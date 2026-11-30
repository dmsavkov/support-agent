"""s14 budget protocol (plan.md section 5): usable calls, HTTP attempts, approvals, reserve.

Why `max(usable, attempts - attempts_429)`: `budget_day.json` counts usable responses only, but a failed non-429
attempt (timeout, 5xx, empty body) still hits the provider and burns quota. 429s are logged separately because
per-minute 429s are rejected before they cost quota. Taking the larger number errs toward stopping early.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from loguru import logger

from lme.budget_day import approved_cap, load_day_count

DAY_FILE = "results/lme/_budget/budget_day.json"
APPROVALS = "results/lme/_budget/approvals.json"
STAGE_CHECKS = "spec/stages/s14-closeout/checks"
HARD_DAY_CAP = 1000
RESERVE = 100
SOFT_CAP = 750


def today() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def attempts_path(root: Path, day: str | None = None) -> Path:
    return root / STAGE_CHECKS / f"attempts-{day or today()}.jsonl"


def record_attempts(root: Path, *, arm: str, qid: str, attempts: int, attempts_429: int, usable: int) -> None:
    """Append one row per question/step; replay and method runners call this after every unit of work."""
    path = attempts_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    row = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "arm": arm,
        "qid": qid,
        "attempts": attempts,
        "attempts_429": attempts_429,
        "usable": usable,
    }
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(row) + "\n")


def spent_today(root: Path) -> dict:
    _day, usable = load_day_count(root / DAY_FILE)
    attempts = attempts_429 = 0
    path = attempts_path(root)
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                row = json.loads(line)
                attempts += int(row["attempts"])
                attempts_429 += int(row["attempts_429"])
    return {
        "usable": usable,
        "attempts": attempts,
        "attempts_429": attempts_429,
        "spent": max(usable, attempts - attempts_429),
    }


def check(root: Path, step: str, estimate: int) -> dict:
    """Raise RuntimeError when `spent + estimate` would pass `min(approved_cap, 1000) - 100`."""
    s = spent_today(root)
    approved = approved_cap(root / APPROVALS)
    if approved is None and s["spent"] + estimate > SOFT_CAP:
        raise RuntimeError(
            f"{step}: no approvals.json entry for {today()}; planned spend {s['spent'] + estimate} passes the "
            f"soft cap {SOFT_CAP}. Add the approval line to fix_plan.md section D, then the entry."
        )
    cap = min(approved if approved is not None else SOFT_CAP, HARD_DAY_CAP)
    limit = cap - RESERVE
    rec = {**s, "step": step, "estimate": estimate, "cap": cap, "limit": limit, "remaining": limit - s["spent"], "ts": datetime.now(timezone.utc).isoformat()}
    if s["spent"] + estimate > limit:
        raise RuntimeError(
            f"{step}: spent {s['spent']} + estimate {estimate} > limit {limit} (cap {cap} - reserve {RESERVE})"
        )
    logger.info("preflight ok: {}", rec)
    return rec
