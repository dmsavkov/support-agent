"""D5 cross-encoder rerank via fastembed ONNX MiniLM. 0 LLM calls."""

from __future__ import annotations

from pathlib import Path

from legal.chunk import Chunk

_MODEL = "Xenova/ms-marco-MiniLM-L-6-v2"
_ENCODER = None


def _encoder(cache: Path):
    global _ENCODER
    if _ENCODER is None:
        from fastembed.rerank.cross_encoder import TextCrossEncoder

        cache.mkdir(parents=True, exist_ok=True)
        _ENCODER = TextCrossEncoder(model_name=_MODEL, cache_dir=str(cache))
    return _ENCODER


def rerank_minilm(
    query: str,
    ranked: list[tuple[Chunk, float]],
    cache: Path,
    candidates: int = 100,
    keep: int = 64,
) -> list[tuple[Chunk, float]]:
    """Rerank the first `candidates` hits; return the top `keep`.

    Default candidates ≥ keep so the top-k *set* can change (not only order).
    """
    if not ranked:
        return []
    head = ranked[:candidates]
    docs = [chunk.text[:2000] for chunk, _score in head]
    encoder = _encoder(cache)
    scores = list(encoder.rerank(query, docs))
    scored = [(head[i][0], float(scores[i])) for i in range(len(head))]
    scored.sort(key=lambda pair: (-pair[1], pair[0].chunk_id))
    if candidates >= keep:
        return scored[:keep]
    tail = ranked[candidates:]
    return (scored + tail)[:keep]
