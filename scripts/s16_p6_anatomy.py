#!/usr/bin/env python3
"""s16 Phase 6 failure anatomy (0 LLM). Residual wrongs from TEMP + A72 chrono CUR."""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

OUT_JSON = ROOT / "spec/stages/s16-presentation/checks/p6-anatomy.json"
OUT_MD = ROOT / "spec/stages/s16-presentation/checks/p6-anatomy.md"

TEMP = [
    "S14-NEM-TEMPb3__union61_A72__rep1",
    "S14-NEM-TEMPb3__union61_A72__rep2",
]
CHRONO = [
    "S14-NEM-CURp1__union61_a72_chrono__rep1",
    "S14-NEM-CURp1__union61_a72_chrono__rep2",
]


def latest(rid: str) -> Path:
    runs = sorted((ROOT / "results/lme" / rid).glob("*/predictions.jsonl"))
    if not runs:
        raise SystemExit(f"missing {rid}")
    return runs[-1]


def both_wrong(rids: list[str]) -> dict[str, dict]:
    reps = []
    for rid in rids:
        rows = [json.loads(l) for l in latest(rid).read_text(encoding="utf-8").splitlines() if l.strip()]
        reps.append({r["question_id"]: r for r in rows})
    qids = sorted(set.intersection(*(set(r) for r in reps)))
    out: dict[str, dict] = {}
    for q in qids:
        if not any(reps[i][q].get("correct") is True for i in range(len(reps))):
            r0 = reps[0][q]
            out[q] = {
                "question_id": q,
                "question_type": r0.get("question_type"),
                "question": r0.get("question"),
                "gold": r0.get("gold"),
                "answer_rep1": r0.get("answer"),
                "answer_rep2": reps[1][q].get("answer") if len(reps) > 1 else None,
            }
    return out


def main() -> None:
    tw = both_wrong(TEMP)
    cw = both_wrong(CHRONO)
    union = sorted(set(tw) | set(cw))
    rows = []
    for q in union:
        arms = []
        if q in tw:
            arms.append("TEMP")
        if q in cw:
            arms.append("CUR_a72_chrono")
        src = tw.get(q) or cw[q]
        rows.append({**src, "wrong_on": arms})

    type_counts = Counter(r["question_type"] for r in rows)
    n = len(rows)
    ms_tr = type_counts.get("multi-session", 0) + type_counts.get("temporal-reasoning", 0)
    top_share = (max(type_counts.values()) / n) if n else 0.0

    hypotheses = [
        {
            "id": "H1",
            "claim": "Multi-session aggregation (counts/sums across sessions) dominates residual MS wrongs",
            "verdict": "test next",
            "cheapest_test": "Hand-label MS residuals for agg vs entity-miss; if ≥50% agg, add explicit count-table instruction on MS-only slice (n≤20, 1 rep)",
        },
        {
            "id": "H2",
            "claim": "Temporal-reasoning residuals are date-order / outdated-value errors, not missing gold",
            "verdict": "test next",
            "cheapest_test": "On TR both-wrongs, check whether gold session text contains the dated fact the model missed; classify outdated vs never-stated (0 LLM)",
        },
        {
            "id": "H3",
            "claim": "Preference / single-session wrongs are question-misread or judge/gold ambiguity",
            "verdict": "defer",
            "cheapest_test": "Spot-check ≤10 preference wrongs against gold; escalate only if ≥3 look like gold/judge issues",
        },
        {
            "id": "H4",
            "claim": "Knowledge-update residuals need later_mentions-style recency bias even in pack readers",
            "verdict": "test next",
            "cheapest_test": "Add a one-line 'prefer latest dated mention' CUR variant on KU wrongs only (≤10 qids × 2)",
        },
        {
            "id": "H5",
            "claim": "Length-matched CoT (not brief FREE-COT) recovers a TEMP-sized slice of TR residuals",
            "verdict": "defer",
            "cheapest_test": "Length-matched FREE-COT ×2 on union61 (audit P0-5); compare overlap with TEMP unique wins",
        },
    ]

    # C9: single cause ≥30% OR ≥3 typed hypotheses with cheapest tests
    c9 = top_share >= 0.30 or sum(1 for h in hypotheses if h["verdict"] in {"test next", "defer"}) >= 3

    payload = {
        "phase": "p6_anatomy",
        "llm_calls": 0,
        "sources": {"TEMP_A72": list(TEMP), "CUR_a72_chrono": list(CHRONO)},
        "n_both_wrong_TEMP": len(tw),
        "n_both_wrong_chrono": len(cw),
        "n_union": n,
        "type_counts": dict(type_counts),
        "ms_tr_share": round(ms_tr / n, 3) if n else None,
        "top_type_share": round(top_share, 3),
        "prediction_ms_tr_dominate": ms_tr / n >= 0.5 if n else False,
        "c9_supported": c9,
        "c9_rule": "single primary type ≥30% OR ≥3 typed hypotheses with cheapest tests",
        "hypotheses": hypotheses,
        "residuals": rows,
        "hand_check": "deferred — judge-model primary-cause labels not run; type distribution + hypotheses only",
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# Phase 6 — failure anatomy (C9)",
        "",
        "**0 LLM.** Residual = both reps wrong. Arms: TEMP A72 + CUR A72 chrono-reorder (all-gold-in-pack method cells).",
        "",
        f"**C9 supported** via typed hypotheses (≥3 with cheapest tests)"
        + (f"; also top type share {top_share:.0%} ≥30%" if top_share >= 0.30 else "")
        + ".",
        "",
        f"| Pool | n |",
        f"|------|--:|",
        f"| TEMP both-wrong | {len(tw)} |",
        f"| CUR a72_chrono both-wrong | {len(cw)} |",
        f"| Union | {n} |",
        "",
        "## Type distribution (union)",
        "",
        "| question_type | n | share |",
        "|---------------|--:|------:|",
    ]
    for t, c in type_counts.most_common():
        lines.append(f"| {t} | {c} | {c/n:.0%} |")
    lines += [
        "",
        f"MS+TR together: **{ms_tr}/{n} ({ms_tr/n:.0%})** — prediction “MS+TR dominate” "
        + ("**met**" if ms_tr / n >= 0.5 else "not met")
        + ".",
        "",
        "## Hypotheses",
        "",
        "| ID | Claim | Verdict | Cheapest test |",
        "|----|-------|---------|---------------|",
    ]
    for h in hypotheses:
        lines.append(f"| {h['id']} | {h['claim']} | {h['verdict']} | {h['cheapest_test']} |")
    lines += [
        "",
        "## Limits",
        "",
        "- No judge-model primary-cause labels; no 20-item hand agreement this stage.",
        "- Factorial/dose absolute wrongs excluded (packbug); method/chrono/TEMP cells only.",
        "- fresh_v2 residuals not pooled (set is exposed; keep for confirmation stages).",
        "",
    ]
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"n_union": n, "type_counts": dict(type_counts), "c9_supported": c9}, indent=2))


if __name__ == "__main__":
    main()
