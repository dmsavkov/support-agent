"""C-TREE L2 collapsed retrieve must keep gold even when a decoy period ranks higher."""

from __future__ import annotations

from datetime import datetime, timezone

from lme.emb import HashEmbedder
from lme.pipeline import _tree_retrieve
from lme.retrieve import ItemIndex
from lme.types import MemoryItem, QueryPlan


def _item(
    item_id: str,
    *,
    session_id: str,
    text: str,
    level: int,
    kind: str,
    children: list[str] | None = None,
) -> MemoryItem:
    meta = {"level": level}
    if children is not None:
        meta["child_session_ids"] = children
    return MemoryItem(
        item_id=item_id,
        session_id=session_id,
        round_idx=None,
        date=datetime(2023, 5, 21, tzinfo=timezone.utc),
        date_label="2023-05-21",
        key=text,
        value=text,
        source_turn_ids=(f"{session_id}#t0",),
        kind=kind,
        original_session_id=session_id,
        meta=meta,
    )


def test_tree_l2_collapsed_keeps_gold_when_period_ranks_low(tmp_path):
    gold = _item(
        "s008",
        session_id="s008",
        text="User: Where did I meet Sophia? Assistant: at a coffee shop in the city.",
        level=0,
        kind="session",
    )
    gold_sum = _item(
        "s008#sum",
        session_id="s008",
        text="Contacts: Sophia at coffee shop.",
        level=1,
        kind="summary",
    )
    decoy = _item(
        "s040",
        session_id="s040",
        text="User: Pythagorean theorem worksheet details.",
        level=0,
        kind="session",
    )
    decoy_sum = _item(
        "s040#sum",
        session_id="s040",
        text="Math worksheet about triangles.",
        level=1,
        kind="summary",
    )
    period_gold = _item(
        "period#p1",
        session_id="s008",
        text="Period about contacts and follow-ups.",
        level=2,
        kind="period",
        children=["s008"],
    )
    period_decoy = _item(
        "period#p3",
        session_id="s040",
        text="Where did the knight meet the dragon in the story worksheet?",
        level=2,
        kind="period",
        children=["s040"],
    )
    items = [gold, gold_sum, decoy, decoy_sum, period_gold, period_decoy]
    embedder = HashEmbedder()
    index = ItemIndex(items, embedder=embedder)
    plan = QueryPlan(queries=("Where did I meet Sophia?",))

    ranked = _tree_retrieve(
        index,
        plan,
        items=items,
        k=5,
        pool=10,
        top_p=1,
        layers=2,
        root=tmp_path,
    )
    ranked_ids = [item_id for item_id, _ in ranked]
    assert "s008" in ranked_ids or "s008#sum" in ranked_ids
    # Gold leaf should stay near the top — not pushed out of first-k by period boost.
    top5 = ranked_ids[:5]
    assert "s008" in top5 or "s008#sum" in top5
