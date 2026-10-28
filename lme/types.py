"""Public view of an instance, and the gold record methods must not see."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Turn:
    role: str
    content: str


@dataclass(frozen=True)
class Session:
    session_id: str
    date_raw: str
    date_label: str
    turns: tuple[Turn, ...]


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
