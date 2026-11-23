"""Deterministic JSON-CALC for s12: parse model JSON, compute sum / date diffs.

Never executes model-written code (no eval / exec / compile).
"""

from __future__ import annotations

import json
import re
from datetime import date, datetime
from typing import Any


class JsonCalcError(ValueError):
    """Parse or schema failure — caller must score the row wrong."""


_FENCE = re.compile(r"```(?:json)?\s*(.*?)```", re.DOTALL | re.I)


def extract_json_object(text: str) -> dict[str, Any]:
    """Pull the first JSON object from reader output. Raises JsonCalcError."""
    raw = (text or "").strip()
    if not raw:
        raise JsonCalcError("empty reader output")
    fence = _FENCE.search(raw)
    if fence:
        raw = fence.group(1).strip()
    # Prefer a full-object scan; fall back to first {...} span.
    try:
        obj = json.loads(raw)
    except json.JSONDecodeError:
        start = raw.find("{")
        end = raw.rfind("}")
        if start < 0 or end <= start:
            raise JsonCalcError("no JSON object found") from None
        try:
            obj = json.loads(raw[start : end + 1])
        except json.JSONDecodeError as exc:
            raise JsonCalcError(f"JSON parse failed: {exc}") from exc
    if not isinstance(obj, dict):
        raise JsonCalcError(f"expected object, got {type(obj).__name__}")
    return obj


def _parse_date(value: str | None) -> date | None:
    if value is None or value == "":
        return None
    text = str(value).strip()
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%Y-%m-%d %H:%M", "%Y/%m/%d %H:%M"):
        try:
            return datetime.strptime(text[: len(fmt.replace("%", "0"))].split()[0]
                                     if " " in text and "%H" not in fmt
                                     else text, fmt).date()
        except ValueError:
            continue
    # ISO date prefix
    m = re.match(r"(\d{4})[-/](\d{2})[-/](\d{2})", text)
    if m:
        return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    raise JsonCalcError(f"unparseable date: {value!r}")


def _parse_date_loose(value: str | None) -> date | None:
    if value is None or value == "":
        return None
    text = str(value).strip()
    m = re.match(r"(\d{4})[-/](\d{2})[-/](\d{2})", text)
    if not m:
        raise JsonCalcError(f"unparseable date: {value!r}")
    return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))


def sum_amounts(items: list[dict[str, Any]]) -> float:
    total = 0.0
    found = False
    for item in items:
        amt = item.get("amount")
        if amt is None:
            continue
        try:
            total += float(amt)
            found = True
        except (TypeError, ValueError) as exc:
            raise JsonCalcError(f"bad amount: {amt!r}") from exc
    if not found:
        raise JsonCalcError("sum op with no amounts")
    if total == int(total):
        return float(int(total))
    return total


def date_diff_days(items: list[dict[str, Any]], question_date: str | None) -> int:
    dates: list[date] = []
    for item in items:
        d = _parse_date_loose(item.get("date"))
        if d is not None:
            dates.append(d)
    qd = _parse_date_loose(question_date)
    if len(dates) >= 2:
        dates_sorted = sorted(dates)
        return (dates_sorted[-1] - dates_sorted[0]).days
    if len(dates) == 1 and qd is not None:
        return abs((qd - dates[0]).days)
    raise JsonCalcError("date_diff_days needs ≥2 item dates, or 1 item date + question_date")


def compute_from_obj(obj: dict[str, Any]) -> tuple[str, str | None]:
    """Return (answer_text, abstain_reason_or_none).

    If op is abstain, answer is the official abstain text and second value is 'abstain'.
    """
    from lme.prompts import ABSTAIN_TEXT

    op = str(obj.get("op") or "").strip().lower()
    items = obj.get("items") or []
    if not isinstance(items, list):
        raise JsonCalcError("items must be a list")
    if op == "abstain":
        return ABSTAIN_TEXT, "abstain"
    if op == "sum":
        total = sum_amounts(items)
        if total == int(total):
            return str(int(total)), None
        return str(total), None
    if op in {"date_diff_days", "date_diff", "days"}:
        n = date_diff_days(items, obj.get("question_date"))
        return str(n), None
    raise JsonCalcError(f"unknown op: {op!r}")


def compute_answer(reader_text: str) -> tuple[str, dict[str, Any]]:
    """Parse reader text → (answer, parsed_obj). Raises JsonCalcError on failure.

    Guarantees: never calls eval/exec/compile on model text.
    """
    obj = extract_json_object(reader_text)
    answer, _ = compute_from_obj(obj)
    return answer, obj
