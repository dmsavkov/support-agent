#!/usr/bin/env python3
"""s14 Q-method retrieval-recall screen (methods.md section 6, shared screen). 0 model calls.

  python3 scripts/s14_query_screen.py --arch S14-PACK-A75-M --qids-file sets/m_union61.json --history data/bench/m_union61.json \
      --set-name union61 --methods Q1 Q3 Q7

For each question the baseline pack (same arch, raw query) and each method pack are built with `NoLLM`, then compared on
the S1 measures at the same k: ALL (every gold session is in the final pack), ANY (at least one gold session), and ALL per
question type. A method **passes to the reader** if any of: ALL +2 questions over baseline, ANY +2, or ALL +2 in one type.
The screen is deliberately permissive. It is diagnostic: the screening sets fed s12-s13 selection, so no label is attached.

Methods implemented here (the rule-based, no-call ones):
- Q1  templates by *predicted* type (`lme/s14_query.py`: question text only, never the dataset label); every plan is
      logged with its `fallback` flag; `unknown` falls back to the raw question and is reported as a fallback row.
- Q0+3 control for Q3: the baseline ranking read 3 sessions deeper (same session count, no sweep). A Q3 gain that the
      control also shows is a "more sessions" effect, not a sweep effect; the pass flag still follows the permissive rule
      against the plain baseline, and the control columns are what the reader-stage decision must read.
- Q3  entity sweep: BM25 over all stored sessions for the question's content words, the top `SWEEP_ADD` sessions that are
      not already in the pack are appended (tokens added are reported; this method is NOT at equal tokens).
- Q7  real date window parsed from the question and the question date, hard filter in retrieval with a fall-through to
      the unfiltered plan when no stored session falls in the window (empty-range rate reported).
- Q4  profile pack: fixed STANDING_QUERIES BM25 hits appended (≤ ~1.5k tokens).
- Q5  same as Q4 but STANDING_BY_TYPE[predicted_type] (unknown → other).
Q2, Q6, Q8 need planner/model calls and are not in this script (0-call screen skips them).
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from loguru import logger

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lme import leak_guard as lg  # noqa: E402
from lme import pipeline  # noqa: E402
from lme.s14_packs import build_method_pack, load_pairs, methods_for, standing_pack, sweep_pack  # noqa: E402
from lme.s14_query import (  # noqa: E402
    STANDING_BY_TYPE,
    STANDING_QUERIES,
    filter_by_window,
    parse_qdate,
    parse_window,
    plan_log,
    predict_type,
    q1_queries,
)
from lme.types import QueryPlan  # noqa: E402

SWEEP_ADD = 3
STAGE = ROOT / "spec/stages/s14-closeout"
ZERO_CALL = ("Q1", "Q3", "Q4", "Q5", "Q7")


def _session_dates(instance) -> dict[str, "date"]:
    out = {}
    for s in instance.sessions:
        try:
            out[s.session_id] = parse_qdate(s.date_label)
        except ValueError:
            continue
    return out


class PlanFactory:
    """Replaces `lme.pipeline.plan_query`; keeps the plan log of every question for fallback and empty-range reporting."""

    def __init__(self, method: str) -> None:
        self.method = method
        self.logs: dict[str, dict] = {}

    def __call__(self, llm, instance, methods, **_kw) -> QueryPlan:
        question = instance.question
        if self.method == "Q1":
            predicted = predict_type(question)
            queries = q1_queries(question, predicted) if predicted != "unknown" else [question]
            self.logs[instance.qid] = plan_log(
                instance.qid, "Q1", predicted, queries, parse_ok=True,
                fallback_reason="predicted type unknown (raw question used)" if predicted == "unknown" else None,
            ).model_dump()
            return QueryPlan(queries=tuple(queries))
        if self.method == "Q7":
            window = parse_window(question, instance.question_date_label)
            kept, empty = filter_by_window(_session_dates(instance), window)
            use = window is not None and kept is not None
            self.logs[instance.qid] = plan_log(
                instance.qid, "Q7", predict_type(question), [question], parse_ok=True, window=window, empty_range=empty,
                fallback_reason=None if use else ("empty window: unfiltered" if empty else "no window in question"),
            ).model_dump()
            date_range = (window.start.isoformat(), window.end.isoformat()) if use else None
            return QueryPlan(queries=(question,), date_range=date_range)
        return QueryPlan(queries=(question,))


def status(gold: set[str], in_pack: set[str]) -> str:
    hit = len(gold & in_pack)
    return "ALL" if hit == len(gold) else "ANY" if hit else "ABSENT"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--arch", required=True)
    ap.add_argument("--qids-file", required=True)
    ap.add_argument("--history", required=True)
    ap.add_argument("--set-name", required=True)
    ap.add_argument("--methods", nargs="+", default=["Q1", "Q3", "Q4", "Q5", "Q7"], choices=list(ZERO_CALL))
    ap.add_argument("--limit", type=int)
    ap.add_argument("--out")
    args = ap.parse_args()
    qids = json.loads(Path(args.qids_file).read_text(encoding="utf-8"))
    qids = (qids["ids"] if isinstance(qids, dict) else qids)[: args.limit]
    held = lg.ban_sets()["heldout110"]
    if any(q in held for q in qids):
        raise SystemExit("held-out qids refused (never read)")
    if args.set_name.startswith("fresh"):
        raise SystemExit("the retrieval screen runs on dev sets only; fresh_v2 is for confirmed winners (plan section 7)")
    cfg, methods = methods_for(ROOT, args.arch)
    cfg["data"]["history_path"] = args.history
    pairs = load_pairs(ROOT, cfg, qids)
    rows: dict[str, dict[str, dict]] = defaultdict(dict)
    plan_logs: dict[str, dict] = {}
    real_plan = pipeline.plan_query
    try:
        for row, public, gold in pairs:
            g = set(gold.answer_session_ids)
            base = build_method_pack(cfg, methods, row, public, gold)
            base_ids = set(base.to_original(base.session_ids_remapped))
            rows["Q0"][public.qid] = {"type": gold.question_type, "status": status(g, base_ids), "added_chars": 0}
            # Control for Q3: the same baseline ranking read SWEEP_ADD sessions deeper (equal session count, no sweep).
            deeper = set(base.to_original(base.ranked_remapped[: len(base.session_ids_remapped) + SWEEP_ADD]))
            rows["Q0+3"][public.qid] = {"type": gold.question_type, "status": status(g, deeper | base_ids), "added_chars": 0}
            for m in args.methods:
                if m == "Q3":
                    v = sweep_pack(base, SWEEP_ADD)
                    ids = set(base.to_original(v["session_ids"]))
                    rows[m][public.qid] = {
                        "type": gold.question_type,
                        "status": status(g, ids),
                        "added_sessions": len(v["swept_ids"]),
                        "added_chars": v["added_chars"],
                    }
                    continue
                if m in ("Q4", "Q5"):
                    predicted = predict_type(public.question)
                    if m == "Q4":
                        queries = STANDING_QUERIES
                    else:
                        key = predicted if predicted in STANDING_BY_TYPE else "other"
                        queries = STANDING_BY_TYPE[key]
                    v = standing_pack(base, queries)
                    ids = set(base.to_original(v["session_ids"]))
                    rows[m][public.qid] = {
                        "type": gold.question_type,
                        "status": status(g, ids),
                        "added_sessions": len(v["standing_ids"]),
                        "added_chars": v["added_chars"],
                        "predicted_type": predicted,
                    }
                    plan_logs.setdefault(m, {})[public.qid] = {
                        "method": m,
                        "predicted_type": predicted,
                        "standing_queries": list(queries),
                        "standing_ids": v["standing_ids"],
                        "added_chars": v["added_chars"],
                    }
                    continue
                factory = PlanFactory(m)
                pipeline.plan_query = factory
                try:
                    pack = build_method_pack(cfg, methods, row, public, gold)
                finally:
                    pipeline.plan_query = real_plan
                ids = set(pack.to_original(pack.session_ids_remapped))
                rows[m][public.qid] = {
                    "type": gold.question_type,
                    "status": status(g, ids),
                    "added_chars": 0,
                    "fallback": bool(factory.logs.get(public.qid, {}).get("fallback")),
                }
                plan_logs.setdefault(m, {})[public.qid] = factory.logs.get(public.qid)
            logger.info("{}: {}", public.qid, {m: rows[m][public.qid]["status"] for m in rows})
    finally:
        pipeline.plan_query = real_plan
    report = summarise(rows, args.methods)
    report["arch"], report["set"] = args.arch, args.set_name
    report["plan_logs"] = plan_logs
    report["skipped_need_planner"] = ["Q2", "Q6", "Q8"]
    stem = Path(args.out) if args.out else STAGE / "checks" / "q-screen" / f"{args.arch}__{args.set_name}"
    stem.parent.mkdir(parents=True, exist_ok=True)
    stem.with_suffix(".json").write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    stem.with_suffix(".md").write_text(render_md(report), encoding="utf-8")
    print(render_md(report))
    return 0


def summarise(rows: dict[str, dict[str, dict]], methods: list[str]) -> dict:
    base = rows["Q0"]
    n = len(base)
    out: dict = {"n": n, "methods": {}}

    def counts(r: dict[str, dict]) -> dict:
        c = Counter(v["status"] for v in r.values())
        by_type: dict[str, int] = Counter(v["type"] for v in r.values() if v["status"] == "ALL")
        return {"ALL": c["ALL"], "ANY": c["ALL"] + c["ANY"], "ABSENT": c["ABSENT"], "ALL_by_type": dict(by_type)}

    out["baseline"] = counts(base)
    for m in ["Q0+3", *methods]:
        c = counts(rows[m])
        d_all, d_any = c["ALL"] - out["baseline"]["ALL"], c["ANY"] - out["baseline"]["ANY"]
        types = set(c["ALL_by_type"]) | set(out["baseline"]["ALL_by_type"])
        d_type = {t: c["ALL_by_type"].get(t, 0) - out["baseline"]["ALL_by_type"].get(t, 0) for t in types}
        flips = Counter((base[q]["status"], rows[m][q]["status"]) for q in base)
        fb = [v.get("fallback", False) for v in rows[m].values()]
        out["methods"][m] = {
            **c, "delta_ALL": d_all, "delta_ANY": d_any, "delta_ALL_by_type": d_type,
            "dALL_vs_Q0+3": c["ALL"] - counts(rows["Q0+3"])["ALL"], "dANY_vs_Q0+3": c["ANY"] - counts(rows["Q0+3"])["ANY"],
            "pass_to_reader": bool(d_all >= 2 or d_any >= 2 or any(v >= 2 for v in d_type.values())),
            "flips": {f"{a}->{b}": v for (a, b), v in sorted(flips.items()) if a != b},
            "fallback_rows": sum(fb), "fallback_rate": round(sum(fb) / n, 3),
            "mean_added_chars": round(sum(v["added_chars"] for v in rows[m].values()) / n),
        }
    return out


def render_md(rep: dict) -> str:
    b = rep["baseline"]
    lines = [
        f"# Q retrieval-recall screen: {rep.get('arch')} on {rep.get('set')} (n={rep['n']}, 0 model calls)",
        "",
        "| method | ALL | ANY | ABSENT | dALL | dANY | dALL vs Q0+3 | dANY vs Q0+3 | dALL by type | fallback rate | mean chars added | pass to reader |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|",
        f"| Q0 baseline | {b['ALL']} | {b['ANY']} | {b['ABSENT']} | - | - | - | - | - | - | 0 | - |",
    ]
    for m, r in rep["methods"].items():
        dt = ", ".join(f"{t} {v:+d}" for t, v in sorted(r["delta_ALL_by_type"].items()) if v)
        lines.append(f"| {m} | {r['ALL']} | {r['ANY']} | {r['ABSENT']} | {r['delta_ALL']:+d} | {r['delta_ANY']:+d} | "
                     f"{r['dALL_vs_Q0+3']:+d} | {r['dANY_vs_Q0+3']:+d} | {dt or '-'} | "
                     f"{r['fallback_rate']} | {r['mean_added_chars']} | {'yes' if r['pass_to_reader'] else 'no'} |")
    lines += ["", "Status flips vs baseline: " + "; ".join(f"{m}: {r['flips']}" for m, r in rep["methods"].items()), ""]
    return "\n".join(lines)


if __name__ == "__main__":
    raise SystemExit(main())
