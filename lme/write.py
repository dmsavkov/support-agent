"""Write-path extraction, batching, CRUD, validity, reflection, summary."""

from __future__ import annotations

import json
import re
from typing import Any

from lme.prompts import (
    CRUD_V1,
    EXTRACT_V1,
    REFLECT_V1,
    SUMMARY_V1,
    BATCH_EXTRACT_V1,
)
from lme.types import MemoryItem, PublicInstance, Session
from lme.units import facts_to_items, rounds_to_items, sessions_to_items, turns_to_items

_JSON_OBJ = re.compile(r"\{.*\}", re.DOTALL)
_JSON_LIST = re.compile(r"\[.*\]", re.DOTALL)


def _parse_json(text: str) -> Any:
    text = (text or "").strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = _JSON_OBJ.search(text) or _JSON_LIST.search(text)
        if not match:
            return None
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            return None


def _numbered_turns(session: Session) -> str:
    lines = []
    for index, turn in enumerate(session.turns):
        speaker = "User" if turn.role == "user" else "Assistant"
        lines.append(f"{index}. {speaker}: {turn.content}")
    return "\n".join(lines)


def _session_blob(session: Session) -> str:
    lines = []
    for turn in session.turns:
        speaker = "User" if turn.role == "user" else "Assistant"
        lines.append(f"{speaker}: {turn.content}")
    return "\n".join(lines)


def extract_session_facts(llm, session: Session, *, model: str, max_tokens: int, temperature: float) -> list[dict]:
    prompt = EXTRACT_V1.format(session_date=session.date_label, turns_numbered=_numbered_turns(session))
    result = llm.chat(
        [{"role": "user", "content": prompt}],
        model=model,
        max_tokens=max_tokens,
        role="write",
        temperature=temperature,
    )
    data = _parse_json(result.text) or {}
    facts = data.get("facts") if isinstance(data, dict) else None
    return list(facts) if isinstance(facts, list) else []


def batch_extract_facts(
    llm,
    sessions: list[Session],
    *,
    model: str,
    max_tokens: int,
    temperature: float,
    batch_n: int = 5,
) -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {session.session_id: [] for session in sessions}
    for start in range(0, len(sessions), batch_n):
        batch = sessions[start : start + batch_n]
        blocks = []
        for session in batch:
            blocks.append(
                f'<session id="{session.session_id}" date="{session.date_label}">\n{_session_blob(session)}\n</session>'
            )
        prompt = BATCH_EXTRACT_V1.format(sessions="\n\n".join(blocks))
        result = llm.chat(
            [{"role": "user", "content": prompt}],
            model=model,
            max_tokens=max_tokens,
            role="write",
            temperature=temperature,
        )
        data = _parse_json(result.text) or {}
        grouping = data.get("sessions") if isinstance(data, dict) else None
        if not isinstance(grouping, dict):
            continue
        allowed = {session.session_id for session in batch}
        for sid, payload in grouping.items():
            if sid not in allowed:
                continue
            facts = payload.get("facts") if isinstance(payload, dict) else None
            if isinstance(facts, list):
                out[sid] = facts
    return out


def summarize_sessions(
    llm,
    sessions: list[Session],
    *,
    model: str,
    max_tokens: int,
    temperature: float,
    batch_n: int = 5,
) -> dict[str, str]:
    """Batch N sessions per call; return one summary string per session id."""
    out: dict[str, str] = {}
    for start in range(0, len(sessions), batch_n):
        batch = sessions[start : start + batch_n]
        blocks = []
        for session in batch:
            blocks.append(
                f'<session id="{session.session_id}" date="{session.date_label}">\n{_session_blob(session)}\n</session>'
            )
        prompt = (
            "Summarize each session in at most 120 words. Keep facts, names, numbers, dates. "
            'Return JSON: {"sessions":{"<id>":"<summary>"}}.\n\n' + "\n\n".join(blocks)
        )
        result = llm.chat(
            [{"role": "user", "content": prompt}],
            model=model,
            max_tokens=max_tokens,
            role="write",
            temperature=temperature,
        )
        data = _parse_json(result.text) or {}
        grouping = data.get("sessions") if isinstance(data, dict) else None
        if isinstance(grouping, dict):
            for session in batch:
                text = grouping.get(session.session_id)
                out[session.session_id] = str(text).strip() if text else f"{session.date_label}: (empty summary)"
        else:
            for session in batch:
                out[session.session_id] = f"{session.date_label}: (empty summary)"
    return out


def apply_crud(
    llm,
    store: list[MemoryItem],
    new_facts: list[dict],
    session: Session,
    original_session_id: str,
    *,
    model: str,
    max_tokens: int,
    temperature: float,
    validity: bool,
) -> list[MemoryItem]:
    if not new_facts:
        return store
    existing = "\n".join(f"{item.item_id}: {item.value}" for item in store[-20:])
    new_block = "\n".join(f"{i}: {fact.get('text')}" for i, fact in enumerate(new_facts))
    prompt = CRUD_V1.format(date=session.date_label, existing=existing or "(none)", new=new_block)
    result = llm.chat(
        [{"role": "user", "content": prompt}],
        model=model,
        max_tokens=max_tokens,
        role="write",
        temperature=temperature,
    )
    data = _parse_json(result.text) or {}
    ops = data.get("ops") if isinstance(data, dict) else None
    if not isinstance(ops, list):
        return store + facts_to_items(new_facts, session, original_session_id)
    by_id = {item.item_id: item for item in store}
    for op in ops:
        if not isinstance(op, dict):
            continue
        kind = str(op.get("op") or "ADD").upper()
        new_idx = op.get("new")
        fact = new_facts[int(new_idx)] if isinstance(new_idx, int) and 0 <= int(new_idx) < len(new_facts) else None
        target_id = op.get("id")
        if kind == "NOOP":
            continue
        if kind == "DELETE" and target_id in by_id:
            if validity:
                old = by_id[target_id]
                meta = dict(old.meta)
                meta["valid_to"] = session.date_label[:10]
                by_id[target_id] = MemoryItem(**{**old.__dict__, "meta": meta})
            else:
                by_id.pop(target_id, None)
            continue
        if kind == "UPDATE" and target_id in by_id and fact is not None:
            old = by_id[target_id]
            if validity:
                meta = dict(old.meta)
                meta["valid_to"] = session.date_label[:10]
                by_id[target_id] = MemoryItem(**{**old.__dict__, "meta": meta})
                added = facts_to_items([fact], session, original_session_id)
                for item in added:
                    by_id[item.item_id] = item
            else:
                text = str(fact.get("text") or old.value)
                by_id[target_id] = MemoryItem(**{**old.__dict__, "key": text, "value": text})
            continue
        if kind == "ADD" and fact is not None:
            for item in facts_to_items([fact], session, original_session_id):
                by_id[item.item_id] = item
    return list(by_id.values())


def reflect_items(
    llm,
    items: list[MemoryItem],
    *,
    model: str,
    max_tokens: int,
    temperature: float,
) -> list[MemoryItem]:
    if not items:
        return items
    sample = items[:40]
    blob = "\n".join(f"- {item.item_id}: {item.value}" for item in sample)
    prompt = REFLECT_V1.format(facts=blob)
    result = llm.chat(
        [{"role": "user", "content": prompt}],
        model=model,
        max_tokens=max_tokens,
        role="write",
        temperature=temperature,
    )
    data = _parse_json(result.text) or {}
    notes = data.get("notes") if isinstance(data, dict) else None
    if not isinstance(notes, list):
        return items
    extras: list[MemoryItem] = []
    base = sample[0]
    for index, note in enumerate(notes):
        text = str(note.get("text") if isinstance(note, dict) else note).strip()
        if not text:
            continue
        extras.append(
            MemoryItem(
                item_id=f"note#{index}",
                session_id=base.session_id,
                round_idx=None,
                date=base.date,
                date_label=base.date_label,
                key=text,
                value=text,
                source_turn_ids=tuple(base.source_turn_ids),
                kind="note",
                original_session_id=base.original_session_id,
                meta={"reflected": True},
            )
        )
    return items + extras


def build_items_for_arch(
    llm,
    instance: PublicInstance,
    original_ids: tuple[str, ...],
    methods: dict,
    *,
    model: str,
    max_tokens: int,
    temperature: float,
) -> list[MemoryItem]:
    unit = methods.get("unit") or "A-SESSION"
    write = methods.get("write") or "B-STOREALL"
    batch_n = int(methods.get("batch_n") or 5)
    sessions = list(instance.sessions)

    if methods.get("context") in {"F-FULL", "F-ORACLE", "F-NONE"}:
        return sessions_to_items(instance, original_ids)

    if unit == "A-TURN":
        return turns_to_items(instance, original_ids)
    if unit == "A-ROUND" and write == "B-STOREALL":
        return rounds_to_items(instance, original_ids)
    if unit == "A-SESSION" and write == "B-STOREALL":
        return sessions_to_items(instance, original_ids)

    if unit == "A-SUMMARY":
        summaries = summarize_sessions(
            llm, sessions, model=model, max_tokens=max_tokens, temperature=temperature, batch_n=batch_n
        )
        items: list[MemoryItem] = []
        for index, session in enumerate(sessions):
            original = original_ids[index] if index < len(original_ids) else session.session_id
            text = summaries.get(session.session_id) or f"{session.date_label}: summary"
            base = sessions_to_items(
                PublicInstance(
                    qid=instance.qid,
                    question=instance.question,
                    question_date_raw=instance.question_date_raw,
                    question_date_label=instance.question_date_label,
                    sessions=(session,),
                ),
                (original,),
            )[0]
            items.append(
                MemoryItem(
                    **{
                        **base.__dict__,
                        "key": text,
                        "value": text,
                        "kind": "summary",
                    }
                )
            )
        return items

    # Fact families
    fact_map: dict[str, list[dict]]
    # B-CRUD defaults to batched extract unless batch: false is set explicitly.
    use_batch = "B-BATCH" in str(write) or methods.get("batch") is True or (
        write in {"B-CRUD", "B-CRUD+B-VALIDITY"} and methods.get("batch") is not False
    )
    if use_batch:
        fact_map = batch_extract_facts(
            llm, sessions, model=model, max_tokens=max_tokens, temperature=temperature, batch_n=batch_n
        )
    else:
        fact_map = {}
        for session in sessions:
            fact_map[session.session_id] = extract_session_facts(
                llm, session, model=model, max_tokens=max_tokens, temperature=temperature
            )

    store: list[MemoryItem] = []
    round_items = rounds_to_items(instance, original_ids)
    rounds_by_session: dict[str, list[MemoryItem]] = {}
    for item in round_items:
        rounds_by_session.setdefault(item.session_id, []).append(item)

    crud = write in {"B-CRUD", "B-CRUD+B-VALIDITY"} or (methods.get("validity") and write == "B-CRUD")
    # Debug-gate affordability: one CRUD call per question over all extracted facts
    # (batched extract first). Per-session CRUD remains available via crud_per_session.
    if crud and not methods.get("crud_per_session"):
        for index, session in enumerate(sessions):
            original = original_ids[index] if index < len(original_ids) else session.session_id
            facts = fact_map.get(session.session_id) or []
            store.extend(facts_to_items(facts, session, original, kind="fact"))
        if store and sessions:
            # Re-run as ADD-heavy consolidation against empty existing via one CRUD prompt.
            all_facts = [{"text": item.value, "turns": [], "event_date": item.meta.get("event_date"), "entities": item.meta.get("entities") or []} for item in store]
            store = apply_crud(
                llm,
                [],
                all_facts[:40],
                sessions[-1],
                original_ids[-1] if original_ids else sessions[-1].session_id,
                model=model,
                max_tokens=max_tokens,
                temperature=temperature,
                validity=bool(methods.get("validity") or "VALIDITY" in str(write)),
            )
    else:
        for index, session in enumerate(sessions):
            original = original_ids[index] if index < len(original_ids) else session.session_id
            facts = fact_map.get(session.session_id) or []
            if crud:
                store = apply_crud(
                    llm,
                    store,
                    facts,
                    session,
                    original,
                    model=model,
                    max_tokens=max_tokens,
                    temperature=temperature,
                    validity=bool(methods.get("validity") or "VALIDITY" in str(write)),
                )
                continue
            if unit == "A-FACTKEY":
                joined = "\n".join(str(f.get("text") or "") for f in facts)
                for r_item in rounds_by_session.get(session.session_id, []):
                    key = f"{joined}\n{r_item.value}" if joined else r_item.value
                    store.append(MemoryItem(**{**r_item.__dict__, "key": key, "kind": "factkey"}))
            elif unit == "A-KVTIME":
                store.extend(facts_to_items(facts, session, original, kind="kv", value_from_round=_session_blob(session), with_date_in_key=True))
            else:
                store.extend(facts_to_items(facts, session, original, kind="fact"))

    if methods.get("reflect"):
        store = reflect_items(llm, store, model=model, max_tokens=max_tokens, temperature=temperature)
    return store
