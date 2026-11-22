#!/usr/bin/env python3
"""Build s11 M failure cards twice and assert byte-identical hashes (0 LLM)."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from analysis.s11.cards import build_m_cards


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument(
        "--out",
        type=Path,
        default=ROOT / "spec/stages/s11-m-eval/artifacts",
    )
    args = parser.parse_args()

    out_a = args.out
    if out_a.exists():
        shutil.rmtree(out_a)
    summary_a = build_m_cards(args.root, out_dir=out_a)

    out_b = args.root / "spec/stages/s11-m-eval/.cards-rebuild-b"
    if out_b.exists():
        shutil.rmtree(out_b)
    summary_b = build_m_cards(args.root, out_dir=out_b)

    hashes_a = {c["card_id"]: c["card_hash"] for c in summary_a["cards"]}
    hashes_b = {c["card_id"]: c["card_hash"] for c in summary_b["cards"]}
    if hashes_a != hashes_b:
        print("NON-DETERMINISTIC card hashes", file=sys.stderr)
        return 2
    shutil.rmtree(out_b)

    report = {
        "n_cards": summary_a["n_cards"],
        "by_run": summary_a["by_run"],
        "deep_fail_qid_n": summary_a["deep_fail_qid_n"],
        "deterministic": True,
    }
    (out_a / "build-report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
