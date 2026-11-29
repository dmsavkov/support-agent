#!/usr/bin/env python3
"""Zero-call: gold-pack status (ALL/PARTIAL/ABSENT) for fresh_v1 on its freshly built A72 pack run, plus the replay set file.

Status comes from retrieval (analysis.s10.gold_mark), never from reader output. Mirrors scripts/s13_m_gold_status.py.
Outputs (spec/stages/s13-reader-robustness/artifacts/): fresh_v1-gold-pack-status.jsonl, fresh_v1.json (replay set).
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
from lme import leak_guard as lg  # noqa: E402

ART = ROOT / "spec/stages/s13-reader-robustness/artifacts"
RUN = "results/lme/A72/20261128_104257"  # full 40-qid pack build (canary 20261128_104232 holds 1 qid, unused)


def main() -> None:
    qids = json.loads((ART / "fresh_v1_qids.json").read_text(encoding="utf-8"))
    # fresh_v1 is on the ban list after retirement; check against the development sets only.
    lg.assert_disjoint(qids, "fresh_v1", {k: v for k, v in lg.ban_sets().items() if k != "fresh_v1"})
    data = json.loads((ROOT / "data/longmemeval_s_cleaned.json").read_text(encoding="utf-8"))
    by_qid = {r["question_id"]: r for r in data}
    preds = {}
    for line in (ROOT / RUN / "predictions.jsonl").read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            preds[row["question_id"]] = row
    assert sorted(preds) == sorted(qids), "pack run qids differ from the frozen fresh_v1 list"
    counts: Counter = Counter()
    items = []
    with (ART / "fresh_v1-gold-pack-status.jsonl").open("w", encoding="utf-8") as fh:
        for q in qids:
            p = preds[q]
            info = gold_spans_for_row(
                by_qid[q],
                reader_context_ids=list(p.get("reader_context_ids") or []),
                ranked_session_ids=list(p.get("ranked_session_ids") or []),
                reader_context_ids_remapped=list(p.get("reader_context_ids_remapped") or []),
            )
            status = info["gold_pack_status"]
            counts[status] += 1
            fh.write(json.dumps({"set": "fresh_v1", "arch": "A72", "qid": q, "gold_pack_status": status}) + "\n")
            items.append({"qid": q, "context_run": RUN, "gold_pack_status": status})
    (ART / "fresh_v1.json").write_text(json.dumps({"n": len(items), "items": items}, indent=1) + "\n", encoding="utf-8")
    abs_n = sum(q.endswith("_abs") for q in qids)
    primary = sum(1 for it in items if it["gold_pack_status"] == "ALL" and not it["qid"].endswith("_abs"))
    logger.info("fresh_v1 pack status {} ({} _abs); primary board (ALL-gold, answerable) n={}", dict(counts), abs_n, primary)


if __name__ == "__main__":
    main()
