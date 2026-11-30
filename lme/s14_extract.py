"""s14 extraction methods, pure-code halves (methods.md section 4): X1/X2 contract, quote check, NONE re-ask, latest value.

The model only copies and labels; code does everything that needs to be right (plan.md section 7, "X-methods"):
- every fact is `{item, value, date, session_id, quote}`; a `quote` that is not a verbatim substring of that session is
  dropped and counted (planted bug 7, leg 1),
- `NONE` (an empty list) is accepted only with `no_quote_possible: true`; otherwise the caller re-asks once with
  "copy the lines that mention <entity>", and that re-ask is counted as an extract call (leg 2),
- the newest value per item is chosen by dates in code (leg 3), so the composer never has to decide what is current.
Nothing here executes model-written code.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Callable

from pydantic import BaseModel, ConfigDict, ValidationError

from lme.s14_log import ExtractLog

X1_PROMPT = (
    "Question: {question} (asked on {question_date}).\n"
    "List every statement in the session below that could help answer it. For each, give the session id, the date, the "
    "value, and an exact quote copied from the session. If nothing relates, return an empty list and say why in one line.\n"
    'Reply as JSON: {{"facts": [{{"item": "...", "value": "...", "date": "...", "session_id": "...", "quote": "..."}}], '
    '"no_quote_possible": false, "why_none": ""}}\n\nSession {session_id} ({session_date}):\n{session_text}'
)
X2_SUFFIX = (
    "\nFor counting or update questions output one row per item or per value, never a summary. "
    "Keep old and new values as separate rows with their own dates."
)
REASK_PROMPT = (
    "You returned nothing for this session. Copy the lines that mention {entity} (exact text), even if they look "
    "unimportant. Same JSON format. If no line mentions it, set no_quote_possible to true.\n\nSession {session_id}:\n{session_text}"
)


class Fact(BaseModel):
    model_config = ConfigDict(extra="ignore")

    item: str
    value: str
    date: str = ""
    session_id: str
    quote: str


class Extraction(BaseModel):
    model_config = ConfigDict(extra="ignore")

    facts: list[Fact] = []
    no_quote_possible: bool = False
    why_none: str = ""


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip().lower()


def parse_extraction(raw: str) -> Extraction | None:
    """First JSON object in the reply, validated. None = unparseable (caller counts it; never silently empty)."""
    start, end = raw.find("{"), raw.rfind("}")
    if start < 0 or end <= start:
        return None
    try:
        return Extraction.model_validate(json.loads(raw[start : end + 1]))
    except (json.JSONDecodeError, ValidationError):
        return None


def quote_valid(fact: Fact, session_text: str) -> bool:
    q = _norm(fact.quote)
    return bool(q) and q in _norm(session_text)


def check_quotes(facts: list[Fact], session_text: str, session_id: str) -> tuple[list[Fact], int]:
    """Keep facts whose quote occurs verbatim in *their own* session; return (kept, dropped)."""
    kept = [f for f in facts if f.session_id == session_id and quote_valid(f, session_text)]
    return kept, len(facts) - len(kept)


@dataclass
class SessionResult:
    log: ExtractLog
    facts: list[Fact]
    dropped_quotes: int
    reasks: int
    accepted_none: bool = False
    parse_failed: bool = False
    extra_calls: int = 0
    notes: list[str] = field(default_factory=list)


def process_session(
    *,
    qid: str,
    session_id: str,
    session_text: str,
    first_output: str,
    entity: str,
    reask: Callable[[str], str],
    batch_id: str = "b0",
    prompt: str = "",
    finish_reason: str | None = "stop",
) -> SessionResult:
    """Apply the X1 contract to one session's reply. `reask(prompt)` returns the raw second reply."""
    out = first_output
    parsed = parse_extraction(out)
    reasks = 0
    if parsed is not None and not parsed.facts and not parsed.no_quote_possible:
        reasks = 1
        out = reask(REASK_PROMPT.format(entity=entity, session_id=session_id, session_text=session_text))
        parsed = parse_extraction(out)
    if parsed is None:
        facts, dropped, quote_flags, accepted = [], 0, [], False
    else:
        facts, dropped = check_quotes(parsed.facts, session_text, session_id)
        quote_flags = [True] * len(facts) + [False] * dropped
        accepted = not facts and parsed.no_quote_possible
    log = ExtractLog(
        qid=qid,
        session_id=session_id,
        batch_id=batch_id,
        input_chars=len(session_text),
        prompt_sha=hashlib.sha256(prompt.encode("utf-8")).hexdigest(),
        output=out,
        rows=[f.model_dump() for f in facts],
        quote_valid=quote_flags,
        n_none=1 if accepted else 0,
        finish_reason=finish_reason,
    )
    return SessionResult(log, facts, dropped, reasks, accepted, parsed is None, extra_calls=reasks)


_DATE = re.compile(r"(\d{4})[-/](\d{1,2})[-/](\d{1,2})")


def date_key(label: str) -> tuple[int, int, int]:
    m = _DATE.search(label or "")
    return (int(m.group(1)), int(m.group(2)), int(m.group(3))) if m else (0, 0, 0)


def mark_latest(facts: list[Fact]) -> list[dict]:
    """X7: group rows by item, order by date, mark the newest value; older values are flagged `superseded`.

    Facts with no parseable date sort first (oldest), so an undated row can never beat a dated one.
    """
    groups: dict[str, list[Fact]] = defaultdict(list)
    for f in facts:
        groups[_norm(f.item)].append(f)
    rows: list[dict] = []
    for _item, group in groups.items():
        ordered = sorted(group, key=lambda f: date_key(f.date))
        newest = date_key(ordered[-1].date)
        for f in ordered:
            latest = date_key(f.date) == newest and newest != (0, 0, 0)
            rows.append({**f.model_dump(), "latest": latest, "superseded": not latest and len(ordered) > 1})
    return rows


def latest_value(facts: list[Fact], item: str) -> str | None:
    marked = [r for r in mark_latest(facts) if _norm(r["item"]) == _norm(item) and r["latest"]]
    return marked[-1]["value"] if marked else None
