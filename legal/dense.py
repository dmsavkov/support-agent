"""Dense retrieval via fastembed. Not invoked by the v1a reference gate.

``query_embed`` / ``passage_embed`` apply the model prefix (BGE instruction,
E5 ``query:`` / ``passage:``). Callers pass raw text and do not add a second prefix.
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


class DenseIndex:
    def __init__(self, chunks: list[Chunk], model_key: str, cache_dir: Path) -> None:
        from fastembed import TextEmbedding

        if model_key not in MODELS:
            raise ValueError(f"unknown dense model {model_key!r}")
        self.chunks = list(chunks)
        self.model_key = model_key
        self.model_id = MODELS[model_key]
        cache_dir.mkdir(parents=True, exist_ok=True)
        self._model = TextEmbedding(self.model_id, cache_dir=str(cache_dir))
        texts = [chunk.index_text for chunk in self.chunks]
        vectors = [np.asarray(vec, dtype=np.float64) for vec in self._model.passage_embed(texts)]
        self._matrix = _normalize(np.stack(vectors)) if vectors else np.zeros((0, 1))

    def query(self, text: str, k: int) -> list[tuple[Chunk, float]]:
        if not self.chunks or k <= 0:
            return []
        query = np.asarray(next(iter(self._model.query_embed([text]))), dtype=np.float64)
        query = _normalize(query.reshape(1, -1))[0]
        scores = self._matrix @ query
        k = min(k, len(self.chunks))
        order = np.argsort(-scores, kind="stable")[:k]
        return [(self.chunks[int(i)], float(scores[int(i)])) for i in order]


def _normalize(matrix: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    return matrix / norms
