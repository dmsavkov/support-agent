#!/usr/bin/env python3
"""Compare a real m_debug8 run to A72 baseline (S6 scale gate). 0 LLM calls."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "spec/stages/s11-m-eval/checks/a72-m-debug8-baseline.json"


def _preds(run: Path) -> dict[str, bool]:
    out: dict[str, bool] = {}
    for line in (run / "predictions.jsonl").read_text().splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        out[r["question_id"]] = r.get("judge_label") is True
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True, help="results/lme/<arch>__m_debug8/<ts>")
    args = ap.parse_args()
    run = ROOT / args.run
    man = json.loads((run / "manifest.json").read_text())
    if man.get("mode") != "real" or man.get("status") != "success":
        raise SystemExit(f"need real success; got mode={man.get('mode')} status={man.get('status')}")
    base = json.loads(BASELINE.read_text())
    cand = _preds(run)
    rows = []
    for row in base["rows"]:
        q = row["qid"]
        rows.append(
            {
                "qid": q,
                "a72": row["a72_correct"],
                "cand": cand.get(q),
            }
        )
    a72_n = sum(1 for r in rows if r["a72"])
    cand_n = sum(1 for r in rows if r["cand"])
    beats = cand_n > a72_n
    print(json.dumps({"run": args.run, "a72": f"{a72_n}/8", "cand": f"{cand_n}/8", "beats_a72": beats, "rows": rows}, indent=2))
    print("SCALE_OK" if beats else "NO_SCALE")
    return 0 if beats else 2


if __name__ == "__main__":
    raise SystemExit(main())
