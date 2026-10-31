"""Dense backends: hash embed norms; graph walk adds a neighbour."""

from __future__ import annotations

from datetime import datetime

import numpy as np

from lme.emb import HashEmbedder, make_embedder
from lme.pipeline import _graph_retrieve
from lme.types import MemoryItem


def test_hash_embed_unit_norm() -> None:
    emb = HashEmbedder()
    X = emb.encode_passages(["hello world", "another doc"])
    assert np.allclose(np.linalg.norm(X, axis=1), 1.0)
    assert make_embedder("hash256").name == "hash256"


def test_graph_walk_adds_neighbour() -> None:
    def item(iid: str, sid: str, day: int, key: str, ents: list[str]) -> MemoryItem:
        return MemoryItem(
            item_id=iid,
            session_id=sid,
            round_idx=0,
            date=datetime(2023, 1, day),
            date_label=f"2023-01-{day:02d}",
            key=key,
            value=key,
            source_turn_ids=(f"{sid}:0",),
            kind="session",
            original_session_id=sid,
            meta={"entities": ents},
        )

    items = [
        item("i1", "s1", 1, "Alice went to Paris", ["alice", "paris"]),
        item("i2", "s2", 2, "Bob stayed home", ["bob"]),
        item("i3", "s3", 3, "Alice bought bread", ["alice", "bread"]),
    ]
    no_walk = _graph_retrieve(items, "Where did Alice go?", k=1, ppr=False, walk=False)
    walked = _graph_retrieve(
        items, "Where did Alice go?", k=1, ppr=False, walk=True, max_added=5, entity_source="facts"
    )
    assert len(no_walk) == 1
    assert len(walked) >= 2
    assert "i3" in {i for i, _ in walked}
