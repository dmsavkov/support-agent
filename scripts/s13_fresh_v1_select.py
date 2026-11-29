#!/usr/bin/env python3
"""Zero-call: draw fresh-v1 (N=40) from S questions that pass the leak guard, stratified by question type.

Blind to outcomes: only question ids and types are used (the candidates have no saved pack or score).
Allocation = proportional to the guard-passing type mix, largest remainder; draw = seeded sample inside each type.
fresh-v1 is used once for confirmation and then retired to the ban list (lme/leak_guard.py).

Output: spec/stages/s13-reader-robustness/artifacts/fresh_v1_qids.json (list, runner --set input)
        spec/stages/s13-reader-robustness/checks/fresh-v1-selection.json
"""

from __future__ import annotations

import hashlib
import json
import random
import sys
from collections import Counter
from pathlib import Path

from loguru import logger

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lme import leak_guard as lg  # noqa: E402

STAGE = ROOT / "spec/stages/s13-reader-robustness"
QIDS_OUT = STAGE / "artifacts/fresh_v1_qids.json"
REPORT = STAGE / "checks/fresh-v1-selection.json"
N = 40
SEED = 20261128
# Frozen estimate inputs: pool120 pack run cost 135 real calls / 120 questions (A72, batch judge 8, 0 writer calls).
PACK_CALLS_PER_QID = 135 / 120


def allocate(counts: dict[str, int], n: int) -> dict[str, int]:
    total = sum(counts.values())
    raw = {t: n * c / total for t, c in counts.items()}
    alloc = {t: int(v) for t, v in raw.items()}
    for t in sorted(raw, key=lambda t: (raw[t] - alloc[t], t), reverse=True)[: n - sum(alloc.values())]:
        alloc[t] += 1
    return alloc


def main() -> None:
    full = lg.load_qids(ROOT / "sets/full500.json")
    # fresh_v1 is itself on the ban list after retirement; the draw must not exclude its own qids.
    bans = {k: v for k, v in lg.ban_sets().items() if k != "fresh_v1"}
    passing = sorted(q for q in full if not lg.overlaps([q], bans)["exact"] and not lg.overlaps([q], bans)["twin"])
    data = json.loads((ROOT / "data/longmemeval_s_cleaned.json").read_text(encoding="utf-8"))
    qtype = {r["question_id"]: r["question_type"] for r in data}
    by_type: dict[str, list[str]] = {}
    for q in passing:
        by_type.setdefault(qtype[q], []).append(q)
    alloc = allocate({t: len(v) for t, v in by_type.items()}, N)
    rng = random.Random(SEED)
    chosen: list[str] = []
    for t in sorted(by_type):
        chosen += rng.sample(by_type[t], alloc[t])
    chosen.sort()
    lg.assert_disjoint(chosen, "fresh_v1", bans)
    assert len(chosen) == N and len(set(chosen)) == N
    QIDS_OUT.write_text(json.dumps(chosen, indent=1) + "\n", encoding="utf-8")
    sha = hashlib.sha256(QIDS_OUT.read_bytes()).hexdigest()
    rep = {
        "n": N,
        "seed": SEED,
        "pool_pass_guard": len(passing),
        "pool_type_mix": {t: len(v) for t, v in sorted(by_type.items())},
        "allocation": dict(sorted(alloc.items())),
        "type_mix": dict(sorted(Counter(qtype[q] for q in chosen).items())),
        "n_abs": sum(q.endswith("_abs") for q in chosen),
        "qids_sha256": sha,
        "pack_calls_estimate": round(N * PACK_CALLS_PER_QID),
        "heldout110_overlap": 0,
    }
    REPORT.write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8")
    logger.info("fresh_v1 selected: {}", rep)


if __name__ == "__main__":
    main()
