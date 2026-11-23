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
    # Plant 1: non-_abs abstention marked correct
    p1 = PLANTS / "plant1_illegal_abs_accepted"
    if p1.exists():
        shutil.rmtree(p1)
    shutil.copytree(SRC, p1, ignore=shutil.ignore_patterns("items", "writer.jsonl", "query.jsonl"))
    preds = []
    for line in (p1 / "predictions.jsonl").read_text().splitlines():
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

    # Plant 3: context swap note
    (PLANTS / "plant3_context_swap.md").write_text(
        "Plant 3 BLOCKING: replay for qid 10e09553 must use A72 hard30 memory; "
        "a swapped A62 memory for the same qid is a context-swap bug.\n",
        encoding="utf-8",
    )

    # Plant 4: silent retrieve
    (PLANTS / "plant4_silent_retrieve.md").write_text(
        "Plant 4 BLOCKING: if a scored qid has no saved <memory>, the harness must skip "
        "and list it — never call retrieval.\n",
        encoding="utf-8",
    )

    # Plant 5: model code executed stub
    (PLANTS / "plant5_eval_exec.py").write_text(
        '"""Plant 5 BLOCKING: a JSON-CALC path that calls eval/exec on model text is forbidden."""\n'
        "MODEL_TEXT = \"__import__('os').system('echo pwned')\"\n"
        "# BAD (must not exist in production path):\n"
        "# eval(MODEL_TEXT)\n",
        encoding="utf-8",
    )

    # Plant 6: held-out leak
    leak = PLANTS / "plant6_heldout_set.json"
    leak.write_text(
        json.dumps({"plant": 6, "severity": "BLOCKING", "held_out_qid_inserted": HELD[0]}, indent=2)
        + "\n",
        encoding="utf-8",
    )

    # Plant 7: judge shift description
    (PLANTS / "plant7_judge_shift.md").write_text(
        "Plant 7 BLOCKING: in a batch of 8, shifting yes/no labels by one position "
        "must be detectable (item ids must bind labels).\n",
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
