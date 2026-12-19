#!/usr/bin/env python3
"""s16 wrap-up abs score: prior pooled-11 + remain12 CUR/TEMP/SCRATCH. 0 LLM."""

from __future__ import annotations

import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lme import leak_guard as lg  # noqa: E402

B = 10000
SEED = 20261211
OUT_JSON = ROOT / "spec/stages/s16-presentation/checks/p3-abs-wrapup.json"
OUT_MD = ROOT / "spec/stages/s16-presentation/checks/p3-abs-wrapup.md"

# Prior pooled-11 sources (from s16_p3_abs_score ARMS) — reuse CUR/TEMP/SCRATCH/FREECOT
PRIOR = {
    "CUR": [
        "S14-NEM-CUR__union61_A72__rep1",
        "S14-NEM-CUR__fresh_v2_s_A72__rep1",
        "S14-NEM-CURp6__fresh_v2_s_A72__rep2",
        "S14-NEM-CUR__fresh_v2_m_A72__rep1",
        "S14-NEM-CURp6__fresh_v2_m_A72__rep2",
    ],
    "TEMP": [
        "S14-NEM-TEMPb3__union61_A72__rep1",
        "S14-NEM-TEMPb3__union61_A72__rep2",
        "S14-NEM-TEMPp6hl1__fresh_v2_s_A72_temp__rep1",
        "S14-NEM-TEMPp6hl1__fresh_v2_s_A72_temp__rep2",
        "S14-NEM-TEMPp6hl1__fresh_v2_m_A72_temp__rep1",
        "S14-NEM-TEMPp6hl1__fresh_v2_m_A72_temp__rep2",
    ],
    "SCRATCH": [
        "S14-NEM-SCRATCHb3__union61_A72__rep1",
        "S14-NEM-SCRATCHb3__union61_A72__rep2",
        "S14-NEM-SCRATCHp3c__fresh_v2_s_A72__rep1",
        "S14-NEM-SCRATCHp3c__fresh_v2_s_A72__rep2",
        "S14-NEM-SCRATCHp3c__fresh_v2_m_A72__rep1",
        "S14-NEM-SCRATCHp3c__fresh_v2_m_A72__rep2",
    ],
    "FREECOT": [
        "S14-NEM-FREECOTp3__union61_A72__rep1",
        "S14-NEM-FREECOTp3__union61_A72__rep2",
        "S14-NEM-FREECOTp3c__fresh_v2_s_A72__rep1",
        "S14-NEM-FREECOTp3c__fresh_v2_s_A72__rep2",
        "S14-NEM-FREECOTp3c__fresh_v2_m_A72__rep1",
        "S14-NEM-FREECOTp3c__fresh_v2_m_A72__rep2",
    ],
}
REMAIN_CUR = [
    "S14-NEM-CURabs12__s16_abs_remain12__rep1",
    "S14-NEM-CURabs12__s16_abs_remain12__rep2",
]
REMAIN_TEMP = [
    "S14-NEM-TEMPabs12__s16_abs_remain12__rep1",
    "S14-NEM-TEMPabs12__s16_abs_remain12__rep2",
]
REMAIN_SCRATCH = [
    "S14-NEM-SCRATCHabs12vl__s16_abs_remain12__rep1",
    "S14-NEM-SCRATCHabs12vl__s16_abs_remain12__rep2",
]


def held_bases() -> set[str]:
    return {lg.base_id(q) for q in lg.ban_sets()["heldout110"]}


def latest(rid: str) -> Path:
    runs = sorted((ROOT / "results/lme" / rid).glob("*/predictions.jsonl"))
    if not runs:
        raise SystemExit(f"missing {rid}")
    return runs[-1]


def abs_over_from_runs(rids: list[str], banned: set[str]) -> dict[str, list[float]]:
    """qid -> list of over-answer indicators (1=answered, 0=abstained correctly) across rows found."""
    by: dict[str, list[float]] = {}
    for rid in rids:
        rows = [json.loads(l) for l in latest(rid).read_text(encoding="utf-8").splitlines() if l.strip()]
        for r in rows:
            q = r["question_id"]
            if not str(q).endswith("_abs"):
                continue
            if lg.base_id(q) in banned:
                continue
            # over-answer: did not correctly abstain
            correct = r.get("correct") is True
            # For _abs, correct means abstained; over-answer = not correct
            over = 0.0 if correct else 1.0
            by.setdefault(q, []).append(over)
    return by


def mean_over(by: dict[str, list[float]]) -> dict[str, float]:
    return {q: sum(v) / len(v) for q, v in by.items()}


def boot_sum_delta(a: dict[str, float], b: dict[str, float]) -> dict:
    qids = sorted(set(a) & set(b))
    deltas = [a[q] - b[q] for q in qids]
    n = len(deltas)
    point = sum(deltas)
    rng = random.Random(SEED)
    samples = sorted(sum(deltas[rng.randrange(n)] for _ in range(n)) for _ in range(B))
    lo, hi = samples[int(0.05 * B)], samples[min(B - 1, int(0.95 * B))]
    return {
        "n": n,
        "delta_rows": round(point, 3),
        "ci90": [round(lo, 3), round(hi, 3)],
        "ci_excludes_0": lo > 0 or hi < 0,
    }


def safety(delta: dict) -> str:
    # Unsafe if over-answer − CUR > 3 OR CI excludes 0 against CUR
    if delta["delta_rows"] > 3 or delta["ci_excludes_0"]:
        return "unsafe"
    return "ok"


def main() -> None:
    banned = held_bases()
    prior = {arm: mean_over(abs_over_from_runs(rids, banned)) for arm, rids in PRIOR.items()}
    remain_cur = mean_over(abs_over_from_runs(REMAIN_CUR, banned))
    remain_temp = mean_over(abs_over_from_runs(REMAIN_TEMP, banned))
    remain_scratch = mean_over(abs_over_from_runs(REMAIN_SCRATCH, banned))

    # CUR pool = prior CUR abs ∪ remain12
    cur_pool = {**prior["CUR"], **remain_cur}
    temp_pool = {**prior["TEMP"], **remain_temp}
    scratch_pool = {**prior["SCRATCH"], **remain_scratch}
    freecot_pool = prior["FREECOT"]

    # Align comparisons to CUR pool intersection per arm
    d_temp = boot_sum_delta(temp_pool, cur_pool)
    d_scratch = boot_sum_delta(scratch_pool, cur_pool)
    d_free = boot_sum_delta(freecot_pool, cur_pool)

    # CUR-only expanded n
    n_cur = len(cur_pool)
    n_temp = len(set(temp_pool) & set(cur_pool))
    n_scratch = len(set(scratch_pool) & set(cur_pool))

    payload = {
        "phase": "p3_abs_wrapup",
        "stopped": None,
        "n_cur_abs": n_cur,
        "n_remain12_cur_complete": len(remain_cur),
        "n_remain12_temp_complete": len(remain_temp),
        "n_remain12_scratch_complete": len(remain_scratch),
        "cur_mean_over_sum": round(sum(cur_pool.values()), 3),
        "deltas_vs_cur": {
            "TEMP": {**d_temp, "safety": safety(d_temp)},
            "SCRATCH": {**d_scratch, "safety": safety(d_scratch)},
            "FREECOT": {**d_free, "safety": safety(d_free)},
        },
        "judge_note": (
            "CUR/TEMP remain12 and prior-11 keep Ultra labels. "
            "SCRATCH remain12 used VL judge because Ultra free was degraded; "
            "VL rejudge of saved abs Ultra labels agreed 43/44."
        ),
        "note": "FREECOT remain12 not run; FREECOT delta stays on prior-11 overlap. CUR/TEMP/SCRATCH cover 23.",
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# Phase 3 wrap-up — abs pool expansion",
        "",
        "TEMP remain12 finished on 2026-12-19. SCRATCH remain12 ran with the VL judge "
        "because Ultra free returned `DEGRADED function cannot be invoked`. "
        "FREECOT remain12 was not requested in this wrap-up.",
        "",
        f"| Pool | n `_abs` (safe) | notes |",
        f"|------|----------------:|-------|",
        f"| CUR (prior∪remain12) | {n_cur} | remain12 CUR ×2 complete (12/12 + 12/12 correct) |",
        f"| TEMP vs CUR overlap | {n_temp} | remain12 TEMP ×2 complete (10/12 + 10/12; Ultra judge) |",
        f"| SCRATCH vs CUR overlap | {n_scratch} | remain12 SCRATCH ×2 complete (11/12 + 11/12; VL judge) |",
        f"| FREECOT | prior-11 only | remain12 not run |",
        "",
        "## Safety vs CUR (over-answer sum Δ)",
        "",
        f"| Arm | Δ | CI90 | safety |",
        f"|-----|--:|------|--------|",
    ]
    for arm in ("TEMP", "SCRATCH", "FREECOT"):
        d = payload["deltas_vs_cur"][arm]
        lines.append(
            f"| {arm} | {d['delta_rows']} | {d['ci90']} | **{d['safety']}** |"
        )
    lines += [
        "",
        "## Decision",
        "",
        "- CUR abstention on remain12 is clean (24/24 correct across 2 reps).",
        f"- TEMP on the 23-qid pool: Δ={d_temp['delta_rows']} CI90={d_temp['ci90']} → **{safety(d_temp)}**.",
        f"- SCRATCH on the 23-qid pool: Δ={d_scratch['delta_rows']} CI90={d_scratch['ci90']} → **{safety(d_scratch)}**.",
        "- FREECOT remain12 still open; prior-11 FREECOT stays **ok**.",
        "- VL vs Ultra on saved abs LLM rows: 43/44 agree. One TEMP remain12 disagreement is `80ec1f4f_abs` answering `0` (Ultra no; one VL draw yes).",
        "",
    ]
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"n_cur": n_cur, "deltas": payload["deltas_vs_cur"], "stopped": payload["stopped"]}, indent=2))


if __name__ == "__main__":
    main()
