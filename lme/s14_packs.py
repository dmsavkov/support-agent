"""s14 0-call pack builder (plan.md section 2, "Packs").

A reader pack is whatever `run_pipeline` hands the reader for an arch: with `B-STOREALL` + `D-RAW` the pipeline needs
no LLM, so packs are rebuilt by calling it with an LLM object whose `chat` raises. A single call would mean the
arch is not pack-only and aborts the build. Oracle-at-k and noise packs reuse the same items and ranking.

Why char counts for the oracle token match: the oracle and method packs are English chat text rendered by the same
template, so a char ratio tracks the reader-token ratio closely. The ratio is stored on every row so the claim is
checkable, and the plan's +-5 % band is applied to it.
"""

from __future__ import annotations

import hashlib
import json
import random
import time
from dataclasses import dataclass
from pathlib import Path

from loguru import logger

from lme.config import history_path, load_run_config
from lme.data import load_rows, to_pair
from lme.pipeline import run_pipeline
from lme.prompts import SYSTEM_READER_V1, assemble_memory, build_reader_messages
from lme.types import Gold, MemoryItem, PublicInstance

TOKEN_BAND = 0.05


class NoLLMCalled(RuntimeError):
    """A pack build tried to call a model."""


class NoLLM:
    """Stand-in LLM for 0-call pack builds. Any `chat` is a bug in the arch, not something to absorb."""

    calls = 0

    def chat(self, *args, **kwargs):
        raise NoLLMCalled("pack builds are 0-call; this arch needs an LLM and cannot be pack-built")


@dataclass
class Pack:
    qid: str
    public: PublicInstance
    gold: Gold
    row: dict
    messages: list[dict]
    memory_text: str
    session_ids_remapped: list[str]
    ranked_remapped: list[str]
    store_items: list[MemoryItem]
    methods: dict

    @property
    def id_map(self) -> dict[str, str]:
        return {
            s.session_id: self.gold.context_session_ids[i]
            for i, s in enumerate(self.public.sessions)
            if i < len(self.gold.context_session_ids)
        }

    def to_original(self, ids: list[str]) -> list[str]:
        m = self.id_map
        return [m.get(i, i) for i in ids]


def methods_for(root: Path, arch: str) -> tuple[dict, dict]:
    cfg = load_run_config(root, arch)
    methods = dict(cfg.get("methods") or {})
    methods["_root"] = str(root)
    return cfg, methods


def load_pairs(root: Path, cfg: dict, qids: list[str]) -> list[tuple[dict, PublicInstance, Gold]]:
    rows = {r["question_id"]: r for r in load_rows(history_path(root, cfg))}
    missing = [q for q in qids if q not in rows]
    if missing:
        raise KeyError(f"qids missing from {history_path(root, cfg)}: {missing[:5]}")
    out = []
    for q in qids:
        public, gold = to_pair(rows[q])
        out.append((rows[q], public, gold))
    return out


def build_method_pack(cfg: dict, methods: dict, row: dict, public: PublicInstance, gold: Gold) -> Pack:
    q_methods = dict(methods)
    q_methods["_question_type"] = gold.question_type
    pipe = run_pipeline(
        NoLLM(),
        public,
        gold,
        q_methods,
        reader_model=cfg["reader"]["model"],
        write_model=cfg["writer"]["model"],
        max_tokens=int(cfg["writer"]["max_tokens"]),
        query_max_tokens=int(cfg["query"]["max_tokens"]),
        temperature=float(cfg["budget"]["temperature"]),
    )
    return Pack(
        qid=public.qid,
        public=public,
        gold=gold,
        row=row,
        messages=pipe.messages,
        memory_text=pipe.assembled.memory_text,
        session_ids_remapped=list(pipe.assembled.session_ids),
        ranked_remapped=list(pipe.ranked_session_ids),
        store_items=list(pipe.store_items),
        methods=q_methods,
    )


def _render(pack: Pack, items: list[MemoryItem], scores: dict[str, float]) -> tuple[list[dict], str, list[str]]:
    assembled = assemble_memory(items, scores, pack.methods)
    messages = build_reader_messages(pack.public, memory=assembled.memory_text, methods=pack.methods)
    return messages, assembled.memory_text, list(assembled.session_ids)


def _items_by_session(pack: Pack) -> dict[str, list[MemoryItem]]:
    out: dict[str, list[MemoryItem]] = {}
    for it in pack.store_items:
        out.setdefault(it.session_id, []).append(it)
    return out


def _gold_session_ids(pack: Pack) -> list[str]:
    """Remapped gold answer session ids that exist in this pack's store (order preserved)."""
    inv = {orig: rem for rem, orig in pack.id_map.items()}
    return list(dict.fromkeys(inv[g] for g in pack.gold.answer_session_ids if g in inv))


def gold_only(pack: Pack) -> dict:
    """Memory = gold answer sessions only (no distractor fill). `_abs` / no-gold rows keep the method pack.

    Used for a pure retrieval-headroom read: same prompt as the method pack, but only gold evidence.
    """
    if pack.qid.endswith("_abs") or not pack.gold.answer_session_ids:
        return {
            "oracle_kind": "method_pack",
            "messages": pack.messages,
            "memory_text": pack.memory_text,
            "session_ids": pack.session_ids_remapped,
            "method_pack_ids": pack.to_original(pack.session_ids_remapped),
            "oracle_pack_ids": pack.to_original(pack.session_ids_remapped),
            "n_gold_in_method_pack": 0,
            "token_ratio": 1.0,
            "matched": True,
        }
    by_sid = _items_by_session(pack)
    chosen = _gold_session_ids(pack)
    items = [it for sid in chosen for it in by_sid.get(sid, [])]
    scores = {it.item_id: float(len(items) - i) for i, it in enumerate(items)}
    messages, memory, sids_out = _render(pack, items, scores)
    target = len(pack.memory_text)
    ratio = len(memory) / target if target else 1.0
    return {
        "oracle_kind": "gold_only",
        "messages": messages,
        "memory_text": memory,
        "session_ids": sids_out,
        "method_pack_ids": pack.to_original(pack.session_ids_remapped),
        "oracle_pack_ids": pack.to_original(chosen),
        "n_gold_in_method_pack": sum(
            1 for g in pack.gold.answer_session_ids if g in set(pack.to_original(pack.session_ids_remapped))
        ),
        "token_ratio": round(ratio, 4),
        "matched": True,
    }


def oracle_at_k(pack: Pack) -> dict:
    """Gold sessions first, then top-ranked non-gold sessions until the method's k and size (+-5 %) are matched.

    `_abs` rows have no gold sessions: they keep the method pack (`oracle_kind="method_pack"`).
    Returns messages/memory plus the audit fields named in the plan.
    """
    k = len(pack.session_ids_remapped)
    if pack.qid.endswith("_abs") or not pack.gold.answer_session_ids:
        return {
            "oracle_kind": "method_pack",
            "messages": pack.messages,
            "memory_text": pack.memory_text,
            "session_ids": pack.session_ids_remapped,
            "method_pack_ids": pack.to_original(pack.session_ids_remapped),
            "oracle_pack_ids": pack.to_original(pack.session_ids_remapped),
            "n_gold_in_method_pack": 0,
            "token_ratio": 1.0,
            "matched": True,
        }
    by_sid = _items_by_session(pack)
    chosen: list[str] = _gold_session_ids(pack)
    rest = [s for s in pack.ranked_remapped if s not in set(chosen)]
    target = len(pack.memory_text)

    def build(sids: list[str]):
        items = [it for sid in sids for it in by_sid.get(sid, [])]
        # Gold first = rank 0..; scores descend so the "relevance" order puts gold on top, as a perfect ranker would.
        scores = {it.item_id: float(len(items) - i) for i, it in enumerate(items)}
        return _render(pack, items, scores)

    messages, memory, sids_out = build(chosen)
    pos = 0
    while pos < len(rest) and (len(chosen) < k or len(memory) < target * (1 - TOKEN_BAND)):
        chosen.append(rest[pos])
        pos += 1
        messages, memory, sids_out = build(chosen)
    ratio = len(memory) / target if target else 1.0
    return {
        "oracle_kind": "oracle_at_k",
        "messages": messages,
        "memory_text": memory,
        "session_ids": sids_out,
        "method_pack_ids": pack.to_original(pack.session_ids_remapped),
        "oracle_pack_ids": pack.to_original(chosen),
        "n_gold_in_method_pack": sum(1 for g in pack.gold.answer_session_ids if g in set(pack.to_original(pack.session_ids_remapped))),
        "token_ratio": round(ratio, 4),
        "matched": abs(ratio - 1.0) <= TOKEN_BAND,
    }


def _noise_fill(pack: Pack, extra_chars: int, pool: list[str], *, tight: bool = False) -> dict:
    """Oracle prefix plus `pool` sessions until `extra_chars` are added (shared by ranked/random noise).

    `tight=True` (random arm): prefer the next shuffled session that stays within 10% of the target
    length so A/B token counts stay matched; fall back to the closest overshoot if none fit.
    """
    base = oracle_at_k(pack)
    by_sid = _items_by_session(pack)
    inv = {orig: rem for rem, orig in pack.id_map.items()}
    have = [inv.get(o, o) for o in base["oracle_pack_ids"]]
    order = list(have)
    target = len(base["memory_text"]) + extra_chars
    remaining = list(pool)
    cap = int(target * 1.10) if tight else None

    def build(sids):
        items = [it for sid in sids for it in by_sid.get(sid, [])]
        scores = {it.item_id: float(len(items) - i) for i, it in enumerate(items)}
        return _render(pack, items, scores)

    messages, memory, sids_out = build(order)
    while remaining and len(memory) < target:
        if not tight:
            order.append(remaining.pop(0))
            messages, memory, sids_out = build(order)
            continue
        # Prefer a session that reaches toward target without blowing past 1.10× target.
        pick = None
        for i, sid in enumerate(remaining):
            _, mem_t, _ = build(order + [sid])
            if len(mem_t) <= cap:
                pick = i
                break
        if pick is None:
            pick = min(range(len(remaining)), key=lambda i: abs(len(build(order + [remaining[i]])[1]) - target))
        order.append(remaining.pop(pick))
        messages, memory, sids_out = build(order)
    return {
        **base,
        "messages": messages,
        "memory_text": memory,
        "session_ids": sids_out,
        "oracle_pack_ids": pack.to_original(order),
        "added_chars": len(memory) - len(base["memory_text"]),
        "requested_extra_chars": extra_chars,
        "exhausted": len(memory) < target,
    }


def _non_gold_pool(pack: Pack) -> list[str]:
    """Non-gold session ids: retrieval-ranked first, then any unranked sessions (deterministic order)."""
    base = oracle_at_k(pack)
    inv = {orig: rem for rem, orig in pack.id_map.items()}
    have = {inv.get(o, o) for o in base["oracle_pack_ids"]}
    ranked_rest = [s for s in pack.ranked_remapped if s not in have]
    unranked = [
        s.session_id
        for s in pack.public.sessions
        if s.session_id not in have and s.session_id not in set(ranked_rest)
    ]
    return ranked_rest + unranked


def noise_pack(pack: Pack, extra_chars: int) -> dict:
    """Oracle pack plus non-gold sessions (descending retrieval rank, deterministic) until `extra_chars` are added.

    Gold sessions keep their oracle rank (first). `_abs` rows add noise to the method pack instead.
    First distractors are the hardest retrieval negatives.
    """
    return {**_noise_fill(pack, extra_chars, _non_gold_pool(pack)), "distractor_kind": "ranked"}


def noise_random_pack(pack: Pack, extra_chars: int, *, seed: int = 20261206) -> dict:
    """Oracle pack plus randomly ordered non-gold sessions until `extra_chars` (token-matched to ranked noise).

    Same char budget as `noise_pack`, but the filler order is a seeded per-qid shuffle. Use this as the
    control when asking whether similar distractors — not length — drive the gold-only gap.
    """
    pool = _non_gold_pool(pack)
    rng = random.Random(f"{seed}:{pack.qid}")
    rng.shuffle(pool)
    return {
        **_noise_fill(pack, extra_chars, pool, tight=True),
        "distractor_kind": "random",
        "random_seed": seed,
    }


def expand_pack(pack: Pack, factor: float) -> dict:
    """Method pack plus more retrieval-ranked sessions until ~`factor` × method `memory_text` chars (P1 bigger pack).

    Keeps the method pack prefix (retrieval order), then appends unused ranked sessions. Raises gold-in-pack
    odds on M without switching to oracle-first. `factor` 2.0 / 4.0 → pack2x / pack4x.
    """
    if factor < 1.0:
        raise ValueError(f"expand_pack factor must be >= 1, got {factor}")
    by_sid = _items_by_session(pack)
    order = list(pack.session_ids_remapped)
    have = set(order)
    pool = [s for s in pack.ranked_remapped if s not in have]
    pool += [
        s.session_id
        for s in pack.public.sessions
        if s.session_id not in have and s.session_id not in set(pool)
    ]
    target = max(len(pack.memory_text), int(len(pack.memory_text) * factor))

    def build(sids):
        items = [it for sid in sids for it in by_sid.get(sid, [])]
        scores = {it.item_id: float(len(items) - i) for i, it in enumerate(items)}
        return _render(pack, items, scores)

    messages, memory, sids_out = build(order)
    pos = 0
    while pos < len(pool) and len(memory) < target:
        order.append(pool[pos])
        pos += 1
        messages, memory, sids_out = build(order)
    return {
        "oracle_kind": "expand",
        "messages": messages,
        "memory_text": memory,
        "session_ids": sids_out,
        "method_pack_ids": pack.to_original(pack.session_ids_remapped),
        "oracle_pack_ids": pack.to_original(order),
        "expand_factor": factor,
        "method_chars": len(pack.memory_text),
        "added_chars": len(memory) - len(pack.memory_text),
        "target_chars": target,
        "exhausted": len(memory) < target,
        "token_ratio": round(len(memory) / len(pack.memory_text), 4) if pack.memory_text else 1.0,
    }


def sweep_sessions(pack: Pack, k_add: int = 3) -> list[str]:
    """Q3 entity sweep: top BM25 sessions (remapped ids) for the question's content words that the pack does not hold."""
    from lme.retrieve import ItemIndex
    from lme.s14_query import main_entity

    index = ItemIndex(pack.store_items)
    have, added = set(pack.session_ids_remapped), []
    for item_id, score in index.bm25(main_entity(pack.public.question)):
        sid = index.by_id[item_id].session_id
        if score <= 0:
            break
        if sid not in have and sid not in added:
            added.append(sid)
        if len(added) >= k_add:
            break
    return added


def sweep_pack(pack: Pack, k_add: int = 3) -> dict:
    """Method pack plus the swept sessions appended after it (the method's own text and order are untouched)."""
    added = sweep_sessions(pack, k_add)
    by_sid = _items_by_session(pack)
    items = [it for sid in added for it in by_sid.get(sid, [])]
    extra = _render(pack, items, {it.item_id: 0.0 for it in items})[1] if items else ""
    memory = pack.memory_text + ("\n\n" + extra if extra else "")
    messages = build_reader_messages(pack.public, memory=memory, methods=pack.methods)
    return {
        "oracle_kind": "sweep",
        "messages": messages,
        "memory_text": memory,
        "session_ids": list(pack.session_ids_remapped) + added,
        "method_pack_ids": pack.to_original(pack.session_ids_remapped),
        "swept_ids": pack.to_original(added),
        "added_chars": len(memory) - len(pack.memory_text),
        "token_ratio": round(len(memory) / len(pack.memory_text), 4) if pack.memory_text else 1.0,
    }


# ~1.5k reader tokens for the standing profile add-on (methods.md Q4/Q5); char proxy matches noise_pack (4 chars/token).
STANDING_EXTRA_CHARS = 1500 * 4


def standing_pack(pack: Pack, queries: tuple[str, ...] | list[str], extra_chars: int = STANDING_EXTRA_CHARS) -> dict:
    """Method pack plus sessions hit by standing BM25 queries, appended until `extra_chars` (Q4/Q5 profile pack)."""
    from lme.retrieve import ItemIndex

    index = ItemIndex(pack.store_items)
    by_sid = _items_by_session(pack)
    have = set(pack.session_ids_remapped)
    scores: dict[str, float] = {}
    for q in queries:
        for item_id, score in index.bm25(q):
            if score <= 0:
                continue
            sid = index.by_id[item_id].session_id
            if sid in have:
                continue
            scores[sid] = max(scores.get(sid, 0.0), float(score))
    ranked = [sid for sid, _ in sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))]
    added: list[str] = []
    memory = pack.memory_text
    for sid in ranked:
        items = by_sid.get(sid, [])
        if not items:
            continue
        chunk = _render(pack, items, {it.item_id: 0.0 for it in items})[1]
        if added and len(memory) + 2 + len(chunk) - len(pack.memory_text) > extra_chars:
            break
        added.append(sid)
        memory = memory + ("\n\n" + chunk if chunk else "")
        if len(memory) - len(pack.memory_text) >= extra_chars:
            break
    messages = build_reader_messages(pack.public, memory=memory, methods=pack.methods)
    return {
        "oracle_kind": "standing",
        "messages": messages,
        "memory_text": memory,
        "session_ids": list(pack.session_ids_remapped) + added,
        "method_pack_ids": pack.to_original(pack.session_ids_remapped),
        "standing_ids": pack.to_original(added),
        "standing_queries": list(queries),
        "added_chars": len(memory) - len(pack.memory_text),
        "token_ratio": round(len(memory) / len(pack.memory_text), 4) if pack.memory_text else 1.0,
    }


def prediction_row(pack: Pack, variant: dict | None, gold_status: str | None, setting: str) -> dict:
    ids_rem = variant["session_ids"] if variant else pack.session_ids_remapped
    ids_orig = pack.to_original(ids_rem)
    return {
        "question_id": pack.qid,
        "ability": pack.gold.ability,
        "deletion_abstention": bool(pack.gold.expect_abstain),
        "question_type": pack.gold.question_type,
        "question_date": pack.public.question_date_label,
        "question": pack.public.question,
        "gold": pack.gold.answer,
        "evidence_ids": list(pack.gold.answer_session_ids),
        "history_session_ids": list(pack.gold.context_session_ids),
        "reader_context_ids": ids_orig,
        "retrieved_session_ids": ids_orig,
        "ranked_session_ids": pack.to_original(pack.ranked_remapped),
        "reader_context_ids_remapped": ids_rem,
        "setting": setting,
        "gold_pack_status": gold_status,
        **({k: v for k, v in variant.items() if k not in {"messages", "memory_text", "session_ids"}} if variant else {}),
    }


def write_pack_run(out: Path, packs: list[tuple[Pack, dict | None, str | None]], *, arch: str, set_name: str, setting: str, mode: str) -> Path:
    """Run-like folder (prompts.md + predictions.jsonl + manifest.json). `real_calls` is 0 and `mode` is pack-only."""
    out.mkdir(parents=True, exist_ok=True)
    chunks = ["# Reader prompts\n", "System prompt:\n", SYSTEM_READER_V1, ""]
    with (out / "predictions.jsonl").open("w", encoding="utf-8") as fh:
        for pack, variant, status in packs:
            messages = variant["messages"] if variant else pack.messages
            chunks.append(f"## {pack.qid}\n\n{messages[1]['content']}\n")
            fh.write(json.dumps(prediction_row(pack, variant, status, setting), ensure_ascii=False) + "\n")
    (out / "prompts.md").write_text("\n".join(chunks), encoding="utf-8")
    sha = hashlib.sha256((out / "prompts.md").read_bytes()).hexdigest()
    manifest = {
        "arch": arch,
        "set": set_name,
        "setting": setting,
        "mode": "pack-only",
        "pack_mode": mode,
        "real_calls": 0,
        "llm_calls": 0,
        "n": len(packs),
        "prompts_sha256": sha,
        "ts": time.strftime("%Y%m%d_%H%M%S", time.gmtime()),
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    logger.info("pack run {} written: {} qids, mode={}, sha {}", out, len(packs), mode, sha[:12])
    return out
