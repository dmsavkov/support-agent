#!/usr/bin/env python3
"""Build s10 failure cards twice and assert byte-identical (0 LLM)."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from analysis.s10.cards import build_cards


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument(
        "--out",
        type=Path,
        default=ROOT / "spec/stages/s10-error-analysis/artifacts",
    )
    parser.add_argument(
        "--instability",
        type=Path,
        default=ROOT / "spec/stages/s10-error-analysis/checks/a72-instability.json",
    )
    args = parser.parse_args()

    unstable = {}
    if args.instability.exists():
        unstable = json.loads(args.instability.read_text(encoding="utf-8")).get(
            "unstable_by_qid", {}
        )

    # build A
    out_a = args.out
    if out_a.exists():
        shutil.rmtree(out_a)
    summary_a = build_cards(args.root, out_dir=out_a, unstable_by_qid=unstable)

    # build B into temp and compare card hashes
    out_b = args.root / "spec/stages/s10-error-analysis/.cards-rebuild-b"
    if out_b.exists():
        shutil.rmtree(out_b)
    summary_b = build_cards(args.root, out_dir=out_b, unstable_by_qid=unstable)

    hashes_a = {c["card_id"]: c["card_hash"] for c in summary_a["cards"]}
    hashes_b = {c["card_id"]: c["card_hash"] for c in summary_b["cards"]}
    if hashes_a != hashes_b:
        print("NON-DETERMINISTIC card hashes", file=sys.stderr)
        return 2
    shutil.rmtree(out_b)

    # count check vs metrics for hard30 baseline
    from analysis.s10.inventory import load_predictions
    from analysis.s10.pins import HARD30, POOL120, VAL40

    mismatches = []
    for pin in (*HARD30, *VAL40, *POOL120):
        if pin.role in {"twin", "noise"}:
            continue
        preds = load_predictions(args.root / "results/lme" / pin.arch / pin.ts)
        if pin.arch == "A04":
            expected = sum(1 for r in preds if r.get("judge_label") is True)
        else:
            expected = sum(1 for r in preds if r.get("judge_label") is not True)
        got = summary_a["by_run"].get(f"{pin.arch}/{pin.ts}", 0)
        if got != expected:
            mismatches.append(
                {"run": f"{pin.arch}/{pin.ts}", "expected": expected, "got": got}
            )

    report = {
        "n_cards": summary_a["n_cards"],
        "by_run": summary_a["by_run"],
        "deterministic": True,
        "count_mismatches": mismatches,
    }
    (args.root / "spec/stages/s10-error-analysis/checks/card-build.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, indent=2))
    return 1 if mismatches else 0


if __name__ == "__main__":
    raise SystemExit(main())
