"""Load LegalBench-RAG mini queries and align the Russian copy.

English offsets come from the official benchmark files. Russian spans are
located by searching the passage text. Query ids are the bilingual ids when a
row matches, so English and Russian share them. MAUD and PrivacyQA, which have
no Russian copy, use ``{source}:{index:04d}``.
"""

from __future__ import annotations

import json
import random
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

from legal.corpus import Corpus
from legal.metric import Span
from legal.paths import (
    BI_EN_GOLDEN,
    BI_RU_GOLDEN,
    EN_CORPUS,
    EN_ROOT,
    RU_CORPUS,
    SOURCES,
)


@dataclass
class Query:
    qid: str
    source: str
    text: str
    language: str
    file_path: str
    spans: list[Span]
    short_doc: bool = False
    duplicate: bool = False
    notes: list[str] = field(default_factory=list)


@dataclass
class Loaded:
    queries: dict[str, list[Query]]  # "en" / "ru"
    documents: dict[str, dict[str, str]]  # lang -> file_path -> text
    mini_ids: dict[str, list[str]]
    log: dict


def mini_tests(tests: list[dict], n: int = 194) -> list[dict]:
    """Official mini sample (benchmark.py, SORT_BY_DOCUMENT).

    The key calls ``random.seed`` on the global generator, matching the
    published snippet. Generator state is restored afterwards.
    """
    if len(tests) <= n:
        return list(tests)
    state = random.getstate()
    try:

        def key(test: dict) -> float:
            random.seed(test["snippets"][0]["file_path"])
            return random.random()

        return sorted(tests, key=key)[:n]
    finally:
        random.setstate(state)


def _span_key(snippets: list[dict]) -> tuple:
    return tuple(sorted((snip["file_path"], snip["span"][0], snip["span"][1]) for snip in snippets))


def parse_notes(notes: str) -> tuple:
    body = notes.split("sources=", 1)[1].split("|", 1)[0]
    spans = []
    for part in body.split(";"):
        part = part.strip()
        if not part:
            continue
        path, rng = part.rsplit("@", 1)
        start_s, end_s = rng.split("-")
        spans.append((path.strip(), int(start_s), int(end_s)))
    return tuple(sorted(spans))


def _read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _load_benchmarks() -> dict[str, list[dict]]:
    out = {}
    for source in SOURCES:
        path = EN_ROOT / "benchmarks" / f"{source}.json"
        out[source] = json.loads(path.read_text(encoding="utf-8"))["tests"]
    return out


def _assign_ids(benchmarks: dict[str, list[dict]], bilingual: list[dict]) -> dict[tuple[str, int], str]:
    by_query: dict[str, list[tuple[str, int, tuple]]] = defaultdict(list)
    for source, tests in benchmarks.items():
        for index, test in enumerate(tests):
            by_query[test["query"]].append((source, index, _span_key(test["snippets"])))
    assigned: dict[tuple[str, int], str] = {}
    used: set[tuple[str, int]] = set()
    for row in bilingual:
        key = parse_notes(row["notes"])
        hits = [hit for hit in by_query[row["query"]] if (hit[0], hit[1]) not in used]
        exact = [hit for hit in hits if hit[2] == key]
        if len(exact) == 1:
            chosen = exact[0]
        else:
            ranked = sorted(hits, key=lambda hit: len(set(hit[2]) & set(key)), reverse=True)
            if not ranked or len(set(ranked[0][2]) & set(key)) == 0:
                raise ValueError(f"no official test for {row['id']}")
            if len(ranked) > 1 and len(set(ranked[0][2]) & set(key)) == len(set(ranked[1][2]) & set(key)):
                raise ValueError(f"ambiguous official test for {row['id']}")
            chosen = ranked[0]
        assigned[(chosen[0], chosen[1])] = row["id"]
        used.add((chosen[0], chosen[1]))
    for source, tests in benchmarks.items():
        for index, _test in enumerate(tests):
            assigned.setdefault((source, index), f"{source}:{index:04d}")
    return assigned


def _find_all(haystack: str, needle: str) -> list[int]:
    if not needle:
        return []
    found = []
    start = 0
    while True:
        index = haystack.find(needle, start)
        if index < 0:
            break
        found.append(index)
        start = index + 1
    return found


def _choose(starts: list[int], en_start: int, en_len: int, ru_len: int) -> int:
    if len(starts) == 1:
        return starts[0]
    en_rel = en_start / en_len if en_len else 0.0
    return min(starts, key=lambda pos: (abs((pos / ru_len if ru_len else 0.0) - en_rel), pos))


def _doc_title(file_path: str) -> str:
    return Path(file_path).name


def load() -> Loaded:
    benchmarks = _load_benchmarks()
    bi_en = _read_jsonl(BI_EN_GOLDEN)
    bi_ru = _read_jsonl(BI_RU_GOLDEN)
    if len(bi_en) != len(bi_ru):
        raise ValueError("EN and RU golden files differ in length")
    ids = _assign_ids(benchmarks, bi_en)
    by_id_en = {}
    for row_en, row_ru in zip(bi_en, bi_ru, strict=True):
        if row_en["id"] != row_ru["id"]:
            raise ValueError("EN/RU golden ids diverged")
        by_id_en[row_en["id"]] = (row_en, row_ru)

    en_corpus = Corpus(EN_CORPUS)
    ru_corpus = Corpus(RU_CORPUS)
    paired_paths = {
        test["snippets"][0]["file_path"]
        for source in ("cuad", "contractnli")
        for test in benchmarks[source]
    }
    short_docs: set[str] = set()
    for rel in sorted(paired_paths):
        en_len = len(en_corpus.read(rel))
        ru_rel = ru_corpus.resolve(rel).relative_to(RU_CORPUS).as_posix()
        ru_len = len(ru_corpus.read(rel))
        if ru_len < en_len:
            short_docs.add(ru_rel)
    en_queries: list[Query] = []
    ru_queries: list[Query] = []
    en_docs: dict[str, str] = {}
    ru_docs: dict[str, str] = {}
    mini_ids: dict[str, list[str]] = {}
    span_mismatch = 0
    ru_missing = 0
    ru_passages = 0
    ru_found = 0
    duplicate_passages = 0
    path_rules = {"exact": 0, "resolved": 0}

    for source in SOURCES:
        chosen = mini_tests(benchmarks[source])
        # Map chosen tests back to full-file indexes via identity of the dict.
        index_of = {id(test): index for index, test in enumerate(benchmarks[source])}
        source_ids = []
        for test in chosen:
            index = index_of[id(test)]
            qid = ids[(source, index)]
            source_ids.append(qid)
            file_path = test["snippets"][0]["file_path"]
            if any(snip["file_path"] != file_path for snip in test["snippets"]):
                raise ValueError(f"{qid} has gold in more than one document")
            if file_path not in en_docs:
                en_docs[file_path] = en_corpus.read(file_path)
            text = en_docs[file_path]
            spans = []
            for snip in test["snippets"]:
                start, end = snip["span"]
                piece = text[start:end]
                if piece != snip["answer"]:
                    span_mismatch += 1
                spans.append(Span(file_path, start, end, snip["answer"]))
            en_queries.append(
                Query(qid=qid, source=source, text=test["query"], language="en", file_path=file_path, spans=spans)
            )
            pair = by_id_en.get(qid)
            if pair is None:
                continue
            row_en, row_ru = pair
            ru_rel = ru_corpus.resolve(file_path).relative_to(RU_CORPUS).as_posix()
            if ru_rel == file_path:
                path_rules["exact"] += 1
            else:
                path_rules["resolved"] += 1
            if ru_rel not in ru_docs:
                ru_docs[ru_rel] = ru_corpus.read(file_path)
                en_len = len(en_docs[file_path])
                if len(ru_docs[ru_rel]) < en_len:
                    short_docs.add(ru_rel)
            ru_text = ru_docs[ru_rel]
            en_by_answer = {snip["answer"]: snip["span"][0] for snip in test["snippets"]}
            ru_spans = []
            dup = False
            notes = []
            en_passages = row_en["relevant_passages"]
            for index, passage in enumerate(row_ru["relevant_passages"]):
                ru_passages += 1
                needle = passage["text"]
                starts = _find_all(ru_text, needle)
                if not starts:
                    ru_missing += 1
                    notes.append("missing")
                    continue
                ru_found += 1
                en_text = en_passages[index]["text"] if index < len(en_passages) else ""
                en_start = en_by_answer.get(en_text)
                if en_start is None:
                    located = en_docs[file_path].find(en_text) if en_text else -1
                    en_start = located if located >= 0 else spans[0].start
                chosen_start = _choose(starts, en_start, len(en_docs[file_path]), len(ru_text))
                if len(starts) > 1:
                    dup = True
                    duplicate_passages += 1
                    notes.append(f"duplicate {len(starts)} -> {chosen_start}")
                ru_spans.append(Span(ru_rel, chosen_start, chosen_start + len(needle), needle))
            ru_queries.append(
                Query(
                    qid=qid,
                    source=source,
                    text=row_ru["query"],
                    language="ru",
                    file_path=ru_rel,
                    spans=ru_spans,
                    short_doc=ru_rel in short_docs,
                    duplicate=dup,
                    notes=notes,
                )
            )
        mini_ids[source] = source_ids

    # Short-doc flag uses the paired document, including docs already stored.
    for query in ru_queries:
        query.short_doc = query.file_path in short_docs

    log = {
        "span_mismatches": span_mismatch,
        "ru_passages": ru_passages,
        "ru_found": ru_found,
        "ru_missing": ru_missing,
        "duplicate_passages": duplicate_passages,
        "short_docs": sorted(short_docs),
        "short_doc_count": len(short_docs),
        "path_rules": path_rules,
        "mini_counts": {source: len(ids_) for source, ids_ in mini_ids.items()},
        "ru_query_count": len(ru_queries),
    }
    return Loaded(
        queries={"en": en_queries, "ru": ru_queries},
        documents={"en": en_docs, "ru": ru_docs},
        mini_ids=mini_ids,
        log=log,
    )
