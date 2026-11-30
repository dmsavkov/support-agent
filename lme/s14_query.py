"""s14 query methods, pure-code halves (methods.md section 6): Q1 templates, Q2 prompt, Q4/Q5 standing queries, Q7 window.

Rules that tests pin (plan.md section 8):
- `predict_type` reads the question text only. The benchmark's own type label is never an input (planted bug 3):
  there is no parameter for it anywhere in this module.
- A plan that fell back to the raw question is logged with `fallback=True` and `method_rows` drops it, so a fallback is
  never scored as the method (planted bug 2).
- The Q7 window comes from the question and the question date. The old D-TIME forced 28 days ending at the question date.
"""

from __future__ import annotations

import calendar
import re
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Iterable

from lme.s14_log import QueryPlanLog

UNKNOWN = "unknown"
TYPES = ("update", "multi_session", "temporal", "preference", "other")

# Ordered: the first matching rule wins. Temporal cues go first because "how many days ago" also contains "how many".
_RULES: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("temporal", re.compile(r"\b(how many (days|weeks|months|years)|how long (ago|since|before|after)|\bago\b|when did|what (date|day|time)|"
                            r"which (came|happened|did i .* first)|before or after|first.*or.*first|\bbefore\b.*\b(trip|move|wedding)\b|last (week|month|year))\b", re.I)),
    ("update", re.compile(r"\b(current(ly)?|now|latest|most recent|these days|still|changed|switched|moved to|updated|new (job|address|phone|car)|"
                          r"used to|no longer|anymore)\b", re.I)),
    ("multi_session", re.compile(r"\b(how many|how much (in total|total)|total|in total|altogether|combined|every|each|all (of )?the|"
                                 r"list|which .* (have|did) i)\b", re.I)),
    ("preference", re.compile(r"\b(recommend|suggest|any (tips|ideas|advice)|what should i|can you (help me )?(pick|choose|find)|"
                              r"something (to|for) (watch|read|eat|cook|play)|ideas for)\b", re.I)),
)


def predict_type(question: str) -> str:
    """Rule-based type from the question text alone; `unknown` means a caller may spend one cheap model call."""
    for label, pattern in _RULES:
        if pattern.search(question or ""):
            return label
    return UNKNOWN


Q1_TEMPLATES: dict[str, tuple[str, ...]] = {
    "update": ("{q}", "{entity} now currently changed moved switched updated"),
    "multi_session": ("{q}", "every time I {entity}", "each {entity} I"),
    "temporal": ("{q}", "{entity} on date when"),
    "preference": ("{q}", "I like {entity}", "I prefer {entity}", "I usually {entity}"),
    "other": ("{q}",),
}

_STOP = frozenset(
    "a an the of to in on at for with and or is are was were be been do did does i my me you your we our it its this that "
    "what which who whom how many much when where why have has had can could should would will about from by as".split()
)


def main_entity(question: str) -> str:
    """Content words of the question, in order (rules, no model); long enough to be a query, short enough to stay specific."""
    words = [w for w in re.findall(r"[A-Za-z0-9']+", question or "") if w.lower() not in _STOP]
    return " ".join(words[:6])


def q1_queries(question: str, predicted: str) -> list[str]:
    """Fixed templates by *predicted* type; `unknown` gets the raw question and is logged as a fallback by the caller."""
    entity = main_entity(question)
    templates = Q1_TEMPLATES.get(predicted, Q1_TEMPLATES["other"])
    out = [t.format(q=question, entity=entity).strip() for t in templates]
    return list(dict.fromkeys(out))


Q2_PROMPT = (
    "You write short first-person lines that a user might have said in a past chat, in the shape the evidence for the "
    "question would take. Question type: {predicted_type}. Question: {question}\n"
    "Write 2 to 3 lines, one per line, each under 20 words, using only details already in the question. "
    "Do not invent names, numbers or places. Output the lines only."
)
Q2_SHAPES = {
    "update": "I recently changed/moved/switched ... ; Now I ...",
    "multi_session": "I did ... again today ; Another one: I ...",
    "temporal": "On <date> I ... ; Last week I ...",
    "preference": "I really like ... ; I prefer ... ; I usually ...",
    "other": "I ...",
}

# Q4/Q5 standing queries: frozen text, appended to the pack with a logged pack_source.
STANDING_QUERIES: tuple[str, ...] = (
    "I like I love my favorite",
    "I dislike I hate I can't stand I avoid",
    "I usually I always every day my routine my habit",
    "I can't I'm allergic I don't eat I have to I need to",
    "I own I have I bought my car my phone my pet",
)
STANDING_BY_TYPE: dict[str, tuple[str, ...]] = {
    "preference": STANDING_QUERIES[:3],
    "update": (STANDING_QUERIES[4], "I used to now I switched I moved I changed"),
    "multi_session": (STANDING_QUERIES[4],),
    "temporal": (STANDING_QUERIES[2],),
    "other": STANDING_QUERIES[:2],
}


@dataclass(frozen=True)
class Window:
    start: date
    end: date

    @property
    def days(self) -> int:
        return (self.end - self.start).days + 1


_QDATE = re.compile(r"(\d{4})[-/](\d{2})[-/](\d{2})")
_MONTHS = {m.lower(): i for i, m in enumerate(calendar.month_name) if m}
_NUMWORDS = {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10}


def parse_qdate(label: str) -> date:
    m = _QDATE.search(label or "")
    if not m:
        raise ValueError(f"no date in {label!r}")
    return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))


def _month_range(year: int, month: int) -> Window:
    return Window(date(year, month, 1), date(year, month, calendar.monthrange(year, month)[1]))


def parse_window(question: str, question_date: str) -> Window | None:
    """Date range the question asks about, relative to the question date. None = no usable range (no filter, logged)."""
    q = (question or "").lower()
    today = parse_qdate(question_date)
    m = re.search(r"\b(?:in|during|on)\s+(" + "|".join(_MONTHS) + r")(?:\s+(\d{4}))?\b", q)
    if m:
        year = int(m.group(2)) if m.group(2) else today.year
        month = _MONTHS[m.group(1)]
        if not m.group(2) and date(year, month, 1) > today:
            year -= 1
        return _month_range(year, month)
    m = re.search(r"\b(\w+)\s+(day|days|week|weeks|month|months|year|years)\s+ago\b", q)
    if m:
        n = _NUMWORDS.get(m.group(1)) or (int(m.group(1)) if m.group(1).isdigit() else None)
        if n:
            unit = {"day": 1, "week": 7, "month": 30, "year": 365}[m.group(2).rstrip("s")]
            centre = today - timedelta(days=n * unit)
            slack = max(1, round(n * unit * 0.2))
            return Window(centre - timedelta(days=slack), min(centre + timedelta(days=slack), today))
    for phrase, days in (("yesterday", 1), ("last week", 7), ("last month", 30), ("last year", 365)):
        if phrase in q:
            if phrase == "yesterday":
                return Window(today - timedelta(days=1), today - timedelta(days=1))
            # Generous on purpose: twice the named span, ending at the question date ("last month" often means ~6 weeks back).
            return Window(today - timedelta(days=2 * days), today)
    return None


def filter_by_window(session_dates: dict[str, date], window: Window | None) -> tuple[list[str] | None, bool]:
    """(kept session ids or None for 'no filter', empty_range). An empty result falls through to unfiltered retrieval."""
    if window is None:
        return None, False
    kept = [sid for sid, d in session_dates.items() if window.start <= d <= window.end]
    if not kept:
        return None, True
    return kept, False


def plan_log(
    qid: str,
    method: str,
    predicted: str,
    queries: Iterable[str],
    *,
    parse_ok: bool,
    fallback_reason: str | None = None,
    window: Window | None = None,
    empty_range: bool = False,
    plan: object = None,
) -> QueryPlanLog:
    fallback = fallback_reason is not None
    return QueryPlanLog(
        qid=qid,
        method=method,
        predicted_type=predicted,
        plan=plan,
        parse_ok=parse_ok,
        fallback=fallback,
        fallback_reason=fallback_reason,
        queries=list(queries),
        date_range=[window.start.isoformat(), window.end.isoformat()] if window else None,
        window_days=window.days if window else None,
        empty_range=empty_range,
    )


def method_rows(rows: list[dict]) -> list[dict]:
    """Rows that count as the method: fallbacks are reported separately and never scored as the method."""
    return [r for r in rows if not r.get("fallback")]


def fallback_rate(rows: list[dict]) -> float:
    return sum(1 for r in rows if r.get("fallback")) / len(rows) if rows else 0.0
