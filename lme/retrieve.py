"""BM25, dense (hash256 or fastembed), hybrid RRF, MMR, and rerank (overlap or cross-encoder)."""

from __future__ import annotations

import math
from collections import Counter
from pathlib import Path

import numpy as np

from lme.emb import HashEmbedder, make_embedder, make_reranker, tokenize
from lme.types import MemoryItem, QueryPlan


class ItemIndex:
    def __init__(self, items: list[MemoryItem], *, embedder=None) -> None:
        self.items = list(items)
        self.by_id = {item.item_id: item for item in self.items}
        self.keys = [item.key for item in self.items]
        self.embedder = embedder or HashEmbedder()
        self._bm25_docs = [tokenize(key) for key in self.keys]
        self._df: Counter[str] = Counter()
        for doc in self._bm25_docs:
            for tok in set(doc):
                self._df[tok] += 1
        self._avgdl = (sum(len(doc) for doc in self._bm25_docs) / len(self._bm25_docs)) if self._bm25_docs else 0.0
        self._dense = (
            self.embedder.encode_passages(self.keys) if self.keys else np.zeros((0, self.embedder.dim))
        )

    def bm25(self, query: str, *, k1: float = 1.2, b: float = 0.75) -> list[tuple[str, float]]:
        q_toks = tokenize(query)
        if not q_toks or not self.items:
            return []
        n = len(self.items)
        scores: list[tuple[str, float]] = []
        for item, doc in zip(self.items, self._bm25_docs, strict=True):
            if not doc:
                scores.append((item.item_id, 0.0))
                continue
            tf = Counter(doc)
            score = 0.0
            dl = len(doc)
            for tok in q_toks:
                if tok not in tf:
                    continue
                df = self._df.get(tok, 0)
                idf = math.log(1.0 + (n - df + 0.5) / (df + 0.5))
                freq = tf[tok]
                denom = freq + k1 * (1.0 - b + b * dl / max(self._avgdl, 1e-9))
                score += idf * (freq * (k1 + 1.0)) / denom
            scores.append((item.item_id, float(score)))
        scores.sort(key=lambda pair: (-pair[1], pair[0]))
        return scores

    def dense(self, query: str) -> list[tuple[str, float]]:
        if not self.items:
            return []
        q = self.embedder.encode_query(query)
        sims = self._dense @ q
        order = np.argsort(-sims, kind="stable")
        return [(self.items[int(i)].item_id, float(sims[int(i)])) for i in order]


def rrf(rankings: list[list[str]], *, k: int = 60) -> list[tuple[str, float]]:
    scores: dict[str, float] = {}
    for ranking in rankings:
        for rank, doc in enumerate(ranking, start=1):
            scores[doc] = scores.get(doc, 0.0) + 1.0 / (k + rank)
    return sorted(scores.items(), key=lambda pair: (-pair[1], pair[0]))


def mmr(
    ranked: list[tuple[str, float]],
    index: ItemIndex,
    query: str,
    *,
    k: int = 5,
    lam: float = 0.7,
) -> list[tuple[str, float]]:
    if not ranked:
        return []
    pool = ranked[: max(4 * k, k)]
    ids = [item_id for item_id, _ in pool]
    rel = {item_id: score for item_id, score in pool}
    max_rel = max(rel.values()) if rel else 1.0
    if max_rel <= 0:
        max_rel = 1.0
    vecs = {
        item_id: index.embedder.encode_passages([index.by_id[item_id].key])[0]
        for item_id in ids
        if item_id in index.by_id
    }
    qv = index.embedder.encode_query(query)
    selected: list[str] = []
    rest = list(ids)
    while rest and len(selected) < k:
        if not selected:
            best = max(rest, key=lambda i: rel.get(i, 0.0))
        else:

            def score(i: str) -> float:
                sim_q = float(vecs[i] @ qv) if i in vecs else 0.0
                redundancy = (
                    max(float(vecs[i] @ vecs[j]) for j in selected if i in vecs and j in vecs)
                    if selected
                    else 0.0
                )
                return lam * (rel.get(i, 0.0) / max_rel) - (1.0 - lam) * redundancy

            best = max(rest, key=score)
        selected.append(best)
        rest.remove(best)
    return [(item_id, rel.get(item_id, 0.0)) for item_id in selected]


def overlap_rerank(
    query: str,
    ranked: list[tuple[str, float]],
    index: ItemIndex,
    *,
    pool: int = 50,
    k: int = 5,
) -> list[tuple[str, float]]:
    q = set(tokenize(query))
    scored: list[tuple[str, float]] = []
    for item_id, _base in ranked[:pool]:
        item = index.by_id.get(item_id)
        if item is None:
            continue
        toks = set(tokenize(item.value))
        overlap = len(q & toks)
        scored.append((item_id, float(overlap) + 0.01 * _base))
    scored.sort(key=lambda pair: (-pair[1], pair[0]))
    return scored[:k]


def crossencoder_rerank(
    query: str,
    ranked: list[tuple[str, float]],
    index: ItemIndex,
    reranker,
    *,
    pool: int = 50,
    k: int = 5,
) -> list[tuple[str, float]]:
    candidates = [(item_id, base) for item_id, base in ranked[:pool] if item_id in index.by_id]
    if not candidates:
        return []
    values = [index.by_id[item_id].value for item_id, _ in candidates]
    scores = reranker.score(query, values)
    order = np.argsort(-scores, kind="stable")
    return [(candidates[int(i)][0], float(scores[int(i)])) for i in order[:k]]


def retrieve(
    index: ItemIndex,
    plan: QueryPlan,
    *,
    store: str,
    rank: str,
    k: int = 5,
    pool: int = 50,
    mmr_lambda: float = 0.7,
    rrf_k: int = 60,
    rerank_backend: str = "overlap",
    root: Path | None = None,
) -> list[tuple[str, float]]:
    queries = list(plan.queries) or [""]
    if plan.hyde_texts and store in {"C-DENSE", "C-HYBRID"}:
        queries = queries + list(plan.hyde_texts)

    def one(query: str) -> list[tuple[str, float]]:
        if store == "C-BM25":
            return index.bm25(query)
        if store == "C-DENSE":
            return index.dense(query)
        bm = [item_id for item_id, _ in index.bm25(query)[:pool]]
        de = [item_id for item_id, _ in index.dense(query)[:pool]]
        return rrf([bm, de], k=rrf_k)

    fused: list[tuple[str, float]]
    if len(queries) == 1:
        fused = one(queries[0])
    else:
        rankings = [[item_id for item_id, _ in one(q)[:pool]] for q in queries]
        fused = rrf(rankings, k=rrf_k)

    if plan.date_range and any(plan.date_range):
        start, end = plan.date_range
        filtered: list[tuple[str, float]] = []
        for item_id, score in fused:
            item = index.by_id.get(item_id)
            if item is None:
                continue
            day = item.date.strftime("%Y-%m-%d")
            if start and day < start:
                continue
            if end and day > end:
                continue
            filtered.append((item_id, score))
        # Always apply the filter when a date_range was requested. The old
        # `if len(filtered) >= 1` fallback silently restored the unfiltered
        # ranking when the window matched nothing (A28≡A07 on 370a8ff4).
        fused = filtered

    if rank == "E-MMR":
        return mmr(fused, index, queries[0], k=k, lam=mmr_lambda)
    if rank == "E-RERANK":
        reranker = make_reranker(rerank_backend, root=root)
        if reranker is None:
            return overlap_rerank(queries[0], fused, index, pool=pool, k=k)
        return crossencoder_rerank(queries[0], fused, index, reranker, pool=pool, k=k)
    # Return up to k. Callers that need the pre-cut pool pass k=pool.
    return fused[:k]
