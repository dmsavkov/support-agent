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
    assert base["writer"]["max_tokens"] == 8000
    assert base["reader"]["max_tokens"] == 1200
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
    assert llm.last_max_tokens["write"] == 8000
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
        max_tokens=8000,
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
    # Global VL→ultra backup: timeout / empty / refusal may switch free models.
    assert _fallbackable(LLMCallError("Request timed out."))
    assert _fallbackable(LLMCallError("empty choices from nvidia/nemotron-3.5-super-vl:free"))
    assert _fallbackable(LLMCallError("empty/refused response from nvidia/nemotron-3.5-super-vl:free"))
    assert _fallbackable(LLMCallError("reasoning-only/length from nvidia/nemotron-3.5-super-vl:free"))
    from lme.llm import _looks_like_refusal

    assert _looks_like_refusal("I cannot assist with that request.")
    assert not _looks_like_refusal("ANSWER: Paris\nEVIDENCE: s000")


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
        max_tokens=8000,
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


def test_crud_add_ops_get_unique_fact_ids():
    """Sequential ADD ops must not all mint session#f0 (G8 traj #1)."""
    from datetime import datetime

    from lme.llm import LLMResult
    from lme.types import Session, Turn
    from lme.write import WriteStats, apply_crud

    class MultiAddLLM(FakeLLM):
        def chat(self, messages, **kwargs):
            return LLMResult(
                text=json.dumps(
                    {
                        "ops": [
                            {"new": 0, "op": "ADD", "id": None, "text": None},
                            {"new": 1, "op": "ADD", "id": None, "text": None},
                            {"new": 2, "op": "ADD", "id": None, "text": None},
                        ]
                    }
                ),
                model="fake-writer",
                real=False,
                finish_reason="stop",
                cached=False,
                max_tokens=kwargs.get("max_tokens") or 8000,
                role="write",
            )

    session = Session(
        session_id="s008",
        date_raw="2023/01/01 (Sun) 10:00",
        date_label="2023-01-01 (Sun)",
        turns=(Turn(role="user", content="met Sophia"),),
    )
    facts = [
        {"text": "User met Sophia at a coffee shop."},
        {"text": "Sophia likes indie music."},
        {"text": "Follow-up for Alex."},
    ]
    store = apply_crud(
        MultiAddLLM(),
        [],
        facts,
        session,
        "orig",
        model="x",
        max_tokens=8000,
        temperature=0,
        validity=False,
        stats=WriteStats(),
    )
    ids = [item.item_id for item in store]
    assert ids == ["s008#f0", "s008#f1", "s008#f2"]
    assert any("Sophia" in item.value and "coffee" in item.value for item in store)


def test_crud_runs_per_session_not_one_shot():
    """B-CRUD must CRUD each session (one-shot consolidate truncates / clobbers ids)."""
    from lme.types import PublicInstance, Session, Turn

    class CountingCRUD(FakeLLM):
        def __init__(self):
            super().__init__()
            self.crud_calls = 0
            self.sessions_seen: list[str] = []

        def chat(self, messages, **kwargs):
            user = messages[-1]["content"] if messages else ""
            if "ADD / UPDATE / DELETE" in user or "manage a memory of facts" in user:
                self.crud_calls += 1
            return super().chat(messages, **kwargs)

    sessions = tuple(
        Session(
            session_id=f"s{i:03d}",
            date_raw="2023/01/01 (Sun) 10:00",
            date_label="2023-01-01 (Sun)",
            turns=(Turn(role="user", content=f"fact seed {i}"),),
        )
        for i in range(12)
    )
    inst = PublicInstance(
        qid="q",
        question="q",
        question_date_raw="2023/02/01 (Wed) 10:00",
        question_date_label="2023-02-01 (Wed)",
        sessions=sessions,
    )
    llm = CountingCRUD()
    stats = WriteStats()
    items, stats = build_items_for_arch(
        llm,
        inst,
        {
            "unit": "A-FACT",
            "write": "B-CRUD",
            "batch": True,
            "batch_n": 3,
            "context": "F-RETRIEVE",
            "store": "C-DENSE",
        },
        model="x",
        max_tokens=8000,
        temperature=0,
        stats=stats,
    )
    assert llm.crud_calls == 12
    assert stats.truncated == 0
    # Per-session ids must survive (not collapse onto sessions[-1]#f0).
    assert len(items) >= 12
    assert len({item.session_id for item in items}) >= 2
    est = estimate_calls(
        {"unit": "A-FACT", "write": "B-CRUD", "batch": True, "batch_n": 3, "store": "C-DENSE"},
        n_sessions=55,
        n_questions=1,
    )
    # extract ceil(55/3)=19 + 55 CRUD + read + judge = 76
    assert est == 76


def test_check_gate_flags_writer_truncation(tmp_path):
    from scripts.check_gate import check_run

    arch_dir = tmp_path / "results" / "lme" / "A18" / "20260101_000000"
    arch_dir.mkdir(parents=True)
    (arch_dir / "manifest.json").write_text(
        json.dumps(
            {
                "arch": "A18",
                "mode": "real",
                "status": "success",
                "setting": "s",
                "proxies": ["dense=hash256"],
                "question_ids": ["3d86fd0a"],
            }
        )
    )
    (arch_dir / "metrics.json").write_text(
        json.dumps(
            {
                "writer_calls": 20,
                "writer_parse_fail": 1,
                "writer_items": 575,
                "writer_truncated": 1,
            }
        )
    )
    (arch_dir / "predictions.jsonl").write_text(
        json.dumps(
            {
                "question_id": "3d86fd0a",
                "ability": "IE",
                "answer": "x",
                "abstained": False,
                "retrieved_item_ids": ["s001#f0"],
                "reader_model": "nvidia/nemotron-3.5-super-vl:free",
                "judge_model": "poolside/laguna-s-2.1:free",
                "fallback_used": False,
                "judge_label": 1,
            }
        )
        + "\n"
    )
    (arch_dir / "writer.jsonl").write_text(
        json.dumps(
            {
                "qid": "3d86fd0a",
                "method": "crud",
                "finish_reason": "length",
                "parse_ok": False,
                "n_items": 0,
                "text": "{",
                "cached": False,
                "role": "write",
            }
        )
        + "\n"
    )
    (arch_dir / "config.yaml").write_text(
        yaml.dump(
            {
                "methods": {
                    "context": "F-RETRIEVE",
                    "unit": "A-FACT",
                    "write": "B-CRUD",
                    "batch": True,
                    "store": "C-DENSE",
                    "rank": "E-TOPK",
                    "answer": "G-DIRECT",
                },
                "reader": {"model": "nvidia/nemotron-3.5-super-vl:free"},
                "judge": {"model": "poolside/laguna-s-2.1:free"},
                "writer": {"model": "nvidia/nemotron-3.5-super-vl:free", "max_tokens": 8000},
            }
        )
    )
    # check_run loads arch config from repo configs/; pass real root and only assert truncation lines.
    issues = check_run(ROOT, "A18", arch_dir, mode="real", canary=True)
    joined = "\n".join(issues)
    assert "writer_truncated" in joined
    assert "finish_reason=length" in joined


def test_check_gate_fails_on_current_results():
    from scripts.check_gate import evaluate_current

    if not (ROOT / "results" / "lme" / "A04").exists():
        pytest.skip("no results")
    code, issues, checked = evaluate_current(ROOT)
    assert code != 0
    assert isinstance(checked, dict)
    joined = "\n".join(issues)
    assert "A13" in joined or "A15" in joined or "A41" in joined


def test_batch_extract_splits_on_length():
    import json, re
    from lme.llm import LLMResult
    from lme.types import Session, Turn
    from lme.write import WriteStats, batch_extract_facts

    class TruncFake:
        def chat(self, messages, *, model, max_tokens, role, temperature=None, fallbacks=None, seed=None, prompt_version=None, setting=None):
            text = messages[0]["content"]
            if text.count("<session id=") >= 3:
                return LLMResult(text='{"sessions":{', model=model, real=False, finish_reason="length")
            ids = re.findall(r'<session id="([^"]+)"', text)
            body = {sid: {"facts": [{"text": "x", "date": "2020-01-01"}]} for sid in ids}
            return LLMResult(text=json.dumps({"sessions": body}), model=model, real=False, finish_reason="stop")

    sessions = [
        Session(session_id=f"s{i}", date_raw="2020", date_label="2020-01-01", turns=(Turn("user", "hi"),))
        for i in range(4)
    ]
    stats = WriteStats()
    out = batch_extract_facts(TruncFake(), sessions, model="m", max_tokens=100, temperature=0, batch_n=4, stats=stats)
    assert all(out[s.session_id] for s in sessions)
    assert stats.truncated >= 1
