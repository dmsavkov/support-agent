#!/usr/bin/env python3
"""s15 0-call pack builders for B1 (no-context) and B2 (gold + random fillers).

Rebuilds packs from existing A72 union61 `items/*.store.jsonl` + S14-PACK predictions
(no need for the gitignored `data/` bench files).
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
    if not path.exists():
        raise FileNotFoundError(path)
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        out[row["session_id"]] = row.get("value") or ""
    return out


def _dates_from_method_memory(mem: str) -> dict[str, str]:
    dates = {}
    for m in HEADER_RE.finditer(mem):
        dates[m.group(1).strip()] = m.group(2).strip()
    return dates


def _render(
    session_ids: list[str],
    store: dict[str, str],
    dates: dict[str, str],
    *,
    gold_sids: set[str] | None = None,
) -> str:
    blocks = []
    for sid in session_ids:
        if sid not in store:
            raise SystemExit(f"pack render: session {sid!r} missing from A72 store (sid padding bug?)")
        text = store.get(sid, "")
        if gold_sids is not None and sid in gold_sids and len(text.strip()) < 20:
            raise SystemExit(
                f"pack render: gold session {sid!r} has empty/near-empty body "
                f"({len(text.strip())} chars); refusing broken gold_fill pack"
            )
        date = dates.get(sid, "unknown date")
        blocks.append(f"[id={sid} | {date}]\n{text}".rstrip())
    return "\n\n".join(blocks) + ("\n" if blocks else "")


def _write_pack(out_dir: Path, *, arch: str, set_name: str, pack_mode: str, rows: list[dict], memories: dict[str, str]) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    # prompts.md format expected by analysis.s10.prompts_extract.load_memories
    parts = ["# Reader prompts\n"]
    for qid, mem in memories.items():
        body = mem if mem.endswith("\n") or mem == "" else mem + "\n"
        # empty memory still needs a blank line inside the tags for the regex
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
    }
    (out_dir / "pack-summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    man = {
        "arch": arch,
        "set": set_name,
        "setting": "m",
        "mode": "pack-only",
        "pack_mode": pack_mode,
        "real_calls": 0,
        "llm_calls": 0,
        "n": len(rows),
        "prompts_sha256": hashlib.sha256((out_dir / "prompts.md").read_bytes()).hexdigest(),
        "ts": _utc(),
        "source_pack": str(A72_PACK.relative_to(ROOT)),
        "source_store": str(A72_RUN.relative_to(ROOT)),
    }
    (out_dir / "manifest.json").write_text(json.dumps(man, indent=2) + "\n", encoding="utf-8")
    return out_dir


def build_noctx(set_name: str = "union61_noctx") -> Path:
    preds = _preds(A72_PACK)
    qids = sorted(preds)
    lg.require_guard("union61", qids)
    held = lg.ban_sets()["heldout110"]
    if any(q in held for q in qids):
        raise SystemExit("held-out hit")
    rows = []
    memories = {}
    for qid in qids:
        base = preds[qid]
        row = {
            **base,
            "reader_context_ids": [],
            "reader_context_ids_remapped": [],
            "retrieved_session_ids": [],
            "ranked_session_ids": [],
            "gold_pack_status": "ABSENT",
            "pack_mode": "noctx",
        }
        rows.append(row)
        memories[qid] = ""  # no history
    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    out = ROOT / "results/lme" / f"S15-PACK-NOCTX__{set_name}" / ts
    return _write_pack(out, arch="S15-PACK-NOCTX", set_name=set_name, pack_mode="noctx", rows=rows, memories=memories)


def build_gold_fill(set_name: str = "union61_A72_gold_fill") -> Path:
    """Gold sessions + random non-gold from same haystack; session count = A72 method pack."""
    preds = _preds(A72_PACK)
    method_mems = load_memories(A72_PACK)
    qids = sorted(preds)
    lg.require_guard("union61", qids)
    rows = []
    memories = {}
    status = Counter()
    for qid in qids:
        base = preds[qid]
        store = _store(qid)
        hist = base.get("history_session_ids") or []
        # remapped id sNNN <-> history[N] — must match A72 store zero-padding
        orig_to_rem = {orig: _hist_sid(i) for i, orig in enumerate(hist)}
        rem_to_orig = {v: k for k, v in orig_to_rem.items()}

        method_rems = list(base.get("reader_context_ids_remapped") or [])
        k = len(method_rems)
        evidence = list(base.get("evidence_ids") or [])
        gold_rems = [orig_to_rem[e] for e in evidence if e in orig_to_rem]
        gold_set: set[str] = set()
        # _abs / no gold: keep method pack (same as gold_only)
        if qid.endswith("_abs") or not gold_rems:
            chosen = method_rems
            gps = base.get("gold_pack_status") or "ABSENT"
            kind = "method_pack"
        else:
            gold_set = set(gold_rems)
            non_gold = [sid for sid in store if sid not in gold_set]
            rng = random.Random(f"{SEED}:{qid}")
            rng.shuffle(non_gold)
            need = max(0, k - len(gold_rems))
            fillers = non_gold[:need]
            chosen = gold_rems + fillers
            # randomize positions of gold among the pack
            rng.shuffle(chosen)
            # if still short (tiny haystack), pad with method order leftovers
            if len(chosen) < k:
                for sid in method_rems:
                    if sid not in chosen:
                        chosen.append(sid)
                    if len(chosen) >= k:
                        break
            chosen = chosen[:k]
            gps = "ALL" if gold_set <= set(chosen) else ("PARTIAL" if gold_set & set(chosen) else "ABSENT")
            kind = "gold_fill"
        dates = _dates_from_method_memory(method_mems.get(qid, ""))
        mem = _render(chosen, store, dates, gold_sids=gold_set or None)
        row = {
            **base,
            "reader_context_ids": [rem_to_orig.get(s, s) for s in chosen],
            "reader_context_ids_remapped": chosen,
            "retrieved_session_ids": [rem_to_orig.get(s, s) for s in chosen],
            "gold_pack_status": gps,
            "pack_mode": kind,
            "n_gold_in_pack": sum(1 for s in chosen if s in set(gold_rems)),
            "n_sessions": len(chosen),
            "target_k": k,
            "gold_fill_seed": SEED,
        }
        status[gps] += 1
        rows.append(row)
        memories[qid] = mem
    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    out = ROOT / "results/lme" / f"S15-PACK-A72-M__{set_name}" / ts
    path = _write_pack(out, arch="S15-PACK-A72-M-gold_fill", set_name=set_name, pack_mode="gold_fill", rows=rows, memories=memories)
    (path / "pack-summary.json").write_text(
        json.dumps(
            {
                "pack_mode": "gold_fill",
                "match": "A72 method session count",
                "seed": SEED,
                "gold_pack_status": dict(status),
                "n": len(rows),
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    return path


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["noctx", "gold_fill", "both"], default="both")
    args = ap.parse_args()
    if args.mode in ("noctx", "both"):
        p = build_noctx()
        print(json.dumps({"mode": "noctx", "path": str(p.relative_to(ROOT))}))
    if args.mode in ("gold_fill", "both"):
        p = build_gold_fill()
        print(json.dumps({"mode": "gold_fill", "path": str(p.relative_to(ROOT))}))


if __name__ == "__main__":
    main()
