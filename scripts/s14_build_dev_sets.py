#!/usr/bin/env python3
"""s14 S1-0 (0 LLM calls): build the two dev sets plan.md section 2 names.

- overabs23: the 23 qids of the s12 noise follow-up (Nemotron-selected, diagnostic only, never a headline).
- dev_x30: 30 rows of m_union61, proportional per question type (largest remainder), seeded sample inside each type.

Dev sets are legitimate to look at; neither is a fresh set and neither goes through the fresh_v2 guard.
Held-out ids are refused.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from collections import Counter
from pathlib import Path

from loguru import logger

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lme import leak_guard as lg  # noqa: E402
from scripts.s14_build_fresh_v2 import allocate  # noqa: E402

ART = ROOT / "spec/stages/s14-closeout/artifacts"
FOLLOWUP = ROOT / "spec/stages/s12-reader-abs/artifacts/followup-nemotron-noise23.jsonl"
UNION61 = ROOT / "data/bench/m_union61.json"
SEED = 20261201
N_X = 30


def overabs23() -> list[str]:
    ids = [json.loads(line)["qid"] for line in FOLLOWUP.read_text().splitlines() if line.strip()]
    assert len(ids) == len(set(ids)) == 23, f"expected 23 unique qids, got {len(ids)}/{len(set(ids))}"
    return sorted(ids)


def dev_x30(rows: list[dict] | None = None, seed: int = SEED, n: int = N_X) -> list[str]:
    rows = rows if rows is not None else json.loads(UNION61.read_text())
    by_type: dict[str, list[str]] = {}
    for r in rows:
        by_type.setdefault(r["question_type"], []).append(r["question_id"])
    alloc = allocate({t: len(v) for t, v in by_type.items()}, n)
    rng = random.Random(seed)
    chosen: list[str] = []
    for t in sorted(by_type):
        pool = sorted(by_type[t])
        chosen += rng.sample(pool, alloc[t])
    return sorted(chosen)


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true", help="rebuild and compare with the saved files, write nothing")
    args = p.parse_args()
    sets = {"overabs23": overabs23(), "dev_x30": dev_x30()}
    union = {r["question_id"]: r["question_type"] for r in json.loads(UNION61.read_text())}
    assert set(sets["dev_x30"]) <= set(union), "dev_x30 must be a subset of m_union61"
    for name, ids in sets.items():
        if set(ids) & lg.ban_sets()["heldout110"]:
            raise SystemExit(f"{name}: held-out qids refused (never read; count only)")
        path = ART / f"{name}.json"
        if args.check:
            assert json.loads(path.read_text()) == ids, f"{name} differs from the saved file"
            logger.info("{} reproduces ({} qids)", name, len(ids))
        else:
            path.write_text(json.dumps(ids, indent=1) + "\n")
            logger.info("wrote {} ({} qids)", path, len(ids))
    logger.info("dev_x30 type mix: {}", dict(Counter(union[q] for q in sets["dev_x30"])))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
