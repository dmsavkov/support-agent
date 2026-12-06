#!/usr/bin/env python3
"""s14 0-call pack builder CLI (plan.md section 2, "Packs"). No LLM call is made, ever.

  reproduce  rebuild a saved run's packs with the NoLLM pipeline and compare the <memory> text byte for byte.
  build      write a run-like folder under results/lme/S14-PACK-<arch>__<set>[-<mode>]/<ts>/ (mode: pack-only).
             --mode method | oracle | noise30k | noise100k | noise30k_random | noise100k_random | pack2x | pack4x

Every qid goes through the leak guard (`fresh*` sets: disjoint from all other ban sets; any set: never held-out 110).
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from collections import Counter
from pathlib import Path

from loguru import logger

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from analysis.s10.gold_mark import gold_spans_for_row  # noqa: E402
from analysis.s10.prompts_extract import load_memories  # noqa: E402
from lme import leak_guard as lg  # noqa: E402
from lme.s14_packs import (  # noqa: E402
    build_method_pack,
    gold_only,
    load_pairs,
    methods_for,
    expand_pack,
    noise_pack,
    noise_random_pack,
    oracle_at_k,
    sweep_pack,
    write_pack_run,
)

NOISE_CHARS = {"noise30k": 30_000 * 4, "noise100k": 100_000 * 4}  # ~4 chars per reader token
# Random distractors match the ranked noise arm's per-qid added_chars (not a fresh absolute budget).
NOISE_RANDOM = {"noise30k_random": "noise30k", "noise100k_random": "noise100k"}
NOISE_RANDOM_SEED = 20261206
EXPAND_FACTORS = {"pack2x": 2.0, "pack4x": 4.0}  # P1 bigger pack on M (method prefix + ranked fill)


def _qids(path: Path) -> list[str]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return data["ids"] if isinstance(data, dict) and "ids" in data else data


def _guard(set_name: str, qids: list[str]) -> None:
    held = lg.ban_sets()["heldout110"]
    hit = [q for q in qids if q in held]
    if hit:
        raise SystemExit(f"refusing {len(hit)} held-out qids (never read; count only)")
    lg.require_guard(set_name, qids)


def _cfg(arch: str, history: str | None):
    cfg, methods = methods_for(ROOT, arch)
    if history:
        cfg["data"]["history_path"] = history
    return cfg, methods


def reproduce(arch: str, run: Path, n: int, history: str | None) -> int:
    saved = load_memories(run)
    qids = [q for q in saved][:n]
    cfg, methods = _cfg(arch, history)
    bad = []
    for row, public, gold in load_pairs(ROOT, cfg, qids):
        pack = build_method_pack(cfg, methods, row, public, gold)
        if pack.memory_text != saved[public.qid]:
            bad.append(public.qid)
    logger.info("reproduce {} vs {}: {}/{} identical", arch, run.name, len(qids) - len(bad), len(qids))
    out = {"arch": arch, "run": str(run.relative_to(ROOT)), "n": len(qids), "identical": len(qids) - len(bad), "different": bad}
    print(json.dumps(out))
    return 0 if not bad else 1


def build(arch: str, qid_file: Path, set_name: str, mode: str, history: str | None, limit: int | None) -> Path:
    qids = _qids(qid_file)[:limit]
    _guard(set_name, qids)
    cfg, methods = _cfg(arch, history)
    setting = cfg["data"]["setting"]
    packs = []
    ratios, status_counts, unmatched = [], Counter(), []
    for row, public, gold in load_pairs(ROOT, cfg, qids):
        pack = build_method_pack(cfg, methods, row, public, gold)
        variant = None
        if mode == "oracle":
            variant = oracle_at_k(pack)
            ratios.append(variant["token_ratio"])
            if not variant["matched"]:
                unmatched.append(pack.qid)
        elif mode == "gold":
            # Gold answer sessions only — no distractor fill (retrieval-headroom read).
            variant = gold_only(pack)
            ratios.append(variant["token_ratio"])
        elif mode == "sweep3":
            variant = sweep_pack(pack)
            ratios.append(variant["token_ratio"])
        elif mode in NOISE_CHARS:
            variant = noise_pack(pack, NOISE_CHARS[mode])
            if variant["exhausted"]:
                unmatched.append(pack.qid)
        elif mode in NOISE_RANDOM:
            # Match each qid's ranked-noise added_chars so A/B compare similarity, not length.
            ranked = noise_pack(pack, NOISE_CHARS[NOISE_RANDOM[mode]])
            variant = noise_random_pack(pack, ranked["added_chars"], seed=NOISE_RANDOM_SEED)
            variant["ranked_added_chars"] = ranked["added_chars"]
            variant["matched_from"] = NOISE_RANDOM[mode]
            if variant["exhausted"]:
                unmatched.append(pack.qid)
        elif mode in EXPAND_FACTORS:
            variant = expand_pack(pack, EXPAND_FACTORS[mode])
            ratios.append(variant["token_ratio"])
            if variant["exhausted"]:
                unmatched.append(pack.qid)
        ids_rem = variant["session_ids"] if variant else pack.session_ids_remapped
        info = gold_spans_for_row(
            row,
            reader_context_ids=pack.to_original(ids_rem),
            ranked_session_ids=pack.to_original(pack.ranked_remapped),
            reader_context_ids_remapped=ids_rem,
        )
        status = info["gold_pack_status"]
        status_counts[status] += 1
        packs.append((pack, variant, status))
    ts = time.strftime("%Y%m%d_%H%M%S", time.gmtime())
    suffix = "" if mode == "method" else f"-{mode}"
    out = ROOT / "results/lme" / f"S14-PACK-{arch.removeprefix('S14-PACK-')}__{set_name}{suffix}" / ts
    write_pack_run(out, packs, arch=arch, set_name=set_name, setting=setting, mode=mode)
    # Round trip: every row must load back from prompts.md with the memory text it was built from. Distractor sessions can
    # carry `## <word>` headings that used to cut a row (audit S3 #1); this catches any such regression at build time.
    loaded = load_memories(out, {p.qid for p, _, _ in packs})
    # prompts.md is re-read with universal newlines, so CRLF inside raw session text (present in some distractor sessions) comes
    # back as LF; the saved pack is what the reader sees, so compare modulo line-ending style.
    norm = lambda t: None if t is None else t.replace("\r\n", "\n").replace("\r", "\n")  # noqa: E731
    bad = [p.qid for p, v, _ in packs if norm(loaded.get(p.qid)) != norm(v["memory_text"] if v else p.memory_text)]
    if bad:
        raise SystemExit(f"pack round-trip failed for {len(bad)} qids: {bad[:5]}")
    summary = {"gold_pack_status": dict(status_counts), "unmatched_or_exhausted": unmatched}
    if ratios:
        summary["token_ratio_min_max"] = [min(ratios), max(ratios)]
    (out / "pack-summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    logger.info("{} {} {}: {}", arch, set_name, mode, summary)
    print(out)
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("reproduce")
    r.add_argument("--arch", required=True)
    r.add_argument("--run", required=True, type=Path)
    r.add_argument("--n", type=int, default=10)
    r.add_argument("--history")
    b = sub.add_parser("build")
    b.add_argument("--arch", required=True)
    b.add_argument("--qids", required=True, type=Path)
    b.add_argument("--set-name", required=True)
    b.add_argument(
        "--mode",
        default="method",
        choices=["method", "oracle", "gold", "sweep3", *NOISE_CHARS, *NOISE_RANDOM, *EXPAND_FACTORS],
    )
    b.add_argument("--history")
    b.add_argument("--limit", type=int)
    args = ap.parse_args()
    if args.cmd == "reproduce":
        raise SystemExit(reproduce(args.arch, (ROOT / args.run).resolve(), args.n, args.history))
    build(args.arch, args.qids, args.set_name, args.mode, args.history, args.limit)


if __name__ == "__main__":
    main()
