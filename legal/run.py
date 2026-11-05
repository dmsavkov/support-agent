"""Score one arm, or the reference gate. v1a makes no LLM calls."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from legal.arms import ARMS
from legal.bm25 import BM25Index
from legal.expected import EN_RECALL_64, RU_RAW_RECALL_64, RU_STEM_RECALL_64, within
from legal.load import load
from legal.paths import CHECKS, RESULTS, RU_SOURCES, SOURCES, data_present
from legal.pipeline import build_chunks, run_arm
from legal.report import markdown_table, summarize
from legal.splits import read_ids, read_mini, ru_ids
from legal.tokenize import Stemmer



# Splits that must share the val80 document index (P4 / hardsets proposal).
VAL80_CORPUS_SPLITS = {"legal-hard40", "legal-route-miss9", "hard40", "route-miss9"}


def _corpus_ids_for(split: str) -> list[str] | None:
    if split in VAL80_CORPUS_SPLITS:
        return read_ids("val80")
    return None


def _stamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")


def _docs_for(queries, documents: dict[str, str]) -> dict[str, str]:
    paths = {query.file_path for query in queries}
    missing = paths - set(documents)
    if missing:
        raise KeyError(f"missing documents: {sorted(missing)[:3]}")
    return {path: documents[path] for path in paths}


def _by_source(queries, sources):
    return {source: [query for query in queries if query.source == source] for source in sources}


def _select(queries, ids: list[str] | None):
    if ids is None:
        return list(queries)
    wanted = set(ids)
    return [query for query in queries if query.qid in wanted]


def _tag(rows: list[dict], index: str, arm: str) -> list[dict]:
    for row in rows:
        row["index"] = index
        row["arm"] = arm
    return rows


def _write_run(folder: Path, payload: dict, rows: list[dict]) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "metrics.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    with (folder / "predictions.jsonl").open("w", encoding="utf-8") as handle:
        for row in rows:
            slim = {
                "qid": row["qid"],
                "source": row["source"],
                "language": row["language"],
                "index": row.get("index", ""),
                "arm": row.get("arm", ""),
                "short_doc": row["short_doc"],
                "failure": row["failure"]["class"],
                "fc8": row["failure"]["fc8_short_doc"],
                "fc9": row["failure"]["fc9_buried"],
                "k": {
                    key: {
                        "recall": row["k"][key]["recall"],
                        "precision": row["k"][key]["precision"],
                        "fully_covered": row["k"][key]["fully_covered"],
                        "tokens": row["k"][key]["tokens"],
                    }
                    for key in row["k"]
                },
            }
            handle.write(json.dumps(slim) + "\n")


def score_sources(
    arm: str,
    queries,
    documents,
    lang: str,
    sources,
    split_ids: list[str] | None,
    *,
    corpus_ids: list[str] | None = None,
) -> tuple[dict, list[dict]]:
    """Index corpus docs per source. Score only the split's queries.

    When corpus_ids is set (e.g. val80 for legal-hard40), the index uses those
    documents rather than the full mini or the scored subset alone.
    """
    grouped = _by_source(queries, sources)
    corpus_set = set(corpus_ids) if corpus_ids is not None else None
    rows = []
    summary = {}
    chunk_count = 0
    for source in sources:
        source_queries = grouped[source]
        if corpus_set is not None:
            corpus_queries = [query for query in source_queries if query.qid in corpus_set]
        else:
            corpus_queries = source_queries
        docs = _docs_for(corpus_queries, documents)
        scored = _select(source_queries, split_ids)
        if not scored:
            continue
        print(f"scoring {arm} {lang} {source} n={len(scored)} docs={len(docs)}", flush=True)
        result = run_arm(arm, scored, docs, lang)
        chunk_count += result["n_chunks"]
        rows.extend(result["rows"])
        full = summarize(result["rows"])
        headline = summarize(result["rows"], drop_short=True) if lang == "ru" else full
        block = dict(headline[source])
        block["unfiltered_n"] = full[source]["n"]
        block["unfiltered_recall_at_64"] = full[source]["recall_at_64"]
        summary[source] = block
    return {"n_chunks": chunk_count, "by_source": summary, "llm_calls": 0}, rows


def score_all(
    arm: str,
    queries,
    documents,
    lang: str,
    split_ids: list[str] | None,
    *,
    corpus_ids: list[str] | None = None,
) -> tuple[dict, list[dict]]:
    # P4: hard40 / route-miss9 index the val80 document set, not the scored subset.
    if corpus_ids is not None:
        corpus_queries = _select(queries, corpus_ids)
    else:
        corpus_queries = list(queries)
    docs = _docs_for(corpus_queries, documents)
    scored = _select(queries, split_ids)
    print(
        f"scoring {arm} {lang} all n={len(scored)} docs={len(docs)}"
        + (f" corpus={len(corpus_ids)}" if corpus_ids is not None else ""),
        flush=True,
    )
    result = run_arm(arm, scored, docs, lang)
    full = summarize(result["rows"])
    headline = summarize(result["rows"], drop_short=True) if lang == "ru" else full
    if "all" in headline:
        headline["all"]["unfiltered_n"] = full["all"]["n"]
        headline["all"]["unfiltered_recall_at_64"] = full["all"]["recall_at_64"]
    return {"n_chunks": result["n_chunks"], "summary": headline, "llm_calls": 0}, result["rows"]


def _misses(summary: dict, expected: dict[str, float]) -> list[str]:
    bad = []
    for name, target in expected.items():
        if name not in summary:
            bad.append(f"{name} missing")
            continue
        actual = summary[name]["recall_at_64"]
        if not within(actual, target):
            bad.append(f"{name} {actual:.2f} vs {target:.1f}")
    return bad


def diagnose_contractnli(loaded) -> dict:
    """One-source probe. Does not change the reference definition."""
    import bm25s

    queries = [query for query in loaded.queries["en"] if query.source == "contractnli"]
    docs = _docs_for(queries, loaded.documents["en"])
    chunks = build_chunks(docs, ARMS["reference"])
    variants = {}

    def score(index) -> float:
        recalls = []
        for query in queries:
            ranked = [chunk for chunk, _score in index.query(query.text, 64)]
            from legal.metric import Span, char_scores

            retrieved = [Span(chunk.file_path, chunk.start, chunk.end) for chunk in ranked]
            recalls.append(char_scores(query.spans, retrieved)["recall"])
        return round(100 * sum(recalls) / len(recalls), 4)

    stem = Stemmer("snowball", "en")
    variants["lucene_word"] = score(BM25Index(chunks, stem, method="lucene"))
    variants["robertson_word"] = score(BM25Index(chunks, stem, method="robertson"))

    class _Snow:
        def __init__(self) -> None:
            import snowballstemmer

            self.engine = snowballstemmer.stemmer("english")

        def stemWords(self, words):
            return self.engine.stemWords(list(words))

    tokenized = bm25s.tokenize(
        [chunk.index_text for chunk in chunks],
        stopwords="english",
        stemmer=_Snow(),
        return_ids=False,
        show_progress=False,
    )
    retriever = bm25s.BM25(k1=1.5, b=0.75, method="lucene")
    retriever.index(tokenized, show_progress=False)
    query_tokens = bm25s.tokenize(
        [query.text for query in queries],
        stopwords="english",
        stemmer=_Snow(),
        return_ids=False,
        show_progress=False,
    )
    result = retriever.retrieve(query_tokens, k=64, show_progress=False)
    from legal.metric import Span, char_scores

    recalls = []
    for row, query in zip(result.documents, queries, strict=True):
        retrieved = []
        for doc_i in row:
            chunk = chunks[int(doc_i)]
            retrieved.append(Span(chunk.file_path, chunk.start, chunk.end))
        recalls.append(char_scores(query.spans, retrieved)["recall"])
    variants["bm25s_tokenize_stopwords"] = round(100 * sum(recalls) / len(recalls), 4)
    variants["expected_contractnli"] = EN_RECALL_64["contractnli"]
    return variants


def gate() -> int:
    if not data_present():
        print("data/legal is missing", file=sys.stderr)
        return 1
    loaded = load()
    en_summary_parts, en_rows = score_sources(
        "reference", loaded.queries["en"], loaded.documents["en"], "en", SOURCES, None
    )
    en_all, en_all_rows = score_all("reference", loaded.queries["en"], loaded.documents["en"], "en", None)
    en_summary = dict(en_summary_parts["by_source"])
    en_summary["all"] = en_all["summary"]["all"]
    ru_summary_parts, ru_rows = score_sources(
        "reference", loaded.queries["ru"], loaded.documents["ru"], "ru", RU_SOURCES, None
    )
    ru_raw_parts, ru_raw_rows = score_sources(
        "D2-raw", loaded.queries["ru"], loaded.documents["ru"], "ru", RU_SOURCES, None
    )
    ru_summary = ru_summary_parts["by_source"]
    ru_raw = ru_raw_parts["by_source"]
    misses = []
    misses += [f"en {item}" for item in _misses(en_summary, EN_RECALL_64)]
    misses += [f"ru stem {item}" for item in _misses(ru_summary, RU_STEM_RECALL_64)]
    misses += [f"ru raw {item}" for item in _misses(ru_raw, RU_RAW_RECALL_64)]
    for name, row in en_summary.items():
        if row["precision_at_64"] > 5:
            misses.append(f"en {name} precision {row['precision_at_64']:.2f} > 5")
    diagnosis = diagnose_contractnli(loaded) if misses else None
    stamp = _stamp()
    folder = RESULTS / "gate" / stamp
    payload = {
        "arm": "reference",
        "split": "mini",
        "llm_calls": 0,
        "en": en_summary,
        "ru_stem": ru_summary,
        "ru_raw": ru_raw,
        "misses": misses,
        "diagnosis": diagnosis,
        "pass": not misses,
    }
    _write_run(
        folder,
        payload,
        _tag(en_rows, "source", "reference")
        + _tag(en_all_rows, "all", "reference")
        + _tag(ru_rows, "source", "reference")
        + _tag(ru_raw_rows, "source", "D2-raw"),
    )
    text = "\n".join(
        [
            markdown_table("EN reference", en_summary, EN_RECALL_64),
            markdown_table("RU Snowball, short docs excluded", ru_summary, RU_STEM_RECALL_64),
            markdown_table("RU raw, short docs excluded", ru_raw, RU_RAW_RECALL_64),
            "",
            "misses: " + (", ".join(misses) if misses else "none"),
            "",
        ]
    )
    (folder / "summary.md").write_text(text, encoding="utf-8")
    CHECKS.mkdir(parents=True, exist_ok=True)
    (CHECKS / "gate.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (CHECKS / "gate.md").write_text(text, encoding="utf-8")
    print(text)
    print(f"wrote {folder}")
    return 0 if not misses else 2


def arm_main(arm: str, split: str, lang: str) -> int:
    spec = ARMS[arm]
    if spec["status"] != "ready":
        print(f"{arm} is {spec['status']}", file=sys.stderr)
        return 1
    if spec["retriever"] != "bm25":
        print(f"{arm} retriever {spec['retriever']} is outside the BM25 wave", file=sys.stderr)
        return 1
    if lang == "ru" and spec["scope"] == "en":
        print(f"{arm} is English-only", file=sys.stderr)
        return 1
    if lang == "en" and spec["scope"] == "ru":
        print(f"{arm} is Russian-only", file=sys.stderr)
        return 1
    loaded = load()
    mini = read_mini()
    ids = None if split == "mini" else read_ids(split)
    if lang == "ru" and ids is not None:
        ids = ru_ids(ids, mini)
    queries = loaded.queries[lang]
    documents = loaded.documents[lang]
    sources = RU_SOURCES if lang == "ru" else SOURCES
    corpus_ids = _corpus_ids_for(split)
    per, rows = score_sources(arm, queries, documents, lang, sources, ids, corpus_ids=corpus_ids)
    shared, shared_rows = score_all(arm, queries, documents, lang, ids, corpus_ids=corpus_ids)
    summary = dict(per["by_source"])
    summary["all"] = shared["summary"]["all"]
    stamp = _stamp()
    folder = RESULTS / arm / lang / split / stamp
    payload = {"arm": arm, "split": split, "language": lang, "llm_calls": 0, "summary": summary}
    # Predictions keep the shared-index rows only. Source aggregates stay in metrics.
    _write_run(folder, payload, _tag(shared_rows, "all", arm))
    text = markdown_table(f"{arm} {lang} {split}", summary, None)
    (folder / "summary.md").write_text(text, encoding="utf-8")
    print(text)
    print(f"wrote {folder}")
    return 0


EN_WAVE = ("reference", "B3-2000", "C1-path", "B1-1000", "B1-2000", "B2-500", "D6-route", "D6-short")
RU_WAVE = EN_WAVE + ("D2-raw", "D2-lemma")
# Cheap lexical arms first; D5 downloads MiniLM; B6 embeds every sentence.
EN_WAVE2 = ("B4-sent", "B5-parent", "E2-template", "F1-xref", "G2-budget", "G3-mmr", "G4-trim", "D5-minilm", "B6-semantic")
RU_WAVE2 = ("B4-sent", "B5-parent", "E2-template", "F1-xref", "G2-budget", "G3-mmr", "G4-trim", "B6-semantic")


def _one(arm: str, split: str, lang: str, loaded) -> dict:
    mini = read_mini()
    ids = None if split == "mini" else read_ids(split)
    if lang == "ru" and ids is not None:
        ids = ru_ids(ids, mini)
    queries = loaded.queries[lang]
    documents = loaded.documents[lang]
    sources = RU_SOURCES if lang == "ru" else SOURCES
    corpus_ids = _corpus_ids_for(split)
    per, rows = score_sources(arm, queries, documents, lang, sources, ids, corpus_ids=corpus_ids)
    shared, shared_rows = score_all(arm, queries, documents, lang, ids, corpus_ids=corpus_ids)
    summary = dict(per["by_source"])
    summary["all"] = shared["summary"]["all"]
    folder = RESULTS / arm / lang / split / _stamp()
    payload = {"arm": arm, "split": split, "language": lang, "llm_calls": 0, "summary": summary}
    _write_run(folder, payload, _tag(shared_rows, "all", arm))
    return summary


def wave(split: str = "val80") -> int:
    """BM25 wave. D3/D4 are not included."""
    if not data_present():
        print("data/legal is missing", file=sys.stderr)
        return 1
    loaded = load()
    lines = [
        "# Wave-1 BM25",
        "",
        "Order: the mini gate's largest English class is FC2 (right document, wrong clause), then FC4. B3 and C1 target FC2. D3/D4 are not in this run.",
        "",
        "| Arm | Lang | privacy | contractnli | maud | cuad | all |",
        "|---|---|---|---|---|---|---|",
    ]
    store = {}
    for lang, names in (("en", EN_WAVE), ("ru", RU_WAVE)):
        for name in names:
            summary = _one(name, split, lang, loaded)
            store[f"{lang}:{name}"] = summary
            def cell(source: str) -> str:
                row = summary.get(source)
                return "" if row is None else f"{row['recall_at_64']:.1f}"
            lines.append(
                f"| {name} | {lang} | {cell('privacy_qa')} | {cell('contractnli')} | {cell('maud')} | {cell('cuad')} | {cell('all')} |"
            )
            print(lines[-1], flush=True)
    text = "\n".join(lines) + "\n"
    CHECKS.mkdir(parents=True, exist_ok=True)
    (CHECKS / "wave1.md").write_text(text, encoding="utf-8")
    (CHECKS / "wave1.json").write_text(json.dumps(store, indent=2) + "\n", encoding="utf-8")
    print(text)
    return 0


def wave2(split: str = "val80") -> int:
    """Wave-2 arms justified by reference class counts. 0 LLM calls."""
    if not data_present():
        print("data/legal is missing", file=sys.stderr)
        return 1
    loaded = load()
    lines = [
        "# Wave-2",
        "",
        "Justified by reference EN shared-index val80 classes: FC4=25, FC2=24, FC5=8, FC6=6, FC9=15, FC3=0.",
        "B5/B6→FC4; D5/E2→FC2; F1→FC5/FC6; B4/G2/G3/G4→FC9. D5 is English-only. 0 LLM calls.",
        "",
        "| Arm | Lang | privacy | contractnli | maud | cuad | all |",
        "|---|---|---|---|---|---|---|",
    ]
    store = {}
    for lang, names in (("en", EN_WAVE2), ("ru", RU_WAVE2)):
        for name in names:
            if ARMS[name]["status"] != "ready":
                continue
            # Skip arms that already have a results folder for this split/lang.
            existing = sorted((RESULTS / name / lang / split).glob("*/metrics.json")) if (RESULTS / name / lang / split).exists() else []
            if existing:
                summary = json.loads(existing[-1].read_text(encoding="utf-8"))["summary"]
                print(f"reuse {name} {lang} {existing[-1].parent}", flush=True)
            else:
                summary = _one(name, split, lang, loaded)
            store[f"{lang}:{name}"] = summary

            def cell(source: str, summary=summary) -> str:
                row = summary.get(source)
                return "" if row is None else f"{row['recall_at_64']:.1f}"

            lines.append(
                f"| {name} | {lang} | {cell('privacy_qa')} | {cell('contractnli')} | {cell('maud')} | {cell('cuad')} | {cell('all')} |"
            )
            print(lines[-1], flush=True)
    text = "\n".join(lines) + "\n"
    CHECKS.mkdir(parents=True, exist_ok=True)
    (CHECKS / "wave2.md").write_text(text, encoding="utf-8")
    (CHECKS / "wave2.json").write_text(json.dumps(store, indent=2) + "\n", encoding="utf-8")
    print(text)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--gate", action="store_true")
    parser.add_argument("--wave", action="store_true")
    parser.add_argument("--wave2", action="store_true")
    parser.add_argument("--dense", action="store_true")
    parser.add_argument("--arm", default="reference")
    parser.add_argument("--split", default="val80")
    parser.add_argument("--lang", default="en", choices=("en", "ru"))
    args = parser.parse_args(argv)
    if args.gate:
        return gate()
    if args.wave:
        return wave(args.split)
    if args.wave2:
        return wave2(args.split)
    if args.dense:
        from legal.dense_wave import main as dense_main

        return dense_main(args.split)
    return arm_main(args.arm, args.split, args.lang)


if __name__ == "__main__":
    raise SystemExit(main())
