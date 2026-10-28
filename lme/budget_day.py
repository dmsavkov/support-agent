"""Persistent daily real-call counter (UTC day)."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path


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


def ensure_room(path: Path, daily_cap: int, estimated: int) -> None:
    _day, count = load_day_count(path)
    if count + estimated > daily_cap:
        raise RuntimeError(
            f"daily cap {daily_cap}: already {count}, estimate {estimated}, would exceed; wait for next UTC day"
        )


def add_calls(path: Path, n: int) -> int:
    _day, count = load_day_count(path)
    count += n
    save_day_count(path, count)
    return count
