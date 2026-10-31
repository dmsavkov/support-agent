"""Indexing units: session, round, turn, and fact wrappers."""

from __future__ import annotations

from lme.dates import parse_lme_date
from lme.types import MemoryItem, PublicInstance, Session


def _session_text(session: Session) -> str:
    lines = []
    for turn in session.turns:
        speaker = "User" if turn.role == "user" else "Assistant"
        lines.append(f"{speaker}: {turn.content}")
    return "\n".join(lines)


def sessions_to_items(
    instance: PublicInstance,
    original_ids: tuple[str, ...],
) -> list[MemoryItem]:
    items: list[MemoryItem] = []
    for index, session in enumerate(instance.sessions):
        original = original_ids[index] if index < len(original_ids) else session.session_id
        text = _session_text(session)
        items.append(
            MemoryItem(
                item_id=session.session_id,
                session_id=session.session_id,
                round_idx=None,
                date=parse_lme_date(session.date_raw),
                date_label=session.date_label,
                key=text,
                value=text,
                source_turn_ids=tuple(f"{session.session_id}#t{i}" for i in range(len(session.turns))),
                kind="session",
                original_session_id=original,
            )
        )
    return items


def rounds_to_items(
    instance: PublicInstance,
    original_ids: tuple[str, ...],
    *,
    max_chars: int = 4000,
) -> list[MemoryItem]:
    items: list[MemoryItem] = []
    for s_index, session in enumerate(instance.sessions):
        original = original_ids[s_index] if s_index < len(original_ids) else session.session_id
        turns = session.turns
        i = 0
        round_idx = 0
        while i < len(turns):
            turn = turns[i]
            if turn.role == "assistant" and (i == 0 or turns[i - 1].role != "user"):
                user_text = ""
                asst_text = turn.content
                sources = (f"{session.session_id}#t{i}",)
                i += 1
            elif turn.role == "user":
                user_text = turn.content
                sources_list = [f"{session.session_id}#t{i}"]
                asst_text = ""
                if i + 1 < len(turns) and turns[i + 1].role == "assistant":
                    asst_text = turns[i + 1].content
                    sources_list.append(f"{session.session_id}#t{i + 1}")
                    i += 2
                else:
                    i += 1
                sources = tuple(sources_list)
            else:
                i += 1
                continue
            if len(asst_text) > max_chars:
                asst_text = asst_text[:max_chars]
            parts = []
            if user_text:
                parts.append(f"User: {user_text}")
            if asst_text:
                parts.append(f"Assistant: {asst_text}")
            text = "\n".join(parts)
            if not text.strip():
                continue
            item_id = f"{session.session_id}#r{round_idx}"
            items.append(
                MemoryItem(
                    item_id=item_id,
                    session_id=session.session_id,
                    round_idx=round_idx,
                    date=parse_lme_date(session.date_raw),
                    date_label=session.date_label,
                    key=text,
                    value=text,
                    source_turn_ids=sources,
                    kind="round",
                    original_session_id=original,
                )
            )
            round_idx += 1
    return items


def turns_to_items(
    instance: PublicInstance,
    original_ids: tuple[str, ...],
    *,
    roles: tuple[str, ...] = ("user",),
) -> list[MemoryItem]:
    items: list[MemoryItem] = []
    for s_index, session in enumerate(instance.sessions):
        original = original_ids[s_index] if s_index < len(original_ids) else session.session_id
        for t_index, turn in enumerate(session.turns):
            if turn.role not in roles:
                continue
            tokens = turn.content.split()
            if len(tokens) < 3:
                continue
            item_id = f"{session.session_id}#t{t_index}"
            items.append(
                MemoryItem(
                    item_id=item_id,
                    session_id=session.session_id,
                    round_idx=None,
                    date=parse_lme_date(session.date_raw),
                    date_label=session.date_label,
                    key=turn.content,
                    value=turn.content,
                    source_turn_ids=(item_id,),
                    kind="turn",
                    original_session_id=original,
                )
            )
    return items


def facts_to_items(
    facts: list[dict],
    session: Session,
    original_session_id: str,
    *,
    kind: str = "fact",
    value_from_round: str | None = None,
    with_date_in_key: bool = False,
    start_index: int = 0,
) -> list[MemoryItem]:
    items: list[MemoryItem] = []
    date = parse_lme_date(session.date_raw)
    for index, fact in enumerate(facts):
        text = str(fact.get("text") or "").strip()
        if not text:
            continue
        fact_index = start_index + index
        turns = fact.get("turns") or []
        sources = tuple(f"{session.session_id}#t{int(t)}" for t in turns) or (
            f"{session.session_id}#fact{fact_index}",
        )
        key = f"{session.date_label}: {text}" if with_date_in_key else text
        value = value_from_round if value_from_round is not None else text
        meta = {
            "entities": list(fact.get("entities") or []),
            "event_date": fact.get("event_date"),
            "valid_from": fact.get("event_date") or session.date_label[:10],
            "valid_to": fact.get("valid_to"),
            "subject": fact.get("subject"),
            "attribute": fact.get("attribute"),
        }
        items.append(
            MemoryItem(
                item_id=f"{session.session_id}#f{fact_index}",
                session_id=session.session_id,
                round_idx=None,
                date=date,
                date_label=session.date_label,
                key=key,
                value=value,
                source_turn_ids=sources,
                kind=kind,
                original_session_id=original_session_id,
                meta=meta,
            )
        )
    return items
