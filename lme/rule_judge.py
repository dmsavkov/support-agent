"""Rule answer-matcher for number / date / name golds (s06). Not the type router."""

from __future__ import annotations

import re
from datetime import datetime

_WORD_NUM = {
    "zero": 0,
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
    "seven": 7,
    "eight": 8,
    "nine": 9,
    "ten": 10,
    "eleven": 11,
    "twelve": 12,
    "thirteen": 13,
    "fourteen": 14,
    "fifteen": 15,
    "sixteen": 16,
    "seventeen": 17,
    "eighteen": 18,
    "nineteen": 19,
    "twenty": 20,
    "twenty-one": 21,
    "twenty-two": 22,
    "twenty-three": 23,
    "twenty-four": 24,
    "twenty-five": 25,
    "twenty-six": 26,
    "twenty-seven": 27,
    "twenty-eight": 28,
    "twenty-nine": 29,
    "thirty": 30,
}
_DATE_FMTS = ("%Y-%m-%d", "%Y/%m/%d", "%d %B %Y", "%B %d, %Y")
_NAME_TOKEN = re.compile(r"^[A-ZÀ-ÖØ-Þ][\w'\-]*$", re.UNICODE)
_WHOLE_INT = re.compile(r"(?<!\d)(-?\d+)(?!\d)")


def _parse_number(gold: str) -> int | None:
    text = (gold or "").strip().lower().replace(",", "")
    if not text:
        return None
    if text in _WORD_NUM:
        return _WORD_NUM[text]
    if re.fullmatch(r"-?\d+", text):
        return int(text)
    return None


def _parse_date(gold: str) -> datetime | None:
    text = (gold or "").strip()
    for fmt in _DATE_FMTS:
        try:
            return datetime.strptime(text, fmt)
        except ValueError:
            continue
    return None


def _is_name(gold: str) -> bool:
    tokens = (gold or "").strip().split()
    if not (1 <= len(tokens) <= 3):
        return False
    return all(_NAME_TOKEN.match(t) for t in tokens)


def rule_match(
    *,
    question_id: str,
    question_type: str,
    gold: str,
    answer: str,
) -> bool | None:
    """Return True/False when the gold is rule-matchable, else None."""
    qid = question_id or ""
    qtype = question_type or ""
    if qid.endswith("_abs"):
        return None
    if qtype == "single-session-preference":
        return None
    gold_s = (gold or "").strip()
    answer_s = answer or ""
    if not gold_s:
        return None

    num = _parse_number(gold_s)
    if num is not None:
        # Whole-token integer match only; no off-by-one.
        found = {int(m.group(1)) for m in _WHOLE_INT.finditer(answer_s)}
        # Also accept the English word form of the gold number in the answer.
        word_forms = {w for w, v in _WORD_NUM.items() if v == num}
        text = answer_s.lower()
        if num in found:
            return True
        for w in word_forms:
            if re.search(rf"\b{re.escape(w)}\b", text):
                return True
        return False

    day = _parse_date(gold_s)
    if day is not None:
        y, m, d = day.year, day.month, day.day
        candidates = {
            f"{y:04d}-{m:02d}-{d:02d}",
            f"{y:04d}/{m:02d}/{d:02d}",
            day.strftime("%d %B %Y"),
            day.strftime("%B %d, %Y"),
            day.strftime("%-d %B %Y") if hasattr(day, "strftime") else "",
        }
        # Portable day-without-zero-pad.
        candidates.add(f"{d} {day.strftime('%B')} {y}")
        candidates.add(f"{day.strftime('%B')} {d}, {y}")
        candidates.discard("")
        return any(c in answer_s for c in candidates)

    if _is_name(gold_s):
        return gold_s.casefold() in answer_s.casefold()

    # Sentence / rubric / other → leave to the LLM judge.
    return None
