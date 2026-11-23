"""Write-path extraction, batching, CRUD, validity, reflection, summary."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Any

from lme.prompts import (
    CRUD_V1,
    EXTRACT_V1,
    REFLECT_V1,
    BATCH_EXTRACT_V1,
)
from lme.types import WRITE_INDEX_SUFFIX, MemoryItem, PublicInstance, Session
from lme.units import facts_to_items, rounds_to_items, sessions_to_items, turns_to_items

_JSON_OBJ = re.compile(r"\{.*\}", re.DOTALL)
_JSON_LIST = re.compile(r"\[.*\]", re.DOTALL)


@dataclass
class WriteStats:
    calls: int = 0
    parse_ok: int = 0
    parse_fail: int = 0
    items_out: int = 0
    truncated: int = 0
    records: list[dict] = field(default_factory=list)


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


def _note_call(stats: WriteStats, result, *, method: str, parse_ok: bool, n_items: int = 0) -> None:
    stats.calls += 1
    finish = getattr(result, "finish_reason", "stop") or "stop"
    if finish == "length":
        stats.truncated += 1
    if parse_ok:
        stats.parse_ok += 1
    else:
        stats.parse_fail += 1
    stats.records.append(
        {
            "method": method,
            "model_used": getattr(result, "model", None),
            "max_tokens": getattr(result, "max_tokens", None),
            "finish_reason": finish,
            "text": getattr(result, "text", ""),
            "parse_ok": parse_ok,
            "n_items": n_items,
            "cached": bool(getattr(result, "cached", False)),
            "role": "write",
        }
    )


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


def _token_set(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", (text or "").lower()))


def _topk_related_facts(store: list[MemoryItem], fact_text: str, *, k: int = 20) -> list[MemoryItem]:
    q = _token_set(fact_text)
    scored = []
    for item in store:
        toks = _token_set(item.value)
        scored.append((len(q & toks), item))
    scored.sort(key=lambda pair: (-pair[0], pair[1].item_id))
    return [item for _score, item in scored[:k]]


def extract_session_facts(
    llm,
    session: Session,
    *,
    model: str,
    max_tokens: int,
    temperature: float,
    stats: WriteStats,
) -> list[dict]:
    prompt = render_extract_prompt(session)
    result = llm.chat(
        [{"role": "user", "content": prompt}],
        model=model,
        max_tokens=max_tokens,
        role="write",
        temperature=temperature,
    )
    data = _parse_json(result.text)
    ok = data is not None
    facts = data.get("facts") if isinstance(data, dict) else None
    facts_list = list(facts) if isinstance(facts, list) else []
    _note_call(stats, result, method="extract", parse_ok=ok, n_items=len(facts_list))
    return facts_list


def iter_batch_windows(sessions: list[Session], batch_n: int) -> list[list[Session]]:
    """Batch windows whose prompts can stay byte-identical across a mutation.

    Clean sessions (``write_index is None``) batch by list order, as before.
    Locked sessions batch the clean prefix by ``write_index`` and batch new
    sessions (index >= ``WRITE_INDEX_SUFFIX``) on their own, so an inserted
    distractor does not rewrite the survivor prompts.
    """
    if batch_n < 1:
        raise ValueError("batch_n must be positive")
    if not any(session.write_index is not None for session in sessions):
        return [sessions[start : start + batch_n] for start in range(0, len(sessions), batch_n)]
    base = [session for session in sessions if session.write_index is not None and session.write_index < WRITE_INDEX_SUFFIX]
    base_ids = {id(session) for session in base}
    extra = [session for session in sessions if id(session) not in base_ids]
    base.sort(key=lambda session: (session.write_index if session.write_index is not None else 0, session.session_id))
    extra.sort(
        key=lambda session: (
            session.write_index if session.write_index is not None else WRITE_INDEX_SUFFIX,
            session.session_id,
        )
    )
    windows: list[list[Session]] = []
    for group in (base, extra):
        for start in range(0, len(group), batch_n):
            chunk = group[start : start + batch_n]
            if chunk:
                windows.append(chunk)
    return windows


def render_extract_prompt(session: Session) -> str:
    return EXTRACT_V1.format(session_date=session.date_label, turns_numbered=_numbered_turns(session))


def render_batch_prompt(batch: list[Session]) -> str:
    blocks = [
        f'<session id="{session.session_id}" date="{session.date_label}">\n{_session_blob(session)}\n</session>'
        for session in batch
    ]
    return BATCH_EXTRACT_V1.format(sessions="\n\n".join(blocks))


def _batch_extract_once(
    llm,
    batch: list[Session],
    *,
    model: str,
    max_tokens: int,
    temperature: float,
    stats: WriteStats,
) -> tuple[dict[str, list[dict]], bool]:
    """One BATCH_EXTRACT call. Returns (facts_by_sid, truncated)."""
    prompt = render_batch_prompt(batch)
    result = llm.chat(
        [{"role": "user", "content": prompt}],
        model=model,
        max_tokens=max_tokens,
        role="write",
        temperature=temperature,
    )
    truncated = str(result.finish_reason or "") == "length"
    data = _parse_json(result.text)
    ok = data is not None and not truncated
    grouping = data.get("sessions") if isinstance(data, dict) else None
    out: dict[str, list[dict]] = {session.session_id: [] for session in batch}
    n_items = 0
    if isinstance(grouping, dict):
        allowed = {session.session_id for session in batch}
        for sid, payload in grouping.items():
            if sid not in allowed:
                continue
            facts = payload.get("facts") if isinstance(payload, dict) else None
            if isinstance(facts, list):
                out[sid] = facts
                n_items += len(facts)
    _note_call(stats, result, method="batch_extract", parse_ok=ok, n_items=n_items)
    return out, truncated


def batch_extract_facts(
    llm,
    sessions: list[Session],
    *,
    model: str,
    max_tokens: int,
    temperature: float,
    batch_n: int = 5,
    stats: WriteStats,
) -> dict[str, list[dict]]:
    """Batched extract. On finish_reason=length, split the batch (keeps D3-b10 intent without dying)."""
    out: dict[str, list[dict]] = {session.session_id: [] for session in sessions}
    queue: list[list[Session]] = iter_batch_windows(sessions, batch_n)
    while queue:
        batch = queue.pop(0)
        chunk, truncated = _batch_extract_once(
            llm,
            batch,
            model=model,
            max_tokens=max_tokens,
            temperature=temperature,
            stats=stats,
        )
        if truncated and len(batch) > 1:
            mid = max(1, len(batch) // 2)
            queue.insert(0, batch[mid:])
            queue.insert(0, batch[:mid])
            continue
        out.update(chunk)
    return out


def summarize_sessions(
    llm,
    sessions: list[Session],
    *,
    model: str,
    max_tokens: int,
    temperature: float,
    batch_n: int = 5,
    stats: WriteStats,
) -> dict[str, str]:
    out: dict[str, str] = {}
    for batch in iter_batch_windows(sessions, batch_n):
        blocks = [
            f'<session id="{session.session_id}" date="{session.date_label}">\n{_session_blob(session)}\n</session>'
            for session in batch
        ]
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
        data = _parse_json(result.text)
        ok = data is not None
        grouping = data.get("sessions") if isinstance(data, dict) else None
        n_items = 0
        if isinstance(grouping, dict):
            for session in batch:
                text = grouping.get(session.session_id)
                out[session.session_id] = str(text).strip() if text else f"{session.date_label}: (empty summary)"
                n_items += 1
        else:
            for session in batch:
                out[session.session_id] = f"{session.date_label}: (empty summary)"
        _note_call(stats, result, method="summary", parse_ok=ok, n_items=n_items)
    return out


def _next_fact_suffix(by_id: dict[str, MemoryItem], session_id: str) -> int:
    """Next free #fN under session_id (avoids ADD clobber when facts_to_items([one]))."""
    prefix = f"{session_id}#f"
    best = -1
    for item_id in by_id:
        if not item_id.startswith(prefix):
            continue
        tail = item_id[len(prefix) :]
        if tail.isdigit():
            best = max(best, int(tail))
    return best + 1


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
    stats: WriteStats,
) -> list[MemoryItem]:
    if not new_facts:
        return store
    # T30: retrieve related existing facts instead of a hard first-40 slice.
    related: list[MemoryItem] = []
    seen: set[str] = set()
    for fact in new_facts:
        for item in _topk_related_facts(store, str(fact.get("text") or ""), k=20):
            if item.item_id not in seen:
                seen.add(item.item_id)
                related.append(item)
    existing = "\n".join(f"{item.item_id}: {item.value}" for item in related[:40])
    new_block = "\n".join(f"{i}: {fact.get('text')}" for i, fact in enumerate(new_facts))
    prompt = CRUD_V1.format(date=session.date_label, existing=existing or "(none)", new=new_block)
    result = llm.chat(
        [{"role": "user", "content": prompt}],
        model=model,
        max_tokens=max_tokens,
        role="write",
        temperature=temperature,
    )
    data = _parse_json(result.text)
    ok = data is not None
    ops = data.get("ops") if isinstance(data, dict) else None
    _note_call(stats, result, method="crud", parse_ok=ok, n_items=len(ops) if isinstance(ops, list) else 0)
    if not isinstance(ops, list):
        start = _next_fact_suffix({item.item_id: item for item in store}, session.session_id)
        return store + facts_to_items(new_facts, session, original_session_id, start_index=start)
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
                start = _next_fact_suffix(by_id, session.session_id)
                for item in facts_to_items([fact], session, original_session_id, start_index=start):
                    by_id[item.item_id] = item
            else:
                text = str(fact.get("text") or old.value)
                by_id[target_id] = MemoryItem(**{**old.__dict__, "key": text, "value": text})
            continue
        if kind == "ADD" and fact is not None:
            # Allocate #fN from existing store — never facts_to_items([one]) → always #f0.
            start = _next_fact_suffix(by_id, session.session_id)
            for item in facts_to_items([fact], session, original_session_id, start_index=start):
                by_id[item.item_id] = item
    return list(by_id.values())


def reflect_items(
    llm,
    items: list[MemoryItem],
    *,
    model: str,
    max_tokens: int,
    temperature: float,
    stats: WriteStats,
) -> list[MemoryItem]:
    if not items:
        return items
    # Sample by token overlap against a join of recent facts (not a hard head slice alone).
    seed = " ".join(item.value for item in items[-10:])
    sample = _topk_related_facts(items, seed, k=40) or items[:40]
    blob = "\n".join(f"- {item.item_id}: {item.value}" for item in sample)
    prompt = REFLECT_V1.format(facts=blob)
    result = llm.chat(
        [{"role": "user", "content": prompt}],
        model=model,
        max_tokens=max_tokens,
        role="write",
        temperature=temperature,
    )
    data = _parse_json(result.text)
    ok = data is not None
    notes = data.get("notes") if isinstance(data, dict) else None
    _note_call(stats, result, method="reflect", parse_ok=ok, n_items=len(notes) if isinstance(notes, list) else 0)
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
                meta={"reflected": True, "level": 1},
            )
        )
    return items + extras


def _normalize_consol_key(text: str) -> str:
    """Lowercase, strip articles — cheap stand-in for spacy lemmatize on D3 consol."""
    toks = re.findall(r"[a-z0-9]+", (text or "").lower())
    skip = {"a", "an", "the", "user", "my", "i"}
    return " ".join(t for t in toks if t not in skip)


def consolidate_facts(items: list[MemoryItem], *, validity: bool = False) -> list[MemoryItem]:
    """B-CONSOL: newest (subject, attribute) wins; older tagged superseded (0 calls)."""
    if not items:
        return items
    # Group key from extract fields when present; else entities+normalized text head.
    groups: dict[str, list[MemoryItem]] = {}
    for item in items:
        if item.kind not in {"fact", "kv"}:
            continue
        meta = dict(item.meta or {})
        subject = str(meta.get("subject") or "").strip()
        attribute = str(meta.get("attribute") or "").strip()
        if not subject:
            ents = meta.get("entities") or []
            subject = str(ents[0]) if ents else "user"
        if not attribute:
            attribute = _normalize_consol_key(item.value)[:80] or item.item_id
        key = f"{_normalize_consol_key(subject)}::{_normalize_consol_key(attribute)}"
        groups.setdefault(key, []).append(item)

    winners: dict[str, MemoryItem] = {}
    for key, group in groups.items():
        ordered = sorted(
            group,
            key=lambda it: (
                str((it.meta or {}).get("event_date") or it.date_label or ""),
                it.date,
                it.item_id,
            ),
        )
        winners[key] = ordered[-1]

    out: list[MemoryItem] = []
    for item in items:
        if item.kind not in {"fact", "kv"}:
            out.append(item)
            continue
        meta = dict(item.meta or {})
        subject = str(meta.get("subject") or "").strip()
        attribute = str(meta.get("attribute") or "").strip()
        if not subject:
            ents = meta.get("entities") or []
            subject = str(ents[0]) if ents else "user"
        if not attribute:
            attribute = _normalize_consol_key(item.value)[:80] or item.item_id
        key = f"{_normalize_consol_key(subject)}::{_normalize_consol_key(attribute)}"
        winner = winners[key]
        if item.item_id == winner.item_id:
            meta = {**meta, "status": "current"}
            out.append(MemoryItem(**{**item.__dict__, "meta": meta}))
            continue
        meta = {
            **meta,
            "status": "superseded",
            "superseded_by": winner.item_id,
        }
        if validity:
            meta["valid_to"] = str(
                (winner.meta or {}).get("event_date") or winner.date_label or winner.date.date().isoformat()
            )
        out.append(MemoryItem(**{**item.__dict__, "meta": meta}))
    return out


def build_tree_items(
    llm,
    instance: PublicInstance,
    *,
    model: str,
    max_tokens: int,
    temperature: float,
    batch_n: int,
    stats: WriteStats,
    layers: int = 1,
    fanout: int = 8,
) -> list[MemoryItem]:
    """C-TREE: L1 session summaries; L2 consecutive period summaries when layers>=2."""
    leaves = sessions_to_items(instance, tuple(s.session_id for s in instance.sessions))
    summaries = summarize_sessions(
        llm,
        list(instance.sessions),
        model=model,
        max_tokens=max_tokens,
        temperature=temperature,
        batch_n=batch_n,
        stats=stats,
    )
    nodes: list[MemoryItem] = []
    for index, session in enumerate(instance.sessions):
        text = summaries.get(session.session_id) or f"{session.date_label}: summary"
        leaf = leaves[index]
        nodes.append(
            MemoryItem(
                **{
                    **leaf.__dict__,
                    "item_id": f"{session.session_id}#sum",
                    "key": text,
                    "value": text,
                    "kind": "summary",
                    "meta": {"level": 1, "child_session_ids": [session.session_id]},
                }
            )
        )
    leveled = [
        MemoryItem(**{**leaf.__dict__, "meta": {**dict(leaf.meta or {}), "level": 0}})
        for leaf in leaves
    ]
    if int(layers or 1) < 2:
        return leveled + nodes

    # L2: consecutive groups of `fanout` sessions (by date order) → period summaries.
    fan = max(2, int(fanout or 8))
    period_nodes: list[MemoryItem] = []
    sessions = list(instance.sessions)
    period_batches: list[tuple[int, list[Session], list[MemoryItem]]] = []
    for start in range(0, len(sessions), fan):
        group = sessions[start : start + fan]
        child_sums = nodes[start : start + fan]
        period_batches.append((start // fan, group, child_sums))

    # Batch LLM period summaries (reuse summarize_sessions shape via synthetic blobs).
    for start in range(0, len(period_batches), batch_n):
        chunk = period_batches[start : start + batch_n]
        blocks = []
        for p_idx, group, child_sums in chunk:
            body = "\n".join(
                f"- {s.session_id} ({s.date_label}): {c.value}" for s, c in zip(group, child_sums)
            )
            blocks.append(f'<period id="p{p_idx}">\n{body}\n</period>')
        prompt = (
            "Summarize each period (group of consecutive sessions) in at most 120 words. "
            "Keep facts, names, numbers, dates. "
            'Return JSON: {"periods":{"<id>":"<summary>"}}.\n\n' + "\n\n".join(blocks)
        )
        result = llm.chat(
            [{"role": "user", "content": prompt}],
            model=model,
            max_tokens=max_tokens,
            role="write",
            temperature=temperature,
        )
        data = _parse_json(result.text)
        ok = data is not None
        grouping = data.get("periods") if isinstance(data, dict) else None
        n_items = 0
        for p_idx, group, child_sums in chunk:
            pid = f"p{p_idx}"
            text = None
            if isinstance(grouping, dict):
                text = grouping.get(pid)
            if not text:
                text = f"Period {p_idx}: " + "; ".join(c.value[:80] for c in child_sums[:3])
            text = str(text).strip()
            first = group[0]
            last = group[-1]
            child_ids = [s.session_id for s in group]
            turn_ids: list[str] = []
            for child in child_sums:
                turn_ids.extend(child.source_turn_ids)
            period_nodes.append(
                MemoryItem(
                    item_id=f"period#{pid}",
                    session_id=first.session_id,
                    round_idx=None,
                    date=child_sums[0].date,
                    date_label=f"{first.date_label}–{last.date_label}",
                    key=text,
                    value=text,
                    source_turn_ids=tuple(turn_ids),
                    kind="period",
                    original_session_id=child_sums[0].original_session_id,
                    meta={
                        "level": 2,
                        "child_session_ids": child_ids,
                        "fanout": fan,
                    },
                )
            )
            n_items += 1
        _note_call(stats, result, method="period_summary", parse_ok=ok, n_items=n_items)
    return leveled + nodes + period_nodes


def build_items_for_arch(
    llm,
    instance: PublicInstance,
    methods: dict,
    *,
    model: str,
    max_tokens: int,
    temperature: float,
    stats: WriteStats | None = None,
) -> tuple[list[MemoryItem], WriteStats]:
    """Build memory items. Does not take gold ids (T31). original_session_id = remapped id."""
    stats = stats or WriteStats()
    # s11 retrieve-then-write: restrict writer input to hybrid top-P sessions.
    if methods.get("pre_top_p") not in (None, ""):
        from pathlib import Path

        from lme.pre_filter import apply_pre_filter

        root = Path(methods["_root"]) if methods.get("_root") else None
        instance, _ranked = apply_pre_filter(instance, methods, root=root)
        stats.records.append(
            {
                "method": "pre_filter",
                "model_used": None,
                "max_tokens": None,
                "finish_reason": "stop",
                "text": f"pre_top_p={int(methods['pre_top_p'])} kept={len(instance.sessions)}",
                "parse_ok": True,
                "n_items": len(instance.sessions),
                "cached": False,
                "role": "write",
            }
        )
    unit = methods.get("unit") or "A-SESSION"
    write = methods.get("write") or "B-STOREALL"
    batch_n = int(methods.get("batch_n") or 5)
    sessions = list(instance.sessions)
    remapped_ids = tuple(session.session_id for session in sessions)

    if methods.get("context") in {"F-FULL", "F-ORACLE", "F-NONE"}:
        items = sessions_to_items(instance, remapped_ids)
        stats.items_out = len(items)
        return items, stats

    if unit == "A-TURN":
        items = turns_to_items(instance, remapped_ids)
        stats.items_out = len(items)
        return items, stats
    if unit == "A-ROUND" and write == "B-STOREALL":
        items = rounds_to_items(instance, remapped_ids)
        stats.items_out = len(items)
        return items, stats
    if unit == "A-SESSION" and write == "B-STOREALL" and methods.get("store") != "C-TREE":
        items = sessions_to_items(instance, remapped_ids)
        stats.items_out = len(items)
        return items, stats

    if methods.get("store") == "C-TREE" or methods.get("tree"):
        items = build_tree_items(
            llm,
            instance,
            model=model,
            max_tokens=max_tokens,
            temperature=temperature,
            batch_n=batch_n,
            stats=stats,
            layers=int(methods.get("layers") or 1),
            fanout=int(methods.get("fanout") or 8),
        )
        stats.items_out = len(items)
        return items, stats

    if unit == "A-SUMMARY":
        summaries = summarize_sessions(
            llm, sessions, model=model, max_tokens=max_tokens, temperature=temperature, batch_n=batch_n, stats=stats
        )
        items = []
        for index, session in enumerate(sessions):
            original = remapped_ids[index]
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
            items.append(MemoryItem(**{**base.__dict__, "key": text, "value": text, "kind": "summary"}))
        stats.items_out = len(items)
        return items, stats

    use_batch = "B-BATCH" in str(write) or methods.get("batch") is True or (
        write in {"B-CRUD", "B-CRUD+B-VALIDITY"} and methods.get("batch") is not False
    )
    if use_batch:
        fact_map = batch_extract_facts(
            llm, sessions, model=model, max_tokens=max_tokens, temperature=temperature, batch_n=batch_n, stats=stats
        )
    else:
        fact_map = {}
        for session in sessions:
            fact_map[session.session_id] = extract_session_facts(
                llm, session, model=model, max_tokens=max_tokens, temperature=temperature, stats=stats
            )

    store: list[MemoryItem] = []
    round_items = rounds_to_items(instance, remapped_ids)
    rounds_by_session: dict[str, list[MemoryItem]] = {}
    for item in round_items:
        rounds_by_session.setdefault(item.session_id, []).append(item)

    crud = write in {"B-CRUD", "B-CRUD+B-VALIDITY"} or (methods.get("validity") and write == "B-CRUD")
    # B-CRUD always applies per session. A one-shot consolidate over the full extract
    # set hits finish_reason=length at writer.max_tokens=8000 (brief G8 stop); chunked
    # consolidate under sessions[-1] also clobbers item ids (#f0.. per chunk).
    # apply_crud BM25-selects related existing facts (T30).
    for index, session in enumerate(sessions):
        original = remapped_ids[index]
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
                stats=stats,
            )
            continue
        if unit == "A-FACTKEY":
            joined = "\n".join(str(f.get("text") or "") for f in facts)
            for r_item in rounds_by_session.get(session.session_id, []):
                key = f"{joined}\n{r_item.value}" if joined else r_item.value
                store.append(MemoryItem(**{**r_item.__dict__, "key": key, "kind": "factkey"}))
        elif unit == "A-KVTIME":
            store.extend(
                facts_to_items(
                    facts,
                    session,
                    original,
                    kind="kv",
                    value_from_round=_session_blob(session),
                    with_date_in_key=True,
                )
            )
        else:
            store.extend(facts_to_items(facts, session, original, kind="fact"))

    if methods.get("reflect"):
        store = reflect_items(llm, store, model=model, max_tokens=max_tokens, temperature=temperature, stats=stats)
    # B-CONSOL: 0-call newest-wins on (subject, attribute); B-VALIDITY tags valid_to.
    if methods.get("consol") or "B-CONSOL" in str(write):
        store = consolidate_facts(
            store,
            validity=bool(methods.get("validity") or "VALIDITY" in str(write)),
        )
    # B-FACTSFIRST needs raw rounds in the same store for θ fallback at retrieve time.
    if methods.get("facts_first") or methods.get("factsfirst"):
        store = list(store) + rounds_to_items(instance, remapped_ids)
    stats.items_out = len(store)
    return store, stats
