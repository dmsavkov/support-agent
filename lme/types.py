"""Public view of an instance, gold, and pipeline memory types."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


@dataclass(frozen=True)
class Turn:
    role: str
    content: str


# Write batches at or above this index are new sessions (distractors, fillers).
# Survivor sessions keep the clean haystack's write index so an unchanged
# batch prompt stays byte-identical and hits the write cache.
WRITE_INDEX_SUFFIX = 1_000_000


@dataclass(frozen=True)
class Session:
    session_id: str
    date_raw: str
    date_label: str
    turns: tuple[Turn, ...]
    # None: batch by list order (clean LongMemEval). Set: batch base sessions
    # by this index, and batch new sessions on their own.
    write_index: int | None = None


@dataclass(frozen=True)
class PublicInstance:
    """Fields a method is allowed to read. No gold, no type, no has_answer."""

    qid: str
    question: str
    question_date_raw: str
    question_date_label: str
    sessions: tuple[Session, ...]


@dataclass(frozen=True)
class Gold:
    qid: str
    question_type: str
    ability: str
    answer: str
    answer_session_ids: tuple[str, ...]
    # Original session ids aligned with PublicInstance.sessions.
    context_session_ids: tuple[str, ...]
    # Deletion abstention. The question id does not gain `_abs`, so EVREC
    # keeps the non-abstention polarity. The judge still uses the abstention rubric.
    expect_abstain: bool = False


@dataclass(frozen=True)
class MemoryItem:
    item_id: str
    session_id: str
    round_idx: int | None
    date: datetime
    date_label: str
    key: str
    value: str
    source_turn_ids: tuple[str, ...]
    kind: str
    original_session_id: str
    meta: dict = field(default_factory=dict)


@dataclass(frozen=True)
class QueryPlan:
    queries: tuple[str, ...]
    date_range: tuple[str | None, str | None] | None = None
    hyde_texts: tuple[str, ...] = ()


@dataclass
class AssembledContext:
    memory_text: str
    item_ids: list[str]
    session_ids: list[str]
    original_session_ids: list[str]
    scores: dict[str, float]
    truncated: bool = False
    n_dropped: int = 0
