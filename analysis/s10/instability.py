"""A72 instability tables for s10 (construction / pool / twin / val40)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from analysis.s10.inventory import load_predictions
from analysis.s10.pins import BASELINE_A72_HARD30


def _labels(run_dir: Path) -> dict[str, bool]:
    out = {}
    for row in load_predictions(run_dir):
        out[row["question_id"]] = row.get("judge_label") is True
    return out


def _answers(run_dir: Path) -> dict[str, str]:
    out = {}
    for row in load_predictions(run_dir):
        out[row["question_id"]] = str(row.get("answer") or "")
    return out


def build_instability(root: Path) -> dict[str, Any]:
    hardsets = json.loads((root / "context/infra/hardsets-ids.json").read_text(encoding="utf-8"))
    construction = {r["id"]: bool(r["a72"]) for r in hardsets["main"]["rows"]}

    baseline = root / BASELINE_A72_HARD30
    twin = root / "results/lme/A72/20261105_153035"
    pool = root / "results/lme/A72/20261105_131455"
    val_main = root / "results/lme/A72/20261101_163235"
    val_n1 = root / "results/lme/A72/20261105_133045"
    val_n2 = root / "results/lme/A72/20261105_134602"

    hard_lab = _labels(baseline)
    twin_lab = _labels(twin)
    pool_lab = _labels(pool)
    hard_ans = _answers(baseline)
    twin_ans = _answers(twin)

    construction_flips = []
    for qid, c_ok in construction.items():
        h_ok = hard_lab.get(qid)
        if h_ok is None:
            continue
        if c_ok != h_ok:
            construction_flips.append(
                {
                    "qid": qid,
                    "construction_a72": c_ok,
                    "hard30_a72": h_ok,
                    "direction": "False→True" if (not c_ok and h_ok) else "True→False",
                }
            )

    twin_judge_flips = [
        {"qid": qid, "a": twin_lab[qid], "b": hard_lab[qid]}
        for qid in hard_lab
        if twin_lab.get(qid) != hard_lab[qid]
    ]
    twin_answer_diffs = [
        {"qid": qid, "a": twin_ans[qid], "b": hard_ans[qid]}
        for qid in hard_lab
        if twin_ans.get(qid) != hard_ans[qid]
    ]

    overlap = set(hard_lab) & set(pool_lab)
    pool_flips = [
        {
            "qid": qid,
            "pool120": pool_lab[qid],
            "hard30": hard_lab[qid],
            "direction": "False→True"
            if (not pool_lab[qid] and hard_lab[qid])
            else "True→False",
        }
        for qid in sorted(overlap)
        if pool_lab[qid] != hard_lab[qid]
    ]

    v_main = _labels(val_main)
    v1 = _labels(val_n1)
    v2 = _labels(val_n2)
    val_noise_flips = [qid for qid in v1 if v1[qid] != v2[qid]]
    val_vs_main = [
        {"qid": qid, "main31": v_main[qid], "noise": v1[qid]}
        for qid in v_main
        if v_main[qid] != v1.get(qid)
    ]

    # Per hard30 qid stability flag for coding / verdicts
    unstable: dict[str, list[str]] = {}
    for flip in construction_flips:
        unstable.setdefault(flip["qid"], []).append("construction_vs_hard30")
    for flip in pool_flips:
        unstable.setdefault(flip["qid"], []).append("pool120_vs_hard30")
    for diff in twin_answer_diffs:
        unstable.setdefault(diff["qid"], []).append("hard30_twin_answer_diff")

    return {
        "baseline": BASELINE_A72_HARD30,
        "construction_correct": sum(1 for v in construction.values() if v),
        "hard30_correct": sum(1 for v in hard_lab.values() if v),
        "construction_flips": construction_flips,
        "twin_judge_flips": twin_judge_flips,
        "twin_answer_diffs": twin_answer_diffs,
        "pool_overlap_n": len(overlap),
        "pool_flips": pool_flips,
        "val40_noise_flips": val_noise_flips,
        "val40_main_vs_noise": val_vs_main,
        "unstable_by_qid": unstable,
    }
