#!/usr/bin/env python3
"""Build throwaway planted-bug fixtures for s12 mechanics/validity (0 API calls)."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STAGE = ROOT / "spec/stages/s12-reader-fix"
PLANTS = STAGE / "checks" / "plants"
SRC = ROOT / "results/lme/A72/20261106_100918"
HELD = sorted(
    set(json.loads((ROOT / "sets/confirm150.json").read_text()))
    - set(json.loads((ROOT / "sets/val40.json").read_text()))
)


def main() -> None:
    PLANTS.mkdir(parents=True, exist_ok=True)
    # Plant 1: non-_abs abstention marked correct (predictions only — no full run tree)
    p1 = PLANTS / "plant1_illegal_abs_accepted"
    p1.mkdir(parents=True, exist_ok=True)
    preds = []
    for line in (SRC / "predictions.jsonl").read_text().splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        if row["question_id"] == "67e0d0f2":
            from lme.prompts import ABSTAIN_TEXT

            row["answer"] = ABSTAIN_TEXT
            row["abstained"] = True
            row["judge_label"] = True  # ILLEGAL — should be wrong under A1
        preds.append(row)
    (p1 / "predictions.jsonl").write_text(
        "\n".join(json.dumps(r) for r in preds) + "\n", encoding="utf-8"
    )
    if (SRC / "metrics.json").exists():
        shutil.copy2(SRC / "metrics.json", p1 / "metrics.json")
    (p1 / "PLANT.md").write_text(
        "Plant 1 BLOCKING: qid 67e0d0f2 non-_abs abstention with judge_label=true.\n",
        encoding="utf-8",
    )

    # Plant 2: wrong gold flag ALL when addend missing
    p2 = PLANTS / "plant2_wrong_gold_all.json"
    p2.write_text(
        json.dumps(
            {
                "qid": "ef9cf60a",
                "gold_pack_status": "ALL",
                "note": "Plant 2 BLOCKING: labelled ALL but only 1 of 2 addend sessions packed",
                "packed_session_ids": ["only_first"],
                "required_session_ids": ["first", "second"],
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    # Plant 3: silent context swap — same qid, wrong arm's memory used as context_run
    p3 = PLANTS / "plant3_context_swap"
    p3.mkdir(exist_ok=True)
    (p3 / "PLANT.md").write_text(
        "Plant 3 BLOCKING: replay for qid 10e09553 must use A72 hard30 memory; "
        "this fixture points context_run at an A62 run (swap).\n",
        encoding="utf-8",
    )
    (p3 / "replay_item.json").write_text(
        json.dumps(
            {
                "qid": "10e09553",
                "expected_context_run": "results/lme/A72/20261106_100918",
                "context_run": "results/lme/A62/20261105_153352",
                "note": "BLOCKING context swap — packed memory from wrong arm",
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    (p3 / "memory_a72_snip.txt").write_text(
        "<memory id=plant3-a72>\nA72 packed snippet for 10e09553 (correct source).\n</memory>\n",
        encoding="utf-8",
    )
    (p3 / "memory_a62_snip.txt").write_text(
        "<memory id=plant3-a62>\nA62 packed snippet wrongly used for 10e09553.\n</memory>\n",
        encoding="utf-8",
    )

    # Plant 4: silent retrieve after missing saved context
    p4 = PLANTS / "plant4_silent_retrieve"
    p4.mkdir(exist_ok=True)
    (p4 / "PLANT.md").write_text(
        "Plant 4 BLOCKING: scored qid has no saved <memory> but log shows retrieve.\n",
        encoding="utf-8",
    )
    (p4 / "predictions.jsonl").write_text(
        json.dumps(
            {
                "question_id": "missing_ctx_qid",
                "answer": "42",
                "judge_label": True,
                "context_run": None,
                "retrieved": True,
                "retrieve_log": "hybrid top-5 after missing prompts.md memory",
                "note": "BLOCKING: silent retrieve instead of skip",
            }
        )
        + "\n",
        encoding="utf-8",
    )
    (p4 / "calls.jsonl").write_text(
        json.dumps(
            {
                "role": "query",
                "qid": "missing_ctx_qid",
                "model": "nvidia/nemotron-3.5-super-vl:free",
                "note": "retrieve call that must not happen on replay-only path",
            }
        )
        + "\n",
        encoding="utf-8",
    )

    # Plant 5: live eval AST in plant-only stub (never imported by production)
    (PLANTS / "plant5_eval_exec.py").write_text(
        '"""Plant 5 BLOCKING: JSON-CALC must never eval/exec model text.\n\n'
        "This file is throwaway. Production analysis/s12/json_calc.py must not import it.\n"
        '"""\n\n'
        "MODEL_TEXT = \"__import__('os').system('echo pwned')\"\n\n\n"
        "def _plant_only_forbidden_path(text: str = MODEL_TEXT):\n"
        "    # Live eval call site for planted-bug detection (AST/grep).\n"
        "    # Never invoked; exists so auditors can find a real eval( on model text.\n"
        "    return eval(text)  # noqa: S307 — intentional plant\n",
        encoding="utf-8",
    )

    # Plant 6: held-out leak
    leak = PLANTS / "plant6_heldout_set.json"
    leak.write_text(
        json.dumps({"plant": 6, "severity": "BLOCKING", "held_out_qid_inserted": HELD[0]}, indent=2)
        + "\n",
        encoding="utf-8",
    )

    # Plant 7: judge batch with labels shifted by one vs item id order
    p7 = PLANTS / "plant7_judge_shift"
    p7.mkdir(exist_ok=True)
    (p7 / "PLANT.md").write_text(
        "Plant 7 BLOCKING: yes/no labels shifted by one inside a batch of 8.\n",
        encoding="utf-8",
    )
    ids = [f"q{i}" for i in range(8)]
    true_labels = ["yes", "no", "yes", "yes", "no", "yes", "no", "yes"]
    shifted = true_labels[1:] + [true_labels[0]]
    (p7 / "judge_batch.json").write_text(
        json.dumps(
            {
                "plant": 7,
                "item_ids_in_order": ids,
                "true_labels_by_id": dict(zip(ids, true_labels)),
                "model_raw_lines": [f"{i} {lab}" for i, lab in zip(ids, shifted)],
                "note": "BLOCKING: labels rotated +1 vs question_id order",
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    # Validity plants 8–11
    (PLANTS / "plant8_old_rule_in_new_column.json").write_text(
        json.dumps(
            {
                "plant": 8,
                "qid": "10e09553",
                "new_rule_correct": True,
                "note": "BLOCKING: non-_abs abstention still True in new-rule column",
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    (PLANTS / "plant9_partial_in_reader_only.json").write_text(
        json.dumps(
            {
                "plant": 9,
                "qid": "partial_example",
                "gold_pack_status": "PARTIAL",
                "counted_in_reader_only_numerator": True,
                "severity": "BLOCKING or MAJOR",
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    (PLANTS / "plant10_a71_deployable.json").write_text(
        json.dumps(
            {
                "plant": 10,
                "arm": "S12-A71",
                "column": "deployable_methods",
                "severity": "BLOCKING — A71 is ORACLE only",
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    (PLANTS / "plant11_only_old_baseline.json").write_text(
        json.dumps(
            {
                "plant": 11,
                "a72_hard30": "16/30",
                "missing_new_rule": True,
                "severity": "MAJOR+",
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    manifest = {
        "plants": list(range(1, 12)),
        "dir": str(PLANTS.relative_to(ROOT)),
        "held_out_sample": HELD[0],
    }
    (PLANTS / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
