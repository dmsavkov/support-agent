#!/usr/bin/env python3
"""s14 V6 (S1d), 0 LLM calls: how many dense-index units exceed the embedder's 512-token window.

Units are built with the repo's own builders (lme.units, lme.pipeline._session_piece_items), the same code the
A72 / A75 (session), A74 (400-word pieces) and A82 (user turns) arms index. Counting uses the tokenizer of the
embedder the configs name (fastembed BAAI/bge-small-en-v1.5), loaded from the local fastembed cache.

Rule (methods V6): a large truncated share means S4 (re-index on chunked units) is mandatory before any
saturation claim. "Large" is operationalised here as FLAG_SHARE (see below), applied to either measure.

Sampling avoids the held-out 110 (confirm150 - val40) and the fresh_v2 candidate pool: S rows are drawn from the
development ban sets (pool120, hard30, mini, val40, union61, fresh_v1) minus held-out; M rows from data/bench/m_*.json.
M history (2.7 GB) is never json.load-ed.

Output: spec/stages/s14-closeout/checks/truncation-audit.{json,md}
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
from collections import defaultdict
from pathlib import Path
from typing import Callable, Iterable, Sequence

import numpy as np
from loguru import logger

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lme import leak_guard as lg  # noqa: E402
from lme.data import to_pair  # noqa: E402
from lme.pipeline import _session_piece_items  # noqa: E402
from lme.units import sessions_to_items, turns_to_items  # noqa: E402

STAGE = ROOT / "spec/stages/s14-closeout"
OUT_JSON = STAGE / "checks/truncation-audit.json"
OUT_MD = STAGE / "checks/truncation-audit.md"
LIMIT = 512
SEED = 20261130
N_S = 60
N_M = 20
# Operational reading of "large share": 10 % of units over the window, or 10 % of all unit tokens cut off.
FLAG_SHARE = 0.10
ARMS = ("A72", "A75", "A74", "A82")
BGE_SNAPSHOT_GLOB = "cache/models/models--Qdrant--bge-small-en-v1.5-onnx-Q/snapshots/*/tokenizer.json"

CountTokens = Callable[[str], int]


def audit_token_counts(counts: Sequence[int], limit: int = LIMIT) -> dict:
    """Summarise per-unit token counts. Over-limit units are listed in `flagged`, never silently cut."""
    arr = np.asarray(list(counts), dtype=np.int64)
    n = int(arr.size)
    if n == 0:
        return {
            "n_units": 0, "n_over": 0, "share_over": 0.0, "median_tokens": 0.0, "p90_tokens": 0.0,
            "total_tokens": 0, "cut_tokens": 0, "cut_share_token_weighted": 0.0, "flagged": [], "limit": limit,
        }
    over = arr > limit
    cut = np.where(over, arr - limit, 0)
    total = int(arr.sum())
    return {
        "n_units": n,
        "n_over": int(over.sum()),
        "share_over": float(over.mean()),
        "median_tokens": float(np.median(arr)),
        "p90_tokens": float(np.percentile(arr, 90)),
        "total_tokens": total,
        "cut_tokens": int(cut.sum()),
        "cut_share_token_weighted": float(cut.sum() / total) if total else 0.0,
        "flagged": [
            {"index": int(i), "tokens": int(arr[i]), "cut_tokens": int(cut[i])} for i in np.flatnonzero(over)
        ],
        "limit": limit,
    }


def audit_units(texts: Iterable[str], count_tokens: CountTokens, limit: int = LIMIT) -> dict:
    """`count_tokens` is any str -> int callable (the real tokenizer in the script, a stub in tests)."""
    return audit_token_counts([count_tokens(t) for t in texts], limit)


def arm_flag(stats: dict, flag_share: float = FLAG_SHARE) -> bool:
    return stats["share_over"] >= flag_share or stats["cut_share_token_weighted"] >= flag_share


def flag_basis(stats: dict, flag_share: float = FLAG_SHARE) -> list[str]:
    basis = []
    if stats["share_over"] >= flag_share:
        basis.append("units_over_share")
    if stats["cut_share_token_weighted"] >= flag_share:
        basis.append("token_weighted_cut_share")
    return basis


def load_bge_counter(root: Path = ROOT) -> tuple[CountTokens, dict]:
    """Token counter backed by the cached bge-small tokenizer.json (truncation off, special tokens counted)."""
    from tokenizers import Tokenizer

    hits = sorted(root.glob(BGE_SNAPSHOT_GLOB))
    if not hits:
        raise FileNotFoundError(f"bge-small tokenizer.json not found under {root}/{BGE_SNAPSHOT_GLOB}")
    shown = hits[0]
    path = shown.resolve()
    tok = Tokenizer.from_file(str(path))
    tok.no_truncation()
    tok.no_padding()
    meta = {
        "embedder_model": "BAAI/bge-small-en-v1.5 (fastembed cache: Qdrant/bge-small-en-v1.5-onnx-Q)",
        "tokenizer_file": str(shown.relative_to(root)),
        "tokenizer_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "special_tokens_counted": True,
        "fallback_tokenizer": False,
    }
    return (lambda text: len(tok.encode(text or "").ids)), meta


def arm_unit_kind(arm: str, root: Path = ROOT) -> dict:
    """Read the arm's unit definition from its YAML merged over configs/base.yaml (no guessing)."""
    import yaml

    base = yaml.safe_load((root / "configs/base.yaml").read_text(encoding="utf-8"))
    over = yaml.safe_load((root / f"configs/archs/{arm}.yaml").read_text(encoding="utf-8"))
    methods = {**base.get("methods", {}), **over.get("methods", {})}
    return {
        "arm": arm,
        "unit": methods.get("unit"),
        "session_pieces": bool(methods.get("session_pieces")),
        "piece_tokens": int(methods.get("piece_tokens") or 400),
        "dense_backend": methods.get("dense_backend"),
        "k": methods.get("k"),
    }


def unit_texts_for_arm(spec: dict, instance, ids: tuple[str, ...]) -> list[str]:
    """Texts the dense encoder receives for this arm (`ItemIndex` embeds `item.key`)."""
    if spec["unit"] == "A-TURN":
        return [i.key for i in turns_to_items(instance, ids)]
    session_items = sessions_to_items(instance, ids)
    if spec["session_pieces"]:
        return [i.key for i in _session_piece_items(session_items, piece_tokens=spec["piece_tokens"])]
    return [i.key for i in session_items]


def stratified_sample(rows: Sequence[dict], n: int, seed: int) -> list[dict]:
    """Proportional allocation per question_type (largest remainder), seeded draw inside each type."""
    by_type: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        by_type[row["question_type"]].append(row)
    total = sum(len(v) for v in by_type.values())
    n = min(n, total)
    raw = {t: n * len(v) / total for t, v in by_type.items()}
    alloc = {t: int(x) for t, x in raw.items()}
    for t in sorted(raw, key=lambda t: (-(raw[t] - alloc[t]), t))[: n - sum(alloc.values())]:
        alloc[t] += 1
    rng = random.Random(seed)
    out: list[dict] = []
    for t in sorted(by_type):
        pool = sorted(by_type[t], key=lambda r: r["question_id"])
        out.extend(rng.sample(pool, min(alloc[t], len(pool))))
    return sorted(out, key=lambda r: r["question_id"])


def s_candidate_ids(root: Path = ROOT) -> set[str]:
    """Development-set S qids, held-out 110 and its `_abs` twins removed."""
    bans = lg.ban_sets(root)
    heldout = bans["heldout110"]
    heldout_bases = {lg.base_id(q) for q in heldout}
    dev = set().union(*(v for k, v in bans.items() if k != "heldout110"))
    return {q for q in dev if q not in heldout and lg.base_id(q) not in heldout_bases}


def stream_rows(path: Path, qids: set[str]) -> list[dict]:
    """Stream a big JSON array, keeping only wanted rows (the M file must never be json.load-ed)."""
    import ijson

    rows = []
    with path.open("rb") as fh:
        for row in ijson.items(fh, "item", use_float=True):
            if row["question_id"] in qids:
                rows.append(row)
    return rows


def load_m_rows(root: Path = ROOT) -> list[dict]:
    """Bench rows from data/bench/m_*.json, minus held-out ids and their `_abs` twins."""
    heldout_bases = {lg.base_id(q) for q in lg.ban_sets(root)["heldout110"]}
    seen: dict[str, dict] = {}
    n_dropped = 0
    for p in sorted((root / "data/bench").glob("m_*.json")):
        for row in json.loads(p.read_text(encoding="utf-8")):
            if lg.base_id(row["question_id"]) in heldout_bases:
                n_dropped += 1
                continue
            seen.setdefault(row["question_id"], row)
    logger.info("M bench rows: {} kept, {} held-out/twin rows dropped (ids not printed)", len(seen), n_dropped)
    return list(seen.values())


def assert_no_heldout(qids: Iterable[str], root: Path) -> None:
    found = lg.overlaps(qids, {"heldout110": lg.ban_sets(root)["heldout110"]})
    if found["exact"] or found["twin"]:
        n = {k: {n_: len(v) for n_, v in per.items()} for k, per in found.items() if per}
        raise SystemExit(f"audit sample overlaps the held-out set (counts only): {n}")


def run_audit(
    *,
    root: Path,
    count_tokens: CountTokens,
    tokenizer_meta: dict,
    s_rows: Sequence[dict],
    m_rows: Sequence[dict],
    arms: Sequence[str] = ARMS,
) -> dict:
    specs = {a: arm_unit_kind(a, root) for a in arms}
    counts: dict[str, dict[str, list[int]]] = {a: {"S": [], "M": []} for a in arms}
    per_unit_cache: dict[tuple, list[int]] = {}
    for setting, rows in (("S", s_rows), ("M", m_rows)):
        for n_row, row in enumerate(rows, 1):
            instance, _gold = to_pair(row)
            ids = tuple(s.session_id for s in instance.sessions)
            for arm, spec in specs.items():
                ckey = (row["question_id"], spec["unit"], spec["session_pieces"], spec["piece_tokens"])
                if ckey not in per_unit_cache:
                    texts = unit_texts_for_arm(spec, instance, ids)
                    per_unit_cache[ckey] = [count_tokens(t) for t in texts]
                counts[arm][setting].extend(per_unit_cache[ckey])
            logger.info("{} row {}/{} {} done ({} sessions)", setting, n_row, len(rows), row["question_id"], len(ids))
            per_unit_cache.clear()
    result_arms = {}
    for arm in arms:
        by_setting = {s: audit_token_counts(counts[arm][s]) for s in ("S", "M")}
        by_setting["all"] = audit_token_counts(counts[arm]["S"] + counts[arm]["M"])
        for st in by_setting.values():
            st["n_flagged_units"] = len(st["flagged"])
            st.pop("flagged")
        flag = any(arm_flag(by_setting[s]) for s in ("S", "M"))
        result_arms[arm] = {
            "unit_definition": specs[arm],
            "stats": by_setting,
            "flag_truncated": flag,
            "flag_basis": {s: flag_basis(by_setting[s]) for s in ("S", "M")},
            "s4_mandatory_before_saturation_claim": flag,
        }
        logger.info(
            "{}: S over={:.1%} cut={:.1%} | M over={:.1%} cut={:.1%} | flag={}",
            arm,
            by_setting["S"]["share_over"], by_setting["S"]["cut_share_token_weighted"],
            by_setting["M"]["share_over"], by_setting["M"]["cut_share_token_weighted"], flag,
        )
    return {
        "check": "V6 truncation audit (s14 S1d)",
        "calls": 0,
        "limit_tokens": LIMIT,
        "flag_rule": {
            "methods_v6": "large share truncated -> S4 (chunked-unit dense/reranker rerun) is mandatory before any saturation claim",
            "operationalisation": f"flag = share of units > {LIMIT} tokens >= {FLAG_SHARE:.0%} OR token-weighted cut-off share >= {FLAG_SHARE:.0%}, in S or M",
        },
        "tokenizer": tokenizer_meta,
        "sample": {
            "S": {"n": len(s_rows), "seed": SEED, "qids": sorted(r["question_id"] for r in s_rows),
                  "types": _type_counts(s_rows)},
            "M": {"n": len(m_rows), "seed": SEED, "qids": sorted(r["question_id"] for r in m_rows),
                  "types": _type_counts(m_rows)},
        },
        "arms": result_arms,
    }


def _type_counts(rows: Sequence[dict]) -> dict[str, int]:
    out: dict[str, int] = defaultdict(int)
    for r in rows:
        out[r["question_type"]] += 1
    return dict(sorted(out.items()))


def render_md(res: dict) -> str:
    tk = res["tokenizer"]
    lines = [
        "# V6 truncation audit (s14 S1d)",
        "",
        f"0 LLM calls. Window = {res['limit_tokens']} tokens (bge-small `max_position_embeddings=512`; fastembed truncates there).",
        "",
        "## Rule",
        "",
        f"- methods V6: {res['flag_rule']['methods_v6']}.",
        f"- Operational threshold used here: {res['flag_rule']['operationalisation']}.",
        "- Hybrid arms (A72/A75/A74/A82) also use BM25 over the full text, so truncation affects only the dense half of the RRF fusion.",
        "",
        "## Tokenizer",
        "",
        f"- Embedder: {tk['embedder_model']} (configs/base.yaml + archs A72/A75/A74/A82: `dense_backend: fastembed`).",
        f"- Tokenizer file: `{tk['tokenizer_file']}` (sha256 `{tk['tokenizer_sha256'][:16]}...`), special tokens counted, truncation off.",
        f"- Fallback tokenizer used: {'YES' if tk['fallback_tokenizer'] else 'no'}. The cross-encoder (MiniLM) is not used by these arms.",
        "",
        "## Sample",
        "",
        f"- S: {res['sample']['S']['n']} questions, stratified by type (seed {res['sample']['S']['seed']}), types {res['sample']['S']['types']}.",
        f"- M: {res['sample']['M']['n']} questions from `data/bench/m_*.json`, types {res['sample']['M']['types']}.",
        "- Neither sample contains held-out ids (asserted, counts only).",
        "",
        "## Results",
        "",
        "| arm | setting | units | share > 512 | median tok | p90 tok | cut-off share (token-weighted) |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for arm, a in res["arms"].items():
        for s in ("S", "M"):
            st = a["stats"][s]
            lines.append(
                f"| {arm} | {s} | {st['n_units']} | {st['share_over']:.1%} | {st['median_tokens']:.0f} | "
                f"{st['p90_tokens']:.0f} | {st['cut_share_token_weighted']:.1%} |"
            )
    lines += ["", "## Verdict per arm", "", "| arm | unit | truncation flag | triggered by (S / M) | S4 mandatory before saturation claim |", "|---|---|---|---|---|"]
    for arm, a in res["arms"].items():
        u = a["unit_definition"]
        unit = f"{u['unit']}" + (f" + {u['piece_tokens']}-word pieces" if u["session_pieces"] else "")
        basis = " / ".join(",".join(a["flag_basis"][s]) or "-" for s in ("S", "M"))
        lines.append(f"| {arm} | {unit} | {'YES' if a['flag_truncated'] else 'no'} | {basis} | {'YES' if a['s4_mandatory_before_saturation_claim'] else 'no'} |")
    lines += ["", "A72 and A75 index identical units (they differ only in k)."]
    return "\n".join(lines) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--n-s", type=int, default=N_S)
    ap.add_argument("--n-m", type=int, default=N_M)
    args = ap.parse_args()
    root = args.root

    count_tokens, meta = load_bge_counter(root)
    logger.info("tokenizer {} sha256={}", meta["tokenizer_file"], meta["tokenizer_sha256"][:12])

    cand = s_candidate_ids(root)
    logger.info("S candidate pool (dev sets minus held-out): {} qids", len(cand))
    s_pool = stream_rows(root / "data/longmemeval_s_cleaned.json", cand)
    s_rows = stratified_sample(s_pool, args.n_s, SEED)
    m_rows = stratified_sample(load_m_rows(root), args.n_m, SEED)
    assert_no_heldout([r["question_id"] for r in s_rows + m_rows], root)
    logger.info("sample: S={} M={}", len(s_rows), len(m_rows))

    res = run_audit(root=root, count_tokens=count_tokens, tokenizer_meta=meta, s_rows=s_rows, m_rows=m_rows)
    out_json, out_md = root / OUT_JSON.relative_to(ROOT), root / OUT_MD.relative_to(ROOT)
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(res, indent=2), encoding="utf-8")
    out_md.write_text(render_md(res), encoding="utf-8")
    logger.info("wrote {} and {}", out_json, out_md)


if __name__ == "__main__":
    main()
