#!/usr/bin/env python3
"""Generate configs/archs/A01–A46.yaml from the stage-2 catalogue."""

from __future__ import annotations

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "configs" / "archs"

# Each entry: arch, parent, setting, prediction, methods, optional budget override
ARCHS: list[dict] = []


def add(arch: str, parent, setting: str, prediction: str, methods: dict, max_calls: int = 20):
    ARCHS.append(
        {
            "arch": arch,
            "parent": parent,
            "setting": setting,
            "prediction": prediction,
            "methods": methods,
            "max_calls": max_calls,
        }
    )


add("A01", None, "s", "Full S history beats closed book; may lag oracle A02.", {"context": "F-FULL", "answer": "G-DIRECT"}, 20)
add("A02", None, "oracle", "Oracle reading ceiling. Most of 8 yes; abstention refused.", {"context": "F-ORACLE", "answer": "G-DIRECT", "order": "chrono"}, 20)
add("A03", "A01", "s", "CoN+JSON on full S helps MS/TR vs A01.", {"context": "F-FULL", "con": True, "json": True, "answer": "G-DIRECT"}, 20)
add("A04", None, "s", "Closed book near chance; abstention may still fire.", {"context": "F-NONE", "answer": "G-DIRECT"}, 20)

# L1
for arch, store, rank, pred in [
    ("A05", "C-BM25", "E-TOPK", "BM25 session retrieval beats closed book."),
    ("A06", "C-DENSE", "E-TOPK", "Dense session retrieval beats closed book."),
    ("A07", "C-HYBRID", "E-RRF", "Hybrid RRF beats BM25 or dense alone."),
    ("A08", "C-HYBRID", "E-RERANK", "Rerank improves precision over hybrid."),
]:
    add(arch, "A05" if arch != "A05" else None, "s", pred, {
        "context": "F-RETRIEVE", "unit": "A-SESSION", "write": "B-STOREALL",
        "store": store, "rank": rank, "k": 5, "pool": 50, "order": "relevance", "answer": "G-DIRECT",
    })
add("A09", "A07", "s", "k=5 is the debug default; sweep later on val40.", {
    "context": "F-RETRIEVE", "unit": "A-SESSION", "write": "B-STOREALL",
    "store": "C-HYBRID", "rank": "E-RRF", "k": 5, "pool": 50, "order": "relevance", "answer": "G-DIRECT",
})
add("A10", "A07", "s", "MMR helps MS by diversifying sessions.", {
    "context": "F-RETRIEVE", "unit": "A-SESSION", "write": "B-STOREALL",
    "store": "C-HYBRID", "rank": "E-MMR", "k": 5, "pool": 50, "mmr_lambda": 0.7, "order": "relevance", "answer": "G-DIRECT",
})

# L2
add("A11", "A07", "s", "Round unit beats session on hybrid.", {
    "context": "F-RETRIEVE", "unit": "A-ROUND", "write": "B-STOREALL",
    "store": "C-HYBRID", "rank": "E-RRF", "k": 10, "pool": 50, "order": "relevance", "answer": "G-DIRECT",
})
add("A12", "A11", "s", "User-turn unit helps SSU, may hurt SSA.", {
    "context": "F-RETRIEVE", "unit": "A-TURN", "write": "B-STOREALL",
    "store": "C-HYBRID", "rank": "E-RRF", "k": 10, "pool": 50, "order": "relevance", "answer": "G-DIRECT",
})
add("A13", "A11", "s", "Summaries lose IE detail; may help MS overview.", {
    "context": "F-RETRIEVE", "unit": "A-SUMMARY", "write": "B-BATCH", "batch": True, "batch_n": 5,
    "store": "C-HYBRID", "rank": "E-RRF", "k": 5, "pool": 50, "order": "relevance", "answer": "G-DIRECT",
}, 80)
add("A14", "A11", "s", "Fact-augmented keys improve recall.", {
    "context": "F-RETRIEVE", "unit": "A-FACTKEY", "write": "B-EXTRACT", "batch": True, "batch_n": 5,
    "store": "C-HYBRID", "rank": "E-RRF", "k": 10, "pool": 50, "order": "relevance", "answer": "G-DIRECT",
}, 100)
add("A15", "A14", "s", "Facts-only hurts wording-sensitive IE.", {
    "context": "F-RETRIEVE", "unit": "A-FACT", "write": "B-EXTRACT", "batch": True, "batch_n": 5,
    "store": "C-HYBRID", "rank": "E-RRF", "k": 10, "pool": 50, "order": "relevance", "answer": "G-DIRECT",
}, 100)
add("A16", "A14", "s", "Date in key helps TR/KU.", {
    "context": "F-RETRIEVE", "unit": "A-KVTIME", "write": "B-EXTRACT", "batch": True, "batch_n": 5,
    "store": "C-HYBRID", "rank": "E-RRF", "k": 10, "pool": 50, "order": "chrono", "answer": "G-DIRECT",
}, 100)

# L3
add("A17", "A11", "s", "Dates-on store-all rounds aid KU/TR.", {
    "context": "F-RETRIEVE", "unit": "A-ROUND", "write": "B-STOREALL",
    "store": "C-HYBRID", "rank": "E-RRF", "k": 10, "pool": 50, "order": "chrono", "answer": "G-DIRECT",
})
add("A18", "A15", "s", "CRUD helps KU; risk of bad deletes.", {
    "context": "F-RETRIEVE", "unit": "A-FACT", "write": "B-CRUD",
    "store": "C-DENSE", "rank": "E-TOPK", "k": 10, "pool": 50, "order": "relevance", "answer": "G-DIRECT",
}, 400)
add("A19", "A18", "s", "Validity intervals keep superseded facts.", {
    "context": "F-RETRIEVE", "unit": "A-FACT", "write": "B-CRUD", "validity": True,
    "store": "C-DENSE", "rank": "E-TOPK", "k": 10, "pool": 50, "order": "chrono", "answer": "G-DIRECT",
}, 400)
add("A20", "A15", "s", "Batched extract is the affordable fact baseline.", {
    "context": "F-RETRIEVE", "unit": "A-FACT", "write": "B-EXTRACT", "batch": True, "batch_n": 5,
    "store": "C-HYBRID", "rank": "E-RRF", "k": 10, "pool": 50, "order": "relevance", "answer": "G-DIRECT",
}, 100)
add("A21", "A15", "s", "Reflection adds notes; may help MS.", {
    "context": "F-RETRIEVE", "unit": "A-FACT", "write": "B-EXTRACT", "batch": True, "batch_n": 5, "reflect": True,
    "store": "C-HYBRID", "rank": "E-RRF", "k": 10, "pool": 50, "order": "relevance", "answer": "G-DIRECT",
}, 120)
add("A22", "A19", "s", "Entity graph helps MS aggregation.", {
    "context": "F-RETRIEVE", "unit": "A-FACT", "write": "B-EXTRACT", "batch": True, "batch_n": 5, "validity": True,
    "store": "C-GRAPH", "rank": "E-TOPK", "k": 10, "pool": 50, "order": "relevance", "answer": "G-DIRECT",
}, 120)
add("A23", "A22", "s", "PPR over graph helps multi-hop MS.", {
    "context": "F-RETRIEVE", "unit": "A-FACT", "write": "B-EXTRACT", "batch": True, "batch_n": 5, "validity": True,
    "store": "C-GRAPH", "ppr": True, "rank": "E-TOPK", "k": 10, "pool": 50, "order": "relevance", "answer": "G-DIRECT",
}, 120)
add("A24", "A07", "s", "Tree summaries help long histories.", {
    "context": "F-RETRIEVE", "unit": "A-SESSION", "write": "B-STOREALL",
    "store": "C-TREE", "rank": "E-TOPK", "k": 5, "pool": 50, "order": "relevance", "answer": "G-DIRECT",
}, 40)
add("A25", "A11", "s", "Core+archival tiers help preferences.", {
    "context": "F-RETRIEVE", "unit": "A-ROUND", "write": "B-STOREALL", "tiers": True,
    "store": "C-TIERS", "rank": "E-RRF", "k": 5, "pool": 50, "order": "relevance", "answer": "G-DIRECT",
}, 40)
add("A26", "A16", "s", "SQL-over-facts helps TR date filters.", {
    "context": "F-RETRIEVE", "unit": "A-KVTIME", "write": "B-EXTRACT", "batch": True, "batch_n": 5,
    "store": "C-TABLE", "query": "D-TIME", "rank": "E-TOPK", "k": 10, "pool": 50, "order": "chrono", "answer": "G-DIRECT",
}, 120)

# L4 parent = A07
for arch, query, pred in [
    ("A27", "D-REWRITE", "Rewrite lifts vague questions."),
    ("A28", "D-TIME", "Time filter helps TR."),
    ("A29", "D-HYDE", "HyDE helps paraphrase gaps."),
    ("A30", "D-DECOMP", "Decomposition helps MS counting."),
    ("A31", "D-MULTI", "Multi-query + RRF lifts recall."),
]:
    add(arch, "A07", "s", pred, {
        "context": "F-RETRIEVE", "unit": "A-SESSION", "write": "B-STOREALL",
        "store": "C-HYBRID", "rank": "E-RRF", "query": query, "k": 5, "pool": 50,
        "order": "relevance", "answer": "G-DIRECT",
    }, 32)

# L5
add("A32", "A07", "s", "Chrono vs relevance order matters for KU/TR.", {
    "context": "F-RETRIEVE", "unit": "A-SESSION", "write": "B-STOREALL",
    "store": "C-HYBRID", "rank": "E-RRF", "k": 5, "pool": 50, "order": "chrono", "answer": "G-DIRECT",
})
add("A33", "A07", "s", "Edge positioning mitigates lost-in-the-middle.", {
    "context": "F-RETRIEVE", "unit": "A-SESSION", "write": "B-STOREALL",
    "store": "C-HYBRID", "rank": "E-RRF", "k": 10, "pool": 50, "position": True, "order": "relevance", "answer": "G-DIRECT",
})
add("A34", "A07", "s", "Chain-of-Note helps MS/TR reading.", {
    "context": "F-RETRIEVE", "unit": "A-SESSION", "write": "B-STOREALL",
    "store": "C-HYBRID", "rank": "E-RRF", "k": 5, "pool": 50, "con": True, "order": "relevance", "answer": "G-DIRECT",
})
add("A35", "A07", "s", "JSON memory helps structured facts.", {
    "context": "F-RETRIEVE", "unit": "A-SESSION", "write": "B-STOREALL",
    "store": "C-HYBRID", "rank": "E-RRF", "k": 5, "pool": 50, "json": True, "order": "relevance", "answer": "G-DIRECT",
})
add("A36", "A07", "s", "Question-last recite remains default; this row marks the ablation slot.", {
    "context": "F-RETRIEVE", "unit": "A-SESSION", "write": "B-STOREALL",
    "store": "C-HYBRID", "rank": "E-RRF", "k": 5, "pool": 50, "recite": True, "order": "relevance", "answer": "G-DIRECT",
})
add("A37", "A07", "s", "Compaction may drop evidence; measure survival.", {
    "context": "F-RETRIEVE", "unit": "A-SESSION", "write": "B-STOREALL",
    "store": "C-HYBRID", "rank": "E-RRF", "k": 5, "pool": 50, "compact": True, "order": "relevance", "answer": "G-DIRECT",
}, 32)

# L6
add("A38", "A07", "s", "CoT helps TR date arithmetic.", {
    "context": "F-RETRIEVE", "unit": "A-SESSION", "write": "B-STOREALL",
    "store": "C-HYBRID", "rank": "E-RRF", "k": 5, "pool": 50, "order": "relevance", "answer": "G-COT",
})
add("A39", "A07", "s", "Verbal confidence abstain improves risk-coverage.", {
    "context": "F-RETRIEVE", "unit": "A-SESSION", "write": "B-STOREALL",
    "store": "C-HYBRID", "rank": "E-RRF", "k": 5, "pool": 50, "order": "relevance",
    "answer": "G-VERBAL", "verbal": True, "abstain": True, "abstain_threshold": 0.35,
})
add("A40", "A07", "s", "Self-consistency n=3; debug8 only.", {
    "context": "F-RETRIEVE", "unit": "A-SESSION", "write": "B-STOREALL",
    "store": "C-HYBRID", "rank": "E-RRF", "k": 5, "pool": 50, "order": "relevance",
    "answer": "G-SC", "abstain": True, "abstain_threshold": 0.34,
}, 40)
add("A41", "A07", "s", "Retrieval-score abstain is free and calibrated later.", {
    "context": "F-RETRIEVE", "unit": "A-SESSION", "write": "B-STOREALL",
    "store": "C-HYBRID", "rank": "E-RRF", "k": 5, "pool": 50, "order": "relevance",
    "answer": "G-SCORE", "score_abstain": True, "abstain": True, "abstain_threshold": 0.05,
})

# L7
add("A42", "A14", "s", "Full cheap recipe: factkey+hybrid+rerank+time+CoN.", {
    "context": "F-RETRIEVE", "unit": "A-FACTKEY", "write": "B-EXTRACT", "batch": True, "batch_n": 5,
    "store": "C-HYBRID", "rank": "E-RERANK", "query": "D-TIME", "k": 10, "pool": 50,
    "order": "chrono", "con": True, "json": True, "answer": "G-DIRECT",
}, 120)
add("A43", "A42", "s", "A42 + validity CRUD.", {
    "context": "F-RETRIEVE", "unit": "A-FACTKEY", "write": "B-CRUD", "validity": True, "batch_n": 5,
    "store": "C-HYBRID", "rank": "E-RERANK", "query": "D-TIME", "k": 10, "pool": 50,
    "order": "chrono", "con": True, "json": True, "answer": "G-DIRECT",
}, 400)
add("A44", "A43", "s", "Full system with verbal abstain.", {
    "context": "F-RETRIEVE", "unit": "A-FACTKEY", "write": "B-CRUD", "validity": True, "batch_n": 5,
    "store": "C-HYBRID", "rank": "E-RERANK", "query": "D-TIME", "k": 10, "pool": 50,
    "order": "chrono", "con": True, "json": True, "answer": "G-VERBAL", "verbal": True,
    "abstain": True, "abstain_threshold": 0.35,
}, 400)
add("A45", "A44", "s", "Cheap-write full system on S (catalogue M deferred).", {
    "context": "F-RETRIEVE", "unit": "A-FACTKEY", "write": "B-EXTRACT", "batch": True, "batch_n": 5,
    "store": "C-HYBRID", "rank": "E-RERANK", "query": "D-TIME", "k": 10, "pool": 50,
    "order": "chrono", "con": True, "json": True, "answer": "G-VERBAL", "verbal": True,
    "abstain": True, "abstain_threshold": 0.35,
}, 140)
add("A46", "A22", "s", "Graph + rewrite + abstain.", {
    "context": "F-RETRIEVE", "unit": "A-FACT", "write": "B-EXTRACT", "batch": True, "batch_n": 5, "validity": True,
    "store": "C-GRAPH", "query": "D-REWRITE", "rank": "E-TOPK", "k": 10, "pool": 50,
    "order": "relevance", "answer": "G-VERBAL", "verbal": True, "abstain": True, "abstain_threshold": 0.35,
}, 140)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for entry in ARCHS:
        payload = {
            "arch": entry["arch"],
            "parent": entry["parent"],
            "prediction": entry["prediction"],
            "data": {"setting": entry["setting"]},
            "budget": {"max_calls": entry["max_calls"]},
            "methods": entry["methods"],
        }
        path = OUT / f"{entry['arch']}.yaml"
        path.write_text(yaml.safe_dump(payload, sort_keys=False, allow_unicode=True), encoding="utf-8")
        print(path.name)
    print(f"wrote {len(ARCHS)} architectures")


if __name__ == "__main__":
    main()
