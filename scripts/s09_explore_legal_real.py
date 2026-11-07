#!/usr/bin/env python3
"""s09 explore legal real: H1 on B1-2000, then E3/F2 on twinB-fb (hard40). Soft 750."""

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
from legal.v1b_score import (
    GateState,
    _stamp,
    _write_run,
    run_h1,
    run_retrieval_method,
)
from lme.budget_day import load_day_count

SOFT = 750
SPLIT = "legal-hard40"


def room() -> int:
    _day, count = load_day_count(ROOT / "results/lme/_budget/budget_day.json")
    return SOFT - count


def hard40_docs_queries():
    loaded = load()
    hard40 = read_ids(SPLIT)
    val80 = read_ids("val80")
    queries = _select(loaded.queries["en"], hard40)
    docs = _docs_for(_select(loaded.queries["en"], val80), loaded.documents["en"])
    return docs, queries


def main() -> int:
    docs, queries = hard40_docs_queries()
    summary: dict = {"split": SPLIT, "corpus": "val80", "runs": []}

    # 1) H1 on B1-2000 (~45)
    if room() < 50:
        print(json.dumps({"SOFT_CAP": True, "before": "H1-B1-2000", "room": room()}))
        return 2
    print(f"=== H1 on B1-2000 room={room()} ===", flush=True)
    v1b.STACK = "B1-2000"
    state = GateState()
    rows, info = run_h1(docs, queries, "en", "real", state)
    if state.stopped:
        print("stopped", state.stopped, file=sys.stderr)
        return 1
    folder = RESULTS / "v1b" / "H1-read" / "en" / f"{SPLIT}-B1-2000" / _stamp()
    payload = {
        "method": "H1-read",
        "stack": "B1-2000",
        "split": SPLIT,
        "corpus": "val80",
        "explore": "running-more-2",
        "summary": info.get("summary"),
    }
    _write_run(folder, payload, rows)
    summary["runs"].append({"name": "H1-B1-2000", "folder": str(folder), "summary": info.get("summary")})
    print(json.dumps(summary["runs"][-1]), flush=True)

    # 2) E3-decomp on twinB-fb (~40)
    if room() < 45:
        print(json.dumps({"SOFT_CAP": True, "before": "E3", "room": room(), "summary": summary}))
        _write_checks(summary)
        return 2
    print(f"=== E3-decomp on twinB-fb room={room()} ===", flush=True)
    v1b.STACK = "D6-short-twinB-fb"
    state = GateState()
    rows, info = run_retrieval_method("E3-decomp", docs, queries, "en", "real", state)
    if state.stopped:
        print("stopped", state.stopped, file=sys.stderr)
        return 1
    folder = RESULTS / "v1b" / "E3-decomp" / "en" / SPLIT / _stamp()
    payload = {
        "method": "E3-decomp",
        "stack": "D6-short-twinB-fb",
        "split": SPLIT,
        "corpus": "val80",
        "explore": "running-more-2",
        "summary": info.get("summary"),
        "llm_calls": state.calls,
    }
    _write_run(folder, payload, rows)
    summary["runs"].append({"name": "E3-decomp", "folder": str(folder), "summary": info.get("summary"), "calls": state.calls})
    print(json.dumps(summary["runs"][-1]), flush=True)

    # 3) F2-iter on twinB-fb (~40)
    if room() < 45:
        print(json.dumps({"SOFT_CAP": True, "before": "F2", "room": room(), "summary": summary}))
        _write_checks(summary)
        return 2
    print(f"=== F2-iter on twinB-fb room={room()} ===", flush=True)
    v1b.STACK = "D6-short-twinB-fb"
    state = GateState()
    rows, info = run_retrieval_method("F2-iter", docs, queries, "en", "real", state)
    if state.stopped:
        print("stopped", state.stopped, file=sys.stderr)
        return 1
    folder = RESULTS / "v1b" / "F2-iter" / "en" / SPLIT / _stamp()
    payload = {
        "method": "F2-iter",
        "stack": "D6-short-twinB-fb",
        "split": SPLIT,
        "corpus": "val80",
        "explore": "running-more-2",
        "summary": info.get("summary"),
        "llm_calls": state.calls,
    }
    _write_run(folder, payload, rows)
    summary["runs"].append({"name": "F2-iter", "folder": str(folder), "summary": info.get("summary"), "calls": state.calls})
    print(json.dumps(summary["runs"][-1]), flush=True)

    _write_checks(summary)
    print(json.dumps({"explore_legal_real_done": True, "room_left": room(), "summary": summary}, indent=2))
    return 0


def _write_checks(summary: dict) -> None:
    checks = ROOT / "spec/stages/s09-new-runs/checks"
    checks.mkdir(parents=True, exist_ok=True)
    (checks / "explore-legal-real.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# Legal explore real (hard40)",
        "",
        "H1 on B1-2000; E3/F2 on `D6-short-twinB-fb`. Corpus val80. Exploration only.",
        "",
    ]
    for run in summary.get("runs") or []:
        s = run.get("summary") or {}
        lines.append(f"- **{run['name']}**: {json.dumps(s)} → `{run['folder']}`")
    lines.append("")
    (checks / "explore-legal-real.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    raise SystemExit(main())
