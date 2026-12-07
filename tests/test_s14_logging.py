"""s14 V4 logging: every calls.jsonl field is emitted; reasoning_tokens is None, not 0; silent paths are flagged."""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from lme.llm import FakeLLM, LLMCallError, Budget, OpenRouterLLM
from lme.s14_log import CallLog, enter_s14_mode, read_calls_jsonl, write_calls_jsonl

MSGS = [{"role": "user", "content": "hi"}]


@pytest.fixture(autouse=True)
def _no_pacing(monkeypatch):
    monkeypatch.setattr("lme.llm._pace_free_route", lambda model: None)


def _llm(tmp_path) -> OpenRouterLLM:
    return OpenRouterLLM(api_key="x", budget=Budget(20), temperature=0.0, cache_dir=tmp_path, setting="s")


def _resp(model, content="ANSWER: x", reasoning=None, usage=None, provider="P1", finish="stop"):
    msg = SimpleNamespace(content=content, reasoning=reasoning)
    return SimpleNamespace(
        choices=[SimpleNamespace(message=msg, finish_reason=finish)], model=model, usage=usage, provider=provider
    )


def test_fake_run_emits_every_field(tmp_path):
    fake = FakeLLM()
    fake.tag = {"arm": "A", "qid": "q1"}
    fake.chat(MSGS, model="m", max_tokens=10, role="read", temperature=0.0)
    path = tmp_path / "calls.jsonl"
    assert write_calls_jsonl(fake.attempt_events, path, "run1") == 1
    row = read_calls_jsonl(path)[0]
    assert set(row.model_dump()) == set(CallLog.model_fields)
    assert row.arm == "A" and row.qid == "q1" and row.real_call is False


def test_missing_field_fails_validation():
    with pytest.raises(Exception):
        CallLog(run_id="r", role="read")


def test_reasoning_tokens_none_when_provider_omits(monkeypatch, tmp_path):
    llm = _llm(tmp_path)
    usage = SimpleNamespace(prompt_tokens=5, completion_tokens=7)
    monkeypatch.setattr(OpenRouterLLM, "_create", lambda self, model, *a, **k: _resp(model, usage=usage))
    res = llm.chat(MSGS, model="a:free", max_tokens=10, role="read")
    assert res.reasoning_tokens is None and res.tokens_in == 5 and res.provider == "P1"
    assert llm.attempt_events[-1]["reasoning_tokens"] is None


def test_reasoning_tokens_read_from_completion_details(monkeypatch, tmp_path):
    llm = _llm(tmp_path)
    usage = {"prompt_tokens": 5, "completion_tokens": 70, "completion_tokens_details": {"reasoning_tokens": 55}}
    monkeypatch.setattr(OpenRouterLLM, "_create", lambda self, model, *a, **k: _resp(model, usage=usage))
    res = llm.chat(MSGS, model="a:free", max_tokens=10, role="read")
    assert res.reasoning_tokens == 55 and res.raw_usage["completion_tokens_details"]["reasoning_tokens"] == 55


def test_reasoning_fallback_text_is_flagged(monkeypatch, tmp_path):
    llm = _llm(tmp_path)
    monkeypatch.setattr(
        OpenRouterLLM, "_create", lambda self, model, *a, **k: _resp(model, content="", reasoning="thinking only")
    )
    res = llm.chat(MSGS, model="a:free", max_tokens=10, role="read")
    assert res.text_source == "reasoning_fallback" and "reasoning_fallback" in res.flags


def test_reasoning_400_retry_is_logged(monkeypatch, tmp_path):
    from openai import APIStatusError

    llm = _llm(tmp_path)
    state = {"n": 0}

    def fake(self, model, messages, max_tokens, temperature, **kw):
        state["n"] += 1
        if not kw.get("omit_reasoning_body"):
            err = APIStatusError("bad reasoning field", response=SimpleNamespace(status_code=400, headers={}, request=None), body=None)
            err.status_code = 400
            raise err
        return _resp(model, usage=SimpleNamespace(prompt_tokens=1, completion_tokens=1))

    monkeypatch.setattr(OpenRouterLLM, "_create", fake)
    res = llm.chat(MSGS, model="a:free", max_tokens=10, role="read")
    assert res.reasoning_body_dropped is True and "reasoning_body_dropped" in res.flags
    assert llm.budget.attempts == 2
    failed = [e for e in llm.attempt_events if not e["ok"]]
    assert failed and failed[0]["http_status"] == 400


def test_new_roles_are_counted_per_role(monkeypatch, tmp_path):
    llm = _llm(tmp_path)
    monkeypatch.setattr(OpenRouterLLM, "_create", lambda self, model, *a, **k: _resp(model, usage=None))
    llm.chat(MSGS, model="a:free", max_tokens=10, role="extract")
    llm.chat(MSGS, model="a:free", max_tokens=10, role="agent")
    assert llm.budget.real_calls_by_role["extract"] == 1 and llm.budget.real_calls_by_role["agent"] == 1
    assert llm.budget.real_calls == 2


def test_per_call_max_attempts_bounds_retries(monkeypatch, tmp_path):
    llm = _llm(tmp_path)
    monkeypatch.setattr(OpenRouterLLM, "_create", lambda self, model, *a, **k: _resp(model, content=""))
    monkeypatch.setattr("lme.llm.time.sleep", lambda s: None)
    with pytest.raises(LLMCallError):
        llm.chat(MSGS, model="a:free", max_tokens=10, role="read", max_attempts=2)
    assert llm.budget.attempts <= 2


def test_discarded_bodies_are_logged_with_usage(monkeypatch, tmp_path):
    """Audit r1 #2: a reasoning-only/length body and an empty body each cost a request and must leave a calls row."""
    llm = _llm(tmp_path)
    usage = {"prompt_tokens": 9, "completion_tokens": 40, "completion_tokens_details": {"reasoning_tokens": 40}}
    replies = iter([
        _resp("a:free", content="thinking", usage=usage, finish="length"),
        _resp("a:free", content="", usage=usage),
        _resp("a:free", content="ANSWER: ok", usage=usage),
    ])
    monkeypatch.setattr(OpenRouterLLM, "_create", lambda self, model, *a, **k: next(replies))
    monkeypatch.setattr("lme.llm.time.sleep", lambda s: None)
    res = llm.chat(MSGS, model="a:free", max_tokens=10, role="read", max_attempts=5)
    assert res.text == "ANSWER: ok"
    discarded = [e for e in llm.attempt_events if not e["ok"]]
    assert [e["flags"][0] for e in discarded] == ["discarded:reasoning_only_length", "discarded:empty_or_refusal"]
    assert all(e["tokens_out"] == 40 and e["reasoning_tokens"] == 40 for e in discarded)
    assert discarded[0]["finish_reason"] == "length"
    assert len(llm.attempt_events) == 3


def test_empty_choices_attempt_is_logged(monkeypatch, tmp_path):
    llm = _llm(tmp_path)
    replies = iter([SimpleNamespace(choices=[], model="a:free", usage=None, provider="P1"), _resp("a:free")])
    monkeypatch.setattr(OpenRouterLLM, "_create", lambda self, model, *a, **k: next(replies))
    monkeypatch.setattr("lme.llm.time.sleep", lambda s: None)
    llm.chat(MSGS, model="a:free", max_tokens=10, role="read", max_attempts=3)
    assert [e["flags"][0] for e in llm.attempt_events if not e["ok"]] == ["discarded:empty_choices"]


def test_cache_roundtrip_keeps_s14_fields(monkeypatch, tmp_path):
    llm = _llm(tmp_path)
    usage = {"prompt_tokens": 1, "completion_tokens": 2, "completion_tokens_details": {"reasoning_tokens": 1}}
    monkeypatch.setattr(OpenRouterLLM, "_create", lambda self, model, *a, **k: _resp(model, usage=usage))
    llm.chat(MSGS, model="a:free", max_tokens=10, role="read")
    monkeypatch.setenv("LME_REPLAY", "1")
    res = llm.chat(MSGS, model="a:free", max_tokens=10, role="read")
    assert res.cached and res.reasoning_tokens == 1 and res.raw_usage["completion_tokens"] == 2


def test_paid_flag_refused_in_s14_mode(monkeypatch, tmp_path):
    monkeypatch.setenv("LME_ALLOW_PAID", "1")
    monkeypatch.delenv("LME_S14", raising=False)
    with pytest.raises(SystemExit):
        enter_s14_mode()
    monkeypatch.setenv("LME_S14", "1")
    with pytest.raises(LLMCallError):
        _llm(tmp_path)
