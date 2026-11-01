"""Score D3 and D4 on one split. Each language's mini corpus is embedded once."""

from __future__ import annotations

import json
from collections import defaultdict

import numpy as np

from legal.arms import ARMS
from legal.bm25 import BM25Index
from legal.dense import apply_prefix
from legal.paths import CHECKS, REPO, RESULTS, RU_SOURCES, SOURCES
from legal.pipeline import build_chunks, score_query
from legal.report import markdown_table, summarize
from legal.splits import read_ids, read_mini, ru_ids
from legal.tokenize import Stemmer
from lme.retrieve import rrf


def _chunks(documents: dict[str, str]) -> list:
    ordered = {path: documents[path] for path in sorted(documents)}
    return build_chunks(ordered, ARMS["D3-e5"])


def _embed(chunks, model, cache) -> np.ndarray:
    path = cache / f"e5-n{len(chunks)}.npy"
    ids_path = cache / f"e5-n{len(chunks)}.ids.json"
    ids = [chunk.chunk_id for chunk in chunks]
    if path.is_file() and ids_path.is_file() and json.loads(ids_path.read_text(encoding="utf-8")) == ids:
        print(f"reusing {path}", flush=True)
        return np.load(path)
    matrix = np.lib.format.open_memmap(path, mode="w+", dtype=np.float32, shape=(len(chunks), 1024))
    for start in range(0, len(chunks), 64):
        group = chunks[start : start + 64]
        texts = [apply_prefix(chunk.index_text, "passage: ") for chunk in group]
        vectors = [np.asarray(vec, dtype=np.float32) for vec in model.passage_embed(texts)]
        matrix[start : start + len(vectors)] = np.stack(vectors)
        matrix.flush()
        print(f"embedded {start + len(vectors)}/{len(chunks)}", flush=True)
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    matrix[:] = matrix / norms
    matrix.flush()
    ids_path.write_text(json.dumps(ids), encoding="utf-8")
    return np.load(path)


def _query_vectors(model, queries) -> np.ndarray:
    texts = [apply_prefix(query.text, "query: ") for query in queries]
    rows = [np.asarray(vec, dtype=np.float32) for vec in model.query_embed(texts)]
    matrix = np.stack(rows)
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    return matrix / norms


def _topk(scores: np.ndarray, k: int = 64) -> list[int]:
    k = min(k, int(scores.shape[0]))
    if k <= 0:
        return []
    if k == scores.shape[0]:
        order = np.argsort(-scores, kind="stable")
    else:
        picked = np.argpartition(-scores, k - 1)[:k]
        order = picked[np.argsort(-scores[picked], kind="stable")]
    return [int(i) for i in order]


def _annotate(queries, chunks, orders: list[list[int]]) -> list[dict]:
    grouped: dict[str, list] = defaultdict(list)
    for chunk in chunks:
        grouped[chunk.file_path].append(chunk)
    rows = []
    for query, order in zip(queries, orders, strict=True):
        ranked = [(chunks[index], 0.0) for index in order]
        row = score_query(query, ranked, grouped.get(query.file_path, []))
        row["short_doc"] = query.short_doc
        row["language"] = query.language
        rows.append(row)
    return rows


def _dense_order(matrix: np.ndarray, qvec: np.ndarray, indexes: list[int] | None) -> list[int]:
    if indexes is None:
        return _topk(matrix @ qvec)
    sub = matrix[indexes]
    local = _topk(sub @ qvec)
    return [indexes[i] for i in local]


def _rrf_order(chunks, matrix, qvec, query_text: str, lexical: BM25Index, indexes: list[int] | None) -> list[int]:
    pool = chunks if indexes is None else [chunks[i] for i in indexes]
    dense_ids = [chunks[i].chunk_id for i in _dense_order(matrix, qvec, indexes)]
    bm_ids = [chunk.chunk_id for chunk, _score in lexical.query(query_text, 64)]
    pos = {chunk.chunk_id: (i if indexes is None else indexes[i]) for i, chunk in enumerate(pool)}
    fused = [chunk_id for chunk_id, _score in rrf([bm_ids, dense_ids], k=60)]
    return [pos[chunk_id] for chunk_id in fused if chunk_id in pos][:64]


def score_language(lang: str, loaded, model, split: str) -> dict:
    from legal.run import _stamp, _tag, _write_run

    chunks = _chunks(loaded.documents[lang])
    cache = REPO / "cache" / "legal" / "emb"
    cache.mkdir(parents=True, exist_ok=True)
    print(f"{lang} chunks {len(chunks)}", flush=True)
    matrix = _embed(chunks, model, cache)
    wanted = set(read_ids(split))
    if lang == "ru":
        wanted = set(ru_ids(sorted(wanted), read_mini()))
    queries = [query for query in loaded.queries[lang] if query.qid in wanted]
    qvecs = _query_vectors(model, queries)
    file_source = {query.file_path: query.source for query in loaded.queries[lang]}
    source_idx: dict[str, list[int]] = defaultdict(list)
    for index, chunk in enumerate(chunks):
        source = file_source.get(chunk.file_path)
        if source is not None:
            source_idx[source].append(index)
    stem = Stemmer("snowball", lang)
    sources = RU_SOURCES if lang == "ru" else SOURCES
    out = {}
    for arm in ("D3-e5", "D4-rrf"):
        per_rows: list[dict] = []
        for source in sources:
            indexes = source_idx.get(source, [])
            chosen = [query for query in queries if query.source == source]
            if not indexes or not chosen:
                continue
            q_rows = [i for i, query in enumerate(queries) if query.source == source]
            orders = []
            lexical = BM25Index([chunks[i] for i in indexes], stem) if arm == "D4-rrf" else None
            for row_i, query in zip(q_rows, chosen, strict=True):
                if arm == "D3-e5":
                    orders.append(_dense_order(matrix, qvecs[row_i], indexes))
                else:
                    orders.append(_rrf_order(chunks, matrix, qvecs[row_i], query.text, lexical, indexes))
            per_rows.extend(_annotate(chosen, chunks, orders))
        shared_orders = []
        shared_lexical = BM25Index(chunks, stem) if arm == "D4-rrf" else None
        for row_i, query in enumerate(queries):
            if arm == "D3-e5":
                shared_orders.append(_dense_order(matrix, qvecs[row_i], None))
            else:
                shared_orders.append(_rrf_order(chunks, matrix, qvecs[row_i], query.text, shared_lexical, None))
        shared_rows = _annotate(queries, chunks, shared_orders)
        summary = summarize(per_rows, drop_short=(lang == "ru"))
        summary["all"] = summarize(shared_rows, drop_short=(lang == "ru"))["all"]
        folder = RESULTS / arm / lang / split / _stamp()
        payload = {"arm": arm, "split": split, "language": lang, "llm_calls": 0, "summary": summary}
        _write_run(folder, payload, _tag(per_rows, "source", arm) + _tag(shared_rows, "all", arm))
        out[arm] = summary
        print(markdown_table(f"{arm} {lang} {split}", summary), flush=True)
    return out


def main(split: str = "val80") -> int:
    from fastembed import TextEmbedding
    from legal.load import load

    loaded = load()
    cache = REPO / "cache" / "legal" / "emb"
    model = TextEmbedding("intfloat/multilingual-e5-large", cache_dir=str(cache))
    store = {}
    lines = [
        "# D3 / D4",
        "",
        "Same val80 queries as the BM25 wave. One E5 embedding of each language's mini corpus.",
        "",
        "| Arm | Lang | privacy | contractnli | maud | cuad | all |",
        "|---|---|---|---|---|---|---|",
    ]
    for lang in ("en", "ru"):
        scored = score_language(lang, loaded, model, split)
        for arm, summary in scored.items():
            store[f"{lang}:{arm}"] = summary

            def cell(source: str, summary=summary) -> str:
                row = summary.get(source)
                return "" if row is None else f"{row['recall_at_64']:.1f}"

            lines.append(
                f"| {arm} | {lang} | {cell('privacy_qa')} | {cell('contractnli')} | {cell('maud')} | {cell('cuad')} | {cell('all')} |"
            )
    text = "\n".join(lines) + "\n"
    CHECKS.mkdir(parents=True, exist_ok=True)
    (CHECKS / "dense.md").write_text(text, encoding="utf-8")
    (CHECKS / "dense.json").write_text(json.dumps(store, indent=2) + "\n", encoding="utf-8")
    print(text)
    return 0
