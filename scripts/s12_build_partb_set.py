#!/usr/bin/env python3
"""Build Part B qid set: OVER-ABS with gold_pack_status=ALL + _abs guard."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from analysis.s10.gold_mark import gold_spans_for_row  # noqa: E402
from analysis.s10.inventory import load_predictions  # noqa: E402
from analysis.s10.pins import BASELINE_A72_HARD30  # noqa: E402
from analysis.s10.prompts_extract import load_memories  # noqa: E402
from lme.data import load_rows  # noqa: E402

STAGE = ROOT / "spec/stages/s12-reader-abs"
CODED = ROOT / "spec/stages/s10-error-analysis/artifacts/report-full-coded-index.json"
A72_HARD30 = ROOT / BASELINE_A72_HARD30
A72_POOL120 = ROOT / "results/lme/A72/20261105_131455"


def _pack_for(row: dict, dataset_row: dict) -> str:
    info = gold_spans_for_row(
        dataset_row,
        reader_context_ids=list(row.get("reader_context_ids") or []),
        ranked_session_ids=list(row.get("ranked_session_ids") or []),
        reader_context_ids_remapped=list(row.get("reader_context_ids_remapped") or []),
    )
    return info["gold_pack_status"]


def main() -> None:
    dataset = {r["question_id"]: r for r in load_rows(ROOT / "data/longmemeval_s_cleaned.json")}
    coded = json.loads(CODED.read_text(encoding="utf-8"))
    over_qids = sorted({r["qid"] for r in coded if r.get("primary") == "OVER-ABS"})

    hard_preds = {r["question_id"]: r for r in load_predictions(A72_HARD30)}
    pool_preds = {r["question_id"]: r for r in load_predictions(A72_POOL120)}
    hard_mem = load_memories(A72_HARD30)
    pool_mem = load_memories(A72_POOL120)

    over_rows = []
    dropped = []
    for qid in over_qids:
        if qid in hard_preds:
            src, pred, mem = "hard30", hard_preds[qid], hard_mem.get(qid)
        elif qid in pool_preds:
            src, pred, mem = "pool120", pool_preds[qid], pool_mem.get(qid)
        else:
            dropped.append({"qid": qid, "reason": "missing_a72_pred"})
            continue
        pack = _pack_for(pred, dataset[qid])
        entry = {
            "qid": qid,
            "bucket": "over_abs",
            "set": src,
            "gold_pack_status": pack,
            "context_run": str(
                (A72_HARD30 if src == "hard30" else A72_POOL120).relative_to(ROOT)
            ),
            "has_memory": bool(mem),
            "question_type": pred.get("question_type"),
            "gold": pred.get("gold"),
            "r0_answer": pred.get("answer"),
            "r0_judge_label": pred.get("judge_label"),
            "r0_abstained": bool(pred.get("abstained")),
        }
        if pack == "ALL" and mem:
            over_rows.append(entry)
        else:
            dropped.append({**entry, "reason": f"pack={pack} mem={bool(mem)}"})

    abs_rows = []
    for src, preds, mems, run in (
        ("hard30", hard_preds, hard_mem, A72_HARD30),
        ("pool120", pool_preds, pool_mem, A72_POOL120),
    ):
        for qid, pred in preds.items():
            if not str(qid).endswith("_abs"):
                continue
            # Prefer hard30 when both have the same abs qid
            if any(r["qid"] == qid for r in abs_rows):
                continue
            mem = mems.get(qid)
            abs_rows.append(
                {
                    "qid": qid,
                    "bucket": "abs_guard",
                    "set": src,
                    "gold_pack_status": _pack_for(pred, dataset[qid]) if qid in dataset else None,
                    "context_run": str(run.relative_to(ROOT)),
                    "has_memory": bool(mem),
                    "question_type": pred.get("question_type"),
                    "gold": pred.get("gold"),
                    "r0_answer": pred.get("answer"),
                    "r0_judge_label": pred.get("judge_label"),
                    "r0_abstained": bool(pred.get("abstained")),
                }
            )

    items = over_rows + abs_rows
    smoke = []
    # smoke3: 2 OVER-ABS + 1 abs if available
    for row in over_rows[:2]:
        smoke.append(row["qid"])
    if abs_rows:
        smoke.append(abs_rows[0]["qid"])
    while len(smoke) < 3 and len(over_rows) > len(smoke):
        smoke.append(over_rows[len(smoke)]["qid"])

    payload = {
        "n_over_abs_all": len(over_rows),
        "n_abs_guard": len(abs_rows),
        "n_total": len(items),
        "smoke3": smoke,
        "dropped": dropped,
        "items": items,
    }
    out = STAGE / "artifacts" / "partb-set.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (STAGE / "artifacts" / "partb-smoke3.json").write_text(
        json.dumps(smoke, indent=2) + "\n", encoding="utf-8"
    )
    print(f"OVER-ABS ALL={len(over_rows)} abs_guard={len(abs_rows)} smoke3={smoke}")
    print(f"wrote {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
