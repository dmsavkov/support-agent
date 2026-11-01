#!/usr/bin/env python3
"""SC7 step 2: validate answerer batching on frozen reader prompts (16 then 8)."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lme.batching import (  # noqa: E402
    BatchError,
    ReadItem,
    answers_match,
    chunk_items,
    pack_read_batch,
    parse_read_batch_reply,
    validate_read_batch_size,
)
from lme.llm import Budget, FakeLLM, OpenRouterLLM  # noqa: E402

STAGE = ROOT / "spec" / "stages" / "s06-performance"
OUT_DEFAULT = STAGE / "checks" / "answerer-validation"
PINNED = [
    {"arch": "A72", "run": "20261030_230800"},
    {"arch": "A47", "run": "20261030_231155"},
]
_SECTION = re.compile(r"(?m)^##\s+(\S+)\s*$")


def _load_prompts_md(path: Path) -> tuple[str, dict[str, str]]:
    text = path.read_text(encoding="utf-8")
    # System prompt sits between the intro and the first ## qid section.
    parts = _SECTION.split(text)
    # parts[0]=preamble, then (qid, body)* 
    if len(parts) < 3:
        raise RuntimeError(f"no qid sections in {path}")
    preamble = parts[0]
    sys_m = re.search(r"(?is)System prompt:\s*\n(.*)$", preamble)
    system = (sys_m.group(1).strip() if sys_m else "").strip()
    by_qid: dict[str, str] = {}
    for i in range(1, len(parts), 2):
        qid = parts[i].strip()
        body = parts[i + 1].strip() if i + 1 < len(parts) else ""
        by_qid[qid] = body
    return system, by_qid


def _load_items() -> list[ReadItem]:
    items: list[ReadItem] = []
    for pin in PINNED:
        run_dir = ROOT / "results" / "lme" / pin["arch"] / pin["run"]
        system, by_qid = _load_prompts_md(run_dir / "prompts.md")
        preds = {
            json.loads(line)["question_id"]: json.loads(line)
            for line in (run_dir / "predictions.jsonl").read_text(encoding="utf-8").splitlines()
            if line.strip()
        }
        for qid, row in preds.items():
            if qid not in by_qid:
                raise RuntimeError(f"missing prompt for {pin['arch']}/{pin['run']}/{qid}")
            items.append(
                ReadItem(
                    item_id=f"{pin['arch']}/{pin['run']}/{qid}",
                    user_prompt=by_qid[qid],
                    saved_answer=str(row.get("answer") or ""),
                    system_prompt=system,
                )
            )
    return items


def _fake_reply(spec) -> str:
    lines = []
    for it in spec.items:
        lines.append(f"Item {it.item_id}")
        lines.append(f"ANSWER: {it.saved_answer or 'fake'}")
        lines.append("EVIDENCE: none")
        lines.append("")
    return "\n".join(lines)


def _run_size(
    *,
    llm,
    items: list[ReadItem],
    size: int,
    model: str,
    max_tokens: int,
    out_dir: Path,
    fake: bool,
) -> dict:
    validate_read_batch_size(size)
    chunks = chunk_items(items, size)
    # Cap: SC7 allows at most 2 real packed calls for the intended sizes (16 and 8).
    # For size 16 take the first chunk only; for size 8 take the first chunk only.
    # That uses 16 + 8 frozen prompts across the two size trials.
    chunks = chunks[:1]
    prompts = []
    replies = []
    comparisons = []
    real_calls = 0
    ok = True
    errors: list[str] = []
    for bi, chunk in enumerate(chunks):
        spec = pack_read_batch(chunk, batch_index=bi)
        messages = []
        if chunk[0].system_prompt:
            messages.append({"role": "system", "content": chunk[0].system_prompt})
        messages.append({"role": "user", "content": spec.prompt})
        prompts.append(
            {
                "batch_index": bi,
                "batch_size": size,
                "study_ids": list(spec.study_ids),
                "prompt_chars": len(spec.prompt),
                "prompt": spec.prompt,
            }
        )
        if fake:
            text = _fake_reply(spec)
            finish = "stop"
            used_model = "fake-reader"
        else:
            judged = llm.chat(
                messages,
                model=model,
                max_tokens=max_tokens,
                role="read",
                temperature=0,
                fallbacks=[],
                seed=42 + bi,
                prompt_version="v1",
                setting="s",
            )
            if getattr(judged, "real", False):
                real_calls += 1
            text = judged.text
            finish = str(getattr(judged, "finish_reason", "stop"))
            used_model = judged.model
        replies.append(
            {
                "batch_index": bi,
                "batch_size": size,
                "raw": text,
                "model": used_model,
                "finish_reason": finish,
            }
        )
        if finish == "length":
            ok = False
            errors.append(f"size {size} batch {bi} finish_reason=length")
            continue
        try:
            parsed = parse_read_batch_reply(text, list(spec.study_ids))
        except BatchError as exc:
            ok = False
            errors.append(f"size {size} batch {bi} parse: {exc}")
            continue
        for it in chunk:
            bat = parsed.answers.get(it.item_id, "")
            exact, norm = answers_match(bat, it.saved_answer)
            comparisons.append(
                {
                    "id": it.item_id,
                    "saved": it.saved_answer,
                    "batched": bat,
                    "exact": exact,
                    "normalized": norm,
                    "evidence": parsed.evidence.get(it.item_id, ""),
                }
            )
    (out_dir / f"batch{size}.prompts.jsonl").write_text(
        "\n".join(json.dumps(r) for r in prompts) + ("\n" if prompts else ""),
        encoding="utf-8",
    )
    (out_dir / f"batch{size}.replies.jsonl").write_text(
        "\n".join(json.dumps(r) for r in replies) + ("\n" if replies else ""),
        encoding="utf-8",
    )
    (out_dir / f"batch{size}.comparison.json").write_text(
        json.dumps({"ok": ok, "errors": errors, "rows": comparisons}, indent=2) + "\n",
        encoding="utf-8",
    )
    n = len(comparisons)
    exact_n = sum(1 for r in comparisons if r["exact"])
    norm_n = sum(1 for r in comparisons if r["normalized"])
    return {
        "ok": ok and n > 0 and not errors,
        "errors": errors,
        "real_calls": real_calls,
        "n": n,
        "exact": exact_n,
        "normalized": norm_n,
        "exact_rate": (exact_n / n) if n else 0.0,
        "normalized_rate": (norm_n / n) if n else 0.0,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--fake", action="store_true")
    ap.add_argument("--out", default=str(OUT_DEFAULT))
    ap.add_argument("--model", default="nvidia/nemotron-3.5-super-vl:free")
    ap.add_argument("--max-tokens", type=int, default=4000)
    ap.add_argument("--max-calls", type=int, default=4)
    args = ap.parse_args()

    out_dir = Path(args.out)
    if not out_dir.is_absolute():
        out_dir = ROOT / out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    items = _load_items()
    # Prefer a mixed 16: first 8 from A72, first 8 from A47 when available.
    a72 = [it for it in items if it.item_id.startswith("A72/")]
    a47 = [it for it in items if it.item_id.startswith("A47/")]
    ordered = a72[:8] + a47[:8]
    if len(ordered) < 16:
        ordered = items[:16]
    inputs = [
        {
            "id": it.item_id,
            "saved_answer": it.saved_answer,
            "user_prompt_chars": len(it.user_prompt),
            "system_prompt_chars": len(it.system_prompt),
        }
        for it in ordered
    ]
    (out_dir / "inputs.json").write_text(json.dumps(inputs, indent=2) + "\n", encoding="utf-8")

    if args.fake:
        llm = FakeLLM()
    else:
        llm = OpenRouterLLM(
            api_key=os.environ.get("OPENROUTER_API_KEY", ""),
            budget=Budget(args.max_calls),
            temperature=0,
            cache_dir=ROOT / "cache" / "llm" / "s" / "v2",
            setting="s",
            prompt_version="v1",
            default_fallbacks=[],
        )

    report = [
        "# s06 answerer-batch validation",
        f"Written: {datetime.now(timezone.utc).isoformat()}",
        f"Mode: {'fake' if args.fake else 'real'}",
        f"Reader model: `{args.model}`",
        f"Items: {len(ordered)} frozen prompts from A72+A47 debug8",
        "",
    ]
    results: dict[str, dict] = {}
    chosen = None
    total_real = 0
    for size in (16, 8):
        if total_real >= args.max_calls:
            report.append(f"STOP: real calls {total_real} >= cap {args.max_calls}")
            break
        # For size 8 after a size-16 attempt, use the first 8 of the same ordered list.
        subset = ordered[:size]
        res = _run_size(
            llm=llm,
            items=subset,
            size=size,
            model=args.model,
            max_tokens=args.max_tokens,
            out_dir=out_dir,
            fake=args.fake,
        )
        results[str(size)] = res
        total_real += res["real_calls"]
        report += [
            f"## Batch {size}",
            f"ok={res['ok']} exact={res['exact']}/{res['n']} "
            f"normalized={res['normalized']}/{res['n']} "
            f"real_calls={res['real_calls']}",
            f"errors={res['errors']}",
            "",
        ]
        if res["ok"] and res["normalized_rate"] >= 0.75:
            if chosen is None or size > chosen:
                chosen = size
    summary = {
        "model": args.model,
        "chosen_size": chosen,
        "total_real": total_real,
        "results": results,
        "batch_read_still_off": True,
        "note": "configs/base.yaml batch.read stays 0 until step-2 audit accepts a size",
    }
    report.append(f"## Chosen read batch size: **{chosen}**" if chosen else "## No size passed")
    (out_dir / "report.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print("\n".join(report))
    return 0 if (args.fake or chosen is not None or results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
