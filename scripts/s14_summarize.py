#!/usr/bin/env python3
"""s14 per-arm STD-ACC and STD-COST tables (methods.md section 0). 0 LLM calls.

Reads one or more run folders written by scripts/s14_replay.py (predictions.jsonl, calls.jsonl, manifest.json).
- A run with manifest status INVALID_MODEL is refused: a non-ERN row must never enter an ERN table.
- Rows whose text came from the reasoning channel (`text_source == reasoning_fallback`) are excluded from accuracy and
  counted in their own column, so a reasoning dump is never scored as an answer.
- With --baseline, adds paired W/L and the exact sign test against that run on shared qids.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

from loguru import logger

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lme import s14_stats  # noqa: E402


def _jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _pct(values: list[float], q: float) -> float | None:
    if not values:
        return None
    s = sorted(values)
    return round(s[min(len(s) - 1, int(q * len(s)))], 1)


def load_run(run: Path, allow_fake: bool = False) -> dict:
    manifest = json.loads((run / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("status") == "INVALID_MODEL":
        raise SystemExit(f"{run}: status INVALID_MODEL, refusing to summarise")
    if manifest.get("mode") == "fake" and not allow_fake:
        raise SystemExit(f"{run}: fake run, pass --allow-fake to summarise it")
    return {"run": run, "manifest": manifest, "rows": _jsonl(run / "predictions.jsonl"), "calls": _jsonl(run / "calls.jsonl")}


def std_acc(rows: list[dict]) -> dict:
    scored = [r for r in rows if r.get("text_source") != "reasoning_fallback"]
    excluded = len(rows) - len(scored)
    ok = [r for r in scored if r["correct"] is True]
    is_abs = lambda r: r["question_id"].endswith("_abs")  # noqa: E731
    abs_rows = [r for r in scored if is_abs(r)]
    plain_wrong = [r for r in scored if not is_abs(r) and r["correct"] is not True]
    ratios = [len(str(r["answer"])) / max(1, len(str(r["gold"]))) for r in scored]
    by_type: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    for r in scored:
        by_type[r["question_type"]][0] += int(r["correct"] is True)
        by_type[r["question_type"]][1] += 1
    return {
        "n": len(scored),
        "excluded_reasoning_fallback": excluded,
        "correct": len(ok),
        "wrong": len(scored) - len(ok),
        "over_abs": sum(1 for r in plain_wrong if r.get("abstained")),
        "over_ans_on_abs": sum(1 for r in abs_rows if not r.get("abstained")),
        "abs_correct": sum(1 for r in abs_rows if r["correct"] is True),
        "abs_n": len(abs_rows),
        "gold_pack_status": dict(Counter(r.get("gold_pack_status") for r in scored)),
        "correct_by_gold_pack_status": {
            st: f"{sum(1 for r in scored if r.get('gold_pack_status') == st and r['correct'] is True)}/{sum(1 for r in scored if r.get('gold_pack_status') == st)}"
            for st in sorted({str(r.get("gold_pack_status")) for r in scored})
        },
        "per_type": {t: f"{c}/{n}" for t, (c, n) in sorted(by_type.items())},
        "median_answer_to_gold_len": round(statistics.median(ratios), 2) if ratios else None,
        "answers_over_3x_gold": sum(1 for x in ratios if x > 3),
    }


def std_cost(rows: list[dict], calls: list[dict], wall_s: float | None = None) -> dict:
    n = max(1, len(rows))
    real = [c for c in calls if c.get("real_call")]
    by_role = Counter(c["role"] for c in real)
    lat = [c["latency_ms"] for c in real if c.get("latency_ms") is not None]
    rt = [c["reasoning_tokens"] for c in real if c.get("reasoning_tokens") is not None]
    reads = [r for r in rows if r.get("tokens_in") is not None]
    failed = [c for c in calls if not c.get("ok") and not c.get("cached")]
    discarded = [c for c in failed if any(str(f).startswith("discarded:") for f in c.get("flags") or [])]
    return {
        "attempts": len(real),
        "failed_attempts": len(failed) - len(discarded),
        "attempts_429": sum(1 for c in failed if c.get("http_status") == 429),
        "discarded_attempts": len(discarded),
        "discarded_tokens_out": sum(c.get("tokens_out") or 0 for c in discarded),
        "calls_per_q_by_role": {k: round(v / n, 2) for k, v in sorted(by_role.items())},
        "tokens_in_per_q": round(sum(c.get("tokens_in") or 0 for c in real) / n, 1),
        "tokens_out_per_q": round(sum(c.get("tokens_out") or 0 for c in real) / n, 1),
        "reasoning_tokens_reported": len(rt),
        "reasoning_tokens_total": sum(rt) if rt else None,
        "reader_context_tokens_median": statistics.median(r["tokens_in"] for r in reads) if reads else None,
        "latency_ms_p50": _pct(lat, 0.5),
        "latency_ms_p95": _pct(lat, 0.95),
        "wall_s": wall_s,
        "finish_reason": dict(Counter(c.get("finish_reason") for c in real)),
        "cap_hits": sum(1 for c in real + discarded if c.get("finish_reason") == "length"),
        "parse_failure_rate": round(sum(1 for r in rows if r.get("parse_fallback")) / n, 3),
    }


def summarise(run: dict, baseline: dict | None = None) -> dict:
    out = {"arm": run["manifest"].get("arch"), "model_label": run["manifest"].get("model_label"), "run": str(run["run"]),
           "STD-ACC": std_acc(run["rows"]), "STD-COST": std_cost(run["rows"], run["calls"])}
    if baseline is not None:
        mismatch = {k: (baseline["manifest"].get(k), run["manifest"].get(k)) for k in ("set", "set_status", "judge")
                    if baseline["manifest"].get(k) != run["manifest"].get(k)}
        if mismatch:
            raise SystemExit(f"refusing paired table across different set/set_status/judge: {mismatch}")
        verdict = lambda rows: {r["question_id"]: r["correct"] is True for r in rows if r.get("text_source") != "reasoning_fallback"}  # noqa: E731
        out["paired_vs_baseline"] = {"baseline": str(baseline["run"]), **s14_stats.paired(verdict(baseline["rows"]), verdict(run["rows"]))}
        # Reader-gain evidence uses rows whose pack holds ALL gold; PARTIAL/ABSENT rows are retrieval failures (audit r1 #7).
        usable = {r["question_id"] for r in s14_stats.exclude_non_all_gold(run["rows"])}
        gain = lambda rows: {q: v for q, v in verdict(rows).items() if q in usable}  # noqa: E731
        out["paired_vs_baseline_all_gold"] = {"baseline": str(baseline["run"]), **s14_stats.paired(gain(baseline["rows"]), gain(run["rows"]))}
    return out


def to_markdown(summaries: list[dict]) -> str:
    lines = ["| arm | n | correct | OVER-ABS | OVER-ANS(_abs) | tok in/q | tok out/q | calls/q | lat p50 ms | parse fail |", "|---|---|---|---|---|---|---|---|---|---|"]
    for s in summaries:
        a, c = s["STD-ACC"], s["STD-COST"]
        lines.append(f"| {s['arm']} ({s['model_label']}) | {a['n']} | {a['correct']} | {a['over_abs']} | {a['over_ans_on_abs']} | "
                     f"{c['tokens_in_per_q']} | {c['tokens_out_per_q']} | {round(sum(c['calls_per_q_by_role'].values()), 2)} | "
                     f"{c['latency_ms_p50']} | {c['parse_failure_rate']} |")
    return "\n".join(lines) + "\n"


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("runs", nargs="+", type=Path)
    p.add_argument("--baseline", type=Path)
    p.add_argument("--allow-fake", action="store_true")
    p.add_argument("--out", type=Path, help="write summary json + md next to this stem")
    args = p.parse_args()
    base = load_run(args.baseline, args.allow_fake) if args.baseline else None
    summaries = [summarise(load_run(r, args.allow_fake), base) for r in args.runs]
    text = to_markdown(summaries)
    print(text)
    if args.out:
        args.out.with_suffix(".json").write_text(json.dumps(summaries, indent=2) + "\n", encoding="utf-8")
        args.out.with_suffix(".md").write_text(text, encoding="utf-8")
        logger.info("wrote {}.json/.md", args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
