#!/usr/bin/env python3
"""s16 Phase 1/2 pack builders (0 LLM calls) from A72 store + pack predictions.

Presentation factorial: gold position × filler kind, plus A72 chrono reorder.
Dose curve: gold-first + n random/hard fillers.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from analysis.s10.prompts_extract import load_memories  # noqa: E402
from lme import leak_guard as lg  # noqa: E402

A72_PACK = ROOT / "results/lme/S14-PACK-A72-M__union61/20261201_094458"
A72_RUN = ROOT / "results/lme/A72__m_union61/20261121_204850"
SEED = 20261211
HEADER_RE = re.compile(r"^\[id=([^\]|]+)\s*\|\s*([^\]]+)\]\s*$", re.M)
POSITIONS = ("first", "chrono", "shuffled", "last")
FILLERS = ("random", "hard")


def _hist_sid(i: int) -> str:
    """A72 store keys are zero-padded (s000, s001, …). Never emit bare s{i}."""
    return f"s{i:03d}"


def _utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _preds(pack: Path) -> dict[str, dict]:
    out = {}
    for line in (pack / "predictions.jsonl").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        out[row["question_id"]] = row
    return out


def _store(qid: str) -> dict[str, str]:
    path = A72_RUN / "items" / f"{qid}.store.jsonl"
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        out[row["session_id"]] = row.get("value") or ""
    return out


def _dates_from_method_memory(mem: str) -> dict[str, str]:
    return {m.group(1).strip(): m.group(2).strip() for m in HEADER_RE.finditer(mem)}


def _parse_date_key(s: str) -> str:
    # "2023-05-30 (Tue)" → sortable prefix
    return (s or "")[:10]


def _render(
    session_ids: list[str],
    store: dict[str, str],
    dates: dict[str, str],
    *,
    require_in_store: bool = True,
    gold_sids: set[str] | None = None,
) -> str:
    blocks = []
    for sid in session_ids:
        if require_in_store and sid not in store:
            raise SystemExit(f"pack render: session {sid!r} missing from A72 store (sid padding bug?)")
        text = store.get(sid, "")
        if gold_sids is not None and sid in gold_sids and len(text.strip()) < 20:
            raise SystemExit(
                f"pack render: gold session {sid!r} has empty/near-empty body "
                f"({len(text.strip())} chars); refusing to write broken perfect-retrieval pack"
            )
        blocks.append(f"[id={sid} | {dates.get(sid, 'unknown date')}]\n{text}".rstrip())
    return "\n\n".join(blocks) + ("\n" if blocks else "")


def _write_pack(out_dir: Path, *, arch: str, set_name: str, pack_mode: str, rows: list[dict], memories: dict[str, str], extra: dict | None = None) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    parts = ["# Reader prompts\n"]
    for qid, mem in memories.items():
        body = mem if mem.endswith("\n") or mem == "" else mem + "\n"
        if body == "":
            body = "\n"
        parts.append(f"## {qid}\n\n<memory>\n{body.rstrip()}\n</memory>\n")
    (out_dir / "prompts.md").write_text("\n".join(parts) + "\n", encoding="utf-8")
    with (out_dir / "predictions.jsonl").open("w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    summary = {
        "pack_mode": pack_mode,
        "n": len(rows),
        "gold_pack_status": dict(Counter(r.get("gold_pack_status") for r in rows)),
        "median_sessions": sorted(len(r.get("reader_context_ids_remapped") or []) for r in rows)[len(rows) // 2] if rows else 0,
        **(extra or {}),
    }
    (out_dir / "pack-summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    man = {
        "arch": arch,
        "set": set_name,
        "setting": "m",
        "mode": "pack-only",
        "pack_mode": pack_mode,
        "real_calls": 0,
        "n": len(rows),
        "prompts_sha256": hashlib.sha256((out_dir / "prompts.md").read_bytes()).hexdigest(),
        "ts": _utc(),
        "token_budget": "match A72 method session count (same k as method pack); not char-trimmed",
        "source_pack": str(A72_PACK.relative_to(ROOT)),
        "source_store": str(A72_RUN.relative_to(ROOT)),
    }
    (out_dir / "manifest.json").write_text(json.dumps(man, indent=2) + "\n", encoding="utf-8")
    return out_dir


def _gold_and_fillers(qid: str, base: dict, store: dict[str, str], *, filler_kind: str, k: int | None = None):
    hist = base.get("history_session_ids") or []
    orig_to_rem = {orig: _hist_sid(i) for i, orig in enumerate(hist)}
    rem_to_orig = {v: k_ for k_, v in orig_to_rem.items()}
    method_rems = list(base.get("reader_context_ids_remapped") or [])
    target_k = k if k is not None else len(method_rems)
    evidence = list(base.get("evidence_ids") or [])
    gold_rems = [orig_to_rem[e] for e in evidence if e in orig_to_rem]
    ranked = list(base.get("ranked_session_ids") or [])
    ranked_rems = [orig_to_rem[s] for s in ranked if s in orig_to_rem]

    if qid.endswith("_abs") or not gold_rems:
        return method_rems[:target_k] if target_k else method_rems, gold_rems, rem_to_orig, "method_fallback"

    non_gold = [sid for sid in store if sid not in set(gold_rems)]
    rng = random.Random(f"{SEED}:{qid}:{filler_kind}")
    if filler_kind == "hard":
        # top-ranked non-gold from A72 retriever ranking
        hard = [s for s in ranked_rems if s not in set(gold_rems)]
        # pad with remaining non-gold if needed
        rest = [s for s in non_gold if s not in set(hard)]
        rng.shuffle(rest)
        filler_pool = hard + rest
    else:
        filler_pool = list(non_gold)
        rng.shuffle(filler_pool)

    need = max(0, target_k - len(gold_rems))
    fillers = filler_pool[:need]
    return gold_rems, fillers, rem_to_orig, "ok"


def _place(gold: list[str], fillers: list[str], position: str, qid: str, dates: dict[str, str]) -> list[str]:
    rng = random.Random(f"{SEED}:{qid}:pos:{position}")
    if position == "first":
        return gold + fillers
    if position == "last":
        return fillers + gold
    if position == "shuffled":
        chosen = gold + fillers
        rng.shuffle(chosen)
        return chosen
    if position == "chrono":
        chosen = gold + fillers
        chosen.sort(key=lambda sid: (_parse_date_key(dates.get(sid, "")), sid))
        return chosen
    raise ValueError(position)


def build_factorial_cell(position: str, filler_kind: str) -> Path:
    preds = _preds(A72_PACK)
    method_mems = load_memories(A72_PACK)
    qids = sorted(preds)
    lg.require_guard("union61", qids)
    rows, memories, status = [], {}, Counter()
    for qid in qids:
        base = preds[qid]
        store = _store(qid)
        dates = _dates_from_method_memory(method_mems.get(qid, ""))
        gold, fillers, rem_to_orig, kind = _gold_and_fillers(qid, base, store, filler_kind=filler_kind)
        if kind == "method_fallback":
            chosen = gold  # actually method pack returned as first tuple elem
            gold_set: set[str] = set()
        else:
            chosen = _place(gold, fillers, position, qid, dates)
            gold_set = set(gold)
        gps = (
            "ALL"
            if gold_set and gold_set <= set(chosen)
            else ("PARTIAL" if gold_set & set(chosen) else (base.get("gold_pack_status") or "ABSENT"))
        )
        if not gold_set:
            gps = base.get("gold_pack_status") or "ABSENT"
        status[gps] += 1
        memories[qid] = _render(chosen, store, dates, gold_sids=gold_set or None)
        rows.append(
            {
                **base,
                "reader_context_ids": [rem_to_orig.get(s, s) for s in chosen],
                "reader_context_ids_remapped": chosen,
                "retrieved_session_ids": [rem_to_orig.get(s, s) for s in chosen],
                "gold_pack_status": gps,
                "pack_mode": f"pres_{position}_{filler_kind}",
                "n_sessions": len(chosen),
                "gold_position": position,
                "filler_kind": filler_kind,
            }
        )
    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    set_name = f"union61_pres_{position}_{filler_kind}"
    out = ROOT / "results/lme" / f"S16-PACK-A72-M__{set_name}" / ts
    return _write_pack(
        out,
        arch=f"S16-PACK-pres-{position}-{filler_kind}",
        set_name=set_name,
        pack_mode=f"pres_{position}_{filler_kind}",
        rows=rows,
        memories=memories,
        extra={"position": position, "filler_kind": filler_kind, "seed": SEED, "gold_pack_status": dict(status)},
    )


def build_a72_chrono() -> Path:
    """Same A72 method sessions, reordered by session date."""
    preds = _preds(A72_PACK)
    method_mems = load_memories(A72_PACK)
    qids = sorted(preds)
    lg.require_guard("union61", qids)
    rows, memories = [], {}
    for qid in qids:
        base = preds[qid]
        store = _store(qid)
        dates = _dates_from_method_memory(method_mems.get(qid, ""))
        hist = base.get("history_session_ids") or []
        rem_to_orig = {_hist_sid(i): orig for i, orig in enumerate(hist)}
        chosen = list(base.get("reader_context_ids_remapped") or [])
        chosen.sort(key=lambda sid: (_parse_date_key(dates.get(sid, "")), sid))
        memories[qid] = _render(chosen, store, dates)
        rows.append(
            {
                **base,
                "reader_context_ids": [rem_to_orig.get(s, s) for s in chosen],
                "reader_context_ids_remapped": chosen,
                "retrieved_session_ids": [rem_to_orig.get(s, s) for s in chosen],
                "pack_mode": "a72_chrono",
            }
        )
    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    out = ROOT / "results/lme" / "S16-PACK-A72-M__union61_a72_chrono" / ts
    return _write_pack(
        out,
        arch="S16-PACK-a72-chrono",
        set_name="union61_a72_chrono",
        pack_mode="a72_chrono",
        rows=rows,
        memories=memories,
        extra={"note": "A72 method sessions in chronological order"},
    )


def build_dose(n_fillers: int, filler_kind: str = "random") -> Path:
    """Gold-first packs with exactly n_fillers (not capped to method-k).

    Factorial cells still pad to method session count via `_gold_and_fillers(..., k=None)`.
    Dose curve must vary filler count independently, so the filler pool is uncapped here.
    """
    preds = _preds(A72_PACK)
    method_mems = load_memories(A72_PACK)
    qids = sorted(preds)
    lg.require_guard("union61", qids)
    rows, memories, status = [], {}, Counter()
    for qid in qids:
        base = preds[qid]
        store = _store(qid)
        dates = _dates_from_method_memory(method_mems.get(qid, ""))
        # High k so filler_pool is not truncated to method session count (~5), which
        # previously made dose5/10/20 identical packs (2026-12-16 discovery).
        gold, fillers, rem_to_orig, kind = _gold_and_fillers(
            qid, base, store, filler_kind=filler_kind, k=64
        )
        if kind == "method_fallback":
            # gold-only empty → keep empty-ish method gold sessions only
            chosen = gold[: max(1, len(gold))]
            gold_set = set()
        else:
            chosen = gold + fillers[:n_fillers]
            gold_set = set(gold)
        # gold first
        if gold_set:
            chosen = [s for s in chosen if s in gold_set] + [s for s in chosen if s not in gold_set]
        gps = (
            "ALL"
            if gold_set and gold_set <= set(chosen)
            else ("PARTIAL" if gold_set & set(chosen) else (base.get("gold_pack_status") or "ABSENT"))
        )
        if not gold_set:
            gps = base.get("gold_pack_status") or "ABSENT"
        status[gps] += 1
        memories[qid] = _render(chosen, store, dates, gold_sids=gold_set or None)
        rows.append(
            {
                **base,
                "reader_context_ids": [rem_to_orig.get(s, s) for s in chosen],
                "reader_context_ids_remapped": chosen,
                "retrieved_session_ids": [rem_to_orig.get(s, s) for s in chosen],
                "gold_pack_status": gps,
                "pack_mode": f"dose_{n_fillers}_{filler_kind}",
                "n_fillers": n_fillers,
                "filler_kind": filler_kind,
                "n_sessions": len(chosen),
            }
        )
    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    set_name = f"union61_dose{n_fillers}_{filler_kind}"
    out = ROOT / "results/lme" / f"S16-PACK-A72-M__{set_name}" / ts
    return _write_pack(
        out,
        arch=f"S16-PACK-dose{n_fillers}-{filler_kind}",
        set_name=set_name,
        pack_mode=f"dose_{n_fillers}_{filler_kind}",
        rows=rows,
        memories=memories,
        extra={"n_fillers": n_fillers, "filler_kind": filler_kind, "gold_position": "first", "seed": SEED, "gold_pack_status": dict(status)},
    )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["factorial", "chrono", "dose", "all"], default="factorial")
    args = ap.parse_args()
    built = []
    if args.mode in ("factorial", "all"):
        for pos in POSITIONS:
            for fill in FILLERS:
                p = build_factorial_cell(pos, fill)
                built.append({"mode": f"pres_{pos}_{fill}", "path": str(p.relative_to(ROOT))})
                print(json.dumps(built[-1]))
    if args.mode in ("chrono", "all"):
        p = build_a72_chrono()
        built.append({"mode": "a72_chrono", "path": str(p.relative_to(ROOT))})
        print(json.dumps(built[-1]))
    if args.mode in ("dose", "all"):
        for n in (0, 2, 5, 10, 20):
            p = build_dose(n, "random")
            built.append({"mode": f"dose_{n}_random", "path": str(p.relative_to(ROOT))})
            print(json.dumps(built[-1]))
        for n in (0, 10):
            p = build_dose(n, "hard")
            built.append({"mode": f"dose_{n}_hard", "path": str(p.relative_to(ROOT))})
            print(json.dumps(built[-1]))


if __name__ == "__main__":
    main()
