#!/usr/bin/env python3
"""Build fresh-N (0 calls): S questions that pass the leak guard AND have a saved pack.

A "saved pack" = the question has memory text in some saved run directory (the same source replay uses).
No retrieval, no memory rebuild. If N < 25 the script writes no set file: the brief says stop, do not pad.

Output: spec/stages/s13-reader-robustness/checks/fresh-n-report.json (+ .md).
"""

from __future__ import annotations

import json
import os
import sys
from collections import Counter
from pathlib import Path

from loguru import logger

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from analysis.s10.prompts_extract import load_memories  # noqa: E402
from lme import leak_guard as lg  # noqa: E402

MIN_N = 25
OUT = ROOT / "spec/stages/s13-reader-robustness/checks/fresh-n-report"
FRESH_SET = ROOT / "spec/stages/s13-reader-robustness/artifacts/fresh_n.json"


def packs_by_qid(full: set[str]) -> dict[str, list[str]]:
    """full500 qids -> saved run dirs that hold a memory for them."""
    out: dict[str, list[str]] = {}
    for pred in (ROOT / "results/lme").glob("**/predictions.jsonl"):
        run = pred.parent
        if not (run / "items").is_dir():
            continue
        try:
            mem = load_memories(run)
        except Exception as exc:  # unreadable run dirs are not packs; log and move on
            logger.warning("skip {}: {}", run, exc)
            continue
        for q in mem:
            if q in full and mem[q]:
                out.setdefault(q, []).append(str(run.relative_to(ROOT)))
    return out


def main() -> None:
    full = set(lg.load_qids(ROOT / "sets/full500.json"))
    bans = lg.ban_sets()
    held_in_full = bans["heldout110"] & full
    packs = packs_by_qid(full)
    logger.info("{} of {} full500 qids have a saved pack somewhere", len(packs), len(full))

    # Pass the guard: exact + twin, against all six ban sets.
    passing = {q for q in full if not lg.overlaps([q], bans)["exact"] and not lg.overlaps([q], bans)["twin"]}
    exact_only_pass = {q for q in full if not lg.overlaps([q], bans)["exact"]}
    with_pack = {q for q in passing if q in packs}

    data = json.loads((ROOT / "data/longmemeval_s_cleaned.json").read_text(encoding="utf-8"))
    qtype = {r["question_id"]: r["question_type"] for r in data}
    rep = {
        "full500": len(full),
        "ban_sizes": {k: len(v) for k, v in bans.items()},
        "full500_with_saved_pack": len(packs),
        "pass_guard_exact": len(exact_only_pass),
        "pass_guard_exact_and_twin": len(passing),
        "pass_guard_and_saved_pack": len(with_pack),
        "N": len(with_pack),
        "min_n": MIN_N,
        "type_mix_pass_guard_no_pack_needed": dict(Counter(qtype[q] for q in passing)),
        "type_mix_fresh_n": dict(Counter(qtype[q] for q in with_pack)),
        "saved_pack_coverage": {
            name: sum(1 for q in bans[name] if q in packs) for name in bans
        },
        # Every pool120 qid (including any unused remainder of the fresh pool) is a ban set member by definition.
        "pool120_pass_guard": sum(1 for q in bans["pool120"] if q in passing),
        "heldout110_in_full500": len(held_in_full),
        "decision": "BUILT" if len(with_pack) >= MIN_N else "STOP: N < 25, no set written (no padding)",
    }
    if len(with_pack) >= MIN_N:
        FRESH_SET.write_text(json.dumps({"n": len(with_pack), "items": [{"qid": q, "context_run": packs[q][0]} for q in sorted(with_pack)]}, indent=1) + "\n")
    OUT.with_suffix(".json").write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    os.chdir(ROOT)
    main()
