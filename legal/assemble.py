"""G2/G3/G4 assembly over a ranked chunk list. 0 LLM calls."""

from __future__ import annotations

import re

from legal.bm25 import BM25Index
from legal.chunk import Chunk
from legal.tokenize import Stemmer, raw_tokens


def take_topk(ranked: list[tuple[Chunk, float]], k: int) -> list[tuple[Chunk, float]]:
    return ranked[:k]


def budget_tokens(ranked: list[tuple[Chunk, float]], budget: int = 2000) -> list[tuple[Chunk, float]]:
    """Fill up to ~budget cl100k tokens in rank order."""
    import tiktoken

    enc = tiktoken.get_encoding("cl100k_base")
    out: list[tuple[Chunk, float]] = []
    used = 0
    for chunk, score in ranked:
        n = len(enc.encode(chunk.text))
        if out and used + n > budget:
            break
        out.append((chunk, score))
        used += n
        if used >= budget:
            break
    return out or ranked[:1]


def _jaccard(a: str, b: str) -> float:
    left = set(raw_tokens(a))
    right = set(raw_tokens(b))
    if not left or not right:
        return 0.0
    return len(left & right) / len(left | right)


def mmr(
    ranked: list[tuple[Chunk, float]],
    k: int = 64,
    lam: float = 0.7,
    dedup: float = 0.9,
) -> list[tuple[Chunk, float]]:
    if not ranked:
        return []
    # Cap the candidate pool — full pairwise Jaccard on 100 long chunks is too slow.
    pool = ranked[: min(len(ranked), max(k, 80))]
    token_sets = [set(raw_tokens(chunk.text)) for chunk, _score in pool]
    scores = [score for _chunk, score in pool]
    lo, hi = min(scores), max(scores)
    span = (hi - lo) or 1.0
    remaining = list(range(len(pool)))
    chosen_idx: list[int] = []

    def jacc(i: int, j: int) -> float:
        a, b = token_sets[i], token_sets[j]
        if not a or not b:
            return 0.0
        return len(a & b) / len(a | b)

    while remaining and len(chosen_idx) < k:
        best_i = remaining[0]
        best_val = float("-inf")
        for i in remaining:
            if chosen_idx:
                sims = [jacc(i, j) for j in chosen_idx]
                if max(sims) >= dedup:
                    penalty = 1.0
                else:
                    penalty = max(sims)
            else:
                penalty = 0.0
            value = lam * ((scores[i] - lo) / span) - (1.0 - lam) * penalty
            if value > best_val:
                best_val = value
                best_i = i
        remaining.remove(best_i)
        if chosen_idx and max(jacc(best_i, j) for j in chosen_idx) >= dedup:
            continue
        chosen_idx.append(best_i)
    return [pool[i] for i in chosen_idx]


_SENT_SPLIT = re.compile(r"(?<=[.!?])\s+")


def trim_sentences(
    ranked: list[tuple[Chunk, float]],
    query: str,
    k: int = 64,
    stem: Stemmer | None = None,
) -> list[tuple[Chunk, float]]:
    """Keep the best BM25 sentence inside each chunk; preserve chunk offsets of that sentence."""
    out: list[tuple[Chunk, float]] = []
    for chunk, score in ranked[:k]:
        parts = [p.strip() for p in _SENT_SPLIT.split(chunk.text) if p.strip()]
        if len(parts) <= 1:
            out.append((chunk, score))
            continue
        # Local BM25 over sentences as tiny docs.
        sent_chunks = []
        cursor = 0
        for i, part in enumerate(parts):
            pos = chunk.text.find(part, cursor)
            if pos < 0:
                pos = cursor
            start = chunk.start + pos
            end = start + len(part)
            sent_chunks.append(
                Chunk(
                    chunk_id=f"{chunk.chunk_id}:s{i}",
                    file_path=chunk.file_path,
                    start=start,
                    end=end,
                    text=part,
                    index_text=part,
                )
            )
            cursor = pos + len(part)
        index = BM25Index(sent_chunks, stem or Stemmer("raw", "en"))
        best = index.query(query, 1)
        if best:
            out.append((best[0][0], score))
        else:
            out.append((chunk, score))
    return out
