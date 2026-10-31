"""One E5 query and one passage. Records the exact strings and whether the prefix was doubled."""

from __future__ import annotations

import json

import numpy as np
from fastembed import TextEmbedding

from legal.dense import apply_prefix
from legal.paths import CHECKS

QUERY = "What are the exceptions to the non-compete?"
PASSAGE = "Nothing in this Section shall prevent the Seller from owning securities."


def main() -> None:
    query = apply_prefix(QUERY, "query: ")
    passage = apply_prefix(PASSAGE, "passage: ")
    doubled = apply_prefix(query, "query: ")
    from legal.paths import REPO

    cache = REPO / "cache" / "legal" / "emb"
    cache.mkdir(parents=True, exist_ok=True)
    model = TextEmbedding("intfloat/multilingual-e5-large", cache_dir=str(cache))
    q = np.asarray(next(iter(model.query_embed([query]))), dtype=np.float64)
    p = np.asarray(next(iter(model.passage_embed([passage]))), dtype=np.float64)
    qn = q / np.linalg.norm(q)
    pn = p / np.linalg.norm(p)
    payload = {
        "model": "intfloat/multilingual-e5-large",
        "llm_calls": 0,
        "query_raw": QUERY,
        "passage_raw": PASSAGE,
        "query_sent": query,
        "passage_sent": passage,
        "query_sent_twice": doubled,
        "doubled": doubled != query,
        "query_dim": int(q.shape[0]),
        "passage_dim": int(p.shape[0]),
        "cosine": round(float(qn @ pn), 4),
    }
    CHECKS.mkdir(parents=True, exist_ok=True)
    (CHECKS / "dense-prefix.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
