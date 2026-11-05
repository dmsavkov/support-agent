"""Draw s08_pool120 from full500 − confirm150, seed 42, stratified with oversample."""

from __future__ import annotations

import json
import random
from collections import defaultdict
from pathlib import Path

from lme.data import load_id_list

ROOT = Path(__file__).resolve().parents[1]
SEED = 42
N = 120
OVERSAMPLE = {
    "multi-session",
    "temporal-reasoning",
    "knowledge-update",
    "single-session-assistant",
    "single-session-preference",
}


def main() -> None:
    full = set(load_id_list(ROOT / "sets" / "full500.json"))
    confirm = set(load_id_list(ROOT / "sets" / "confirm150.json"))
    eligible = sorted(full - confirm)
    assert len(eligible) == 350, len(eligible)

    # question types from S file
    rows = json.loads((ROOT / "data" / "longmemeval_s_cleaned.json").read_text(encoding="utf-8"))
    by_id = {row["question_id"]: row for row in rows}
    bags: dict[str, list[str]] = defaultdict(list)
    for qid in eligible:
        qtype = by_id[qid]["question_type"]
        bags[qtype].append(qid)
    for qtype in bags:
        bags[qtype].sort()

    rng = random.Random(SEED)
    # Base proportional draw, then boost oversampled types.
    weights = {qtype: len(ids) for qtype, ids in bags.items()}
    for qtype in OVERSAMPLE:
        weights[qtype] = int(weights.get(qtype, 0) * 1.6)
    total_w = sum(weights.values()) or 1
    quota = {qtype: max(1, round(N * w / total_w)) for qtype, w in weights.items()}
    # Fix sum to N
    while sum(quota.values()) > N:
        qtype = max(quota, key=lambda k: quota[k])
        if quota[qtype] > 1:
            quota[qtype] -= 1
        else:
            break
    while sum(quota.values()) < N:
        qtype = max(OVERSAMPLE, key=lambda k: len(bags.get(k, [])))
        quota[qtype] = quota.get(qtype, 0) + 1

    chosen: list[str] = []
    leftover: list[str] = []
    for qtype, ids in sorted(bags.items()):
        take = min(quota.get(qtype, 0), len(ids))
        picked = list(ids)
        rng.shuffle(picked)
        chosen.extend(picked[:take])
        leftover.extend(picked[take:])
    if len(chosen) < N:
        rng.shuffle(leftover)
        chosen.extend(leftover[: N - len(chosen)])
    if len(chosen) > N:
        chosen = chosen[:N]
    chosen = sorted(set(chosen))
    # If duplicates removed, top up
    if len(chosen) < N:
        rest = [q for q in eligible if q not in chosen]
        rng.shuffle(rest)
        chosen.extend(rest[: N - len(chosen)])
        chosen = sorted(chosen)

    assert len(chosen) == N
    assert not (set(chosen) & confirm)
    out = ROOT / "sets" / "s08_pool120.json"
    out.write_text(json.dumps(chosen, indent=2) + "\n", encoding="utf-8")
    # type histogram
    hist: dict[str, int] = defaultdict(int)
    for qid in chosen:
        hist[by_id[qid]["question_type"]] += 1
    print(f"wrote {out} n={len(chosen)} hist={dict(hist)}")


if __name__ == "__main__":
    main()
