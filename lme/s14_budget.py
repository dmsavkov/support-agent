"""s14 budget protocol (plan.md section 5): usable calls, HTTP attempts, approvals, reserve.

Why `max(usable, attempts - attempts_429)`: `budget_day.json` counts usable responses only, but a failed non-429
attempt (timeout, 5xx, empty body) still hits the provider and burns quota. 429s are logged separately because
per-minute 429s are rejected before they cost quota. Taking the larger number errs toward stopping early.
"""

from __future__ import annotations

import json
import os
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from loguru import logger

from lme.budget_day import approved_cap, load_day_count

DAY_FILE = "results/lme/_budget/budget_day.json"
APPROVALS = "results/lme/_budget/approvals.json"
STAGE_CHECKS = "spec/stages/s14-closeout/checks"
# Override with S14_HARD_DAY_CAP when Dmitry authorizes burning past the usual 1000 soft-day hard stop.
HARD_DAY_CAP = int(os.environ.get("S14_HARD_DAY_CAP", "1000"))
# Default keep-back from the approved cap. Override with S14_RESERVE (e.g. 20) when Dmitry
# releases the buffer for a named burn and wants a hard stop-at-N-left.
RESERVE = int(os.environ.get("S14_RESERVE", "100"))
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


def remote_used() -> int | None:
    """OpenRouter's own free-model request counter for the current UTC day (`GET /api/v1/key`, no completion).

    Authoritative for what the provider will refuse, and it counts requests we may not have logged (other agents,
    429s if the provider counts them). None when the key or the endpoint is unavailable.
    """
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        return None
    try:
        req = urllib.request.Request("https://openrouter.ai/api/v1/key", headers={"Authorization": f"Bearer {key}"})
        data = json.load(urllib.request.urlopen(req, timeout=20))["data"]
        return int(data["free_model_daily_requests"]["used"])
    except Exception as exc:  # noqa: BLE001 - network/shape failures must not crash a run; the local ledger still applies
        logger.warning("remote free-model counter unavailable: {}", exc)
        return None


def check(root: Path, step: str, estimate: int, remote: int | None = None) -> dict:
    """Raise RuntimeError when `spent + estimate` would pass `min(approved_cap, 1000) - 100`.

    `remote` (provider counter) raises `spent` when it is larger than the local ledger.
    """
    s = spent_today(root)
    if remote is not None:
        s = {**s, "remote_used": remote, "spent": max(s["spent"], remote)}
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
