"""Retrieve-then-write (`pre`) session filter for s11.

At write time only: run the 0-request hybrid index (BM25 + dense, RRF) and keep
the top-P sessions. Read path is unchanged. Labelled as question-aware write —
not a question-agnostic memory store.
"""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

from lme.emb import make_embedder
from lme.retrieve import ItemIndex, retrieve
from lme.types import PublicInstance, QueryPlan
from lme.units import sessions_to_items


def pre_top_session_ids(
    instance: PublicInstance,
    *,
    top_p: int,
    methods: dict | None = None,
    root: Path | None = None,
) -> list[str]:
    """Return remapped session ids in hybrid rank order, truncated to ``top_p``."""
    if top_p <= 0:
        return []
    methods = methods or {}
    remapped = tuple(session.session_id for session in instance.sessions)
    items = sessions_to_items(instance, remapped)
    if not items:
        return []
    backend = methods.get("dense_backend") or "fastembed"
    embedder = make_embedder(backend, root=root)
    index = ItemIndex(items, embedder=embedder)
    plan = QueryPlan(queries=(instance.question,))
    ranked = retrieve(
        index,
        plan,
        store="C-HYBRID",
        rank="E-RRF",
        k=top_p,
        pool=max(int(methods.get("pool") or 50), top_p),
        rrf_k=int(methods.get("rrf_k") or 60),
        root=root,
    )
    out: list[str] = []
    seen: set[str] = set()
    for item_id, _score in ranked:
        if item_id in seen:
            continue
        seen.add(item_id)
        out.append(item_id)
        if len(out) >= top_p:
            break
    return out


def apply_pre_filter(
    instance: PublicInstance,
    methods: dict,
    *,
    root: Path | None = None,
) -> tuple[PublicInstance, list[str]]:
    """Slice ``instance.sessions`` to hybrid top-P when ``methods.pre_top_p`` is set.

    Returns (possibly filtered instance, ranked session ids kept). Chronological
    order of kept sessions is preserved (not rank order) so writers see a
    date-sorted slice.
    """
    raw = methods.get("pre_top_p")
    if raw is None or raw == "":
        return instance, [session.session_id for session in instance.sessions]
    top_p = int(raw)
    ranked_ids = pre_top_session_ids(instance, top_p=top_p, methods=methods, root=root)
    keep = set(ranked_ids)
    filtered = tuple(session for session in instance.sessions if session.session_id in keep)
    return replace(instance, sessions=filtered), ranked_ids
