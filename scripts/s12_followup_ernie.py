#!/usr/bin/env python3
"""s12 follow-up: Ernie hard30+val40 + Nemotron noise re-run (cap 120)."""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from analysis.s10.inventory import load_predictions  # noqa: E402
from analysis.s10.pins import BASELINE_A72_HARD30  # noqa: E402
from analysis.s10.prompts_extract import load_memories  # noqa: E402
from lme.batching import JudgeItem  # noqa: E402
from lme.budget_day import add_calls, day_file, ensure_room  # noqa: E402
from lme.judge_batch import run_judge_pass  # noqa: E402
from lme.llm import Budget, LLMCallError, OpenRouterLLM  # noqa: E402
from lme.parse import abstained, abstention_rule_label, parse_reader  # noqa: E402
from lme.prompts import INSTR_DIRECT_V1, READER_USER_TEMPLATE_V1, SYSTEM_READER_V1  # noqa: E402

STAGE = ROOT / "spec/stages/s12-reader-abs"
LEDGER = STAGE / "checks" / "budget-s12-followup.jsonl"
CAP = 120
NEMOTRON = "nvidia/nemotron-3.5-super-vl:free"
ERNIE = "baidu/ernie-5.5-flash-preview:free"
JUDGE = "nvidia/nemotron-3-ultra-550b-a55b:free"
A72_HARD30 = ROOT / BASELINE_A72_HARD30
A72_VAL40 = ROOT / "results/lme/A72/20261101_163235"
BATCH_JUDGE = 8


def _spent() -> int:
    if not LEDGER.exists():
        return 0
    return sum(int(json.loads(l)["real_calls"]) for l in LEDGER.read_text().splitlines() if l.strip())


def _log_spend(tag: str, n: int, extra: dict | None = None) -> None:
    if n <= 0:
        return
    add_calls(day_file(ROOT, {"day_file": "results/lme/_budget/budget_day.json"}), n)
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    rec = {"tag": tag, "real_calls": n, "ts": datetime.now(timezone.utc).isoformat()}
    if extra:
        rec.update(extra)
    with LEDGER.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec) + "\n")


def _messages(question: str, question_date: str, memory: str) -> list[dict]:
    user = READER_USER_TEMPLATE_V1.format(
        instructions=INSTR_DIRECT_V1,
        memory=memory,
        current_date=question_date,
        question=question,
    )
    return [{"role": "system", "content": SYSTEM_READER_V1}, {"role": "user", "content": user}]


def _rescored_label(row: dict) -> bool | None:
    rule = abstention_rule_label(row["question_id"], row.get("answer") or "")
    if rule is not None:
        return rule
    lab = row.get("judge_label")
    return lab if isinstance(lab, bool) else None


def _load_set(set_name: str, run: Path) -> list[dict]:
    preds = load_predictions(run)
    mems = load_memories(run)
    out = []
    for row in preds:
        qid = row["question_id"]
        mem = mems.get(qid)
        if not mem:
            raise RuntimeError(f"missing memory {qid} in {run}")
        out.append(
            {
                "qid": qid,
                "set": set_name,
                "question": row["question"],
                "question_date": row.get("question_date") or "",
                "question_type": row.get("question_type") or "",
                "gold": row.get("gold"),
                "memory": mem,
                "a72_answer": row.get("answer") or "",
                "a72_rescored": _rescored_label(row),
                "a72_abstained": bool(row.get("abstained")),
                "expect_abstain": str(qid).endswith("_abs") or bool(row.get("deletion_abstention")),
            }
        )
    return out


def _read_all(
    llm: OpenRouterLLM,
    items: list[dict],
    *,
    reader_model: str,
    out_path: Path,
    tag: str,
) -> list[dict]:
    done: dict[str, dict] = {}
    if out_path.exists():
        for line in out_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rec = json.loads(line)
                done[rec["qid"]] = rec
    remaining = [it for it in items if it["qid"] not in done]
    print(f"{tag} reader: done={len(done)} remaining={len(remaining)} spent={_spent()}/{CAP}", flush=True)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("a", encoding="utf-8") as fh:
        for it in remaining:
            if _spent() >= CAP:
                raise RuntimeError(f"stage cap {CAP} reached before {it['qid']}")
            before = llm.budget.real_calls
            before_log = len(llm.call_log)
            t0 = time.perf_counter()
            try:
                read = llm.chat(
                    _messages(it["question"], it["question_date"], it["memory"]),
                    model=reader_model,
                    max_tokens=1200,
                    role="read",
                    temperature=0,
                    fallbacks=[],
                    prompt_version="s12-followup-direct",
                    setting="s",
                )
            except LLMCallError as exc:
                err = {
                    **{k: it[k] for k in ("qid", "set", "question", "question_type", "gold")},
                    "error": str(exc),
                    "infra_error": True,
                    "ts": datetime.now(timezone.utc).isoformat(),
                }
                fh.write(json.dumps(err, ensure_ascii=False) + "\n")
                fh.flush()
                print(f"INFRA {tag} {it['qid']}: {exc}", flush=True)
                raise
            answer, cited, parse_fb = parse_reader(read.text)
            q_real = llm.budget.real_calls - before
            # Collect call metrics from new log entries
            new_calls = llm.call_log[before_log:]
            tokens_out = read.tokens_out
            latency_ms = read.latency_ms
            rate_limits = sum(
                1
                for c in new_calls
                if False  # CallRecord doesn't store 429; track via printed logs separately
            )
            rec = {
                "qid": it["qid"],
                "set": it["set"],
                "question": it["question"],
                "question_type": it["question_type"],
                "question_date": it["question_date"],
                "gold": it["gold"],
                "answer": answer,
                "cited": cited,
                "parse_fallback": parse_fb,
                "abstained": abstained(answer),
                "reader_raw": read.text,
                "reader_model": read.model,
                "tokens_in": read.tokens_in,
                "tokens_out": tokens_out,
                "latency_ms": latency_ms,
                "wall_s": time.perf_counter() - t0,
                "real_calls": q_real,
                "finish_reason": read.finish_reason,
                "a72_answer": it["a72_answer"],
                "a72_rescored": it["a72_rescored"],
                "a72_abstained": it["a72_abstained"],
                "expect_abstain": it["expect_abstain"],
                "ts": datetime.now(timezone.utc).isoformat(),
            }
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            fh.flush()
            _log_spend(f"{tag}:read", q_real, {"qid": it["qid"]})
            print(
                f"{tag} {it['qid']} abs={rec['abstained']} tok_out={tokens_out} "
                f"lat_ms={latency_ms} real={q_real} spent={_spent()}",
                flush=True,
            )
    rows = [
        json.loads(l)
        for l in out_path.read_text(encoding="utf-8").splitlines()
        if l.strip() and not json.loads(l).get("infra_error")
    ]
    return rows


def _row_key(row: dict) -> str:
    """Unique key across hard30∩val40 overlap (same qid, different contexts)."""
    return f"{row.get('set') or 'na'}__{row['qid']}"


def _judge_rows(llm: OpenRouterLLM, rows: list[dict], *, tag: str, labels_path: Path) -> list[dict]:
    """Apply abstention rule; batch-judge the rest. Mutates rows with correct/judge_*."""
    existing: dict[str, dict] = {}
    if labels_path.exists():
        for line in labels_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            e = json.loads(line)
            existing[e.get("key") or e["qid"]] = e

    pending_items: list[JudgeItem] = []
    pending_rows: list[dict] = []
    for row in rows:
        key = _row_key(row)
        if key in existing and "correct" in existing[key]:
            e = existing[key]
            row["correct"] = e["correct"]
            row["judge_raw"] = e.get("judge_raw")
            row["judge_model"] = e.get("judge_model")
            continue
        rule = abstention_rule_label(row["qid"], row.get("answer") or "")
        if rule is not None:
            row["correct"] = rule
            row["judge_raw"] = f"rule:abstention:{'yes' if rule else 'no'}"
            row["judge_model"] = "rule:abstention"
            existing[key] = {
                "key": key,
                "qid": row["qid"],
                "set": row.get("set"),
                "correct": rule,
                "judge_raw": row["judge_raw"],
                "judge_model": row["judge_model"],
            }
            continue
        pending_items.append(
            JudgeItem(
                item_id=key,
                question_type=row["question_type"],
                question=row["question"],
                gold=str(row["gold"]),
                answer=row.get("answer") or "",
                abstention=bool(row.get("expect_abstain")),
            )
        )
        pending_rows.append(row)

    print(f"{tag} judge: pending={len(pending_items)} rule_done={len(rows)-len(pending_items)}", flush=True)
    if pending_items:
        if _spent() + max(1, (len(pending_items) + BATCH_JUDGE - 1) // BATCH_JUDGE) > CAP:
            raise RuntimeError(f"judge would exceed stage cap {_spent()}/{CAP}")
        before = llm.budget.real_calls
        result = run_judge_pass(
            llm,
            pending_items,
            model=JUDGE,
            batch_size=BATCH_JUDGE,
            max_tokens=800,
            setting="s",
            ledger=None,
            read_item_cache=False,
            guards=[],
            fallbacks=[],
            seed=42,
        )
        q_real = llm.budget.real_calls - before
        _log_spend(f"{tag}:judge", q_real, {"n_items": len(pending_items), "batch": BATCH_JUDGE})
        if not result.ok:
            raise RuntimeError(f"judge pass failed: {result.errors}")
        by_id = {r.item_id: r for r in result.rows if not r.is_guard}
        for row in pending_rows:
            key = _row_key(row)
            j = by_id[key]
            row["correct"] = j.label
            row["judge_raw"] = j.raw
            row["judge_model"] = j.model
            existing[key] = {
                "key": key,
                "qid": row["qid"],
                "set": row.get("set"),
                "correct": j.label,
                "judge_raw": j.raw,
                "judge_model": j.model,
            }

    labels_path.parent.mkdir(parents=True, exist_ok=True)
    with labels_path.open("w", encoding="utf-8") as fh:
        for key, e in sorted(existing.items()):
            fh.write(json.dumps(e, ensure_ascii=False) + "\n")
    return rows


def _summarize_ernie(rows: list[dict]) -> dict:
    by_set: dict[str, list] = defaultdict(list)
    by_type: dict[str, list] = defaultdict(list)
    for r in rows:
        by_set[r["set"]].append(r)
        by_type[r["question_type"]].append(r)

    def _acc(xs: list[dict], key: str) -> dict:
        labs = [x.get(key) for x in xs if isinstance(x.get(key), bool)]
        n = len(labs)
        c = sum(1 for x in labs if x)
        return {"n": n, "correct": c, "accuracy": (c / n) if n else None}

    sets = {}
    for name, xs in by_set.items():
        sets[name] = {
            "ernie": _acc(xs, "correct"),
            "a72_rescored": _acc(xs, "a72_rescored"),
            "ernie_minus_a72": None,
        }
        e, a = sets[name]["ernie"]["accuracy"], sets[name]["a72_rescored"]["accuracy"]
        if e is not None and a is not None:
            sets[name]["ernie_minus_a72"] = round(e - a, 4)

    types = {}
    for name, xs in sorted(by_type.items()):
        types[name] = {
            "ernie": _acc(xs, "correct"),
            "a72_rescored": _acc(xs, "a72_rescored"),
        }

    abs_rows = [r for r in rows if str(r["qid"]).endswith("_abs")]
    over = [r for r in abs_rows if not r.get("abstained")]
    return {
        "n": len(rows),
        "by_set": sets,
        "by_question_type": types,
        "abs": {
            "n": len(abs_rows),
            "correct_abstain": sum(1 for r in abs_rows if r.get("abstained") and r.get("correct")),
            "over_answer": len(over),
            "over_answer_qids": [r["qid"] for r in over],
            "over_answer_correct": sum(1 for r in over if r.get("correct")),
        },
        "overall": {
            "ernie": _acc(rows, "correct"),
            "a72_rescored": _acc(rows, "a72_rescored"),
        },
    }


def _format_fail(raw: str, answer: str) -> str | None:
    text = raw or ""
    ans = (answer or "").strip()
    if ans in {"<short answer>", "<answer>", "ANSWER:", ""}:
        return "stub"
    if "<short answer>" in text.lower() or ans.startswith("<") and ans.endswith(">"):
        return "stub"
    if "ANSWER:" not in text and not abstained(ans):
        # parse_reader may still salvage last line
        if not ans:
            return "missing_ANSWER"
    if not ans:
        return "empty_answer"
    return None


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--step",
        choices=("ernie", "ernie-judge", "noise", "report", "all"),
        default="all",
    )
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    if os.environ.get("LME_ALLOW_PAID", "").strip() in {"1", "true", "yes"}:
        print("Refuse: unset LME_ALLOW_PAID", file=sys.stderr)
        return 2

    hard = _load_set("hard30", A72_HARD30)
    val = _load_set("val40", A72_VAL40)
    ernie_items = hard + val
    partb = json.loads((STAGE / "artifacts" / "partb-set.json").read_text())
    over_qids = {i["qid"] for i in partb["items"] if i["bucket"] == "over_abs"}
    # Prefer hard30 contexts for OVER-ABS qids when present
    by_qid = {it["qid"]: it for it in hard}
    for it in val:
        by_qid.setdefault(it["qid"], it)
    # OVER-ABS may be pool120-only — load from partb context_run
    noise_items = []
    for it in partb["items"]:
        if it["bucket"] != "over_abs":
            continue
        run = ROOT / it["context_run"]
        preds = {r["question_id"]: r for r in load_predictions(run)}
        mems = load_memories(run)
        row = preds[it["qid"]]
        noise_items.append(
            {
                "qid": it["qid"],
                "set": it["set"],
                "question": row["question"],
                "question_date": row.get("question_date") or "",
                "question_type": row.get("question_type") or "",
                "gold": row.get("gold"),
                "memory": mems[it["qid"]],
                "a72_answer": row.get("answer") or "",
                "a72_rescored": _rescored_label(row),
                "a72_abstained": bool(row.get("abstained")),
                "expect_abstain": False,
            }
        )

    print(
        f"ernie_items={len(ernie_items)} noise_items={len(noise_items)} "
        f"spent={_spent()}/{CAP} dry={args.dry_run}",
        flush=True,
    )
    if args.dry_run:
        return 0

    llm = None
    if args.step in {"ernie", "ernie-judge", "noise", "all"}:
        ensure_room(
            day_file(ROOT, {"day_file": "results/lme/_budget/budget_day.json"}),
            950,
            min(CAP - _spent(), 80),
            soft_cap=750,
            approvals_path=ROOT / "results/lme/_budget/approvals.json",
        )
        llm = OpenRouterLLM(
            api_key=os.environ.get("OPENROUTER_API_KEY", ""),
            budget=Budget(CAP - _spent() + 5),
            temperature=0,
            cache_dir=ROOT / "cache" / "llm" / "s" / "v2",
            setting="s",
            prompt_version="s12-followup",
            default_fallbacks=[],
        )

    ernie_path = STAGE / "artifacts" / "followup-ernie-hard30-val40.jsonl"
    noise_path = STAGE / "artifacts" / "followup-nemotron-noise23.jsonl"
    ernie_labels = STAGE / "artifacts" / "followup-ernie-labels.jsonl"
    noise_labels = STAGE / "artifacts" / "followup-noise-labels.jsonl"

    try:
        if args.step in {"ernie", "all"}:
            rows = _read_all(llm, ernie_items, reader_model=ERNIE, out_path=ernie_path, tag="ernie")
            rows = _judge_rows(llm, rows, tag="ernie", labels_path=ernie_labels)
            with ernie_path.open("w", encoding="utf-8") as fh:
                for r in rows:
                    fh.write(json.dumps(r, ensure_ascii=False) + "\n")
            summary = _summarize_ernie(rows)
            (STAGE / "checks" / "followup-ernie-summary.json").write_text(
                json.dumps(summary, indent=2) + "\n", encoding="utf-8"
            )
            print(json.dumps(summary["by_set"], indent=2))
            print("abs", summary["abs"])

        if args.step == "ernie-judge":
            rows = [
                json.loads(l)
                for l in ernie_path.read_text(encoding="utf-8").splitlines()
                if l.strip() and not json.loads(l).get("infra_error")
            ]
            # Drop stale labels from failed pass (qid-only keys).
            if ernie_labels.exists():
                ernie_labels.unlink()
            rows = _judge_rows(llm, rows, tag="ernie", labels_path=ernie_labels)
            with ernie_path.open("w", encoding="utf-8") as fh:
                for r in rows:
                    fh.write(json.dumps(r, ensure_ascii=False) + "\n")
            summary = _summarize_ernie(rows)
            (STAGE / "checks" / "followup-ernie-summary.json").write_text(
                json.dumps(summary, indent=2) + "\n", encoding="utf-8"
            )
            print(json.dumps(summary["by_set"], indent=2))
            print("abs", summary["abs"])

        if args.step in {"noise", "all"}:
            rows = _read_all(
                llm, noise_items, reader_model=NEMOTRON, out_path=noise_path, tag="noise"
            )
            rows = _judge_rows(llm, rows, tag="noise", labels_path=noise_labels)
            with noise_path.open("w", encoding="utf-8") as fh:
                for r in rows:
                    fh.write(json.dumps(r, ensure_ascii=False) + "\n")
            # Compare to first R0
            r0 = {
                json.loads(l)["qid"]: json.loads(l)
                for l in (STAGE / "artifacts" / "partb-r0.jsonl").read_text().splitlines()
                if l.strip()
            }
            flips = []
            for r in rows:
                base = r0.get(r["qid"])
                if not base:
                    continue
                # Map noise outcome
                if r.get("abstained"):
                    outcome = "abstained"
                elif r.get("correct"):
                    outcome = "correct"
                else:
                    outcome = "wrong_answer"
                r["outcome"] = outcome
                if outcome != base.get("outcome") or (r.get("answer") or "") != (base.get("answer") or ""):
                    flips.append(
                        {
                            "qid": r["qid"],
                            "r0_outcome": base.get("outcome"),
                            "r0_answer": base.get("answer"),
                            "new_outcome": outcome,
                            "new_answer": r.get("answer"),
                            "outcome_changed": outcome != base.get("outcome"),
                        }
                    )
            noise_report = {
                "n": len(rows),
                "outcome_flips": sum(1 for f in flips if f["outcome_changed"]),
                "answer_flips": len(flips),
                "flips": flips,
                "outcomes": dict(Counter(r.get("outcome") for r in rows)),
                "r0_outcomes": dict(
                    Counter(r0[q]["outcome"] for q in over_qids if q in r0)
                ),
            }
            (STAGE / "checks" / "followup-noise23.json").write_text(
                json.dumps(noise_report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
            )
            print(
                f"noise: outcome_flips={noise_report['outcome_flips']} "
                f"answer_flips={noise_report['answer_flips']}",
                flush=True,
            )

    except (LLMCallError, RuntimeError) as exc:
        (STAGE / "checks" / "followup-infra-error.json").write_text(
            json.dumps({"error": str(exc), "spent": _spent(), "ts": datetime.now(timezone.utc).isoformat()}, indent=2)
            + "\n",
            encoding="utf-8",
        )
        print(f"STOP: {exc}", file=sys.stderr)
        return 5

    if args.step in {"report", "all"}:
        # metrics from ernie rows
        if ernie_path.exists():
            rows = [json.loads(l) for l in ernie_path.read_text().splitlines() if l.strip()]
            toks = [r["tokens_out"] for r in rows if r.get("tokens_out") is not None]
            lats = [r["latency_ms"] for r in rows if r.get("latency_ms") is not None]
            # Also Part B R2/R3 ernie if present — metrics from this follow-up only
            fmt = []
            for r in rows:
                kind = _format_fail(r.get("reader_raw") or "", r.get("answer") or "")
                if kind:
                    fmt.append({"qid": r["qid"], "set": r["set"], "kind": kind, "answer": r.get("answer")})
            metrics = {
                "reasoning_setting": {
                    "openrouter_extra_body": {"reasoning": {"enabled": False}},
                    "note": "OpenRouterLLM._create passes reasoning=True which sets enabled:false (disable hidden reasoning)",
                },
                "n_rows": len(rows),
                "mean_tokens_out": (sum(toks) / len(toks)) if toks else None,
                "median_tokens_out": sorted(toks)[len(toks) // 2] if toks else None,
                "mean_latency_ms": (sum(lats) / len(lats)) if lats else None,
                "format_failures_heuristic": fmt,
                "stage_spent": _spent(),
                "cap": CAP,
            }
            (STAGE / "checks" / "followup-ernie-metrics.json").write_text(
                json.dumps(metrics, indent=2) + "\n", encoding="utf-8"
            )
            print(json.dumps(metrics, indent=2))
    print(f"done spent={_spent()}/{CAP}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
