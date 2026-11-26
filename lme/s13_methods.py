"""s13 reader-side methods that read the SAVED pack only (no retrieval, no new data).

E2: one extraction call over the whole pack (per-session notes), then one compose call that sees
    the notes only. D2: one small extraction call per packed session, then the same compose call.
Both reuse the TEMP compose instruction, so E2/D2 vs TEMP isolates the extract-then-compose step.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from lme.prompts import INSTR_TEMPORAL_NOABS_V1, READER_USER_TEMPLATE_V1, SYSTEM_READER_V1

_SESSION_HEADER = re.compile(r"^\[id=(?P<sid>[^\s|\]]+) \| (?P<date>[^\]]*)\]\n", re.MULTILINE)

COMPOSE_INSTR = INSTR_TEMPORAL_NOABS_V1

_RECALL_RULE = (
    " Prefer recall over precision: when unsure, include the line. Keep older and newer values of the same "
    "thing with their dates (the user may have updated it), and for counting or total questions list every "
    "item and amount you find."
)
EXTRACT_ALL_INSTR = (
    "You will read several past conversation sessions. Do NOT answer the question. For every session that "
    "contains information relevant to the question, write one line `[id | date] facts`, quoting concrete "
    "values (names, numbers, dates, places) exactly as stated. Skip sessions with nothing relevant. If no "
    "session is relevant, write `NONE`." + _RECALL_RULE + " Output the notes only."
)
EXTRACT_ONE_INSTR = (
    "You will read ONE past conversation session. Do NOT answer the question. If the session contains "
    "information relevant to the question, write the facts as one short line, quoting concrete values "
    "(names, numbers, dates, places) exactly as stated. Otherwise write `NONE`." + _RECALL_RULE
    + " Output the notes only."
)


@dataclass(frozen=True)
class Session:
    sid: str
    date: str
    text: str  # full block including the header, so join(texts) reproduces the pack


def split_sessions(memory: str) -> list[Session]:
    """Split a saved pack on its `[id=sN | date]` headers; join of `.text` equals the input."""
    heads = list(_SESSION_HEADER.finditer(memory))
    if not heads or heads[0].start() != 0:
        raise ValueError("pack does not start with a [id=... | ...] session header")
    out = []
    for i, m in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(memory)
        out.append(Session(m.group("sid"), m.group("date"), memory[m.start():end]))
    return out


def _msgs(instr: str, memory: str, question: str, qdate: str) -> list[dict]:
    user = READER_USER_TEMPLATE_V1.format(instructions=instr, memory=memory, current_date=qdate, question=question)
    return [{"role": "system", "content": SYSTEM_READER_V1}, {"role": "user", "content": user}]


def extract_all_messages(memory: str, question: str, qdate: str) -> list[dict]:
    return _msgs(EXTRACT_ALL_INSTR, memory, question, qdate)


def extract_one_messages(session: Session, question: str, qdate: str) -> list[dict]:
    return _msgs(EXTRACT_ONE_INSTR, session.text, question, qdate)


def compose_messages(notes: str, question: str, qdate: str) -> list[dict]:
    """The compose call never sees the raw pack: `notes` is the only memory (the point of the method)."""
    return _msgs(COMPOSE_INSTR, notes, question, qdate)


def notes_block(per_session: list[tuple[Session, str]]) -> str:
    """Join per-session notes in pack order; NONE/empty sessions are dropped."""
    lines = []
    for sess, note in per_session:
        note = (note or "").strip()
        if note and note.upper().rstrip(".") != "NONE":
            lines.append(f"[id={sess.sid} | {sess.date}]\n{note}")
    return "\n\n".join(lines) if lines else "(no relevant notes were extracted)"
