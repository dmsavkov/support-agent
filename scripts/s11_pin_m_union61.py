#!/usr/bin/env python3
"""Rebuild checks/accuracy-table-m-union61.json from analysis.s11.pins. 0 LLM calls."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from analysis.s11.pins import M_UNION61  # noqa: E402


def _row(pin) -> dict:
    run = ROOT / pin.run_rel
    man = json.loads((run / "manifest.json").read_text())
    met = json.loads((run / "metrics.json").read_text())
    if man.get("mode") != "real":
        raise SystemExit(f"{pin.run_rel}: mode={man.get('mode')} (need real)")
    if man.get("status") != "success":
        raise SystemExit(f"{pin.run_rel}: status={man.get('status')}")
    n_calls = sum(1 for _ in open(run / "calls.jsonl"))
    cfg_path = run / "config.yaml"
    reader = judge = None
    if cfg_path.exists():
        text = cfg_path.read_text()
        for line in text.splitlines():
            if line.strip().startswith("model:") and reader is None and "reader" in text[: text.index(line) + 1]:
                pass  # fall through — parse simply below
    # Prefer metrics / manifest fields when present; else skim config.yaml
    reader = man.get("reader_model")
    judge = man.get("judge_model")
    if cfg_path.exists() and (not reader or not judge):
        import re

        m_r = re.search(r"reader:\s*\n(?:.*\n)*?\s*model:\s*(\S+)", cfg_path.read_text())
        m_j = re.search(r"judge:\s*\n(?:.*\n)*?\s*model:\s*(\S+)", cfg_path.read_text())
        reader = reader or (m_r.group(1) if m_r else None)
        judge = judge or (m_j.group(1) if m_j else None)
    return {
        "arch": pin.arch,
        "path": pin.run_rel,
        "run_id": pin.ts,
        "mode": "real",
        "role": pin.role,
        "n_correct": met["n_correct"],
        "n": met["n"],
        "accuracy": met["accuracy"],
        "real_calls": n_calls,
        "reader_model": reader,
        "judge_model": judge,
    }


def main() -> int:
    rows = [_row(p) for p in M_UNION61]
    deferred = []
    known = {p.arch for p in M_UNION61}
    if "A74" not in known:
        deferred.append(
            {
                "arch": "A74",
                "reason": "reserve/pending; add MPin after real succeeds (fake at results/lme/A74__m_union61/20261122_023747)",
            }
        )
    dest = ROOT / "spec/stages/s11-m-eval/checks/accuracy-table-m-union61.json"
    prev = json.loads(dest.read_text()) if dest.exists() else {}
    out = {
        "note": prev.get(
            "note",
            "Real-only m_union61 pins (validity caveat #1: never fake siblings).",
        ),
        "set": "m_union61",
        "rows": rows,
        "deferred": deferred,
    }
    # Preserve historical budget attestations
    for k, v in prev.items():
        if k.startswith("budget_day_"):
            out[k] = v
    dest.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {dest.relative_to(ROOT)} n_rows={len(rows)} deferred={deferred}")
    for r in sorted(rows, key=lambda x: -x["accuracy"]):
        print(f"  {r['arch']} {r['n_correct']}/{r['n']} {r['accuracy']:.3f} {r['run_id']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
