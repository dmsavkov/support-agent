"""Config-driven architecture pipeline for A01–A46."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from lme.prompts import COMPACT_V1, assemble_memory, build_reader_messages
from lme.query import plan_query
from pathlib import Path

from lme.emb import make_embedder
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
    rrf_confidence: float | None = None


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
        layers = int(methods.get("layers") or 1)
        if layers >= 2:
            fanout = max(2, int(methods.get("fanout") or 8))
            n_periods = (n_sessions + fanout - 1) // fanout
            write_calls += (n_periods + batch_n - 1) // batch_n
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
        # Free VL/ultra batch JSON often hits finish_reason=length; runner splits
        # the batch and retries (A59 canary: est write 6 → real write 14). Pad ×2
        # so the <12 canary gate sees a realistic ceiling.
        if write == "B-EXTRACT" or unit == "A-FACT":
            write_calls *= 2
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
    if answer == "G-VERIFY" or methods.get("verify"):
        calls += 1  # second read may abstain
    return (calls + write_calls) * n_questions


def proxies_for(methods: dict) -> list[str]:
    """Stand-in labels from the *actual* backend, not the method id alone."""
    # Full/oracle/none contexts never instantiate dense/rerank/graph stand-ins.
    if methods.get("context") in {"F-FULL", "F-ORACLE", "F-NONE"}:
        return []
    labels: list[str] = []
    store = methods.get("store") or ""
    rank = methods.get("rank") or ""
    dense_backend = (methods.get("dense_backend") or "hash256").lower()
    rerank_backend = (methods.get("rerank_backend") or "overlap").lower()
    if store in {"C-DENSE", "C-HYBRID", "C-TIERS", "C-TREE"} and dense_backend in {
        "hash256",
        "hash",
        "standin",
    }:
        labels.append("dense=hash256")
    if rank == "E-RERANK" and rerank_backend in {"overlap", "standin"}:
        labels.append("rerank=overlap")
    graph_walk = bool(methods.get("graph_walk"))
    if store == "C-GRAPH" and not graph_walk:
        labels.append("graph=no-walk")
    if methods.get("ppr") and not graph_walk:
        labels.append("graph=no-walk")

    # unique preserve order
    seen = set()
    out = []
    for label in labels:
        if label not in seen:
            seen.add(label)
            out.append(label)
    return out


def _normalize_entity(name: str) -> str:
    text = re.sub(r"^(the|a|an)\s+", "", (name or "").strip().lower())
    return text


def _spacy_entities(text: str) -> set[str]:
    """PERSON/ORG/GPE/LOC/PRODUCT/EVENT/WORK_OF_ART + noun-chunk heads. Lazy-loads spaCy."""
    try:
        import spacy
    except ImportError:
        return set(re.findall(r"[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*", text or ""))
    if not hasattr(_spacy_entities, "_nlp"):
        try:
            _spacy_entities._nlp = spacy.load("en_core_web_sm")  # type: ignore[attr-defined]
        except OSError:
            from spacy.cli import download

            download("en_core_web_sm")
            _spacy_entities._nlp = spacy.load("en_core_web_sm")  # type: ignore[attr-defined]
    doc = _spacy_entities._nlp(text or "")  # type: ignore[attr-defined]
    keep = {"PERSON", "ORG", "GPE", "LOC", "PRODUCT", "EVENT", "WORK_OF_ART"}
    out = {_normalize_entity(ent.text) for ent in doc.ents if ent.label_ in keep}
    for chunk in doc.noun_chunks:
        head = _normalize_entity(chunk.root.text)
        if head:
            out.add(head)
    return {e for e in out if e}


def _item_entities(item: MemoryItem, *, source: str) -> set[str]:
    if source == "facts":
        raw = item.meta.get("entities") or []
        return {_normalize_entity(str(e)) for e in raw if str(e).strip()}
    text = f"{item.key}\n{item.value}"
    return _spacy_entities(text)


def _graph_retrieve(
    items: list[MemoryItem],
    question: str,
    *,
    k: int,
    ppr: bool,
    walk: bool = False,
    max_added: int = 5,
    entity_source: str = "spacy",
) -> list[tuple[str, float]]:
    """Overlap base rank; optional 1-hop entity walk (METHODS C-GRAPH v0.2)."""
    q = set(re.findall(r"[a-z0-9]+", question.lower()))
    scored: list[tuple[str, float]] = []
    ent_by_id: dict[str, set[str]] = {}
    for item in items:
        entities = _item_entities(item, source=entity_source if walk else "facts")
        ent_by_id[item.item_id] = entities
        text_toks = set(re.findall(r"[a-z0-9]+", (item.key + " " + item.value).lower()))
        overlap = len(q & (entities | text_toks))
        score = float(overlap)
        if ppr:
            score += 0.1 * len(entities & q)
        scored.append((item.item_id, score))
    scored.sort(key=lambda pair: (-pair[1], pair[0]))
    if not walk:
        return scored[:k]

    # 1-hop: from top-k seeds, add sessions sharing ≥1 entity (max_added).
    seeds = scored[:k]
    seed_ids = {item_id for item_id, _ in seeds}
    seed_ents: set[str] = set()
    for item_id, _ in seeds:
        seed_ents |= ent_by_id.get(item_id, set())
    extras: list[tuple[str, float, int]] = []
    for item_id, base in scored:
        if item_id in seed_ids:
            continue
        shared = len(ent_by_id.get(item_id, set()) & seed_ents)
        if shared <= 0:
            continue
        extras.append((item_id, base, shared))
    extras.sort(key=lambda t: (-t[2], -t[1], t[0]))
    out = list(seeds)
    for item_id, base, shared in extras[:max_added]:
        out.append((item_id, base + 0.01 * shared))
    return out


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


def _tree_retrieve(
    index: ItemIndex,
    plan,
    *,
    items: list[MemoryItem],
    k: int,
    pool: int,
    top_p: int,
    layers: int,
    root: Path,
) -> list[tuple[str, float]]:
    """C-TREE v0.2 retrieve = collapsed dense over all layers (+ mild period boost).

    Hard top-p period→session gating zeroed canary 3d86fd0a: the gold period
    ranked 6th (top_p=2) so evidence never entered context. Soft-prepending
    period-scoped hits still buried gold under wrong-period sessions.

    METHODS also names collapsed-tree (all nodes in one dense index) as RAPTOR's
    stronger variant. Keep L2 period nodes in that index and apply a small
    additive boost from period scores so top-down signal can help without veto.
    """
    periods = [it for it in items if (it.meta or {}).get("level") == 2]
    session_sums = [it for it in items if (it.meta or {}).get("level") == 1]
    leaves = [it for it in items if (it.meta or {}).get("level") == 0]
    collapsed_items = leaves + session_sums + periods
    if not collapsed_items:
        collapsed_items = list(items)
    collapsed_index = ItemIndex(collapsed_items, embedder=index.embedder)
    collapsed = retrieve(
        collapsed_index, plan, store="C-DENSE", rank="E-TOPK", k=max(pool, k), pool=max(pool, k), root=root
    )
    if int(layers or 1) < 2 or not periods:
        return collapsed[:pool]

    # Period scores over *all* periods (not truncated to top_p) → per-session boost.
    period_index = ItemIndex(periods, embedder=index.embedder)
    period_hits = retrieve(
        period_index,
        plan,
        store="C-DENSE",
        rank="E-TOPK",
        k=len(periods),
        pool=len(periods),
        root=root,
    )
    by_period = {it.item_id: it for it in periods}
    session_boost: dict[str, float] = {}
    for item_id, score in period_hits:
        period = by_period.get(item_id)
        if period is None:
            continue
        for sid in (period.meta or {}).get("child_session_ids") or []:
            sid = str(sid)
            # Keep the best parent period score for each session.
            session_boost[sid] = max(session_boost.get(sid, 0.0), float(score))

    # Mild boost: enough to break near-ties, not enough to overturn a clear leaf hit.
    # top_p is retained as a config knob for how many period boosts to apply.
    top_period_ids = {item_id for item_id, _ in period_hits[: max(1, int(top_p) or 2)]}
    boosted_sessions = set()
    for item_id in top_period_ids:
        period = by_period.get(item_id)
        if period is None:
            continue
        for sid in (period.meta or {}).get("child_session_ids") or []:
            boosted_sessions.add(str(sid))

    by_item = {it.item_id: it for it in collapsed_items}
    rescored: list[tuple[str, float]] = []
    for item_id, score in collapsed:
        item = by_item.get(item_id)
        bonus = 0.0
        if item is not None and item.session_id in boosted_sessions:
            bonus = 0.05 * session_boost.get(item.session_id, 0.0)
        rescored.append((item_id, float(score) + bonus))
    rescored.sort(key=lambda pair: (-pair[1], pair[0]))
    return rescored[:pool]



def _token_windows(text: str, *, max_tokens: int = 400) -> list[str]:
    """Rough whitespace token windows for dense scoring (bge-small ~512)."""
    toks = (text or "").split()
    if not toks:
        return [""]
    if len(toks) <= max_tokens:
        return [" ".join(toks)]
    out: list[str] = []
    step = max(1, max_tokens // 2)
    for start in range(0, len(toks), step):
        chunk = toks[start : start + max_tokens]
        if not chunk:
            break
        out.append(" ".join(chunk))
        if start + max_tokens >= len(toks):
            break
    return out or [" ".join(toks[:max_tokens])]


def _session_piece_items(items: list[MemoryItem], *, piece_tokens: int = 400) -> list[MemoryItem]:
    """Expand session-level items into ~piece_tokens windows for dense/BM25 scoring."""
    pieces: list[MemoryItem] = []
    for item in items:
        windows = _token_windows(item.value or item.key or "", max_tokens=piece_tokens)
        for index, window in enumerate(windows):
            pieces.append(
                MemoryItem(
                    item_id=f"{item.item_id}#p{index}",
                    session_id=item.session_id,
                    round_idx=item.round_idx,
                    date=item.date,
                    date_label=item.date_label,
                    key=window,
                    value=window,
                    source_turn_ids=item.source_turn_ids,
                    kind="session_piece",
                    original_session_id=item.original_session_id,
                    meta={**(item.meta or {}), "parent_item_id": item.item_id, "piece_index": index},
                )
            )
    return pieces


def _collapse_piece_ranks(
    ranked: list[tuple[str, float]],
    pieces: list[MemoryItem],
) -> list[tuple[str, float]]:
    """Session score = best piece score; return parent item ids."""
    parent_of = {
        piece.item_id: str((piece.meta or {}).get("parent_item_id") or piece.item_id)
        for piece in pieces
    }
    best: dict[str, float] = {}
    for item_id, score in ranked:
        parent = parent_of.get(item_id, item_id)
        prev = best.get(parent)
        if prev is None or float(score) > prev:
            best[parent] = float(score)
    return sorted(best.items(), key=lambda pair: (-pair[1], pair[0]))


def _facts_first_retrieve(
    index: ItemIndex,
    plan,
    *,
    items: list[MemoryItem],
    store: str,
    rank: str,
    k: int,
    pool: int,
    theta: float,
    raw_k: int,
    mmr_lambda: float,
    rrf_k: int,
    rerank_backend: str,
    root: Path,
) -> list[tuple[str, float]]:
    """B-FACTSFIRST: retrieve facts and fuse raw-session hits by score into the pool.

    Raw candidates always compete inside top-``pool`` (they are not appended after a
    hard cut of ``pool`` facts). ``theta`` only controls whether a weak fact list
    also pulls a larger raw_k; strong fact hits still keep raw in the merge.
    """
    facts = [it for it in items if it.kind in {"fact", "kv"}]
    raw = [it for it in items if it.kind not in {"fact", "kv", "period", "summary"}]
    fact_ranked: list[tuple[str, float]] = []
    if facts:
        fact_index = ItemIndex(facts, embedder=index.embedder)
        fact_ranked = retrieve(
            fact_index,
            plan,
            store=store,
            rank=rank,
            k=pool if rank in {"E-TOPK", "E-RRF", ""} or rank is None else k,
            pool=pool,
            mmr_lambda=mmr_lambda,
            rrf_k=rrf_k,
            rerank_backend=rerank_backend,
            root=root,
        )
    top = fact_ranked[0][1] if fact_ranked else 0.0
    weak_facts = (not fact_ranked) or float(top) < float(theta)
    take_raw = int(raw_k) if weak_facts else min(int(raw_k), max(1, pool // 2))
    raw_ranked: list[tuple[str, float]] = []
    if raw and take_raw > 0:
        raw_index = ItemIndex(raw, embedder=index.embedder)
        raw_ranked = retrieve(
            raw_index,
            plan,
            store=store,
            rank=rank,
            k=take_raw,
            pool=max(pool, take_raw),
            mmr_lambda=mmr_lambda,
            rrf_k=rrf_k,
            rerank_backend=rerank_backend,
            root=root,
        )
    by_id: dict[str, float] = {}
    for item_id, score in fact_ranked + raw_ranked:
        prev = by_id.get(item_id)
        if prev is None or float(score) > prev:
            by_id[item_id] = float(score)
    merged = sorted(by_id.items(), key=lambda pair: (-pair[1], pair[0]))
    return merged[:pool]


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

    root = Path(methods.get("_root") or ".")
    store_needs_dense = (methods.get("store") or "") in {"C-DENSE", "C-HYBRID", "C-TIERS", "C-TREE"}
    dense_backend = methods.get("dense_backend")
    if store_needs_dense and (dense_backend is None or str(dense_backend).strip() == ""):
        raise ValueError(
            f"dense_backend required for store={methods.get('store')!r} "
            "(set fastembed or hash256 explicitly)"
        )
    dense_backend = dense_backend or "hash256"
    embedder = make_embedder(dense_backend, root=root)
    index = ItemIndex(archival if archival else items, embedder=embedder)
    # Request the pool (not only top-k) so ranked_session_ids can support assembly_drop.
    # MMR/rerank still return k; TOPK/RRF return up to pool when retrieve is asked for pool.
    if store == "C-GRAPH":
        ranked_pool = _graph_retrieve(
            index.items,
            instance.question,
            k=pool,
            ppr=bool(methods.get("ppr")),
            walk=bool(methods.get("graph_walk")),
            max_added=int(methods.get("graph_max_added") or 5),
            entity_source=str(methods.get("entity_source") or "spacy"),
        )
    elif store == "C-TABLE":
        ranked_pool = _table_retrieve(index.items, list(plan.queries), plan.date_range, k=pool)
    elif store == "C-TREE":
        ranked_pool = _tree_retrieve(
            index,
            plan,
            items=list(archival if archival else items),
            k=k,
            pool=pool,
            top_p=int(methods.get("tree_top_p") or 2),
            layers=int(methods.get("layers") or 1),
            root=root,
        )
    elif store == "C-TIERS":
        ranked_pool = retrieve(index, plan, store="C-HYBRID", rank="E-RRF", k=pool, pool=pool, root=root)
    elif methods.get("facts_first") or methods.get("factsfirst"):
        ranked_pool = _facts_first_retrieve(
            index,
            plan,
            items=list(archival if archival else items),
            store=store,
            rank=rank,
            k=k,
            pool=pool,
            theta=float(methods.get("facts_theta") or 0.05),
            raw_k=int(methods.get("facts_raw_k") or 5),
            mmr_lambda=float(methods.get("mmr_lambda") or 0.7),
            rrf_k=int(methods.get("rrf_k") or 60),
            rerank_backend=str(methods.get("rerank_backend") or "overlap"),
            root=root,
        )
    elif methods.get("session_pieces"):
        base_items = list(archival if archival else items)
        pieces = _session_piece_items(
            base_items, piece_tokens=int(methods.get("piece_tokens") or 400)
        )
        piece_index = ItemIndex(pieces, embedder=index.embedder)
        piece_ranked = retrieve(
            piece_index,
            plan,
            store=store,
            rank=rank,
            k=pool if rank in {"E-TOPK", "E-RRF", ""} or rank is None else k,
            pool=pool,
            mmr_lambda=float(methods.get("mmr_lambda") or 0.7),
            rrf_k=int(methods.get("rrf_k") or 60),
            rerank_backend=str(methods.get("rerank_backend") or "overlap"),
            root=root,
        )
        ranked_pool = _collapse_piece_ranks(piece_ranked, pieces)
    else:
        ranked_pool = retrieve(
            index,
            plan,
            store=store,
            rank=rank,
            k=pool if rank in {"E-TOPK", "E-RRF", ""} or rank is None else k,
            pool=pool,
            mmr_lambda=float(methods.get("mmr_lambda") or 0.7),
            rrf_k=int(methods.get("rrf_k") or 60),
            rerank_backend=str(methods.get("rerank_backend") or "overlap"),
            root=root,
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
    rrf_confidence = None
    if scores and (rank == "E-RRF" or store in {"C-HYBRID", "C-TIERS"}):
        rrf_confidence = _normalize_rrf_confidence(scores)
    confidence = None
    if methods.get("score_abstain") or methods.get("answer") == "G-SCORE":
        if rrf_confidence is not None:
            confidence = rrf_confidence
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
        rrf_confidence=rrf_confidence,
    )


def parse_confidence(text: str) -> float | None:
    match = _CONF.search(text or "")
    if not match:
        return None
    return float(match.group(1))
