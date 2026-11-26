#!/usr/bin/env python3
"""Zero-call: pick the D2 deep-gold subset on the saved A75 M pack.

Deep-gold = non-`_abs`, gold pack status ALL, and at least one gold session ranked >= 4 in the
retriever ranking (i.e. beyond the top 3 (only 8 qualify at rank >= 6; brief asked ~20, 12 qualify at >= 4)). Those are the questions where a longer pack
adds evidence that a single reader call must find in ~10 sessions. Selection ignores reader outcomes
(no outcome-based cherry-picking); if more than 20 qualify, the first 20 by sha256(qid) are kept.
Output: spec/stages/s13-reader-robustness/artifacts/deep_gold_a75.json
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

from loguru import logger

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from analysis.s10.gold_mark import gold_spans_for_row  # noqa: E402

OUT = ROOT / "spec/stages/s13-reader-robustness/artifacts/deep_gold_a75.json"
RUN = ROOT / "results/lme/A75__m_union61/20261121_224720"
MIN_RANK = 4
MAX_N = 20


def main() -> None:
    bench = json.loads((ROOT / "data/bench/m_union61.json").read_text(encoding="utf-8"))
    rows = bench if isinstance(bench, list) else bench.get("questions") or bench.get("data")
    by_qid = {r["question_id"]: r for r in rows}
    cands: list[dict] = []
    for line in (RUN / "predictions.jsonl").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        pred = json.loads(line)
        qid = pred["question_id"]
        if qid.endswith("_abs"):
            continue
        info = gold_spans_for_row(
            by_qid[qid],
            reader_context_ids=list(pred.get("reader_context_ids") or []),
            ranked_session_ids=list(pred.get("ranked_session_ids") or []),
            reader_context_ids_remapped=list(pred.get("reader_context_ids_remapped") or []),
        )
        ranks = [s["rank_in_ranked"] for s in info["spans"] if s.get("rank_in_ranked")]
        if info["gold_pack_status"] == "ALL" and ranks and max(ranks) >= MIN_RANK:
            cands.append({"qid": qid, "max_gold_rank": max(ranks), "n_pack_sessions": len(pred.get("reader_context_ids") or [])})
    cands.sort(key=lambda c: hashlib.sha256(c["qid"].encode()).hexdigest())
    chosen = cands[:MAX_N]
    logger.info("deep-gold candidates {} -> chosen {}", len(cands), len(chosen))
    OUT.write_text(json.dumps({"n_candidates": len(cands), "min_rank": MIN_RANK, "items": [c["qid"] for c in chosen],
                               "detail": chosen}, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
