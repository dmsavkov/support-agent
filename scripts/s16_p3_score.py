#!/usr/bin/env python3
"""s16 Phase 3 FREE-COT scorer (0 LLM). C5/C6 decision rules on union61 A72."""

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
OUT_JSON = ROOT / "spec/stages/s16-presentation/checks/p3-freecot.json"
OUT_MD = ROOT / "spec/stages/s16-presentation/checks/p3-freecot.md"

# Reuse s15 / pack baselines (CUR has one A72 rep on disk).
ARMS: dict[str, list[str]] = {
    "CUR": ["S14-NEM-CUR__union61_A72__rep1"],
    "TEMP": [
        "S14-NEM-TEMPb3__union61_A72__rep1",
        "S14-NEM-TEMPb3__union61_A72__rep2",
    ],
    "SCRATCH": [
        "S14-NEM-SCRATCHb3__union61_A72__rep1",
        "S14-NEM-SCRATCHb3__union61_A72__rep2",
    ],
    "WORDS": [
        "S14-NEM-WORDSb3__union61_A72__rep1",
        "S14-NEM-WORDSb3__union61_A72__rep2",
    ],
    "FREECOT": [
        "S14-NEM-FREECOTp3__union61_A72__rep1",
        "S14-NEM-FREECOTp3__union61_A72__rep2",
    ],
}


def latest_preds(run_id: str) -> Path:
    runs = sorted((ROOT / "results/lme" / run_id).glob("*/predictions.jsonl"))
    if not runs:
        raise SystemExit(f"missing predictions: {run_id}")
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
        if len(rows) != 61:
            raise SystemExit(f"{rid}: expected 61 rows, got {len(rows)}")
        verdict = {r["question_id"]: r.get("correct") is True for r in rows}
        reps.append(verdict)
        metas.append(
            {
                "run_id": rid,
                "path": str(latest_preds(rid).parent.relative_to(ROOT)),
                "n": len(rows),
                "n_correct": sum(1 for r in rows if r.get("correct") is True),
                "mean_tokens_in": round(
                    sum(int(r.get("tokens_in") or 0) for r in rows) / len(rows), 1
                ),
                "mean_tokens_out": round(
                    sum(int(r.get("tokens_out") or 0) for r in rows) / len(rows), 1
                ),
                "real_calls": sum(int(r.get("real_calls") or 0) for r in rows),
            }
        )
    qids = sorted(set.intersection(*(set(r) for r in reps)))
    scores = {q: sum(1.0 if r[q] else 0.0 for r in reps) / len(reps) for q in qids}
    return {
        "run_ids": run_ids,
        "n_reps": len(reps),
        "correct": [m["n_correct"] for m in metas],
        "mean_correct": sum(m["n_correct"] for m in metas) / len(metas),
        "mean_tokens_out": round(
            sum(m["mean_tokens_out"] for m in metas) / len(metas), 1
        ),
        "mean_tokens_in": round(sum(m["mean_tokens_in"] for m in metas) / len(metas), 1),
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
    cells = {name: arm_cell(rids) for name, rids in ARMS.items()}
    freecot, cur, temp, scratch, words = (
        cells["FREECOT"],
        cells["CUR"],
        cells["TEMP"],
        cells["SCRATCH"],
        cells["WORDS"],
    )

    d_fc_cur = boot_delta(freecot["scores"], cur["scores"])
    d_fc_temp = boot_delta(freecot["scores"], temp["scores"])
    d_sc_fc = boot_delta(scratch["scores"], freecot["scores"])
    d_sc_temp = boot_delta(scratch["scores"], temp["scores"])
    d_temp_words = boot_delta(temp["scores"], words["scores"])

    # C6: supported if FREE−CUR CI excludes 0 and |Δ|>5 AND FREE≥TEMP−3
    within_cur_noise = abs(d_fc_cur["delta_rows"]) <= NOISE and not d_fc_cur["ci_excludes_0"]
    freecot_near_temp = freecot["mean_correct"] >= temp["mean_correct"] - 3
    c6_supported = (
        d_fc_cur["ci_excludes_0"]
        and d_fc_cur["abs_gt_noise"]
        and freecot_near_temp
    )
    if within_cur_noise:
        c6 = "not_supported"
    elif c6_supported:
        c6 = "supported"
    else:
        c6 = "not_supported"

    # C5 reinforced if SCRATCH − FREE-COT > 5/61
    c5 = "reinforced" if d_sc_fc["delta_rows"] > NOISE else "not_reinforced"

    ranking_ok = (
        scratch["mean_correct"] >= temp["mean_correct"] >= words["mean_correct"] - 1e-9
    )

    payload = {
        "phase": 3,
        "set": "union61_A72",
        "arms": {
            k: {
                "run_ids": v["run_ids"],
                "n_reps": v["n_reps"],
                "correct": v["correct"],
                "mean_correct": v["mean_correct"],
                "mean_tokens_out": v["mean_tokens_out"],
                "mean_tokens_in": v["mean_tokens_in"],
                "metas": v["metas"],
            }
            for k, v in cells.items()
        },
        "deltas": {
            "FREECOT_minus_CUR": d_fc_cur,
            "FREECOT_minus_TEMP": d_fc_temp,
            "SCRATCH_minus_FREECOT": d_sc_fc,
            "SCRATCH_minus_TEMP": d_sc_temp,
            "TEMP_minus_WORDS": d_temp_words,
        },
        "ranking_scratch_ge_temp_ge_words": ranking_ok,
        "freecot_ge_temp_minus_3": freecot_near_temp,
        "claims": {"C5": c5, "C6": c6},
        "decision_notes": {
            "C6_rule": "supported if FREE−CUR CI excludes 0 and |Δ|>5/61 and FREE≥TEMP−3; not_supported if FREE within noise of CUR",
            "C5_rule": "reinforced if SCRATCH−FREE > 5/61",
        },
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# Phase 3 — FREE-COT mechanism (union61 A72)",
        "",
        f"**C6 {c6.replace('_', ' ')}.** **C5 {c5.replace('_', ' ')}.**",
        "",
        "## Means (correct / 61)",
        "",
        "| Arm | reps | correct | mean | mean tok out |",
        "|-----|-----:|--------:|-----:|-------------:|",
    ]
    for name in ("CUR", "TEMP", "SCRATCH", "WORDS", "FREECOT"):
        v = cells[name]
        lines.append(
            f"| {name} | {v['n_reps']} | {v['correct']} | {v['mean_correct']:.1f} | {v['mean_tokens_out']} |"
        )
    lines += [
        "",
        "## Paired deltas (qid-bootstrap 90% CI)",
        "",
        f"- FREECOT − CUR: {d_fc_cur['delta_rows']} CI90={d_fc_cur['ci90']} excludes0={d_fc_cur['ci_excludes_0']}",
        f"- FREECOT − TEMP: {d_fc_temp['delta_rows']} CI90={d_fc_temp['ci90']} excludes0={d_fc_temp['ci_excludes_0']}",
        f"- SCRATCH − FREECOT: {d_sc_fc['delta_rows']} CI90={d_sc_fc['ci90']} excludes0={d_sc_fc['ci_excludes_0']}",
        f"- SCRATCH ≥ TEMP ≥ WORDS: {ranking_ok} (means {scratch['mean_correct']:.1f} / {temp['mean_correct']:.1f} / {words['mean_correct']:.1f})",
        "",
        "## Decision",
        "",
        f"- **C6:** {c6} — FREE within noise of CUR={within_cur_noise}; "
        f"supported-pattern={c6_supported}; FREE≥TEMP−3={freecot_near_temp}.",
        f"- **C5:** {c5} — SCRATCH−FREE={d_sc_fc['delta_rows']} (need >{NOISE}).",
        "",
        "## Next",
        "",
        "Confirm (fresh_v2 SCRATCH/FREECOT) + abs probe as budget allows.",
        "",
    ]
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"C5": c5, "C6": c6, "means": {k: v["mean_correct"] for k, v in cells.items()}}, indent=2))


if __name__ == "__main__":
    main()
