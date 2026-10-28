"""Config-driven architecture pipeline for A01–A46."""

from __future__ import annotations

import re
from dataclasses import dataclass

from lme.prompts import COMPACT_V1, assemble_memory, build_reader_messages, render_memory
from lme.query import plan_query
from lme.retrieve import ItemIndex, retrieve
from lme.types import AssembledContext, Gold, MemoryItem, PublicInstance
from lme.write import build_items_for_arch

_CONF = re.compile(r"CONFIDENCE:\s*([01](?:\.\d+)?)", re.I)


@dataclass
class PipelineResult:
    messages: list[dict[str, str]]
    assembled: AssembledContext
    confidence: float | None
    estimated_extra_calls: int


def estimate_calls(methods: dict, n_sessions: int, n_questions: int = 1) -> int:
    """Rough call count for one question (read+judge + write/query extras)."""
    write = methods.get("write") or "B-STOREALL"
    unit = methods.get("unit") or "A-SESSION"
    query = methods.get("query") or "D-RAW"
    answer = methods.get("answer") or "G-DIRECT"
    batch_n = int(methods.get("batch_n") or 5)
    calls = 2  # read + judge
    if methods.get("context") in {"F-FULL", "F-ORACLE", "F-NONE"}:
        if answer == "G-SC":
            calls += 2  # two extra reads
        if methods.get("compact"):
            calls += 1
        if query != "D-RAW":
            calls += 1
        return calls * n_questions
    if write == "B-STOREALL" and unit in {"A-SESSION", "A-ROUND", "A-TURN"}:
        write_calls = 0
    elif unit == "A-SUMMARY" or "B-BATCH" in str(write) or methods.get("batch"):
        write_calls = (n_sessions + batch_n - 1) // batch_n
    elif write in {"B-CRUD", "B-CRUD+B-VALIDITY"} or (methods.get("validity") and write == "B-CRUD"):
        if methods.get("crud_per_session"):
            write_calls = n_sessions * 2
        else:
            # batched extract + one CRUD call per question
            write_calls = (n_sessions + batch_n - 1) // batch_n + 1
    elif methods.get("validity") and methods.get("batch"):
        write_calls = (n_sessions + batch_n - 1) // batch_n
    else:
        write_calls = n_sessions
    if methods.get("reflect"):
        write_calls += 1
    if query != "D-RAW":
        calls += 1
    if methods.get("compact"):
        calls += 1
    if answer == "G-SC":
        calls += 2
    return (calls + write_calls) * n_questions


def _graph_retrieve(items: list[MemoryItem], question: str, *, k: int, ppr: bool) -> list[tuple[str, float]]:
    q = set(re.findall(r"[a-z0-9]+", question.lower()))
    scored: list[tuple[str, float]] = []
    for item in items:
        entities = {str(e).lower() for e in (item.meta.get("entities") or [])}
        text_toks = set(re.findall(r"[a-z0-9]+", (item.key + " " + item.value).lower()))
        overlap = len(q & (entities | text_toks))
        score = float(overlap)
        if ppr:
            score += 0.1 * len(entities & q)
        scored.append((item.item_id, score))
    scored.sort(key=lambda pair: (-pair[1], pair[0]))
    return scored[:k]


def _table_retrieve(items: list[MemoryItem], plan_queries: list[str], date_range, *, k: int) -> list[tuple[str, float]]:
    q = set(re.findall(r"[a-z0-9]+", " ".join(plan_queries).lower()))
    start, end = (date_range or (None, None))
    scored = []
    for item in items:
        day = item.date.strftime("%Y-%m-%d")
        if start and day < start:
            continue
        if end and day > end:
            continue
        toks = set(re.findall(r"[a-z0-9]+", item.value.lower()))
        scored.append((item.item_id, float(len(q & toks))))
    scored.sort(key=lambda pair: (-pair[1], pair[0]))
    return scored[:k]


def run_pipeline(
    llm,
    instance: PublicInstance,
    gold: Gold,
    methods: dict,
    *,
    reader_model: str,
    write_model: str | None = None,
    max_tokens: int,
    temperature: float,
) -> PipelineResult:
    write_model = write_model or reader_model
    context = methods.get("context") or "F-RETRIEVE"
    k = int(methods.get("k") or 5)
    pool = int(methods.get("pool") or 50)
    store = methods.get("store") or "C-HYBRID"
    rank = methods.get("rank") or "E-TOPK"
    extra_calls = 0

    if context == "F-NONE":
        assembled = AssembledContext(
            memory_text="(no records)",
            item_ids=[],
            session_ids=[],
            original_session_ids=[],
            scores={},
        )
        messages = build_reader_messages(instance, memory=assembled.memory_text, methods=methods)
        return PipelineResult(messages, assembled, None, 0)

    if context == "F-ORACLE":
        # Evidence sessions only: the loaded split already is oracle when setting=oracle.
        # When pointing at S by mistake, fall back to all sessions in the public instance.
        assembled = AssembledContext(
            memory_text=render_memory(instance),
            item_ids=[s.session_id for s in instance.sessions],
            session_ids=[s.session_id for s in instance.sessions],
            original_session_ids=list(gold.context_session_ids),
            scores={},
        )
        messages = build_reader_messages(instance, memory=assembled.memory_text, methods={**methods, "con": methods.get("con")})
        return PipelineResult(messages, assembled, None, 0)

    if context == "F-FULL":
        assembled = AssembledContext(
            memory_text=render_memory(instance),
            item_ids=[s.session_id for s in instance.sessions],
            session_ids=[s.session_id for s in instance.sessions],
            original_session_ids=list(gold.context_session_ids),
            scores={},
        )
        messages = build_reader_messages(instance, memory=assembled.memory_text, methods=methods)
        return PipelineResult(messages, assembled, None, 0)

    items = build_items_for_arch(
        llm,
        instance,
        gold.context_session_ids,
        methods,
        model=write_model,
        max_tokens=max_tokens,
        temperature=temperature,
    )
    if methods.get("tiers"):
        # Core block: first few fact-like items always kept; archival = the rest via retrieval.
        core = items[:3]
        archival = items[3:] or items
    else:
        core = []
        archival = items

    plan = plan_query(
        llm,
        instance,
        methods,
        model=write_model,
        max_tokens=min(max_tokens, 200),
        temperature=temperature,
    )
    if (methods.get("query") or "D-RAW") != "D-RAW":
        extra_calls += 1

    index = ItemIndex(archival if archival else items)
    if store == "C-GRAPH":
        ranked = _graph_retrieve(index.items, instance.question, k=k, ppr=bool(methods.get("ppr")))
    elif store == "C-TABLE":
        ranked = _table_retrieve(index.items, list(plan.queries), plan.date_range, k=k)
    elif store == "C-TREE":
        # Collapsed tree: retrieve over items as leaves (summaries already folded into keys when present).
        ranked = retrieve(index, plan, store="C-DENSE", rank="E-TOPK", k=k, pool=pool)
    elif store == "C-TIERS":
        ranked = retrieve(index, plan, store="C-HYBRID", rank="E-RRF", k=k, pool=pool)
    else:
        ranked = retrieve(index, plan, store=store, rank=rank, k=k, pool=pool, mmr_lambda=float(methods.get("mmr_lambda") or 0.7))

    by_id = {item.item_id: item for item in (core + index.items)}
    selected: list[MemoryItem] = list(core)
    scores = {item.item_id: 1.0 for item in core}
    for item_id, score in ranked:
        if item_id in by_id and all(existing.item_id != item_id for existing in selected):
            selected.append(by_id[item_id])
            scores[item_id] = float(score)
        if len(selected) >= k + len(core):
            break
    if not selected and index.items:
        selected = index.items[:k]
        scores = {item.item_id: 0.0 for item in selected}

    assembled = assemble_memory(selected, scores, methods)
    if methods.get("compact"):
        prompt = COMPACT_V1.format(memory=assembled.memory_text, question=instance.question)
        compacted = llm.chat(
            [{"role": "user", "content": prompt}],
            model=write_model,
            max_tokens=max_tokens,
            role="query",
            temperature=temperature,
        )
        assembled = AssembledContext(
            memory_text=compacted.text.strip() or assembled.memory_text,
            item_ids=assembled.item_ids,
            session_ids=assembled.session_ids,
            original_session_ids=assembled.original_session_ids,
            scores=assembled.scores,
        )
        extra_calls += 1

    messages = build_reader_messages(instance, memory=assembled.memory_text, methods=methods)
    confidence = None
    if methods.get("score_abstain") or methods.get("answer") == "G-SCORE":
        confidence = max(scores.values()) if scores else 0.0
        # normalize roughly
        if confidence > 1.0:
            confidence = min(1.0, confidence / (confidence + 1.0))
    return PipelineResult(messages, assembled, confidence, extra_calls)


def parse_confidence(text: str) -> float | None:
    match = _CONF.search(text or "")
    if not match:
        return None
    return float(match.group(1))
