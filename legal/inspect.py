"""Side-by-side gold vs retrieved chunks for a small split. No LLM calls."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from legal.arms import ARMS
from legal.load import load
from legal.metric import Span, char_scores
from legal.paths import CHECKS, RESULTS, RU_SOURCES, SOURCES, data_present
from legal.pipeline import build_chunks, retrieve
from legal.run import _docs_for, _select, _stamp, _tag, _write_run, score_all, score_sources
from legal.splits import read_ids, read_mini, ru_ids

TOP_SHOW = 4
WIN_RECALL = 0.95


def _clip(text: str, n: int = 220) -> str:
    text = " ".join(text.split())
    if len(text) <= n:
        return text
    return text[: n - 1] + "…"


def _why(row: dict, gold: list[Span], top: list) -> str:
    label = row["failure"]["class"]
    recall = row["k"]["64"]["recall"]
    if recall >= WIN_RECALL:
        return f"win: recall {recall:.2f}, class {label}"
    if not top:
        return f"loss: empty retrieval, class {label}"
    gold_files = {span.file_path for span in gold}
    top_files = {chunk.file_path for chunk, _score in top[:64]}
    if not (gold_files & top_files):
        return f"loss: wrong document (FC1), top file {next(iter(top_files))}"
    best = top[0][0]
    overlap = char_scores(gold, [Span(best.file_path, best.start, best.end, best.text)])["recall"]
    if label == "FC4":
        return f"loss: gold spans split across windows (FC4), top-1 overlap {overlap:.2f}"
    if label == "FC5":
        return f"loss: section id hit but gold chars uncovered (FC5), top-1 overlap {overlap:.2f}"
    if label == "FC2":
        return f"loss: right document, wrong clause (FC2), top-1 overlap {overlap:.2f}"
    if label == "FC6":
        return f"loss: definition-shaped gold still incomplete (FC6), recall {recall:.2f}"
    if label == "partial":
        return f"loss: partial coverage (partial), recall {recall:.2f}"
    return f"loss: class {label}, recall {recall:.2f}, top-1 overlap {overlap:.2f}"


def _score_arm(arm: str, lang: str, split: str, loaded) -> tuple[Path, dict, list[dict], dict]:
    mini = read_mini()
    ids = read_ids(split)
    if lang == "ru":
        ids = ru_ids(ids, mini)
    queries = loaded.queries[lang]
    documents = loaded.documents[lang]
    sources = RU_SOURCES if lang == "ru" else SOURCES
    per, rows = score_sources(arm, queries, documents, lang, sources, ids)
    shared, shared_rows = score_all(arm, queries, documents, lang, ids)
    summary = dict(per["by_source"])
    summary["all"] = shared["summary"]["all"]
    folder = RESULTS / arm / lang / split / _stamp()
    payload = {"arm": arm, "split": split, "language": lang, "llm_calls": 0, "summary": summary}
    _write_run(folder, payload, _tag(shared_rows, "all", arm))
    by_qid = {row["qid"]: row for row in shared_rows}
    return folder, summary, shared_rows, by_qid


def _ranked_for(arm: str, lang: str, score_queries, documents, corpus_queries) -> dict:
    """Retrieve with the same shared mini corpus score_all uses.

    Index documents from corpus_queries (full language mini). Score only
    score_queries. Using score_queries alone shrinks the corpus and invents
    wrong-document wins that the stored recalls do not have.
    """
    docs = _docs_for(corpus_queries, documents)
    chunks = build_chunks(docs, ARMS[arm])
    return retrieve(chunks, score_queries, ARMS[arm], lang, k=64, documents=docs)


def _load_reuse(folder: Path, arm: str) -> tuple[dict, dict]:
    summary = json.loads((folder / "metrics.json").read_text(encoding="utf-8"))["summary"]
    by_qid = {}
    for line in (folder / "predictions.jsonl").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        # Older dual-index files may still be present; prefer shared-index rows.
        if row.get("index") and row["index"] != "all":
            continue
        by_qid[row["qid"]] = {
            "qid": row["qid"],
            "source": row["source"],
            "k": row["k"],
            "failure": {"class": row["failure"], "fc8_short_doc": row.get("fc8", False), "fc9_buried": row.get("fc9", False)},
            "short_doc": row.get("short_doc", False),
            "language": row.get("language", ""),
            "index": row.get("index", "all"),
            "arm": row.get("arm", arm),
        }
    return summary, by_qid


def write_report(
    arms: list[str],
    split: str,
    langs: tuple[str, ...] = ("en", "ru"),
    reuse: dict | None = None,
) -> Path:
    if not data_present():
        raise SystemExit("data/legal is missing")
    loaded = load()
    mini = read_mini()
    lines: list[str] = [
        f"# debug inspection — {split}",
        "",
        "Each query shows the gold span(s) next to the top retrieved chunks on the shared mini index.",
        "Tops are retrieved against the full language mini corpus (same docs as score_all).",
        f"Win means recall@64 ≥ {WIN_RECALL}. Arms: " + ", ".join(arms) + ".",
        "",
    ]
    store: dict = {"split": split, "arms": {}, "llm_calls": 0, "corpus": "full_mini"}
    for lang in langs:
        ids = read_ids(split)
        if lang == "ru":
            ids = ru_ids(ids, mini)
        if not ids:
            continue
        queries = _select(loaded.queries[lang], ids)
        corpus_queries = loaded.queries[lang]
        documents = loaded.documents[lang]
        lines.append(f"## {lang} (n={len(queries)})")
        lines.append("")
        arm_state = {}
        for arm in arms:
            if reuse and lang in reuse.get("arms", {}) and arm in reuse["arms"][lang]:
                folder = Path(reuse["arms"][lang][arm]["folder"])
                summary, by_qid = _load_reuse(folder, arm)
            else:
                folder, summary, _rows, by_qid = _score_arm(arm, lang, split, loaded)
            ranked = _ranked_for(arm, lang, queries, documents, corpus_queries)
            arm_state[arm] = {
                "folder": str(folder),
                "summary": summary,
                "by_qid": by_qid,
                "ranked": ranked,
            }
            all_row = summary.get("all", {})
            lines.append(
                f"- `{arm}` shared-index recall@64 {all_row.get('recall_at_64', float('nan')):.1f} "
                f"(n={all_row.get('n', 0)}), wrote `{folder}`"
            )
        lines.append("")
        store["arms"][lang] = {
            arm: {"folder": arm_state[arm]["folder"], "summary": arm_state[arm]["summary"]}
            for arm in arms
        }
        for query in queries:
            lines.append(f"### `{query.qid}` ({query.source})")
            lines.append("")
            lines.append(f"Query: {_clip(query.text, 320)}")
            lines.append("")
            lines.append("Gold:")
            for span in query.spans:
                lines.append(
                    f"- `{span.file_path}` [{span.start},{span.end}) {_clip(span.text or '', 280)}"
                )
            lines.append("")
            for arm in arms:
                row = arm_state[arm]["by_qid"][query.qid]
                ranked = arm_state[arm]["ranked"][query.qid]
                verdict = _why(row, query.spans, ranked)
                marker = "WIN" if row["k"]["64"]["recall"] >= WIN_RECALL else "LOSS"
                lines.append(
                    f"**{arm}** — {marker} — recall@64 {row['k']['64']['recall']:.3f}, "
                    f"precision@64 {row['k']['64']['precision']:.3f}, class {row['failure']['class']}"
                )
                lines.append(f"- why: {verdict}")
                for rank, (chunk, score) in enumerate(ranked[:TOP_SHOW], start=1):
                    lines.append(
                        f"- top{rank} `{chunk.file_path}` [{chunk.start},{chunk.end}) "
                        f"score={score:.4f} {_clip(chunk.text, 200)}"
                    )
                lines.append("")
            lines.append("---")
            lines.append("")
    CHECKS.mkdir(parents=True, exist_ok=True)
    out = CHECKS / f"{split}-inspect.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    (CHECKS / f"{split}-inspect.json").write_text(json.dumps(store, indent=2) + "\n", encoding="utf-8")
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", default="debug16")
    parser.add_argument(
        "--arms",
        default="reference,B1-2000,D6-route,D6-short",
        help="comma-separated ready arms",
    )
    parser.add_argument("--lang", default="both", choices=("en", "ru", "both"))
    parser.add_argument(
        "--reuse-json",
        default="",
        help="reuse existing result folders from a prior *-inspect.json (do not rescore)",
    )
    args = parser.parse_args(argv)
    arms = [name.strip() for name in args.arms.split(",") if name.strip()]
    for name in arms:
        if name not in ARMS or ARMS[name]["status"] != "ready":
            print(f"{name} is not a ready arm", file=sys.stderr)
            return 1
    langs = ("en", "ru") if args.lang == "both" else (args.lang,)
    reuse = None
    if args.reuse_json:
        reuse = json.loads(Path(args.reuse_json).read_text(encoding="utf-8"))
    path = write_report(arms, args.split, langs, reuse=reuse)
    print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
