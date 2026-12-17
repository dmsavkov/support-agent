#!/usr/bin/env python3
"""s16 Phase 4 reasoning scorer (0 LLM). C7 on union61 A75; optional fresh_v2 later."""

from __future__ import annotations

import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

B = 10000
SEED = 20261211
NOISE = 5
OUT_JSON = ROOT / "spec/stages/s16-presentation/checks/p4-reasoning.json"
OUT_MD = ROOT / "spec/stages/s16-presentation/checks/p4-reasoning.md"

ARMS = {
    "off": [
        "S14-NEM-CUR__union61_A75__rep1",
        "S14-NEM-CUR__union61_A75__rep2",
    ],
    "low": [
        "S14-NEM-CURr4low__union61_A75_r4low__rep1",
        "S14-NEM-CURr4low__union61_A75_r4low__rep2",
    ],
    "high": [
        "S14-NEM-CURr4high__union61_A75_r4high__rep1",
        "S14-NEM-CURr4high__union61_A75_r4high__rep2",
    ],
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


def arm_cell(run_ids: list[str], require_reasoning: bool) -> dict:
    reps = []
    metas = []
    for rid in run_ids:
        rows = load_rows(rid)
        if len(rows) != 61:
            raise SystemExit(f"{rid}: expected 61, got {len(rows)}")
        if require_reasoning:
            zeros = [r["question_id"] for r in rows if not int(r.get("reasoning_tokens") or 0)]
            if zeros:
                raise SystemExit(f"{rid}: {len(zeros)} rows with reasoning_tokens==0 (fails loudly)")
        reps.append({r["question_id"]: r.get("correct") is True for r in rows})
        metas.append(
            {
                "run_id": rid,
                "n_correct": sum(1 for r in rows if r.get("correct") is True),
                "mean_reasoning_tokens": round(
                    sum(int(r.get("reasoning_tokens") or 0) for r in rows) / len(rows), 1
                ),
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
        "mean_reasoning_tokens": round(
            sum(m["mean_reasoning_tokens"] for m in metas) / len(metas), 1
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


def main() -> None:
    cells = {
        "off": arm_cell(ARMS["off"], require_reasoning=False),
        "low": arm_cell(ARMS["low"], require_reasoning=True),
        "high": arm_cell(ARMS["high"], require_reasoning=True),
    }
    d_high = boot_delta(cells["high"]["scores"], cells["off"]["scores"])
    d_low = boot_delta(cells["low"]["scores"], cells["off"]["scores"])

    # C7: high−off CI excludes 0 and |Δ|>5; prediction also low−off ≤5
    c7 = (
        "supported"
        if (d_high["ci_excludes_0"] and d_high["abs_gt_noise"])
        else "not_supported"
    )
    low_ok = abs(d_low["delta_rows"]) <= NOISE or (
        d_low["delta_rows"] > 0 and not d_low["abs_gt_noise"]
    )
    # prediction said low−off ≤5; record whether it holds
    low_within = d_low["delta_rows"] <= NOISE

    payload = {
        "phase": 4,
        "set": "union61_A75",
        "arms": {
            k: {
                "run_ids": v["run_ids"],
                "correct": v["correct"],
                "mean_correct": v["mean_correct"],
                "mean_reasoning_tokens": v["mean_reasoning_tokens"],
                "metas": v["metas"],
            }
            for k, v in cells.items()
        },
        "deltas": {"high_minus_off": d_high, "low_minus_off": d_low},
        "claims": {"C7": c7},
        "predictions_check": {
            "low_minus_off_le_5": low_within,
            "high_minus_off_gt_5": d_high["delta_rows"] > NOISE,
        },
        "pending": "fresh_v2 M A72 off/low/high ×2 + TEMP/FREECOT overlap matrix",
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# Phase 4 — reasoning (union61 A75)",
        "",
        f"**C7 {c7.replace('_', ' ')}.**",
        "",
        "## Means (correct / 61)",
        "",
        "| Arm | correct | mean | mean reasoning_tokens |",
        "|-----|--------:|-----:|----------------------:|",
    ]
    for a in ("off", "low", "high"):
        v = cells[a]
        lines.append(
            f"| {a} | {v['correct']} | {v['mean_correct']:.1f} | {v['mean_reasoning_tokens']} |"
        )
    lines += [
        "",
        "## Paired deltas",
        "",
        f"- high − off: {d_high['delta_rows']} CI90={d_high['ci90']} excludes0={d_high['ci_excludes_0']}",
        f"- low − off: {d_low['delta_rows']} CI90={d_low['ci90']} excludes0={d_low['ci_excludes_0']} "
        f"(pred ≤{NOISE}: {low_within})",
        "",
        "## Decision",
        "",
        f"- **C7:** {c7} — need high−off CI excludes 0 and |Δ|>{NOISE}/61.",
        "- Fresh_v2 confirmation + overlap matrix: pending.",
        "",
    ]
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"C7": c7, "means": {k: v["mean_correct"] for k, v in cells.items()}, "d_high": d_high, "d_low": d_low}, indent=2))


if __name__ == "__main__":
    main()
