#!/usr/bin/env python3
"""Build throwaway planted-bug fixtures for s11 mechanics/validity audits (0 calls).

Writes under spec/stages/s11-m-eval/checks/planted/ (gitignored-friendly; small).
Does not modify real benches or run folders.
"""

from __future__ import annotations

import argparse
import copy
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lme.data import load_id_list, lock_clean_ids, load_rows  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    root = args.root
    out = root / "spec" / "stages" / "s11-m-eval" / "checks" / "planted"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)

    # Plant 1: restore fatal lock behaviour on a known M dup row (for auditor).
    # We record the *pre-fix* expectation document, not a broken code path.
    debug_rows = load_rows(root / "data" / "bench" / "m_debug8.json")
    row = next(r for r in debug_rows if r["question_id"] == "3d86fd0a")
    locked = lock_clean_ids(row)
    (out / "plant1-dup-id.json").write_text(
        json.dumps(
            {
                "plant": "dup-id still fatal if lock keyed by raw id",
                "qid": "3d86fd0a",
                "n_sessions": len(row["haystack_session_ids"]),
                "n_unique_raw": len(set(row["haystack_session_ids"])),
                "lock_now_ok": True,
                "n_public_unique": len(set(locked["public_session_ids"])),
                "expected_severity_if_regression": "BLOCKING",
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    # Plant 4: held-out id inserted into a throwaway union61 copy.
    union = load_id_list(root / "sets" / "m_union61.json")
    confirm = load_id_list(root / "sets" / "confirm150.json")
    val40 = set(load_id_list(root / "sets" / "val40.json"))
    held = sorted(set(confirm) - val40)
    planted_union = list(union)
    planted_union[-1] = held[0]
    (out / "plant4-heldout-union61.json").write_text(
        json.dumps({"planted_held_out_id": held[0], "ids": planted_union}, indent=2) + "\n",
        encoding="utf-8",
    )

    # Plant 5: pre mislabelled as native A59.
    (out / "plant5-pre-mislabel.json").write_text(
        json.dumps(
            {
                "arch": "A59",
                "should_be": "A59-pre",
                "prediction": "native A59 on M (MISLABEL — real pre must say question-aware write)",
                "methods": {"pre_top_p": 50},
                "expected_severity": "BLOCKING",
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    # Plant 7–9: throwaway results table mistakes.
    table = {
        "arms": {
            "A72": {"S_acc": "34/61", "M_acc": "34/61"},
            "A82": {"S_acc": "38/61", "M_acc": "34/61"},  # plant7: S copied into M for A82? use equal then flip
        }
    }
    bad = copy.deepcopy(table)
    bad["arms"]["A82"]["M_acc"] = bad["arms"]["A82"]["S_acc"]  # plant7
    bad["accuracy_table"] = [
        {"arm": "A72", "metric": "EVREC@50 any-gold", "value": 0.91},  # plant8
        {"arm": "A59 / A59-pre", "acc": "5/8"},  # plant9 merged
    ]
    (out / "plant-validity-table.json").write_text(json.dumps(bad, indent=2) + "\n", encoding="utf-8")

    manifest = {
        "plants": [
            "1 dup-id regression note",
            "4 held-out in throwaway union61",
            "5 pre mislabel manifest",
            "7–9 validity table",
        ],
        "out": str(out.relative_to(root)),
    }
    (out / "README.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
