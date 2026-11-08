#!/usr/bin/env python3
"""Resume explore legal E3 + F2 on twinB-fb hard40."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import legal.v1b_score as v1b
from legal.load import load
from legal.paths import RESULTS
from legal.run import _docs_for, _select
from legal.splits import read_ids
from legal.v1b_score import GateState, _stamp, _write_run, run_retrieval_method
from lme.budget_day import load_day_count

SOFT = 750


def room() -> int:
    _day, count = load_day_count(ROOT / "results/lme/_budget/budget_day.json")
    return SOFT - count


def main() -> int:
    loaded = load()
    queries = _select(loaded.queries["en"], read_ids("legal-hard40"))
    docs = _docs_for(_select(loaded.queries["en"], read_ids("val80")), loaded.documents["en"])
    summary = {
        "split": "legal-hard40",
        "corpus": "val80",
        "runs": [
            {
                "name": "H1-B1-2000",
                "folder": "results/legal/v1b/H1-read/en/legal-hard40-B1-2000/20261107_134506",
                "summary": {"judge_yes_rate": 62.5},
            }
        ],
    }
    v1b.STACK = "D6-short-twinB-fb"
    for method in ["E3-decomp", "F2-iter"]:
        if room() < 45:
            print(json.dumps({"SOFT_CAP": True, "before": method, "room": room()}))
            break
        print(f"=== {method} room={room()} ===", flush=True)
        state = GateState()
        rows, info = run_retrieval_method(method, docs, queries, "en", "real", state)
        if state.stopped:
            print("stopped", state.stopped, file=sys.stderr)
            return 1
        folder = RESULTS / "v1b" / method / "en" / "legal-hard40" / _stamp()
        payload = {
            "method": method,
            "stack": "D6-short-twinB-fb",
            "split": "legal-hard40",
            "corpus": "val80",
            "explore": "running-more-2",
            "summary": info.get("summary"),
            "llm_calls": state.calls,
            "recall_at_64": info.get("recall_at_64"),
        }
        _write_run(folder, payload, rows)
        summary["runs"].append(
            {
                "name": method,
                "folder": str(folder),
                "summary": info.get("summary"),
                "calls": state.calls,
                "recall_at_64": info.get("recall_at_64"),
            }
        )
        print(json.dumps(summary["runs"][-1]), flush=True)

    checks = ROOT / "spec/stages/s09-new-runs/checks"
    checks.mkdir(parents=True, exist_ok=True)
    (checks / "explore-legal-real.json").write_text(json.dumps(summary, indent=2) + "\n")
    lines = [
        "# Legal explore real (hard40)",
        "",
        "H1 on B1-2000; E3/F2 on `D6-short-twinB-fb`. Corpus val80.",
        "",
    ]
    for run in summary["runs"]:
        lines.append(
            f"- **{run['name']}**: summary={json.dumps(run.get('summary') or {})} "
            f"r64={run.get('recall_at_64')} → `{run['folder']}`"
        )
    lines.append("")
    (checks / "explore-legal-real.md").write_text("\n".join(lines) + "\n")
    print(json.dumps({"done": True, "room": room(), "summary": summary}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
