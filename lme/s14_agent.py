"""s14 agent controller (methods.md section 7). The rules live in code, never in the prompt (plan.md section 7):

- the agent ends only through `answer(text, evidence_session_ids)`,
- hard cap of 6 steps; at the cap the controller demands `answer` and refuses every other tool,
- for predicted `update` and `temporal` questions `answer` is refused until `later_mentions(entity)` was called once,
- every step is logged (`AgentStepLog`), refusals included, and each question gets one failure bucket.

Tools are plain lookups over the session store (BM25-style token overlap, date order). No model output is executed.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Any

from lme.s14_log import AgentStepLog

STEP_CAP = 6
GATED_TYPES = frozenset({"update", "temporal"})
TOOLS = ("open_session", "later_mentions", "neighbors", "search", "answer")
BUCKETS = ("stopped_too_early", "looped_same_sessions", "evidence_not_opened", "found_but_wrong", "correct")


@dataclass(frozen=True)
class Session:
    id: str
    date: date
    text: str


def _tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9']+", text.lower())


def _as_date(value: Any) -> date | None:
    """Model tool args often send ISO strings; Store compares against datetime.date."""
    if value is None or value == "":
        return None
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return None
        # Accept YYYY-MM-DD or longer ISO timestamps.
        try:
            return date.fromisoformat(text[:10])
        except ValueError:
            return None
    return None


def _as_keywords(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, (list, tuple)):
        return " ".join(str(x) for x in value)
    return str(value)


class Store:
    """Sessions in date order plus the lookups the tools need."""

    def __init__(self, sessions: list[Session]) -> None:
        self.sessions = sorted(sessions, key=lambda s: (s.date, s.id))
        self.by_id = {s.id: s for s in self.sessions}
        self._tf = {s.id: Counter(_tokens(s.text)) for s in self.sessions}
        n = len(self.sessions)
        df: Counter[str] = Counter()
        for tf in self._tf.values():
            df.update(tf.keys())
        self._idf = {t: math.log(1 + (n - c + 0.5) / (c + 0.5)) for t, c in df.items()}

    def score(self, sid: str, query: str) -> float:
        tf = self._tf[sid]
        return sum(self._idf.get(t, 0.0) * (tf[t] / (tf[t] + 1.2)) for t in set(_tokens(query)) if t in tf)

    def search(self, keywords: str, start: date | None = None, end: date | None = None, top: int = 5) -> list[str]:
        pool = [s for s in self.sessions if (start is None or s.date >= start) and (end is None or s.date <= end)]
        ranked = sorted(((self.score(s.id, keywords), s.id) for s in pool), reverse=True)
        return [sid for sc, sid in ranked[:top] if sc > 0]

    def later_mentions(self, entity: str, after: date | None = None, top: int = 5) -> list[str]:
        hits = [s.id for s in self.sessions if (after is None or s.date > after) and self.score(s.id, entity) > 0]
        return hits[-top:]

    def neighbors(self, sid: str, radius: int = 1) -> list[str]:
        ids = [s.id for s in self.sessions]
        i = ids.index(sid)
        return [x for x in ids[max(0, i - radius) : i + radius + 1] if x != sid]


@dataclass
class Controller:
    qid: str
    predicted_type: str
    store: Store
    # None = full TOOLS. Arms like G0 omit later_mentions; the update/temporal answer gate only applies when that tool is listed.
    allowed_tools: frozenset[str] | None = None
    log: list[AgentStepLog] = field(default_factory=list)
    opened: list[str] = field(default_factory=list)
    steps: int = 0
    later_called: bool = False
    gate_waived: bool = False
    answer_text: str | None = None
    answer_evidence: list[str] = field(default_factory=list)

    def _tools(self) -> frozenset[str]:
        return self.allowed_tools if self.allowed_tools is not None else frozenset(TOOLS)

    def _record(self, tool: str, args: dict[str, Any], tokens: int, refusal: str | None) -> None:
        self.log.append(AgentStepLog(qid=self.qid, step=self.steps, tool=tool, args=args, result_tokens=tokens,
                                     refused=refusal is not None, refusal_reason=refusal))

    @property
    def at_cap(self) -> bool:
        return self.steps >= STEP_CAP

    def call(self, tool: str, **args: Any) -> dict[str, Any]:
        """One agent step. Returns {'ok': bool, 'result'|'refused': ...}. Refused calls still use a step."""
        if self.answer_text is not None:
            return {"ok": False, "refused": "already answered"}
        self.steps += 1
        refusal = self._refusal(tool, args)
        if refusal:
            self._record(tool, args, 0, refusal)
            return {"ok": False, "refused": refusal}
        result, tokens = self._run(tool, args)
        self._record(tool, args, tokens, None)
        return {"ok": True, "result": result}

    def _refusal(self, tool: str, args: dict[str, Any]) -> str | None:
        if tool not in TOOLS:
            return f"unknown tool {tool}"
        if tool not in self._tools():
            return f"tool {tool} not available in this arm"
        if self.steps >= STEP_CAP and tool != "answer":
            return "step cap reached: call answer now"
        if tool == "answer":
            if not str(args.get("text", "")).strip():
                return "answer needs text"
            # Gate only when later_mentions is on the arm (G3/G1b). G0/G1a/G2 answer without it (methods.md).
            # At the cap the gate is waived (otherwise a gated question could never end); the waiver is recorded.
            gated = "later_mentions" in self._tools() and self.predicted_type in GATED_TYPES
            if gated and not self.later_called and self.steps < STEP_CAP:
                return "call later_mentions(entity) once before answering an update or temporal question"
        return None

    def _run(self, tool: str, args: dict[str, Any]) -> tuple[Any, int]:
        if tool == "open_session":
            sid = str(args.get("id", ""))
            if sid not in self.store.by_id:
                return {"error": f"no session {sid}"}, 0
            self.opened.append(sid)
            s = self.store.by_id[sid]
            return {"id": sid, "date": s.date.isoformat(), "text": s.text}, len(s.text) // 4
        if tool == "later_mentions":
            self.later_called = True
            return self.store.later_mentions(
                str(args.get("entity", "")),
                after=_as_date(args.get("after")),
            ), 0
        if tool == "neighbors":
            sid = str(args.get("id", ""))
            return (self.store.neighbors(sid) if sid in self.store.by_id else []), 0
        if tool == "search":
            # LLM JSON args pass start/end as strings; coerce before Store date compares.
            return self.store.search(
                _as_keywords(args.get("keywords")),
                _as_date(args.get("start")),
                _as_date(args.get("end")),
            ), 0
        gated = "later_mentions" in self._tools() and self.predicted_type in GATED_TYPES
        self.gate_waived = gated and not self.later_called
        self.answer_text = str(args["text"])
        self.answer_evidence = [str(x) for x in args.get("evidence_session_ids", [])]
        return {"answered": True}, 0


def classify(ctrl: Controller, gold_session_ids: set[str], correct: bool | None) -> str:
    """One failure bucket per question (offline: needs gold ids and the judge verdict).

    stopped_too_early: cap not reached and answered with fewer than 2 opens while gold was not opened;
    looped_same_sessions: the same session opened twice or more;
    evidence_not_opened: answered wrong and no gold session was opened (finding failed);
    found_but_wrong: answered wrong although gold was opened (reading failed).
    """
    if correct:
        return "correct"
    opened = set(ctrl.opened)
    if any(ctrl.opened.count(s) > 1 for s in opened):
        return "looped_same_sessions"
    if gold_session_ids & opened:
        return "found_but_wrong"
    if not ctrl.at_cap and len(ctrl.opened) < 2:
        return "stopped_too_early"
    return "evidence_not_opened"
