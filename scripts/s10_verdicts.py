#!/usr/bin/env python3
"""Build card verdicts + category counts (S7). 0 LLM calls."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from analysis.s10.verdicts import build_verdicts


def main() -> int:
    out = build_verdicts(ROOT)
    stage = ROOT / "spec/stages/s10-error-analysis"
    (stage / "artifacts/card-verdicts.json").write_text(
        json.dumps(out, indent=2) + "\n", encoding="utf-8"
    )
    (stage / "artifacts/taxonomy/category-counts.json").write_text(
        json.dumps(out["category_counts"], indent=2) + "\n", encoding="utf-8"
    )

    lines = [
        "# Card verdicts (S7)\n",
        f"Baseline A72 `{out['baseline']}`. Rule: `analysis/s10/verdicts.py`.\n",
        "Mapping: `artifacts/card-to-category.json` (committed before this file).\n",
        "| arm | verdict | hard30 | W | L | win∈tgt | loss∈tgt | nontgt L | tgt opp | fixed | targets | reason |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|",
    ]
    for v in out["verdicts"]:
        if v.get("baseline") or v["verdict"] == "NOT RUN":
            lines.append(
                f"| {v['arm']} | **{v['verdict']}** | {v.get('hard30_correct', '—')} | "
                f"— | — | — | — | — | — | — | "
                f"{','.join(v.get('target_primaries') or []) or '—'} | {v.get('reason', '')} |"
            )
        else:
            lines.append(
                f"| {v['arm']} | **{v['verdict']}** | {v.get('hard30_correct')} | "
                f"{v.get('W')} | {v.get('L')} | {v.get('win_in_target')} | "
                f"{v.get('loss_in_target')} | {v.get('nontarget_losses')} | "
                f"{v.get('a72_fail_target_seen')} | {v.get('fixed_target')} | "
                f"{','.join(v.get('target_primaries') or [])} | {v.get('reason', '')} |"
            )
    (stage / "artifacts/card-verdicts.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps(out["counts_by_verdict"], indent=2))
    for v in out["verdicts"]:
        print(f"{v['arm']:4} {v['verdict']:12} {v.get('reason', '')[:90]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
