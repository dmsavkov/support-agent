"""Dense retrieval via fastembed. Not invoked by the v1a reference gate.

fastembed does not add E5 prefixes. This module adds ``query: `` and ``passage: ``
once. Callers pass raw text.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

from legal.chunk import Chunk

MODELS = {
    "dense-e5": "intfloat/multilingual-e5-large",
    "dense-bge": "BAAI/bge-small-en-v1.5",
    "dense-mpnet": "sentence-transformers/paraphrase-multilingual-mpnet-base-v2",
}

# fastembed's query_embed does not add these. E5 requires them; the others do not.
PREFIXES = {
    "dense-e5": ("query: ", "passage: "),
    "dense-bge": ("", ""),
    "dense-mpnet": ("", ""),
}


def apply_prefix(text: str, prefix: str) -> str:
    """Add a model prefix once. An existing prefix is left alone."""
    if not prefix or text.startswith(prefix):
        return text
    return prefix + text


_MODEL_CACHE: dict[tuple[str, str], object] = {}


def _get_model(model_id: str, cache_dir: Path):
    """Reuse TextEmbedding across DenseIndex builds (routed dense makes many)."""
    from fastembed import TextEmbedding

    key = (model_id, str(cache_dir.resolve()))
    model = _MODEL_CACHE.get(key)
    if model is None:
        cache_dir.mkdir(parents=True, exist_ok=True)
        model = TextEmbedding(model_id, cache_dir=str(cache_dir))
        _MODEL_CACHE[key] = model
    return model


class DenseIndex:
    def __init__(self, chunks: list[Chunk], model_key: str, cache_dir: Path) -> None:
        if model_key not in MODELS:
            raise ValueError(f"unknown dense model {model_key!r}")
        self.chunks = list(chunks)
        self.model_key = model_key
        self.model_id = MODELS[model_key]
        self.query_prefix, self.passage_prefix = PREFIXES[model_key]
        cache_dir.mkdir(parents=True, exist_ok=True)
        self._model = _get_model(self.model_id, cache_dir)
        texts = [apply_prefix(chunk.index_text, self.passage_prefix) for chunk in self.chunks]
        vectors = [np.asarray(vec, dtype=np.float64) for vec in self._model.passage_embed(texts)]
        self._matrix = _normalize(np.stack(vectors)) if vectors else np.zeros((0, 1))

    def query(self, text: str, k: int) -> list[tuple[Chunk, float]]:
        if not self.chunks or k <= 0:
            return []
        query = np.asarray(
            next(iter(self._model.query_embed([apply_prefix(text, self.query_prefix)]))),
            dtype=np.float64,
        )
        query = _normalize(query.reshape(1, -1))[0]
        scores = self._matrix @ query
        k = min(k, len(self.chunks))
        order = np.argsort(-scores, kind="stable")[:k]
        return [(self.chunks[int(i)], float(scores[int(i)])) for i in order]


def _normalize(matrix: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    return matrix / norms
