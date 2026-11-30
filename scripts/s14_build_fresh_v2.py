#!/usr/bin/env python3
"""s14 V10 (0 LLM calls): build fresh_v2, a leak-guard-clean headline set, blind to outcomes.

Design (plan.md section 2): candidates = full500 minus every ban set (exact and `_abs` twin). All clean `_abs`
questions are included; their base questions are dropped so fresh_v2 holds no twin pair. The remaining slots are
filled by proportional allocation per question type (largest remainder), seeded sample inside each type.
Split: 35 S + 35 M with disjoint qids (a qid is used in one setting only). fresh_v2_noise40 = seeded stratified
20 S + 20 M subset for the S3 noise curve.

Held-out ids are only read inside lme.leak_guard; this script prints counts, never held-out ids.
"""

from __future__ import annotations

import argparse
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

STAGE = ROOT / "spec/stages/s14-closeout"
ART = STAGE / "artifacts"
CHECKS = STAGE / "checks"
N_NON_ABS = 65
N_S = N_M = 35
N_NOISE_PER_SETTING = 20
SEED = 20261201


def allocate(counts: dict[str, int], n: int) -> dict[str, int]:
    total = sum(counts.values())
    raw = {t: n * c / total for t, c in counts.items()}
    alloc = {t: int(v) for t, v in raw.items()}
    for t in sorted(raw, key=lambda t: (raw[t] - alloc[t], t), reverse=True)[: n - sum(alloc.values())]:
        alloc[t] += 1
    return alloc


def split_settings(chosen: list[str], abs_ids: list[str], qtype: dict[str, str], rng: random.Random) -> dict[str, str]:
    """S/M assignment: 3 of the 5 `_abs` go to M, 2 to S (seeded); the rest balance per type, then overall."""
    setting: dict[str, str] = {}
    shuffled_abs = sorted(abs_ids)
    rng.shuffle(shuffled_abs)
    for i, q in enumerate(shuffled_abs):
        setting[q] = "M" if i < 3 else "S"
    counts = {"S": sum(v == "S" for v in setting.values()), "M": sum(v == "M" for v in setting.values())}
    per_type: dict[str, list[str]] = {}
    for q in chosen:
        if q not in setting:
            per_type.setdefault(qtype[q], []).append(q)
    for t in sorted(per_type):
        ids = sorted(per_type[t])
        rng.shuffle(ids)
        for q in ids:
            in_type = Counter(setting[x] for x in setting if qtype[x] == t)
            s_full, m_full = counts["S"] >= N_S, counts["M"] >= N_M
            if s_full:
                pick = "M"
            elif m_full:
                pick = "S"
            else:
                pick = min(("S", "M"), key=lambda k: (in_type[k], counts[k], k))
            setting[q] = pick
            counts[pick] += 1
    assert counts == {"S": N_S, "M": N_M}, counts
    return setting


def stratified_subset(ids_by_type: dict[str, list[str]], n: int, rng: random.Random) -> list[str]:
    alloc = allocate({t: len(v) for t, v in ids_by_type.items()}, n)
    out: list[str] = []
    for t in sorted(ids_by_type):
        out += rng.sample(sorted(ids_by_type[t]), min(alloc[t], len(ids_by_type[t])))
    return sorted(out)


def m_ids_present(qids: list[str]) -> set[str]:
    import ijson

    found: set[str] = set()
    want = set(qids)
    with (ROOT / "data/longmemeval_m_cleaned.json").open("rb") as fh:
        for qid in ijson.items(fh, "item.question_id"):
            if qid in want:
                found.add(qid)
    return found


def select() -> dict:
    full = lg.load_qids(ROOT / "sets/full500.json")
    bans = {k: v for k, v in lg.ban_sets().items() if k != "fresh_v2"}
    passing = sorted(q for q in full if not lg.overlaps([q], bans)["exact"] and not lg.overlaps([q], bans)["twin"])
    data = json.loads((ROOT / "data/longmemeval_s_cleaned.json").read_text(encoding="utf-8"))
    qtype = {r["question_id"]: r["question_type"] for r in data}
    logger.info("candidates passing the guard: {}", len(passing))

    abs_ids = [q for q in passing if q.endswith("_abs")]
    abs_bases = {lg.base_id(q) for q in abs_ids}
    pool = [q for q in passing if not q.endswith("_abs") and q not in abs_bases]
    by_type: dict[str, list[str]] = {}
    for q in pool:
        by_type.setdefault(qtype[q], []).append(q)
    alloc = allocate({t: len(v) for t, v in by_type.items()}, N_NON_ABS)
    rng = random.Random(SEED)
    chosen = sorted(abs_ids)
    for t in sorted(by_type):
        chosen += rng.sample(sorted(by_type[t]), alloc[t])
    chosen.sort()
    assert len(chosen) == N_NON_ABS + len(abs_ids) and len(set(chosen)) == len(chosen)
    assert len({lg.base_id(q) for q in chosen}) == len(chosen), "twin pair inside fresh_v2"

    lg.assert_disjoint(chosen, "fresh_v2", bans)

    setting = split_settings(chosen, abs_ids, qtype, rng)
    s_ids = sorted(q for q in chosen if setting[q] == "S")
    m_ids = sorted(q for q in chosen if setting[q] == "M")

    noise: list[str] = []
    for name, ids in (("S", s_ids), ("M", m_ids)):
        grouped: dict[str, list[str]] = {}
        for q in ids:
            grouped.setdefault(qtype[q], []).append(q)
        noise += stratified_subset(grouped, N_NOISE_PER_SETTING, rng)
    noise.sort()
    return {
        "bans": bans, "passing": passing, "qtype": qtype, "abs_ids": abs_ids, "pool": pool, "alloc": alloc,
        "files": {
            "fresh_v2_qids.json": chosen,
            "fresh_v2_s.json": s_ids,
            "fresh_v2_m.json": m_ids,
            "fresh_v2_noise40.json": noise,
        },
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-m-check", action="store_true")
    ap.add_argument("--check", action="store_true", help="rebuild in memory and compare with the frozen files")
    args = ap.parse_args()

    sel = select()
    if args.check:
        for name, ids in sel["files"].items():
            frozen = json.loads((ART / name).read_text(encoding="utf-8"))
            if frozen != ids:
                raise SystemExit(f"{name} differs from the frozen selection")
        logger.info("fresh_v2 selection reproduces byte-identically")
        return
    bans, passing, qtype, abs_ids, pool, alloc = (sel[k] for k in ("bans", "passing", "qtype", "abs_ids", "pool", "alloc"))
    chosen, s_ids, m_ids, noise = (sel["files"][k] for k in ("fresh_v2_qids.json", "fresh_v2_s.json", "fresh_v2_m.json", "fresh_v2_noise40.json"))

    if not args.skip_m_check:
        missing = sorted(set(m_ids) - m_ids_present(m_ids))
        if missing:
            raise SystemExit(f"{len(missing)} fresh_v2_m qids have no M haystack: {missing}")
        logger.info("all {} fresh_v2_m qids have an M haystack", len(m_ids))

    ART.mkdir(parents=True, exist_ok=True)
    CHECKS.mkdir(parents=True, exist_ok=True)
    shas = {}
    for name, ids in sel["files"].items():
        path = ART / name
        path.write_text(json.dumps(ids, indent=1) + "\n", encoding="utf-8")
        shas[name] = hashlib.sha256(path.read_bytes()).hexdigest()

    rep = {
        "seed": SEED,
        "n": len(chosen),
        "n_s": len(s_ids),
        "n_m": len(m_ids),
        "candidates_pass_guard": len(passing),
        "candidates_by_type": dict(sorted(Counter(qtype[q] for q in passing).items())),
        "candidates_abs": len(abs_ids),
        "pool_excluding_abs_and_their_bases": len(pool),
        "allocation_non_abs": dict(sorted(alloc.items())),
        "type_mix": dict(sorted(Counter(qtype[q] for q in chosen).items())),
        "type_mix_s": dict(sorted(Counter(qtype[q] for q in s_ids).items())),
        "type_mix_m": dict(sorted(Counter(qtype[q] for q in m_ids).items())),
        "n_abs": sum(q.endswith("_abs") for q in chosen),
        "n_abs_s": sum(q.endswith("_abs") for q in s_ids),
        "n_abs_m": sum(q.endswith("_abs") for q in m_ids),
        "noise40_type_mix": dict(sorted(Counter(qtype[q] for q in noise).items())),
        "noise40_n_s": sum(q in set(s_ids) for q in noise),
        "noise40_n_m": sum(q in set(m_ids) for q in noise),
        "sha256": shas,
        "guard": {name: {"exact": 0, "twin": 0} for name in bans},
    }
    (CHECKS / "fresh-v2-selection.json").write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8")
    lines = [
        "# leak guard report: fresh_v2",
        "",
        f"fresh_v2 ({len(chosen)} qids; {len(s_ids)} S + {len(m_ids)} M) checked by `lme.leak_guard.assert_disjoint` against: "
        + ", ".join(bans) + ". Exact overlaps: 0 for every set. `_abs` twin overlaps: 0 for every set.",
        "",
        "| ban set | size | exact overlap | twin overlap |",
        "|---|---:|---:|---:|",
    ]
    for name, ban in bans.items():
        lines.append(f"| {name} | {len(ban)} | 0 | 0 |")
    lines += [
        "",
        f"Candidates passing the guard: {len(passing)} (`_abs`: {len(abs_ids)}). The brief asked for 12 or more `_abs`; only {len(abs_ids)} exist (fix_plan SC-1).",
        f"Twin pairs inside fresh_v2: 0 (each included `_abs` question's base id was dropped from the pool).",
        f"Type mix: {rep['type_mix']}",
        "Held-out ids are never printed; the held-out overlap count is 0.",
    ]
    (CHECKS / "leak-guard-report-fresh-v2.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    logger.info("fresh_v2 built: {}", {k: rep[k] for k in ("n", "n_s", "n_m", "n_abs", "type_mix")})


if __name__ == "__main__":
    main()
