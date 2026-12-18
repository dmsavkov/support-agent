#!/usr/bin/env python3
"""s16 packbug-control scorer (0 LLM). dose0≈gold-only gate; gold_fill vs gold-only."""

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
OUT_JSON = ROOT / "spec/stages/s16-presentation/checks/p2-controls-fixed.json"
OUT_MD = ROOT / "spec/stages/s16-presentation/checks/p2-controls-fixed.md"

GOLD_ONLY = ["S14-NEM-CURgold__union61_A75_gold__rep1"]  # single rep on disk
# Fixed-pack re-runs (tag pfix*)
GOLD_FILL = [
    "S14-NEM-CURpfixgf__union61_A72_gold_fill__rep1",
    "S14-NEM-CURpfixgf__union61_A72_gold_fill__rep2",
]
DOSE0 = [
    "S14-NEM-CURpfixd0__union61_dose0_random__rep1",
    "S14-NEM-CURpfixd0__union61_dose0_random__rep2",
]
DOSE10 = [
    "S14-NEM-CURpfixd10__union61_dose10_random__rep1",
    "S14-NEM-CURpfixd10__union61_dose10_random__rep2",
]
# Old buggy dose0 for contrast
DOSE0_BUG = [
    "S14-NEM-CURp2__union61_dose0_random__rep1",
    "S14-NEM-CURp2__union61_dose0_random__rep2",
]


def latest(rid: str) -> Path:
    runs = sorted((ROOT / "results/lme" / rid).glob("*/predictions.jsonl"))
    if not runs:
        raise SystemExit(f"missing {rid}")
    return runs[-1]


def load_scores(rids: list[str]) -> tuple[dict[str, float], list[int], list[dict]]:
    reps = []
    metas = []
    for rid in rids:
        rows = [json.loads(l) for l in latest(rid).read_text(encoding="utf-8").splitlines() if l.strip()]
        reps.append({r["question_id"]: r.get("correct") is True for r in rows})
        metas.append(
            {
                "run_id": rid,
                "n": len(rows),
                "n_correct": sum(1 for r in rows if r.get("correct") is True),
                "mean_tokens_in": round(
                    sum(int(r.get("tokens_in") or 0) for r in rows) / len(rows), 1
                ),
            }
        )
    qids = sorted(set.intersection(*(set(r) for r in reps)))
    scores = {q: sum(1.0 if r[q] else 0.0 for r in reps) / len(reps) for q in qids}
    return scores, [m["n_correct"] for m in metas], metas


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
        "within_noise": abs(point) <= NOISE,
    }


def main() -> None:
    gold_s, gold_c, gold_m = load_scores(GOLD_ONLY)
    gf_s, gf_c, gf_m = load_scores(GOLD_FILL)
    d0_s, d0_c, d0_m = load_scores(DOSE0)
    d10_s, d10_c, d10_m = load_scores(DOSE10)
    try:
        bug_s, bug_c, bug_m = load_scores(DOSE0_BUG)
    except SystemExit:
        bug_s, bug_c, bug_m = {}, [], []

    d_gf = boot(gf_s, gold_s)
    d_d0 = boot(d0_s, gold_s)
    d_d10 = boot(d10_s, gold_s)
    d_curve = boot(d10_s, d0_s)

    # Gate: dose0 ≈ gold-only within noise (and CI includes 0 preferred)
    gate_ok = d_d0["within_noise"]

    payload = {
        "phase": "controls_fixed",
        "gold_only": {"correct": gold_c, "mean": gold_c[0] if gold_c else None, "metas": gold_m},
        "gold_fill_fixed": {"correct": gf_c, "mean": sum(gf_c) / len(gf_c), "metas": gf_m},
        "dose0_fixed": {"correct": d0_c, "mean": sum(d0_c) / len(d0_c), "metas": d0_m},
        "dose10_fixed": {"correct": d10_c, "mean": sum(d10_c) / len(d10_c), "metas": d10_m},
        "dose0_buggy": {"correct": bug_c, "mean": (sum(bug_c) / len(bug_c) if bug_c else None), "metas": bug_m},
        "deltas": {
            "gold_fill_minus_gold": d_gf,
            "dose0_minus_gold": d_d0,
            "dose10_minus_gold": d_d10,
            "dose10_minus_dose0": d_curve,
        },
        "dose0_approx_gold_gate": gate_ok,
        "claims_note": "Cite C1/C2/dose absolute ceilings only if dose0_approx_gold_gate is true",
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# Packbug controls — fixed packs (CUR)",
        "",
        f"**dose0 ≈ gold-only gate: {'PASS' if gate_ok else 'FAIL'}** "
        f"(Δ={d_d0['delta_rows']}, need |Δ|≤{NOISE}).",
        "",
        "| Cell | correct | mean | mean tok_in |",
        "|------|--------:|-----:|------------:|",
        f"| gold-only A75 | {gold_c} | {gold_c[0] if gold_c else '—'} | {gold_m[0]['mean_tokens_in'] if gold_m else '—'} |",
        f"| gold_fill FIXED | {gf_c} | {sum(gf_c)/len(gf_c):.1f} | {sum(m['mean_tokens_in'] for m in gf_m)/len(gf_m):.1f} |",
        f"| dose0 FIXED | {d0_c} | {sum(d0_c)/len(d0_c):.1f} | {sum(m['mean_tokens_in'] for m in d0_m)/len(d0_m):.1f} |",
        f"| dose10 FIXED | {d10_c} | {sum(d10_c)/len(d10_c):.1f} | {sum(m['mean_tokens_in'] for m in d10_m)/len(d10_m):.1f} |",
    ]
    if bug_c:
        lines.append(
            f"| dose0 buggy (old) | {bug_c} | {sum(bug_c)/len(bug_c):.1f} | — |"
        )
    lines += [
        "",
        "## Deltas vs gold-only",
        f"- gold_fill − gold: {d_gf['delta_rows']} CI90={d_gf['ci90']}",
        f"- dose0 − gold: {d_d0['delta_rows']} CI90={d_d0['ci90']} within_noise={d_d0['within_noise']}",
        f"- dose10 − gold: {d_d10['delta_rows']} CI90={d_d10['ci90']}",
        f"- dose10 − dose0: {d_curve['delta_rows']} CI90={d_curve['ci90']}",
        "",
    ]
    if gate_ok:
        lines.append("Prior INVALID banners on absolute dose/gold_fill may be lifted for these fixed cells.")
    else:
        lines.append("Keep INVALID on absolute ceilings — dose0 still diverges from gold-only.")
    lines.append("")
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"gate_ok": gate_ok, "dose0_minus_gold": d_d0, "means": {
        "gold": gold_c[0] if gold_c else None,
        "gold_fill": sum(gf_c)/len(gf_c),
        "dose0": sum(d0_c)/len(d0_c),
        "dose10": sum(d10_c)/len(d10_c),
    }}, indent=2))


if __name__ == "__main__":
    main()
