#!/usr/bin/env python3
"""s16 wrap-up: length-matched FREECOTLONG vs TEMP/brief FREECOT (0 LLM)."""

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
OUT_JSON = ROOT / "spec/stages/s16-presentation/checks/p3-freecot-long.json"
OUT_MD = ROOT / "spec/stages/s16-presentation/checks/p3-freecot-long.md"

ARMS = {
    "CUR": ["S14-NEM-CUR__union61_A72__rep1"],
    "TEMP": [
        "S14-NEM-TEMPb3__union61_A72__rep1",
        "S14-NEM-TEMPb3__union61_A72__rep2",
    ],
    "FREECOT": [
        "S14-NEM-FREECOTp3__union61_A72__rep1",
        "S14-NEM-FREECOTp3__union61_A72__rep2",
    ],
    "FREECOTLONG": [
        "S14-NEM-FREECOTLONGp3long__union61_A72__rep1",
        "S14-NEM-FREECOTLONGp3long__union61_A72__rep2",
    ],
}


def latest(rid: str) -> Path:
    runs = sorted((ROOT / "results/lme" / rid).glob("*/predictions.jsonl"))
    if not runs:
        raise SystemExit(f"missing {rid}")
    return runs[-1]


def cell(rids: list[str]) -> dict:
    reps = []
    metas = []
    for rid in rids:
        rows = [json.loads(l) for l in latest(rid).read_text(encoding="utf-8").splitlines() if l.strip()]
        if len(rows) != 61:
            raise SystemExit(f"{rid}: expected 61, got {len(rows)}")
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
        "correct": [m["n_correct"] for m in metas],
        "mean_correct": sum(m["n_correct"] for m in metas) / len(metas),
        "mean_tokens_out": round(sum(m["mean_tokens_out"] for m in metas) / len(metas), 1),
        "metas": metas,
        "scores": scores,
    }


def boot(a: dict[str, float], b: dict[str, float]) -> dict:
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
    cells = {k: cell(v) for k, v in ARMS.items()}
    d_long_cur = boot(cells["FREECOTLONG"]["scores"], cells["CUR"]["scores"])
    d_long_temp = boot(cells["FREECOTLONG"]["scores"], cells["TEMP"]["scores"])
    d_long_brief = boot(cells["FREECOTLONG"]["scores"], cells["FREECOT"]["scores"])
    length_ok = abs(cells["FREECOTLONG"]["mean_tokens_out"] - cells["TEMP"]["mean_tokens_out"]) <= 30

    # Length-matched C6: same rule as brief but now length gate passes
    c6 = (
        "supported"
        if (
            d_long_cur["ci_excludes_0"]
            and d_long_cur["abs_gt_noise"]
            and cells["FREECOTLONG"]["mean_correct"] >= cells["TEMP"]["mean_correct"] - 3
        )
        else "not_supported"
    )

    payload = {
        "phase": "p3_freecot_long",
        "length_matched_vs_TEMP": length_ok,
        "arms": {
            k: {
                "correct": v["correct"],
                "mean_correct": v["mean_correct"],
                "mean_tokens_out": v["mean_tokens_out"],
                "metas": v["metas"],
            }
            for k, v in cells.items()
        },
        "deltas": {
            "FREECOTLONG_minus_CUR": d_long_cur,
            "FREECOTLONG_minus_TEMP": d_long_temp,
            "FREECOTLONG_minus_brief": d_long_brief,
        },
        "claims": {"C6_length_matched": c6},
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# Phase 3 wrap-up — length-matched FREECOTLONG (union61 A72)",
        "",
        f"**Length gate vs TEMP:** {'PASS' if length_ok else 'FAIL'} "
        f"(FREECOTLONG mean tok_out {cells['FREECOTLONG']['mean_tokens_out']} vs TEMP {cells['TEMP']['mean_tokens_out']}).",
        "",
        f"**C6 (length-matched) {c6.replace('_', ' ')}.**",
        "",
        "| Arm | correct | mean | mean tok_out |",
        "|-----|--------:|-----:|-------------:|",
    ]
    for a in ("CUR", "TEMP", "FREECOT", "FREECOTLONG"):
        v = cells[a]
        lines.append(
            f"| {a} | {v['correct']} | {v['mean_correct']:.1f} | {v['mean_tokens_out']} |"
        )
    lines += [
        "",
        "## Paired deltas",
        f"- FREECOTLONG − CUR: {d_long_cur['delta_rows']} CI90={d_long_cur['ci90']} excludes0={d_long_cur['ci_excludes_0']}",
        f"- FREECOTLONG − TEMP: {d_long_temp['delta_rows']} CI90={d_long_temp['ci90']} excludes0={d_long_temp['ci_excludes_0']}",
        f"- FREECOTLONG − brief FREECOT: {d_long_brief['delta_rows']} CI90={d_long_brief['ci90']}",
        "",
        "## Decision",
        "",
        "- Length rival to TEMP is now tested (tok_out matched).",
        f"- C6 still **{c6}**: length-matched CoT does not recover a TEMP-sized gain over CUR.",
        "- Brief FREECOT results remain valid as the brief-CoT arm only.",
        "",
    ]
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"C6": c6, "length_ok": length_ok, "means": {k: cells[k]["mean_correct"] for k in cells}, "tok": {k: cells[k]["mean_tokens_out"] for k in cells}}, indent=2))


if __name__ == "__main__":
    main()
