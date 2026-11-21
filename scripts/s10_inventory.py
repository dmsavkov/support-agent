#!/usr/bin/env python3
"""Build s10 run inventory + A72 instability tables (0 LLM)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from analysis.s10.instability import build_instability
from analysis.s10.inventory import build_inventory
from analysis.s10.pins import EXPECTED_DATA_SHA256


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument(
        "--out",
        type=Path,
        default=ROOT / "spec/stages/s10-error-analysis/checks",
    )
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    data = args.root / "data/longmemeval_s_cleaned.json"
    if not data.exists():
        print(f"MISSING {data}", file=sys.stderr)
        return 2
    import hashlib

    sha = hashlib.sha256(data.read_bytes()).hexdigest()
    (args.out / "data-sha.txt").write_text(
        f"{sha}  data/longmemeval_s_cleaned.json\nexpected {EXPECTED_DATA_SHA256}\n",
        encoding="utf-8",
    )
    if sha != EXPECTED_DATA_SHA256:
        print(f"data sha mismatch: {sha}", file=sys.stderr)
        return 2

    inv = build_inventory(args.root)
    (args.out / "run-inventory.json").write_text(
        json.dumps(inv, indent=2) + "\n", encoding="utf-8"
    )
    inst = build_instability(args.root)
    (args.out / "a72-instability.json").write_text(
        json.dumps(inst, indent=2) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {
                "inventory_errors": inv["errors"],
                "n_pins": inv["n_pins"],
                "construction_flips": len(inst["construction_flips"]),
                "pool_flips": len(inst["pool_flips"]),
                "twin_judge_flips": len(inst["twin_judge_flips"]),
                "twin_answer_diffs": len(inst["twin_answer_diffs"]),
            },
            indent=2,
        )
    )
    return 1 if inv["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
