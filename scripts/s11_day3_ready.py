#!/usr/bin/env python3
"""Exit 0 when Day-3 real spend may start. 0 LLM calls."""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUDGET = ROOT / "results/lme/_budget/budget_day.json"
APPROVALS = ROOT / "results/lme/_budget/approvals.json"
TARGET_DAY = "2026-11-23"
FAKES = [
    "results/lme/A74__m_union61/20261122_023747",
    "results/lme/A61-pre__m_debug8/20261122_043128",
    "results/lme/A59-pre__m_debug8/20261122_043133",
]


def main() -> int:
    utc = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    day = json.loads(BUDGET.read_text())
    appr = json.loads(APPROVALS.read_text())
    ok = True
    print(f"utc_date={utc} budget_day={day.get('day')} count={day.get('count')}")
    if utc < TARGET_DAY:
        print(f"WAIT: UTC day is {utc}; need {TARGET_DAY}+")
        ok = False
    if day.get("day") != TARGET_DAY and utc >= TARGET_DAY:
        print(f"NOTE: budget_day.json still {day.get('day')} — runner should roll on first real call")
    if appr.get(TARGET_DAY, 0) < 1000:
        print(f"FAIL: approvals[{TARGET_DAY}]={appr.get(TARGET_DAY)}")
        ok = False
    else:
        print(f"approvals[{TARGET_DAY}]={appr[TARGET_DAY]}")
    for rel in FAKES:
        man = ROOT / rel / "manifest.json"
        if not man.exists():
            print(f"FAIL: missing fake {rel}")
            ok = False
            continue
        m = json.loads(man.read_text())
        if m.get("mode") != "fake" or m.get("status") != "success":
            print(f"FAIL: {rel} mode={m.get('mode')} status={m.get('status')}")
            ok = False
        else:
            print(f"OK fake {rel}")
    print("READY" if ok and utc >= TARGET_DAY else "NOT_READY")
    print("Order: A74__m_union61 → A61-pre__m_debug8 → A59-pre__m_debug8 (see checks/next-day-budget-plan.json)")
    return 0 if (ok and utc >= TARGET_DAY) else 1


if __name__ == "__main__":
    raise SystemExit(main())
