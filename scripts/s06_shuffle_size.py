#!/usr/bin/env python3
"""SC7 helper: shuffle + ledger replay for one already-measured batch size.

Used when a prior rejudge chose a smaller size after the larger size failed
shuffle, but did not re-shuffle the smaller size.
"""

from __future__ import annotations

import argparse
import json
import os
import random
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lme.batching import (  # noqa: E402
    ItemLedger,
    disagree_set,
    judge_item_from_prediction,
    load_guards,
    position_ok,
)
from lme.config import load_run_config  # noqa: E402
from lme.judge_batch import dump_jsonl, run_judge_pass  # noqa: E402
from lme.llm import Budget, OpenRouterLLM  # noqa: E402


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--model", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--size", type=int, required=True)
    p.add_argument("--max-calls", type=int, default=40)
    args = p.parse_args()

    stage = ROOT / "spec" / "stages" / "s06-performance"
    checks = stage / "checks"
    sample = _load_json(checks / "sample-ids.json")
    rules = _load_json(checks / "pass-rules.json")
    guards = load_guards(checks / "reference-guards.json")
    out_dir = Path(args.out)
    if not out_dir.is_absolute():
        out_dir = ROOT / out_dir
    summary = _load_json(out_dir / "summary.json")
    labels_path = out_dir / "labels.json"
    labels_blob = _load_json(labels_path) if labels_path.exists() else {}

    rows: dict[str, dict] = {}
    for arch_meta in sample["arches"]:
        arch = arch_meta["arch"]
        run = arch_meta["run"]
        path = ROOT / "results" / "lme" / arch / run / "predictions.jsonl"
        by_qid = {
            json.loads(line)["question_id"]: json.loads(line)
            for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        }
        for item in sample["items"]:
            if item["arch"] != arch or item["run"] != run:
                continue
            rows[item["id"]] = by_qid[item["qid"]]

    study_items = [
        judge_item_from_prediction(item_id=it["id"], row=rows[it["id"]]) for it in sample["items"]
    ]
    laguna80 = {it["id"]: bool(it["laguna_label"]) for it in sample["items"]}
    size_labels = (labels_blob.get("sizes") or {}).get(str(args.size)) or {}
    if not size_labels:
        raise SystemExit(f"no labels for size {args.size} in {labels_path}")

    cfg = load_run_config(ROOT, "A72")
    llm = OpenRouterLLM(
        api_key=os.environ.get("OPENROUTER_API_KEY", ""),
        budget=Budget(args.max_calls),
        temperature=0,
        cache_dir=ROOT / "cache" / "llm" / "s" / "v2",
        setting="s",
        prompt_version="v1",
        default_fallbacks=[],
    )
    ledger = ItemLedger(ROOT, setting="s")

    rng = random.Random(int(rules["batch"]["shuffle_seed"]))
    shuffled = [it.item_id for it in study_items]
    rng.shuffle(shuffled)
    sh = run_judge_pass(
        llm,
        study_items,
        model=args.model,
        batch_size=args.size,
        max_tokens=int(rules["batch"]["judge_max_tokens"]),
        setting="s",
        ledger=ledger,
        read_item_cache=False,
        guards=guards,
        fallbacks=[],
        seed=42,
        shuffle_ids=shuffled,
        length_retry_tokens=int(rules["batch"]["length_retry_max_tokens"]),
    )
    dump_jsonl(out_dir / f"shuffle{args.size}.prompts.jsonl", sh.prompts)
    dump_jsonl(out_dir / f"shuffle{args.size}.replies.jsonl", sh.replies)

    first = {i: bool(v) for i, v in size_labels.items()}
    second = dict(sh.study_labels)
    d1 = disagree_set(first, laguna80)
    d2 = disagree_set(second, laguna80)
    pos_ok, pos_errs = position_ok(
        first_disagree=d1,
        second_disagree=d2,
        named_qids=list(rules["batch"]["named_qids_same_label"]),
        labels_a=first,
        labels_b=second,
        max_diff=int(rules["batch"]["position_disagree_set_max_diff"]),
    )

    replay = run_judge_pass(
        llm,
        study_items,
        model=args.model,
        batch_size=args.size,
        max_tokens=int(rules["batch"]["judge_max_tokens"]),
        setting="s",
        ledger=ledger,
        read_item_cache=True,
        guards=guards,
        fallbacks=[],
        seed=42,
        length_retry_tokens=int(rules["batch"]["length_retry_max_tokens"]),
    )

    note = {
        "written": datetime.now(timezone.utc).isoformat(),
        "model": args.model,
        "size": args.size,
        "shuffle_real_calls": sh.real_calls,
        "replay_real_calls": replay.real_calls,
        "replay_ledger_hits": replay.ledger_hits,
        "disagree_a": sorted(d1),
        "disagree_b": sorted(d2),
        "symmetric_diff": sorted(d1.symmetric_difference(d2)),
        "position_ok": pos_ok,
        "position_errors": pos_errs,
    }
    (out_dir / f"shuffle{args.size}.supplement.json").write_text(
        json.dumps(note, indent=2) + "\n", encoding="utf-8"
    )

    report = (out_dir / "report.md").read_text(encoding="utf-8")
    addon = [
        "",
        f"## Shuffle supplement (size {args.size}, seed {rules['batch']['shuffle_seed']})",
        f"Written: {note['written']}",
        f"Disagree-set A: {note['disagree_a']}",
        f"Disagree-set B: {note['disagree_b']}",
        f"Symmetric diff: {note['symmetric_diff']}",
        f"Position pass: {pos_ok} {pos_errs}",
        f"Shuffle real calls: {sh.real_calls}",
        f"Replay real calls: {replay.real_calls} (expect 0); ledger hits {replay.ledger_hits}",
        "",
    ]
    if pos_ok:
        addon.append(f"## Chosen batch size after shuffle supplement: **{args.size}**")
        summary["chosen_size"] = args.size
    else:
        addon.append(f"STOP: shuffle size {args.size} failed position check")
    call_counts = dict(summary.get("call_counts") or {})
    call_counts[f"shuffle_{args.size}"] = sh.real_calls
    call_counts[f"replay_{args.size}"] = replay.real_calls
    summary["call_counts"] = call_counts
    summary["total_real"] = int(summary.get("total_real") or 0) + sh.real_calls + replay.real_calls
    summary["shuffle_supplement"] = note
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    (out_dir / "report.md").write_text(report.rstrip() + "\n" + "\n".join(addon) + "\n", encoding="utf-8")
    print(json.dumps(note, indent=2))
    return 0 if pos_ok and replay.real_calls == 0 else 4


if __name__ == "__main__":
    raise SystemExit(main())
