"""Build chunks, retrieve, score. v1a makes no LLM calls."""

from __future__ import annotations

from collections import defaultdict

from legal.arms import ARMS
from legal.bm25 import BM25Index
from legal.chunk import Chunk, make_chunks
from legal.failure import classify
from legal.load import Query
from legal.metric import Span, char_scores, official_char_scores
from legal.tokenize import Stemmer

KS = (1, 4, 16, 64)


def doc_title(file_path: str) -> str:
    name = file_path.rsplit("/", 1)[-1]
    if name.endswith(".txt"):
        name = name[:-4]
    return name.replace("_", " ")


def build_chunks(documents: dict[str, str], arm: dict) -> list[Chunk]:
    chunks: list[Chunk] = []
    for file_path, text in documents.items():
        chunks.extend(
            make_chunks(
                file_path,
                text,
                doc_title(file_path),
                arm["chunk"],
                arm["prefix"],
            )
        )
    return chunks


def _question_parts(text: str) -> tuple[str, str]:
    if ";" not in text:
        return text, text
    left, right = text.split(";", 1)
    right = right.strip()
    return left.strip(), right or text


def _query_text(query: Query, arm: dict, definitions) -> str:
    mode = arm["query"]
    if mode == "raw":
        return query.text
    if mode == "short":
        _hint, short = _question_parts(query.text)
        return short
    if mode == "template":
        from legal.templates import expand_query

        return expand_query(query.text, definitions)
    raise ValueError(f"query mode {mode!r} is not built")


def retrieve(
    chunks: list[Chunk],
    queries: list[Query],
    arm: dict,
    lang: str,
    k: int = 64,
    documents: dict[str, str] | None = None,
) -> dict[str, list[tuple[Chunk, float]]]:
    retriever = arm["retriever"]
    if retriever not in {"bm25", "dense-e5", "hybrid-e5"}:
        raise ValueError(f"retriever {retriever!r} is not built")
    if arm["query"] not in {"raw", "short", "template"}:
        raise ValueError(f"query mode {arm['query']!r} is not built")
    if arm["query"] == "short" and arm["route"] == "none":
        raise ValueError("query=short is only built for a routed arm")
    if arm["rerank"] not in {"none", "minilm"}:
        raise ValueError(f"rerank {arm['rerank']!r} is not built")
    if arm["assemble"] not in {"topk", "mmr", "budget", "trim"}:
        raise ValueError(f"assemble {arm['assemble']!r} is not built")
    if arm["expand"] not in {"none", "xref1"}:
        raise ValueError(f"expand {arm['expand']!r} is not built")

    documents = documents or {}
    definitions = []
    if arm["query"] == "template":
        from legal.terms import definitions_for

        definitions = definitions_for(documents)

    # Pull a wider pool when a later stage will cut or reorder.
    pool = 100 if arm["rerank"] != "none" or arm["assemble"] != "topk" or arm["expand"] != "none" else k
    stem = Stemmer(arm["stem"], lang)

    if arm["route"] != "none" and retriever == "bm25":
        # Routed arms keep their own query-mode handling.
        base = _routed(chunks, queries, stem, arm["route"], arm["query"], pool, documents)
    elif arm["route"] == "none" and retriever == "bm25":
        index = BM25Index(chunks, stem)
        base = {}
        for query in queries:
            text = _query_text(query, arm, definitions)
            base[query.qid] = index.query(text, pool)
    else:
        base = _dense(chunks, queries, arm, lang, pool)

    from legal.paths import REPO

    cache = REPO / "cache" / "legal" / "rerank"
    out: dict[str, list[tuple[Chunk, float]]] = {}
    for query in queries:
        ranked = list(base.get(query.qid, []))
        qtext = _query_text(query, arm, definitions)
        if arm["expand"] == "xref1":
            from legal.xref import expand_xref

            # Splice xref hits into the top-k window. Appending after the pool
            # then cutting at k left expand as a no-op for recall@64 (wave2 audit #1).
            before = len(ranked)
            ranked = expand_xref(ranked, documents, chunks, hops=1, max_add=4)
            added = ranked[before:]
            core = ranked[:before]
            if added:
                keep_core = max(0, k - len(added))
                ranked = core[:keep_core] + added + core[keep_core:]
        if arm["rerank"] == "minilm":
            from legal.rerank import rerank_minilm

            # Rerank the full pool and keep k so the top-64 set can change
            # (wave2 audit #2: candidates=50 made recall@64 identical to BM25).
            ranked = rerank_minilm(qtext, ranked, cache, candidates=pool, keep=k)
        if arm["assemble"] == "mmr":
            from legal.assemble import mmr

            ranked = mmr(ranked, k=k, lam=0.7)
        elif arm["assemble"] == "budget":
            from legal.assemble import budget_tokens

            ranked = budget_tokens(ranked, budget=2000)[:k]
        elif arm["assemble"] == "trim":
            from legal.assemble import trim_sentences

            ranked = trim_sentences(ranked, qtext, k=k, stem=stem)
        else:
            ranked = ranked[:k]
        out[query.qid] = ranked[:k]
    return out


def _routed(
    chunks,
    queries,
    stem: Stemmer,
    route: str,
    query_mode: str,
    k: int,
    documents: dict[str, str],
) -> dict[str, list[tuple[Chunk, float]]]:
    n_docs = 1 if route == "doc1" else 3
    by_file: dict[str, list[Chunk]] = defaultdict(list)
    for chunk in chunks:
        by_file[chunk.file_path].append(chunk)
    doc_chunks = []
    for file_path in by_file:
        body = (documents.get(file_path) or "")[:2000]
        doc_chunks.append(
            Chunk(
                chunk_id=file_path,
                file_path=file_path,
                start=0,
                end=0,
                text=body,
                index_text=doc_title(file_path) + "\n" + body,
            )
        )
    doc_index = BM25Index(doc_chunks, stem)
    file_index = {file_path: BM25Index(group, stem) for file_path, group in by_file.items()}
    out = {}
    for query in queries:
        # Router always uses the text before ";". The chunk query is either the
        # full string (D6-route) or only the text after ";" (D6-short).
        hint, short = _question_parts(query.text)
        question = short if query_mode == "short" else query.text
        picked = [chunk.file_path for chunk, _score in doc_index.query(hint, n_docs)]
        ranked: list[tuple[Chunk, float]] = []
        for file_path in picked:
            ranked.extend(file_index[file_path].query(question, k))
        ranked.sort(key=lambda pair: (-pair[1], pair[0].chunk_id))
        out[query.qid] = ranked[:k]
    return out


def _dense(chunks, queries, arm: dict, lang: str, k: int) -> dict[str, list[tuple[Chunk, float]]]:
    from legal.dense import DenseIndex
    from legal.paths import REPO

    cache = REPO / "cache" / "legal" / "emb"
    if arm["retriever"] == "dense-e5":
        index = DenseIndex(chunks, "dense-e5", cache)
        return {query.qid: index.query(query.text, k) for query in queries}
    # Hybrid: BM25 and E5, fused with the main-track RRF.
    from lme.retrieve import rrf

    stem = Stemmer(arm["stem"], lang)
    lexical = BM25Index(chunks, stem)
    dense = DenseIndex(chunks, "dense-e5", cache)
    by_id = {chunk.chunk_id: chunk for chunk in chunks}
    out = {}
    for query in queries:
        bm = [chunk.chunk_id for chunk, _score in lexical.query(query.text, k)]
        de = [chunk.chunk_id for chunk, _score in dense.query(query.text, k)]
        fused = rrf([bm, de], k=60)
        ranked = []
        for chunk_id, score in fused[:k]:
            ranked.append((by_id[chunk_id], score))
        out[query.qid] = ranked
    return out


def score_query(query: Query, ranked: list[tuple[Chunk, float]], doc_chunks: list[Chunk]) -> dict:
    chunks = [chunk for chunk, _score in ranked]
    by_k = {}
    for k in KS:
        top = chunks[:k]
        retrieved = [Span(chunk.file_path, chunk.start, chunk.end, chunk.text) for chunk in top]
        union = char_scores(query.spans, retrieved)
        official = official_char_scores(query.spans, retrieved)
        by_k[str(k)] = {
            **union,
            "official_precision": official["precision"],
            "official_recall": official["recall"],
            "tokens": _tokens([chunk.text for chunk in top]),
        }
    label = classify(
        query.spans,
        chunks[:64],
        doc_chunks,
        recall=by_k["64"]["recall"],
        precision=by_k["64"]["precision"],
        short_doc=query.short_doc,
    )
    return {"qid": query.qid, "source": query.source, "k": by_k, "failure": label, "llm_calls": 0}


def chunks_by_file(chunks: list[Chunk]) -> dict[str, list[Chunk]]:
    grouped: dict[str, list[Chunk]] = defaultdict(list)
    for chunk in chunks:
        grouped[chunk.file_path].append(chunk)
    return grouped


_ENCODER = None


def _tokens(texts: list[str]) -> int:
    global _ENCODER
    if not texts:
        return 0
    if _ENCODER is None:
        import tiktoken

        _ENCODER = tiktoken.get_encoding("cl100k_base")
    return sum(len(_ENCODER.encode(text)) for text in texts)


def run_arm(arm_name: str, queries: list[Query], documents: dict[str, str], lang: str) -> dict:
    arm = ARMS[arm_name]
    if arm["status"] != "ready":
        raise ValueError(f"{arm_name} is {arm['status']}")
    chunks = build_chunks(documents, arm)
    ranked = retrieve(chunks, queries, arm, lang, k=64, documents=documents)
    grouped = chunks_by_file(chunks)
    rows = []
    for query in queries:
        doc_chunks = grouped.get(query.file_path, [])
        row = score_query(query, ranked.get(query.qid, []), doc_chunks)
        row["short_doc"] = query.short_doc
        row["language"] = lang
        rows.append(row)
    return {"arm": arm_name, "language": lang, "n_chunks": len(chunks), "rows": rows, "llm_calls": 0}
