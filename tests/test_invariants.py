"""Planted-bug and harness invariants (HANDOFF T32 and related)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import yaml

from lme.config import merge_config
from lme.llm import CACHE_SCHEMA, FakeLLM, OpenRouterLLM, Budget, cache_writable
from lme.metrics import summarize
from lme.pipeline import _normalize_rrf_confidence, estimate_calls, proxies_for
from lme.runner import execute
from lme.write import WriteStats, batch_extract_facts, build_items_for_arch

ROOT = Path(__file__).resolve().parents[1]


def test_writer_uses_writer_config():
    base = yaml.safe_load((ROOT / "configs" / "base.yaml").read_text())
    assert base["writer"]["max_tokens"] == 4000
    assert base["reader"]["max_tokens"] == 600
    assert base["query"]["max_tokens"] == 400
    llm = FakeLLM()
    from lme.types import PublicInstance, Session, Turn
    from datetime import datetime

    session = Session(
        session_id="s000",
        date_raw="2023/01/01 (Sun) 10:00",
        date_label="2023-01-01 (Sun)",
        turns=(Turn(role="user", content="I like tea"),),
    )
    inst = PublicInstance(
        qid="q",
        question="what?",
        question_date_raw="2023/02/01 (Wed) 10:00",
        question_date_label="2023-02-01 (Wed)",
        sessions=(session,),
    )
    stats = WriteStats()
    batch_extract_facts(
        llm,
        [session],
        model=base["writer"]["model"],
        max_tokens=int(base["writer"]["max_tokens"]),
        temperature=0,
        stats=stats,
    )
    assert llm.last_max_tokens["write"] == 4000
    assert stats.parse_ok >= 1


def test_writer_parse_failure_counts():
    class BadLLM(FakeLLM):
        def chat(self, messages, **kwargs):
            result = super().chat(messages, **kwargs)
            if kwargs.get("role") == "write":
                result.text = "not json at all"
                result.finish_reason = "stop"
            return result

    from lme.types import PublicInstance, Session, Turn

    session = Session(
        session_id="s000",
        date_raw="2023/01/01 (Sun) 10:00",
        date_label="2023-01-01 (Sun)",
        turns=(Turn(role="user", content="hi"),),
    )
    inst = PublicInstance(
        qid="q",
        question="q",
        question_date_raw="2023/02/01 (Wed) 10:00",
        question_date_label="2023-02-01 (Wed)",
        sessions=(session,),
    )
    stats = WriteStats()
    items, stats = build_items_for_arch(
        BadLLM(),
        inst,
        {"unit": "A-FACT", "write": "B-BATCH", "batch": True, "batch_n": 5, "context": "F-RETRIEVE"},
        model="x",
        max_tokens=4000,
        temperature=0,
        stats=stats,
    )
    assert stats.parse_fail >= 1
    assert stats.items_out == 0


def test_cache_rejects_truncated(tmp_path):
    assert cache_writable(role="write", text='{"facts":[]}', finish_reason="stop")
    assert not cache_writable(role="write", text='{"facts":[', finish_reason="length")
    assert not cache_writable(role="write", text="not json", finish_reason="stop")
    assert CACHE_SCHEMA == 2


def test_cache_key_changes_with_prompt_version(tmp_path):
    llm = OpenRouterLLM(
        api_key="sk-test",
        budget=Budget(10),
        temperature=0,
        cache_dir=tmp_path / "v2",
        setting="s",
        prompt_version="v1",
    )
    path_a = llm._cache_path(
        model="m",
        role="write",
        messages=[{"role": "user", "content": "x"}],
        max_tokens=100,
        temperature=0,
        prompt_version="v1",
        setting="s",
    )
    path_b = llm._cache_path(
        model="m",
        role="write",
        messages=[{"role": "user", "content": "x"}],
        max_tokens=100,
        temperature=0,
        prompt_version="v2",
        setting="s",
    )
    assert path_a != path_b


def test_429_does_not_fallback():
    from lme.llm import LLMCallError, _fallbackable

    assert not _fallbackable(LLMCallError("429 free-models-per-min"))
    assert _fallbackable(LLMCallError("401 unauthorized"))


def test_rrf_confidence_in_unit_range():
    # Perfect top of two lists: 1/61 + 1/61 = 2/61 → normalize to 1.0
    conf = _normalize_rrf_confidence({"a": 2.0 / 61.0})
    assert abs(conf - 1.0) < 1e-9
    conf_low = _normalize_rrf_confidence({"a": 0.0328})
    assert conf_low > 0.9


def test_errors_count_as_wrong():
    rows = [
        {"ability": "IE", "judge_label": True, "error": None, "abstained": False, "parse_fallback": False},
        {"ability": "IE", "judge_label": None, "error": "boom", "abstained": False, "parse_fallback": False},
    ]
    summary = summarize(rows)
    assert summary["accuracy_all"] == 0.5
    assert summary["n_errors"] == 1


def test_g_sc_uses_distinct_seeds():
    llm = FakeLLM()
    for i in range(3):
        llm.chat(
            [{"role": "user", "content": "q"}],
            model="m",
            max_tokens=10,
            role="read",
            temperature=0.7,
            seed=42 + i,
        )
    seeds = [rec.seed for rec in llm.call_log if rec.role == "read"]
    assert seeds == [42, 43, 44]


def test_no_positional_fallback_empty_retrieval():
    from lme.pipeline import run_pipeline
    from lme.types import Gold, PublicInstance, Session, Turn

    class EmptyIndexLLM(FakeLLM):
        pass

    session = Session(
        session_id="s000",
        date_raw="2023/01/01 (Sun) 10:00",
        date_label="2023-01-01 (Sun)",
        turns=(Turn(role="user", content="hello"),),
    )
    inst = PublicInstance(
        qid="q",
        question="q",
        question_date_raw="2023/02/01 (Wed) 10:00",
        question_date_label="2023-02-01 (Wed)",
        sessions=(session,),
    )
    gold = Gold(
        qid="q",
        question_type="multi-session",
        ability="MS",
        answer="a",
        answer_session_ids=("answer_0",),
        context_session_ids=("answer_0",),
    )
    # STOREALL still yields items; force empty by ranking over empty archival via tiers with empty items after filter.
    # Direct unit: call assemble path with empty selected by using F-RETRIEVE on zero items from a write that returns [].
    class ZeroWrite(FakeLLM):
        def chat(self, messages, **kwargs):
            result = super().chat(messages, **kwargs)
            if kwargs.get("role") == "write":
                result.text = '{"sessions":{}}'
            return result

    pipe = run_pipeline(
        ZeroWrite(),
        inst,
        gold,
        {"context": "F-RETRIEVE", "unit": "A-FACT", "write": "B-BATCH", "batch": True, "store": "C-BM25", "rank": "E-TOPK", "k": 5},
        reader_model="r",
        write_model="w",
        max_tokens=4000,
        temperature=0,
    )
    assert pipe.retrieval_empty is True
    assert pipe.assembled.item_ids == []


def test_manifest_lists_proxies():
    assert "dense=hash256" in proxies_for({"store": "C-DENSE"})
    assert "rerank=overlap" in proxies_for({"rank": "E-RERANK", "store": "C-BM25"})
    assert "graph=no-walk" in proxies_for({"store": "C-GRAPH", "ppr": True})


def test_crud_can_update_late_facts():
    from lme.types import MemoryItem
    from datetime import datetime
    from lme.write import _topk_related_facts

    items = []
    for i in range(100):
        items.append(
            MemoryItem(
                item_id=f"f{i}",
                session_id="s000",
                round_idx=None,
                date=datetime(2023, 1, 1),
                date_label="2023-01-01",
                key=f"fact number {i} unique_token_{i}",
                value=f"fact number {i} unique_token_{i}",
                source_turn_ids=(),
                kind="fact",
                original_session_id="s000",
            )
        )
    related = _topk_related_facts(items, "unique_token_90", k=20)
    assert any(item.item_id == "f90" for item in related)


def test_check_gate_fails_on_current_results():
    from scripts.check_gate import evaluate_current

    if not (ROOT / "results" / "lme" / "A04").exists():
        pytest.skip("no results")
    code, issues = evaluate_current(ROOT)
    assert code != 0
    joined = "\n".join(issues)
    assert "A13" in joined or "A15" in joined or "A41" in joined
