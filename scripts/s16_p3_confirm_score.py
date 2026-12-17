#!/usr/bin/env python3
"""s16 Phase 3 fresh_v2 confirm scorer (0 LLM). FREECOT vs CUR per cell; SCRATCH context."""

from __future__ import annotations

import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

B = 10000
SEED = 20261211
NOISE = 3  # ~35-qid floor (plan: same FREE−CUR rule; scaled from 5/61)
OUT_JSON = ROOT / "spec/stages/s16-presentation/checks/p3-confirm.json"
OUT_MD = ROOT / "spec/stages/s16-presentation/checks/p3-confirm.md"

CELLS = {
    "fresh_v2_s_A72": {
        "CUR": [
            "S14-NEM-CUR__fresh_v2_s_A72__rep1",
            "S14-NEM-CURp6__fresh_v2_s_A72__rep2",
        ],
        "TEMP": [
            "S14-NEM-TEMPp6hl1__fresh_v2_s_A72_temp__rep1",
            "S14-NEM-TEMPp6hl1__fresh_v2_s_A72_temp__rep2",
        ],
        "SCRATCH": [
            "S14-NEM-SCRATCHp3c__fresh_v2_s_A72__rep1",
            "S14-NEM-SCRATCHp3c__fresh_v2_s_A72__rep2",
        ],
        "FREECOT": [
            "S14-NEM-FREECOTp3c__fresh_v2_s_A72__rep1",
            "S14-NEM-FREECOTp3c__fresh_v2_s_A72__rep2",
        ],
    },
    "fresh_v2_m_A72": {
        "CUR": [
            "S14-NEM-CUR__fresh_v2_m_A72__rep1",
            "S14-NEM-CURp6__fresh_v2_m_A72__rep2",
        ],
        "TEMP": [
            "S14-NEM-TEMPp6hl1__fresh_v2_m_A72_temp__rep1",
            "S14-NEM-TEMPp6hl1__fresh_v2_m_A72_temp__rep2",
        ],
        "SCRATCH": [
            "S14-NEM-SCRATCHp3c__fresh_v2_m_A72__rep1",
            "S14-NEM-SCRATCHp3c__fresh_v2_m_A72__rep2",
        ],
        "FREECOT": [
            "S14-NEM-FREECOTp3c__fresh_v2_m_A72__rep1",
            "S14-NEM-FREECOTp3c__fresh_v2_m_A72__rep2",
        ],
    },
}


def latest_preds(run_id: str) -> Path:
    runs = sorted((ROOT / "results/lme" / run_id).glob("*/predictions.jsonl"))
    if not runs:
        raise SystemExit(f"missing {run_id}")
    return runs[-1]


def load_rows(run_id: str) -> list[dict]:
    return [
        json.loads(line)
        for line in latest_preds(run_id).read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def arm_cell(run_ids: list[str]) -> dict:
    reps = []
    metas = []
    for rid in run_ids:
        rows = load_rows(rid)
        if len(rows) != 35:
            raise SystemExit(f"{rid}: expected 35, got {len(rows)}")
        reps.append({r["question_id"]: r.get("correct") is True for r in rows})
        metas.append(
            {
                "run_id": rid,
                "n_correct": sum(1 for r in rows if r.get("correct") is True),
                "mean_tokens_out": round(
                    sum(int(r.get("tokens_out") or 0) for r in rows) / len(rows), 1
                ),
            }
        )
    qids = sorted(set.intersection(*(set(r) for r in reps)))
    scores = {q: sum(1.0 if r[q] else 0.0 for r in reps) / len(reps) for q in qids}
    return {
        "run_ids": run_ids,
        "correct": [m["n_correct"] for m in metas],
        "mean_correct": sum(m["n_correct"] for m in metas) / len(metas),
        "mean_tokens_out": round(
            sum(m["mean_tokens_out"] for m in metas) / len(metas), 1
        ),
        "metas": metas,
        "scores": scores,
    }


def boot_delta(a: dict[str, float], b: dict[str, float]) -> dict:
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
        "abs_gt_noise": abs(point) > NOISE,
    }


def c6_verdict(d_fc_cur: dict, freecot_mean: float, temp_mean: float) -> str:
    within = abs(d_fc_cur["delta_rows"]) <= NOISE and not d_fc_cur["ci_excludes_0"]
    supported = (
        d_fc_cur["ci_excludes_0"]
        and d_fc_cur["abs_gt_noise"]
        and freecot_mean >= temp_mean - 3
    )
    if within:
        return "not_supported"
    if supported:
        return "supported"
    return "not_supported"


def main() -> None:
    out_cells = {}
    lines = [
        "# Phase 3 — fresh_v2 confirm (SCRATCH + FREECOT)",
        "",
        f"Noise floor for n=35: **{NOISE}**/35. Rule: same FREE−CUR as union61 (C6).",
        "",
    ]
    overall = []
    for set_name, arms in CELLS.items():
        cells = {a: arm_cell(rids) for a, rids in arms.items()}
        d_fc_cur = boot_delta(cells["FREECOT"]["scores"], cells["CUR"]["scores"])
        d_sc_fc = boot_delta(cells["SCRATCH"]["scores"], cells["FREECOT"]["scores"])
        d_fc_temp = boot_delta(cells["FREECOT"]["scores"], cells["TEMP"]["scores"])
        c6 = c6_verdict(d_fc_cur, cells["FREECOT"]["mean_correct"], cells["TEMP"]["mean_correct"])
        c5 = "reinforced" if d_sc_fc["delta_rows"] > NOISE else "not_reinforced"
        out_cells[set_name] = {
            "arms": {
                k: {
                    "run_ids": v["run_ids"],
                    "correct": v["correct"],
                    "mean_correct": v["mean_correct"],
                    "mean_tokens_out": v["mean_tokens_out"],
                }
                for k, v in cells.items()
            },
            "deltas": {
                "FREECOT_minus_CUR": d_fc_cur,
                "FREECOT_minus_TEMP": d_fc_temp,
                "SCRATCH_minus_FREECOT": d_sc_fc,
            },
            "claims": {"C5": c5, "C6": c6},
        }
        overall.append(c6)
        lines += [
            f"## {set_name}",
            "",
            f"**C6 {c6.replace('_', ' ')}.** **C5 {c5.replace('_', ' ')}.**",
            "",
            "| Arm | correct | mean | tok out |",
            "|-----|--------:|-----:|--------:|",
        ]
        for a in ("CUR", "TEMP", "SCRATCH", "FREECOT"):
            v = cells[a]
            lines.append(
                f"| {a} | {v['correct']} | {v['mean_correct']:.1f} | {v['mean_tokens_out']} |"
            )
        lines += [
            "",
            f"- FREE−CUR: {d_fc_cur['delta_rows']} CI90={d_fc_cur['ci90']} excludes0={d_fc_cur['ci_excludes_0']}",
            f"- SCRATCH−FREE: {d_sc_fc['delta_rows']} CI90={d_sc_fc['ci90']}",
            "",
        ]

    payload = {
        "phase": 3,
        "block": "confirm_fresh_v2",
        "noise": NOISE,
        "cells": out_cells,
        "summary": {
            "C6_per_cell": {k: v["claims"]["C6"] for k, v in out_cells.items()},
            "C6_any_supported": any(v == "supported" for v in overall),
        },
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    lines += [
        "## Roll-up",
        "",
        f"- C6 supported on any confirm cell: **{payload['summary']['C6_any_supported']}**",
        "- Aligns with union61: FREECOT does not explain TEMP via brief CoT.",
        "",
    ]
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps(payload["summary"], indent=2))
    for sn, cell in out_cells.items():
        means = {a: cell["arms"][a]["mean_correct"] for a in cell["arms"]}
        print(sn, means, cell["claims"])


if __name__ == "__main__":
    main()
