#!/usr/bin/env python3
"""s09 explore: 0-LLM HyDE-cached comps — G3/F1/E2 on twinB-fb with E4 call_meta."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from legal.arms import ARMS
from legal.load import Query, load
from legal.paths import RESULTS
from legal.pipeline import build_chunks, retrieve, chunks_by_file, score_query
from legal.run import _docs_for, _select, _stamp, _tag, _write_run
from legal.report import summarize
from legal.splits import read_ids

E4_META = (
    RESULTS / "v1b" / "E4-hyde" / "en" / "legal-hard40" / "20261106_154507" / "call_meta.json"
)
# Apply HyDE rewrite, then score these factor arms (route/query already twinB-fb-like).
COMP_ARMS = [
    "D6-short-twinB-fb",  # HyDE alone on honest stack
    "G3-mmr-twinB-fb",
    "F1-xref-twinB-fb",
    "E2-template-twinB-fb",
]
SPLITS = ["legal-hard40"]  # E4 meta is hard40-only


def _hyde_queries(queries: list[Query], call_meta: list[dict]) -> list[Query]:
    by_qid = {m["qid"]: m.get("text") or "" for m in call_meta if m.get("qid")}
    out = []
    for query in queries:
        hyp = (by_qid.get(query.qid) or "").strip()[:500]
        if hyp:
            text = f"{query.text.split(';')[0]}; {hyp}" if ";" in query.text else hyp
        else:
            text = query.text
        out.append(
            Query(
                qid=query.qid,
                source=query.source,
                language=query.language,
                file_path=query.file_path,
                text=text,
                spans=list(query.spans),
                short_doc=query.short_doc,
            )
        )
    return out


def _score_arm(arm_name: str, docs: dict, queries: list[Query], lang: str = "en") -> tuple[dict, list[dict]]:
    arm = dict(ARMS[arm_name])
    chunks = build_chunks(docs, arm)
    ranked = retrieve(chunks, queries, arm, lang, k=64, documents=docs)
    grouped = chunks_by_file(chunks)
    rows = []
    for query in queries:
        row = score_query(query, ranked.get(query.qid, []), grouped.get(query.file_path, []))
        row["short_doc"] = query.short_doc
        row["language"] = lang
        rows.append(row)
    summary = summarize(rows)
    return {"n_chunks": len(chunks), "summary": summary, "llm_calls": 0}, rows


def main() -> int:
    if not E4_META.exists():
        print(f"missing E4 call_meta: {E4_META}", file=sys.stderr)
        return 1
    call_meta = json.loads(E4_META.read_text(encoding="utf-8"))
    loaded = load()
    table: list[dict] = []
    for split in SPLITS:
        qids = read_ids(split)
        queries = _select(loaded.queries["en"], qids)
        docs = _docs_for(_select(loaded.queries["en"], read_ids("val80")), loaded.documents["en"])
        hyde_qs = _hyde_queries(queries, call_meta)
        print(
            json.dumps(
                {
                    "split": split,
                    "n": len(hyde_qs),
                    "hyde_hits": sum(
                        1
                        for q, h in zip(queries, hyde_qs)
                        if q.text != h.text
                    ),
                }
            ),
            flush=True,
        )
        for arm_name in COMP_ARMS:
            print(f"=== HyDE+{arm_name} {split} ===", flush=True)
            # E2-template replaces query mode; HyDE text still used as the question body.
            payload_core, rows = _score_arm(arm_name, docs, hyde_qs)
            rows = _tag(rows, index="shared", arm=f"HyDE+{arm_name}")
            summary = payload_core["summary"]
            folder = RESULTS / f"HyDE-{arm_name}" / "en" / split / _stamp()
            payload = {
                "arm": f"HyDE+{arm_name}",
                "base_arm": arm_name,
                "hyde_source": str(E4_META),
                "language": "en",
                "split": split,
                "corpus": "val80",
                "n_chunks": payload_core["n_chunks"],
                "summary": summary,
                "llm_calls": 0,
                "explore": "running-more-2",
            }
            _write_run(folder, payload, rows)
            byk = (summary.get("all") or {}).get("by_k") or {}
            row = {
                "arm": f"HyDE+{arm_name}",
                "split": split,
                "r4": (byk.get("4") or {}).get("recall"),
                "r16": (byk.get("16") or {}).get("recall"),
                "r64": (summary.get("all") or {}).get("recall_at_64"),
                "folder": str(folder),
            }
            table.append(row)
            print(json.dumps(row), flush=True)

    checks = ROOT / "spec/stages/s09-new-runs/checks"
    checks.mkdir(parents=True, exist_ok=True)
    (checks / "explore-hyde-comps.json").write_text(
        json.dumps({"rows": table, "hyde_source": str(E4_META)}, indent=2) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Legal explore HyDE-cached compositions (hard40)",
        "",
        f"HyDE texts from `{E4_META}` (0 new LLM). Corpus: val80.",
        "",
        "| Arm | R@4 | R@16 | R@64 |",
        "|---|---:|---:|---:|",
    ]
    for row in table:
        lines.append(
            f"| `{row['arm']}` | {row['r4']:.1f} | {row['r16']:.1f} | {row['r64']:.1f} |"
        )
    lines.append("")
    (checks / "explore-hyde-comps.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("wrote checks/explore-hyde-comps.md", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
