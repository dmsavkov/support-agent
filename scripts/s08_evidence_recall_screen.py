"""0-call evidence-recall screen: A72 vs A74 session-piece twin, k-sweep."""

from __future__ import annotations

import json
from pathlib import Path

from lme.config import history_path, load_run_config
from lme.data import load_id_list, load_split
from lme.emb import make_embedder
from lme.pipeline import _collapse_piece_ranks, _session_piece_items
from lme.retrieve import ItemIndex, retrieve
from lme.types import QueryPlan
from lme.units import sessions_to_items

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "spec" / "stages" / "s08-minor-issues-and-run" / "checks"


def _tokens(text: str) -> int:
    return len((text or "").split())


def _screen(arch: str, set_path: str, ks: list[int]) -> dict:
    print(f"screen {arch} {set_path}", flush=True)
    cfg = load_run_config(ROOT, arch)
    methods = dict(cfg["methods"])
    methods["_root"] = str(ROOT)
    ids = load_id_list(ROOT / set_path)
    pairs = load_split(history_path(ROOT, cfg), ids)
    embedder = make_embedder(methods.get("dense_backend") or "fastembed", root=ROOT)
    piece = bool(methods.get("session_pieces"))
    piece_tokens = int(methods.get("piece_tokens") or 400)

    # Rank once at a wide pool, then cut to each k (avoid re-embedding per k).
    per_q: list[dict] = []
    for index, (public, gold) in enumerate(pairs):
        if index % 10 == 0:
            print(f"  {arch} {index}/{len(pairs)}", flush=True)
        remapped = list(gold.context_session_ids)
        items = sessions_to_items(public, tuple(remapped))
        index_items = ItemIndex(items, embedder=embedder)
        plan = QueryPlan(queries=(public.question,))
        if piece:
            pieces = _session_piece_items(items, piece_tokens=piece_tokens)
            pindex = ItemIndex(pieces, embedder=embedder)
            ranked = retrieve(
                pindex,
                plan,
                store="C-HYBRID",
                rank="E-RRF",
                k=50,
                pool=50,
                rrf_k=60,
                root=ROOT,
            )
            ranked = _collapse_piece_ranks(ranked, pieces)
        else:
            ranked = retrieve(
                index_items,
                plan,
                store="C-HYBRID",
                rank="E-RRF",
                k=50,
                pool=50,
                rrf_k=60,
                root=ROOT,
            )
        by_id = {item.item_id: item for item in items}
        ordered_items = []
        for item_id, _score in ranked:
            item = by_id.get(item_id)
            if item is not None:
                ordered_items.append(item)
        gold_ids = set(gold.answer_session_ids)
        per_q.append({"ordered": ordered_items, "gold_ids": gold_ids})

    per_k: dict[str, dict] = {}
    for k in ks:
        any_hits = all_hits = tok_sum = 0
        n = len(per_q)
        for row in per_q:
            selected = row["ordered"][:k]
            tok_sum += sum(_tokens(item.value) for item in selected)
            orig = {item.original_session_id for item in selected}
            got = orig | {item.session_id for item in selected}
            ctx = orig if orig & row["gold_ids"] else got
            if row["gold_ids"] & ctx:
                any_hits += 1
            if row["gold_ids"] and row["gold_ids"] <= ctx:
                all_hits += 1
        per_k[str(k)] = {
            "n": n,
            "any_gold": any_hits / n if n else None,
            "all_gold": all_hits / n if n else None,
            "tokens_mean": tok_sum / n if n else None,
        }
    return {"arch": arch, "set": set_path, "session_pieces": piece, "k": per_k}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    payload = {
        "val40": {
            "A72": _screen("A72", "sets/val40.json", [1, 3, 5, 10]),
            "A74": _screen("A74", "sets/val40.json", [1, 3, 5, 10]),
        }
    }
    pool = ROOT / "sets" / "s08_pool120.json"
    if pool.exists():
        payload["pool120"] = {
            "A72": _screen("A72", "sets/s08_pool120.json", [1, 3, 5, 10]),
            "A74": _screen("A74", "sets/s08_pool120.json", [1, 3, 5, 10]),
        }
    out = OUT_DIR / "evidence-recall-ksweep.json"
    out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    lines = ["# Evidence-recall k-sweep (0 LLM)", ""]
    for split, arches in payload.items():
        lines.append(f"## {split}")
        lines.append("")
        lines.append("| Arch | k | any-gold | all-gold | tokens_mean |")
        lines.append("|---|---:|---:|---:|---:|")
        for arch, block in arches.items():
            for k, row in block["k"].items():
                lines.append(
                    f"| {arch} | {k} | {100 * row['any_gold']:.1f}% | "
                    f"{100 * row['all_gold']:.1f}% | {row['tokens_mean']:.0f} |"
                )
        lines.append("")
    (OUT_DIR / "evidence-recall-ksweep.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {out}", flush=True)
    a72_5 = payload["val40"]["A72"]["k"]["5"]
    print(
        f"A72 val40@k=5 any={a72_5['any_gold']:.3f} all={a72_5['all_gold']:.3f}",
        flush=True,
    )


if __name__ == "__main__":
    main()
