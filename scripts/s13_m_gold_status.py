#!/usr/bin/env python3
"""Zero-call: ALL/PARTIAL/ABSENT gold-pack status for m_union61 on the saved A72/A75/A82 packs.

Mirrors scripts/s12_build_partb_set.py (S) using analysis.s10.gold_mark on the M bench rows.
Output: spec/stages/s13-reader-robustness/artifacts/m-gold-pack-status.jsonl
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

from loguru import logger

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from analysis.s10.gold_mark import gold_spans_for_row  # noqa: E402

OUT = ROOT / "spec/stages/s13-reader-robustness/artifacts/m-gold-pack-status.jsonl"
BENCH = ROOT / "data/bench/m_union61.json"
RUNS = {
    "A72": ROOT / "results/lme/A72__m_union61/20261121_204850",
    "A75": ROOT / "results/lme/A75__m_union61/20261121_224720",
    "A82": ROOT / "results/lme/A82__m_union61/20261122_000607",
}


def main() -> None:
    logger.info("loading M bench {}", BENCH.name)
    bench = json.loads(BENCH.read_text(encoding="utf-8"))
    rows = bench if isinstance(bench, list) else bench.get("questions") or bench.get("data")
    by_qid = {r["question_id"]: r for r in rows}
    qids = json.loads((ROOT / "sets/m_union61.json").read_text(encoding="utf-8"))
    assert set(qids) <= set(by_qid), "bench lacks some m_union61 qids"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    counts: dict[str, Counter] = {}
    with OUT.open("w", encoding="utf-8") as fh:
        for arch, run in RUNS.items():
            counts[arch] = Counter()
            for line in (run / "predictions.jsonl").read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                pred = json.loads(line)
                qid = pred["question_id"]
                info = gold_spans_for_row(
                    by_qid[qid],
                    reader_context_ids=list(pred.get("reader_context_ids") or []),
                    ranked_session_ids=list(pred.get("ranked_session_ids") or []),
                    reader_context_ids_remapped=list(pred.get("reader_context_ids_remapped") or []),
                )
                status = info["gold_pack_status"]
                counts[arch][status] += 1
                fh.write(json.dumps({"set": "m_union61", "arch": arch, "qid": qid,
                                     "gold_pack_status": status}) + "\n")
    for arch, c in counts.items():
        logger.info("{}: {}", arch, dict(c))


if __name__ == "__main__":
    main()
