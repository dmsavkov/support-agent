#!/usr/bin/env python3
"""0-call EVREC@P screen for s11 pre (hybrid top-P any-gold / all-gold).

Default set: sets/m_union61.json with history data/bench/m_union61.json.
Also useful on m_debug8 for a fast smoke of the metric.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lme.data import load_id_list, load_split  # noqa: E402
from lme.emb import make_embedder  # noqa: E402
from lme.pre_filter import pre_top_session_ids  # noqa: E402
from lme.units import sessions_to_items  # noqa: E402


def _eval_p(pairs, *, top_p: int, methods: dict, root: Path) -> dict:
    any_hits = 0
    all_hits = 0
    n = 0
    per_q: list[dict] = []
    for index, (public, gold) in enumerate(pairs):
        # Map remapped → original for gold compare.
        remap = [s.session_id for s in public.sessions]
        original = list(gold.context_session_ids)
        rem_to_orig = {r: o for r, o in zip(remap, original, strict=True)}
        ranked_rem = pre_top_session_ids(public, top_p=top_p, methods=methods, root=root)
        ranked_orig = [rem_to_orig.get(r, r) for r in ranked_rem]
        gold_ids = set(gold.answer_session_ids)
        if public.qid.endswith("_abs") and not gold_ids:
            # Abstention with empty evidence: skip presence metrics.
            per_q.append({"qid": public.qid, "skip": "abs_no_evidence"})
            continue
        n += 1
        hit_any = any(g in ranked_orig for g in gold_ids) if gold_ids else False
        hit_all = all(g in ranked_orig for g in gold_ids) if gold_ids else False
        any_hits += int(hit_any)
        all_hits += int(hit_all)
        per_q.append(
            {
                "qid": public.qid,
                "n_gold": len(gold_ids),
                "hit_any": hit_any,
                "hit_all": hit_all,
                "top_p_orig": ranked_orig,
            }
        )
        if index % 10 == 0:
            print(f"  P={top_p} {index}/{len(pairs)}", flush=True)
    return {
        "p": top_p,
        "n": n,
        "any_gold": (any_hits / n) if n else None,
        "all_gold": (all_hits / n) if n else None,
        "any_hits": any_hits,
        "all_hits": all_hits,
        "per_q": per_q,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--history", default="data/bench/m_union61.json")
    parser.add_argument("--set", default="sets/m_union61.json")
    parser.add_argument("--ps", default="20,50,100")
    parser.add_argument("--dense-backend", default="fastembed")
    parser.add_argument(
        "--out",
        default="spec/stages/s11-m-eval/checks/evrec-m-union61.json",
    )
    args = parser.parse_args()
    root = args.root
    ids = load_id_list(root / args.set)
    pairs = load_split(root / args.history, ids)
    methods = {
        "dense_backend": args.dense_backend,
        "pool": 100,
        "rrf_k": 60,
        "_root": str(root),
    }
    # Warm embedder once.
    _ = make_embedder(args.dense_backend, root=root)
    _ = sessions_to_items  # noqa: F841 — imported for clarity of unit path
    results = []
    for p in [int(x) for x in args.ps.split(",")]:
        print(f"EVREC@{p} on {args.set} n={len(pairs)}", flush=True)
        results.append(_eval_p(pairs, top_p=p, methods=methods, root=root))
    slim = {
        "history": args.history,
        "set": args.set,
        "dense_backend": args.dense_backend,
        "results": [
            {
                "p": r["p"],
                "n": r["n"],
                "any_gold": r["any_gold"],
                "all_gold": r["all_gold"],
                "any_hits": r["any_hits"],
                "all_hits": r["all_hits"],
            }
            for r in results
        ],
        "stop_rule": "any-gold < 0.90 or all-gold < 0.80 at P=50 → do not spend more write on that pre family",
    }
    out = root / args.out
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(slim, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    # Full per-qid detail stays local/gitignored-friendly next to the slim file.
    full_path = out.with_name(out.stem + "-full.json")
    full_path.write_text(
        json.dumps({**slim, "per_p": results}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(slim["results"], indent=2))
    print(f"wrote {out} and {full_path}", flush=True)


if __name__ == "__main__":
    main()
