"""Persistent daily real-call counter (UTC day).

The counter and the approvals file live under ``results/lme/_budget/`` and are
committed, so a fresh cloud VM starts from the last pushed count instead of 0.
Two VMs running at once can still race; commit the counter after each real run.
"""

from __future__ import annotations

import json
import math
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_DAY_FILE = "results/lme/_budget/budget_day.json"
DEFAULT_APPROVALS_FILE = "results/lme/_budget/approvals.json"
LEGACY_DAY_FILE = "cache/budget_day.json"


def _today() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def load_day_count(path: Path) -> tuple[str, int]:
    if not path.exists():
        return _today(), 0
    data = json.loads(path.read_text(encoding="utf-8"))
    day = str(data.get("day") or "")
    count = int(data.get("count") or 0)
    if day != _today():
        return _today(), 0
    return day, count


def save_day_count(path: Path, count: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"day": _today(), "count": count}, indent=2) + "\n", encoding="utf-8")


def day_file(root: Path, budget_cfg: dict) -> Path:
    """Tracked counter; adopts a same-day legacy ``cache/`` count once."""
    path = root / str(budget_cfg.get("day_file") or DEFAULT_DAY_FILE)
    legacy = root / LEGACY_DAY_FILE
    if not path.exists() and legacy.exists():
        _day, count = load_day_count(legacy)
        if count:
            save_day_count(path, count)
    return path


def approved_cap(path: Path) -> int | None:
    """Today's human-approved cap, or None. Written only after an approval line in fix_plan.md."""
    if not path.exists():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    value = data.get(_today())
    return int(value) if value is not None else None


def ensure_room(
    path: Path,
    daily_cap: int,
    estimated: int,
    *,
    soft_cap: int | None = None,
    approvals_path: Path | None = None,
) -> None:
    _day, count = load_day_count(path)
    cap = daily_cap
    approved = approved_cap(approvals_path) if approvals_path is not None else None
    if approved is not None:
        cap = min(daily_cap, approved)
    elif soft_cap is not None:
        cap = min(daily_cap, soft_cap)
    if count + estimated > cap:
        if approved is None and soft_cap is not None and count + estimated <= daily_cap:
            raise RuntimeError(
                f"soft cap {soft_cap}: already {count}, estimate {estimated}; needs a human approval "
                f"line in fix_plan.md, then today's cap in {approvals_path}"
            )
        raise RuntimeError(
            f"daily cap {cap}: already {count}, estimate {estimated}, would exceed; wait for next UTC day"
        )


def per_run_cap(max_calls: int, estimated: int, factor: float = 1.5) -> int:
    """Per-run kill switch. A flat floor alone killed writer runs whose honest estimate exceeds it."""
    return max(int(max_calls), math.ceil(estimated * factor))


def add_calls(path: Path, n: int) -> int:
    _day, count = load_day_count(path)
    count += n
    save_day_count(path, count)
    return count
