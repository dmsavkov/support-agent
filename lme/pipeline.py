"""Config-driven architecture pipeline for A01–A46."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from lme.prompts import COMPACT_V1, assemble_memory, build_reader_messages
from lme.query import plan_query
from lme.retrieve import ItemIndex, retrieve
from lme.types import AssembledContext, Gold, MemoryItem, PublicInstance
from lme.write import WriteStats, build_items_for_arch

_CONF = re.compile(r"CONFIDENCE:\s*([01](?:\.\d+)?)", re.I)


@dataclass
class PipelineResult:
    messages: list[dict[str, str]]
    assembled: AssembledContext
    confidence: float | None
    estimated_extra_calls: int
    write_stats: WriteStats = field(default_factory=WriteStats)
    retrieval_empty: bool = False
    query_plan: dict | None = None
    # Full writer store (not just assembled top-k) for items/<qid> audits.
    store_items: list[MemoryItem] = field(default_factory=list)
    ranked_session_ids: list[str] = field(default_factory=list)


def estimate_calls(methods: dict, n_sessions: int, n_questions: int = 1) -> int:
    """Call count for a full set: read+judge + write/query extras (T17)."""
    write = methods.get("write") or "B-STOREALL"
    unit = methods.get("unit") or "A-SESSION"
    query = methods.get("query") or "D-RAW"
    answer = methods.get("answer") or "G-DIRECT"
    batch_n = int(methods.get("batch_n") or 5)
    store = methods.get("store") or "C-HYBRID"
    calls = 2  # read + judge
    if methods.get("context") in {"F-FULL", "F-ORACLE", "F-NONE"}:
        if answer == "G-SC":
            calls += 2
        if methods.get("compact"):
            calls += 1
        if query != "D-RAW":
            calls += 1
        return calls * n_questions

    write_calls = 0
    is_crud = write in {"B-CRUD", "B-CRUD+B-VALIDITY"} or (methods.get("validity") and write == "B-CRUD")
    if store == "C-TREE" or methods.get("tree"):
        write_calls = (n_sessions + batch_n - 1) // batch_n
    elif write == "B-STOREALL" and unit in {"A-SESSION", "A-ROUND", "A-TURN"}:
        write_calls = 0
    elif is_crud:
        # Match write.build_items_for_arch: B-CRUD batches extract unless batch:false,
        # then one CRUD call per session (never one-shot full-store consolidate).
        use_batch = (
            "B-BATCH" in str(write)
            or methods.get("batch") is True
            or methods.get("batch") is not False
        )
        extract = (n_sessions + batch_n - 1) // batch_n if use_batch else n_sessions
        write_calls = extract + n_sessions
    elif unit == "A-SUMMARY" or "B-BATCH" in str(write) or methods.get("batch"):
        write_calls = (n_sessions + batch_n - 1) // batch_n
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


def proxies_for(methods: dict) -> list[str]:
    # Full/oracle/none contexts never instantiate dense/rerank/graph stand-ins.
    if methods.get("context") in {"F-FULL", "F-ORACLE", "F-NONE"}:
        return []
    labels: list[str] = []
    store = methods.get("store") or ""
    rank = methods.get("rank") or ""
    if store in {"C-DENSE", "C-HYBRID", "C-TIERS", "C-TREE"}:
        labels.append("dense=hash256")
    if rank == "E-RERANK":
        labels.append("rerank=overlap")
    if store == "C-GRAPH":
        labels.append("graph=no-walk")
    if methods.get("ppr"):
        labels.append("graph=no-walk")

    # unique preserve order
    seen = set()
    out = []
    for label in labels:
        if label not in seen:
            seen.add(label)
            out.append(label)
    return out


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


def _normalize_rrf_confidence(scores: dict[str, float], *, n_lists: int = 2, rrf_k: int = 60) -> float:
    """T11: RRF raw max is n_lists/(rrf_k+1); normalize so a perfect top hit is 1.0."""
    if not scores:
        return 0.0
    raw = max(scores.values())
    denom = n_lists / float(rrf_k + 1)
    if denom <= 0:
        return 0.0
    return min(1.0, raw / denom)


def run_pipeline(
    llm,
    instance: PublicInstance,
    gold: Gold,
    methods: dict,
    *,
    reader_model: str,
    write_model: str | None = None,
    max_tokens: int,
    query_max_tokens: int = 400,
    temperature: float,
) -> PipelineResult:
    del gold  # T31: pipeline must not use gold for writes/retrieval.
    del reader_model
    write_model = write_model or "writer"
    context = methods.get("context") or "F-RETRIEVE"
    k = int(methods.get("k") or 5)
    pool = int(methods.get("pool") or 50)
    store = methods.get("store") or "C-HYBRID"
    rank = methods.get("rank") or "E-TOPK"
    extra_calls = 0
    write_stats = WriteStats()

    if context == "F-NONE":
        assembled = AssembledContext(
            memory_text="(no records)",
            item_ids=[],
            session_ids=[],
            original_session_ids=[],
            scores={},
        )
        messages = build_reader_messages(instance, memory=assembled.memory_text, methods=methods)
        return PipelineResult(
            messages, assembled, None, 0, write_stats, store_items=[], ranked_session_ids=[]
        )

    if context in {"F-ORACLE", "F-FULL"}:
        # Route through items + assemble_memory so methods.json / order / etc.
        # apply (A03 json:true was a no-op when render_memory short-circuited).
        items, write_stats = build_items_for_arch(
            llm,
            instance,
            methods,
            model=write_model,
            max_tokens=max_tokens,
            temperature=temperature,
            stats=write_stats,
        )
        scores = {item.item_id: 0.0 for item in items}
        assembled = assemble_memory(items, scores, methods)
        messages = build_reader_messages(instance, memory=assembled.memory_text, methods=methods)
        return PipelineResult(
            messages,
            assembled,
            None,
            0,
            write_stats,
            store_items=list(items),
            ranked_session_ids=list(assembled.session_ids),
        )

    items, write_stats = build_items_for_arch(
        llm,
        instance,
        methods,
        model=write_model,
        max_tokens=max_tokens,
        temperature=temperature,
        stats=write_stats,
    )
    if methods.get("tiers"):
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
        max_tokens=query_max_tokens,
        temperature=temperature,
    )
    query_plan = {
        "queries": list(plan.queries),
        "date_range": list(plan.date_range) if plan.date_range else None,
        "hyde_texts": list(plan.hyde_texts) if plan.hyde_texts else [],
    }
    if (methods.get("query") or "D-RAW") != "D-RAW":
        extra_calls += 1

    index = ItemIndex(archival if archival else items)
    # Request the pool (not only top-k) so ranked_session_ids can support assembly_drop.
    # MMR/rerank still return k; TOPK/RRF return up to pool when retrieve is asked for pool.
    if store == "C-GRAPH":
        ranked_pool = _graph_retrieve(index.items, instance.question, k=pool, ppr=bool(methods.get("ppr")))
    elif store == "C-TABLE":
        ranked_pool = _table_retrieve(index.items, list(plan.queries), plan.date_range, k=pool)
    elif store == "C-TREE":
        ranked_pool = retrieve(index, plan, store="C-DENSE", rank="E-TOPK", k=pool, pool=pool)
    elif store == "C-TIERS":
        ranked_pool = retrieve(index, plan, store="C-HYBRID", rank="E-RRF", k=pool, pool=pool)
    else:
        ranked_pool = retrieve(
            index,
            plan,
            store=store,
            rank=rank,
            k=pool if rank in {"E-TOPK", "E-RRF", ""} or rank is None else k,
            pool=pool,
            mmr_lambda=float(methods.get("mmr_lambda") or 0.7),
        )

    by_id = {item.item_id: item for item in (core + index.items)}
    ranked_session_ids: list[str] = []
    seen_sessions: set[str] = set()
    for item_id, _score in ranked_pool:
        item = by_id.get(item_id)
        if item is None:
            continue
        sid = item.session_id
        if sid not in seen_sessions:
            seen_sessions.add(sid)
            ranked_session_ids.append(sid)

    selected: list[MemoryItem] = list(core)
    scores = {item.item_id: 1.0 for item in core}
    for item_id, score in ranked_pool:
        if item_id in by_id and all(existing.item_id != item_id for existing in selected):
            selected.append(by_id[item_id])
            scores[item_id] = float(score)
        if len(selected) >= k + len(core):
            break
    retrieval_empty = False
    # T05: no silent positional fallback.
    if not selected:
        retrieval_empty = True
        scores = {}

    assembled = assemble_memory(selected, scores, methods)
    if methods.get("compact"):
        prompt = COMPACT_V1.format(memory=assembled.memory_text, question=instance.question)
        compacted = llm.chat(
            [{"role": "user", "content": prompt}],
            model=write_model,
            max_tokens=query_max_tokens,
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
        if rank == "E-RRF" or store in {"C-HYBRID", "C-TIERS"}:
            confidence = _normalize_rrf_confidence(scores)
        else:
            confidence = max(scores.values()) if scores else 0.0
            if confidence > 1.0:
                confidence = min(1.0, confidence / (confidence + 1.0))
    return PipelineResult(
        messages,
        assembled,
        confidence,
        extra_calls,
        write_stats,
        retrieval_empty=retrieval_empty,
        query_plan=query_plan,
        store_items=list(items),
        ranked_session_ids=ranked_session_ids,
    )


def parse_confidence(text: str) -> float | None:
    match = _CONF.search(text or "")
    if not match:
        return None
    return float(match.group(1))
