"""Part A checks for s08 stage 1 (0 LLM)."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

import pytest
import yaml

from lme.config import ConfigError, load_run_config, merge_config
from lme.metrics import failure_class, summarize
from lme.parse import parse_reader
from lme.pipeline import (
    _collapse_piece_ranks,
    _facts_first_retrieve,
    _normalize_rrf_confidence,
    _session_piece_items,
    _token_windows,
    proxies_for,
)
from lme.prompts import (
    INSTR_COT_V1,
    INSTR_DIRECT_V1,
    INSTR_TEMPORAL_V1,
    assemble_memory,
    instructions_for,
)
from lme.retrieve import ItemIndex
from lme.route import apply_route, branch_overrides
from lme.types import MemoryItem, QueryPlan


ROOT = Path(__file__).resolve().parents[1]


def _item(item_id: str, session: str, text: str, *, kind: str = "session") -> MemoryItem:
    return MemoryItem(
        item_id=item_id,
        session_id=session,
        round_idx=None,
        date=datetime(2024, 1, 1, tzinfo=timezone.utc),
        date_label="2024-01-01",
        key=text,
        value=text,
        source_turn_ids=(),
        kind=kind,
        original_session_id=session,
        meta={},
    )


def test_dense_backend_required_for_hybrid() -> None:
    base = yaml.safe_load((ROOT / "configs" / "base.yaml").read_text(encoding="utf-8"))
    arch = {
        "arch": "TX",
        "prediction": "x",
        "methods": {"context": "F-RETRIEVE", "store": "C-HYBRID", "rank": "E-RRF"},
    }
    with pytest.raises(ConfigError, match="dense_backend required"):
        merge_config(base, arch, arch_name="TX")


def test_hash256_only_when_explicit() -> None:
    assert "dense=hash256" in proxies_for(
        {"context": "F-RETRIEVE", "store": "C-HYBRID", "dense_backend": "hash256"}
    )
    assert proxies_for({"context": "F-RETRIEVE", "store": "C-HYBRID", "dense_backend": "fastembed"}) == []


def test_failure_classes_sum_to_n_and_abstain_not_infra() -> None:
    abstain = "I don't have enough information in our past conversations to answer this."
    answer, _cited, fallback = parse_reader(abstain)
    assert answer == abstain
    assert fallback is False

    rows = [
        {
            "question_id": "ok1",
            "ability": "IE",
            "question_type": "single-session-user",
            "error": None,
            "judge_label": True,
            "abstained": False,
            "parse_fallback": False,
            "evidence_ids": ["e1"],
            "reader_context_ids": ["e1"],
            "ranked_session_ids": ["e1"],
            "recall_at_k": 1.0,
        },
        {
            "question_id": "abs_ok",
            "ability": "IE",
            "question_type": "single-session-preference",
            "error": None,
            "judge_label": True,
            "abstained": True,
            "parse_fallback": True,  # historical; must not become infra
            "evidence_ids": ["e1"],
            "reader_context_ids": ["e1"],
            "ranked_session_ids": ["e1"],
            "recall_at_k": 1.0,
        },
        {
            "question_id": "miss",
            "ability": "IE",
            "question_type": "multi-session",
            "error": None,
            "judge_label": False,
            "abstained": False,
            "parse_fallback": False,
            "evidence_ids": ["e1"],
            "reader_context_ids": ["e2"],
            "ranked_session_ids": ["e2"],
            "recall_at_k": 0.0,
        },
    ]
    assert failure_class(rows[0]) is None
    assert failure_class(rows[1]) is None
    assert failure_class(rows[2]) == "retrieval_miss"
    summary = summarize(rows)
    counts = summary["failure_class_counts"]
    assert sum(counts.values()) == len(rows)
    assert counts["correct"] == 2
    assert summary["n_abstained_but_correct"] == 1


def test_real_mode_refuses_dirty_tree(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from lme import runner as runner_mod

    monkeypatch.setattr(runner_mod, "_git_dirty", lambda _root: True)
    with pytest.raises(ConfigError, match="dirty"):
        runner_mod.execute(ROOT, "A72", "real")


def test_a38_cot_prompt_not_empty() -> None:
    assert INSTR_COT_V1.strip()
    assert INSTR_COT_V1 != INSTR_DIRECT_V1
    cot = instructions_for({"answer": "G-COT"})
    direct = instructions_for({"answer": "G-DIRECT"})
    assert cot != direct
    assert "REASONING:" in INSTR_TEMPORAL_V1.split("ANSWER:")[0]
    # Temporal prompt only on temporal questions unless temporal_always.
    non_tr = instructions_for({"answer": "G-TEMPORAL"}, question_type="multi-session")
    tr = instructions_for({"answer": "G-TEMPORAL"}, question_type="temporal-reasoning")
    assert non_tr == INSTR_DIRECT_V1 or non_tr.startswith(INSTR_DIRECT_V1[:40])
    assert "REASONING:" in tr
    always = instructions_for(
        {"answer": "G-TEMPORAL", "temporal_always": True}, question_type="multi-session"
    )
    assert "REASONING:" in always


def test_a41_threshold_on_normalised_scale() -> None:
    cfg = load_run_config(ROOT, "A41")
    thr = float(cfg["methods"]["abstain_threshold"])
    weak = _normalize_rrf_confidence({"a": 1.0 / 61.0})  # single-list top ≈ 0.5
    strong = _normalize_rrf_confidence({"a": 2.0 / 61.0})  # dual-list top ≈ 1.0
    assert weak < thr <= strong or (weak < thr and strong >= thr)
    assert weak < thr
    assert strong >= thr


def test_facts_first_raw_competes_inside_pool() -> None:
    facts = [_item(f"f{i}", f"sf{i}", f"fact noise {i}", kind="fact") for i in range(8)]
    raw = [_item("gold", "sgold", "unique gold pineapple passport", kind="session")]
    items = facts + raw
    index = ItemIndex(items)
    plan = QueryPlan(queries=("pineapple passport",))
    ranked = _facts_first_retrieve(
        index,
        plan,
        items=items,
        store="C-BM25",
        rank="E-TOPK",
        k=5,
        pool=5,
        theta=0.0,  # strong facts still fuse raw
        raw_k=3,
        mmr_lambda=0.7,
        rrf_k=60,
        rerank_backend="overlap",
        root=ROOT,
    )
    ids = [item_id for item_id, _ in ranked]
    assert "gold" in ids
    assert len(ids) <= 5


def test_route_overlays_change_assembled_text() -> None:
    items = [
        _item("a", "s1", "User: likes tea\nAssistant: noted"),
        _item("b", "s1", "User: likes coffee\nAssistant: ok"),
        _item("c", "s2", "User: travels\nAssistant: cool"),
    ]
    scores = {"a": 0.9, "b": 0.8, "c": 0.7}
    pref = apply_route({"order": "relevance"}, "preference")
    assert pref.get("user_turns_only") is True
    assembled = assemble_memory(items, scores, pref)
    assert "Assistant:" not in assembled.memory_text
    assert "likes tea" in assembled.memory_text

    multi = apply_route({"order": "relevance"}, "multi-session")
    assert multi.get("dedupe_session") is True
    deduped = assemble_memory(items, scores, multi)
    assert deduped.session_ids.count("s1") == 1

    temporal = branch_overrides("temporal")
    assert temporal["dates"] == "F-DATES"
    with pytest.raises(ValueError, match="unknown dates"):
        assemble_memory(items, scores, {"dates": "F-BOGUS"})


def test_session_piece_best_score_and_chrono_arm() -> None:
    assert load_run_config(ROOT, "A73")["methods"]["order"] == "chrono"
    assert load_run_config(ROOT, "A74")["methods"]["session_pieces"] is True
    long_text = " ".join(f"word{i}" for i in range(900))
    long_text = long_text.replace("word100", "secretmarker")
    parent = _item("sess", "s1", long_text)
    pieces = _session_piece_items([parent], piece_tokens=400)
    assert len(pieces) > 1
    assert all(p.meta.get("parent_item_id") == "sess" for p in pieces)
    # Best piece wins
    ranked = [(pieces[0].item_id, 0.1), (pieces[-1].item_id, 0.9)]
    collapsed = _collapse_piece_ranks(ranked, pieces)
    assert collapsed[0][0] == "sess"
    assert collapsed[0][1] == 0.9
    assert len(_token_windows(long_text, max_tokens=400)) > 1


def test_finish_reason_logged_on_fake_run(tmp_path: Path) -> None:
    import json

    from lme.llm import FakeLLM
    from lme.runner import execute

    from tests.test_accounting import _mini_root

    root = _mini_root(tmp_path)
    out = execute(root, "A02", "fake", llm=FakeLLM())
    calls = [json.loads(line) for line in (out / "calls.jsonl").read_text(encoding="utf-8").splitlines()]
    assert calls
    assert all("finish_reason" in row for row in calls)
