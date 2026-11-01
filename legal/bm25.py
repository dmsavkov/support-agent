"""bm25s index. k1 1.5, b 0.75, Lucene method (bm25s default)."""

from __future__ import annotations

from legal.chunk import Chunk
from legal.tokenize import Stemmer


class BM25Index:
    def __init__(self, chunks: list[Chunk], stem: Stemmer, method: str = "lucene") -> None:
        import bm25s

        self.chunks = list(chunks)
        self.stem = stem
        tokens = [stem.tokens(chunk.index_text) or [""] for chunk in self.chunks]
        self._bm25 = bm25s.BM25(k1=1.5, b=0.75, method=method)
        self._bm25.index(tokens, show_progress=False)

    def query(self, text: str, k: int) -> list[tuple[Chunk, float]]:
        if not self.chunks or k <= 0:
            return []
        tokens = self.stem.tokens(text)
        if not tokens:
            return []
        k = min(k, len(self.chunks))
        result = self._bm25.retrieve([tokens], k=k, show_progress=False)
        out: list[tuple[Chunk, float]] = []
        for doc_i, score in zip(result.documents[0], result.scores[0], strict=True):
            out.append((self.chunks[int(doc_i)], float(score)))
        return out
