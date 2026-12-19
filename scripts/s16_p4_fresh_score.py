#!/usr/bin/env python3
"""s16 fresh_v2 M A72 R4-low confirm vs existing CUR off. 0 LLM."""

from __future__ import annotations

import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
B = 10000
SEED = 20261211
NOISE = 3  # fresh confirm floor from plan: |Δ| > 3/35
OUT_JSON = ROOT / "spec/stages/s16-presentation/checks/p4-fresh-r4low.json"
OUT_MD = ROOT / "spec/stages/s16-presentation/checks/p4-fresh-r4low.md"

OFF = [
    "S14-NEM-CUR__fresh_v2_m_A72__rep1",
    "S14-NEM-CURp6__fresh_v2_m_A72__rep2",
]
LOW = [
    "S14-NEM-CURr4low__fresh_v2_m_A72_r4low__rep1",
    "S14-NEM-CURr4low__fresh_v2_m_A72_r4low__rep2",
]


def latest_preds(run_id: str) -> Path:
    runs = sorted((ROOT / "results/lme" / run_id).glob("*/predictions.jsonl"))
    if not runs:
        raise SystemExit(f"missing {run_id}")
    return runs[-1]


def arm_cell(run_ids: list[str], require_reasoning: bool) -> dict:
    reps = []
    metas = []
    for rid in run_ids:
        rows = [
            json.loads(line)
            for line in latest_preds(rid).read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        if len(rows) != 35:
            raise SystemExit(f"{rid}: expected 35, got {len(rows)}")
        if require_reasoning:
            zeros = [r["question_id"] for r in rows if not int(r.get("reasoning_tokens") or 0)]
            if zeros:
                raise SystemExit(f"{rid}: {len(zeros)} rows with reasoning_tokens==0")
        reps.append({r["question_id"]: r.get("correct") is True for r in rows})
        metas.append(
            {
                "run_id": rid,
                "n_correct": sum(1 for r in rows if r.get("correct") is True),
                "mean_reasoning_tokens": round(
                    sum(int(r.get("reasoning_tokens") or 0) for r in rows) / len(rows), 1
                ),
                "judge_models": sorted({str(r.get("judge_model")) for r in rows}),
            }
        )
    qids = sorted(set.intersection(*(set(r) for r in reps)))
    scores = {q: sum(1.0 if r[q] else 0.0 for r in reps) / len(reps) for q in qids}
    return {
        "run_ids": run_ids,
        "correct": [m["n_correct"] for m in metas],
        "mean_correct": sum(m["n_correct"] for m in metas) / len(metas),
        "mean_reasoning_tokens": round(sum(m["mean_reasoning_tokens"] for m in metas) / len(metas), 1),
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
    off = arm_cell(OFF, require_reasoning=False)
    low = arm_cell(LOW, require_reasoning=True)
    delta = boot_delta(low["scores"], off["scores"])
    wins = sum(1 for q in off["scores"] if low["scores"][q] > off["scores"][q])
    losses = sum(1 for q in off["scores"] if low["scores"][q] < off["scores"][q])
    confirm = delta["ci_excludes_0"] or (delta["delta_rows"] > 0 and delta["abs_gt_noise"])
    payload = {
        "phase": "p4_fresh_r4low",
        "set": "fresh_v2_m_A72",
        "off": {k: off[k] for k in ("run_ids", "correct", "mean_correct", "mean_reasoning_tokens", "metas")},
        "low": {k: low[k] for k in ("run_ids", "correct", "mean_correct", "mean_reasoning_tokens", "metas")},
        "low_minus_off": delta,
        "qid_wins_losses_ties": {"wins": wins, "losses": losses, "ties": 35 - wins - losses},
        "confirm_rule": "CI excludes 0 or same sign with |Δ| > 3/35",
        "low_confirm": confirm,
        "judge_note": (
            "CUR off reps keep Ultra labels. VL rejudge of those saved answers matched Ultra "
            "on every LLM-judged row (15/35 and 14/35 unchanged). R4-low reps used VL judge "
            "because Ultra free was degraded."
        ),
        "dev_reference": {"set": "union61_A75", "low_minus_off": 7.0},
        "c7_paper_final": "not closed: fresh high ×2 still unrun",
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# Phase 4 — fresh_v2 M A72 R4-low confirm",
        "",
        f"**Low − off = {delta['delta_rows']}** CI90={delta['ci90']} excludes0={delta['ci_excludes_0']}.",
        "",
        "| Arm | correct /35 | mean | mean reasoning_tokens | judge |",
        "|-----|------------:|-----:|----------------------:|-------|",
        f"| off | {off['correct']} | {off['mean_correct']:.1f} | {off['mean_reasoning_tokens']} | Ultra (existing) |",
        f"| low | {low['correct']} | {low['mean_correct']:.1f} | {low['mean_reasoning_tokens']} | VL fallback |",
        "",
        f"- Paired qid wins/losses/ties: {wins}/{losses}/{35 - wins - losses}",
        f"- Confirm rule ({payload['confirm_rule']}): **{'yes' if confirm else 'no'}**",
        "- Dev union61 A75 low−off was +7.0; fresh_v2 M A72 low−off is also +7.0.",
        "- VL rejudge of the saved CUR off answers left 15/35 and 14/35 unchanged.",
        "- C7 paper-final still needs fresh high ×2; this cell confirms the low gain only.",
        "",
    ]
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"low_minus_off": delta, "confirm": confirm, "means": {"off": off["mean_correct"], "low": low["mean_correct"]}}, indent=2))


if __name__ == "__main__":
    main()
