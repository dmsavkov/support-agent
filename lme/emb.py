"""Embedding backends: hash256 stand-in and fastembed bge-small (cached under cache/emb/)."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

import numpy as np

_TOKEN = re.compile(r"[a-z0-9]+", re.I)

DENSE_MODEL = "BAAI/bge-small-en-v1.5"
DENSE_DIM = 384
HASH_DIM = 256
QUERY_PREFIX = "Represent this sentence for searching relevant passages: "


def tokenize(text: str) -> list[str]:
    return [tok.lower() for tok in _TOKEN.findall(text or "")]


def hash_embed(text: str, dim: int = HASH_DIM) -> np.ndarray:
    vec = np.zeros(dim, dtype=np.float64)
    for tok in tokenize(text):
        digest = hashlib.sha1(tok.encode("utf-8")).digest()
        idx = int.from_bytes(digest[:4], "little") % dim
        sign = 1.0 if digest[4] % 2 == 0 else -1.0
        vec[idx] += sign
    norm = np.linalg.norm(vec)
    if norm > 0:
        vec /= norm
    return vec


def _emb_cache_key(model_id: str, prefix: str, text: str) -> str:
    blob = f"{model_id}|{prefix}|{text}".encode("utf-8")
    return hashlib.sha1(blob).hexdigest()


class HashEmbedder:
    """Stand-in dense encoder. Label: dense=hash256."""

    name = "hash256"
    dim = HASH_DIM
    model_id = "hash256"

    def encode_passages(self, texts: list[str]) -> np.ndarray:
        if not texts:
            return np.zeros((0, self.dim))
        return np.stack([hash_embed(t, self.dim) for t in texts])

    def encode_query(self, text: str) -> np.ndarray:
        return hash_embed(text, self.dim)


class FastembedEmbedder:
    """BAAI/bge-small-en-v1.5 via fastembed. Vectors cached under cache/emb/."""

    name = "fastembed"
    dim = DENSE_DIM
    model_id = DENSE_MODEL

    def __init__(self, *, cache_models: Path, cache_emb: Path) -> None:
        self.cache_models = cache_models
        self.cache_emb = cache_emb
        self.cache_emb.mkdir(parents=True, exist_ok=True)
        self.cache_models.mkdir(parents=True, exist_ok=True)
        self._enc = None

    def _encoder(self):
        if self._enc is None:
            from fastembed import TextEmbedding

            self._enc = TextEmbedding(self.model_id, cache_dir=str(self.cache_models))
        return self._enc

    def _load_or_embed(self, texts: list[str], *, prefix: str, kind: str) -> np.ndarray:
        out: list[np.ndarray] = []
        missing_idx: list[int] = []
        missing_texts: list[str] = []
        for i, text in enumerate(texts):
            path = self.cache_emb / f"{_emb_cache_key(self.model_id, prefix, text)}.npy"
            if path.exists():
                out.append(np.load(path))
            else:
                out.append(None)  # type: ignore[arg-type]
                missing_idx.append(i)
                missing_texts.append(text)
        if missing_texts:
            enc = self._encoder()
            if kind == "query":
                # Prefer query_embed; fall back to passage_embed with manual prefix.
                try:
                    vecs = list(enc.query_embed(missing_texts))
                except Exception:
                    prefixed = [prefix + t for t in missing_texts]
                    vecs = list(enc.passage_embed(prefixed, batch_size=64))
            else:
                vecs = list(enc.passage_embed(missing_texts, batch_size=64))
            for j, vec in enumerate(vecs):
                arr = np.asarray(vec, dtype=np.float64)
                norm = np.linalg.norm(arr)
                if norm > 0:
                    arr = arr / norm
                i = missing_idx[j]
                path = self.cache_emb / f"{_emb_cache_key(self.model_id, prefix, texts[i])}.npy"
                np.save(path, arr)
                out[i] = arr
        return np.stack(out) if out else np.zeros((0, self.dim))

    def encode_passages(self, texts: list[str]) -> np.ndarray:
        return self._load_or_embed(texts, prefix="", kind="passage")

    def encode_query(self, text: str) -> np.ndarray:
        return self._load_or_embed([text], prefix=QUERY_PREFIX, kind="query")[0]


def make_embedder(backend: str, *, root: Path | None = None) -> HashEmbedder | FastembedEmbedder:
    backend = (backend or "hash256").lower()
    if backend in {"hash256", "hash", "standin"}:
        return HashEmbedder()
    if backend in {"fastembed", "bge", "real"}:
        root = root or Path(".")
        return FastembedEmbedder(
            cache_models=root / "cache" / "models",
            cache_emb=root / "cache" / "emb",
        )
    raise ValueError(f"unknown dense_backend={backend!r}")


class CrossEncoderReranker:
    """Xenova/ms-marco-MiniLM-L-6-v2 via fastembed TextCrossEncoder."""

    name = "crossencoder"
    model_id = "Xenova/ms-marco-MiniLM-L-6-v2"

    def __init__(self, *, cache_models: Path) -> None:
        self.cache_models = cache_models
        self.cache_models.mkdir(parents=True, exist_ok=True)
        self._ce = None

    def _model(self):
        if self._ce is None:
            from fastembed.rerank.cross_encoder import TextCrossEncoder

            self._ce = TextCrossEncoder(self.model_id, cache_dir=str(self.cache_models))
        return self._ce

    def score(self, query: str, values: list[str]) -> np.ndarray:
        if not values:
            return np.zeros(0)
        ce = self._model()
        return np.asarray(list(ce.rerank(query, values, batch_size=32)), dtype=np.float64)


def make_reranker(backend: str, *, root: Path | None = None):
    backend = (backend or "overlap").lower()
    if backend in {"overlap", "standin"}:
        return None  # caller uses overlap_rerank
    if backend in {"crossencoder", "ce", "real", "fastembed"}:
        root = root or Path(".")
        return CrossEncoderReranker(cache_models=root / "cache" / "models")
    raise ValueError(f"unknown rerank_backend={backend!r}")
