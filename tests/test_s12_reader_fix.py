"""s12-reader-fix: new prompts, JSON-CALC no-eval, reasoning payload shape."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from analysis.s12.json_calc import JsonCalcError, compute_answer, extract_json_object, sum_amounts
from lme.llm import OpenRouterLLM
from lme.prompts import (
    ABSTAIN_TEXT,
    INSTR_ABS_HARD_V1,
    INSTR_ENUM_V1,
    INSTR_JSON_CALC_V1,
    instructions_for,
)

ROOT = Path(__file__).resolve().parents[1]


def test_abs_hard_prompt_exists_and_differs_from_soft():
    assert "explicitly has no answer" in INSTR_ABS_HARD_V1 or "unanswerable" in INSTR_ABS_HARD_V1
    assert "Never abstain on preference" in INSTR_ABS_HARD_V1


def test_enum_prompt_no_stop_after_first():
    assert "Do not stop after the first" in INSTR_ENUM_V1
    assert ABSTAIN_TEXT in INSTR_ENUM_V1


def test_instructions_for_new_flags():
    assert instructions_for({"abs_hard": True}) == INSTR_ABS_HARD_V1
    assert instructions_for({"json_calc": True}) == INSTR_JSON_CALC_V1
    assert instructions_for({"enum": True}) == INSTR_ENUM_V1
    # revised type prompts
    text = instructions_for(
        {"answer": "G-TEMPORAL", "no_illegal_abs": True, "temporal_always": True},
        question_type="temporal-reasoning",
    )
    assert "nothing relevant" in text


def test_json_calc_sum():
    raw = json.dumps(
        {
            "op": "sum",
            "items": [
                {"amount": 200, "date": None, "session": "a", "text": "x"},
                {"amount": 100, "date": None, "session": "b", "text": "y"},
            ],
            "question_date": None,
        }
    )
    answer, obj = compute_answer(raw)
    assert answer == "300"
    assert obj["op"] == "sum"


def test_json_calc_date_diff():
    raw = json.dumps(
        {
            "op": "date_diff_days",
            "items": [
                {"amount": None, "date": "2023-04-01", "session": "a", "text": ""},
                {"amount": None, "date": "2023-04-11", "session": "b", "text": ""},
            ],
            "question_date": "2023-05-01",
        }
    )
    answer, _ = compute_answer(raw)
    assert answer == "10"


def test_json_calc_abstain():
    raw = '{"op":"abstain","items":[],"question_date":null}'
    answer, _ = compute_answer(raw)
    assert answer == ABSTAIN_TEXT


def test_json_calc_bad_parse_raises():
    with pytest.raises(JsonCalcError):
        compute_answer("not json at all ANSWER: 5")


def test_json_calc_never_uses_eval_exec():
    """Guard: compute path must not call eval/exec on model text."""
    evil = '{"op":"sum","items":[{"amount":1}],"question_date":null}'
    with patch("builtins.eval", side_effect=AssertionError("eval called")):
        with patch("builtins.exec", side_effect=AssertionError("exec called")):
            answer, _ = compute_answer(evil)
            assert answer == "1"


def test_sum_amounts_empty_raises():
    with pytest.raises(JsonCalcError):
        sum_amounts([{"amount": None}])


def test_reasoning_payload_enabled():
    """_create must send enabled:true + max_tokens and never reasoning_effort."""
    client = MagicMock()
    llm = OpenRouterLLM.__new__(OpenRouterLLM)
    llm.client = client
    llm._create(
        "nvidia/nemotron-3.5-super-vl:free",
        [{"role": "user", "content": "hi"}],
        1200,
        0.0,
        enable_reasoning=True,
        reasoning_max_tokens=800,
        seed=0,
    )
    kwargs = client.chat.completions.create.call_args.kwargs
    assert kwargs["extra_body"]["reasoning"]["enabled"] is True
    assert kwargs["extra_body"]["reasoning"]["max_tokens"] == 800
    assert "effort" not in kwargs["extra_body"]["reasoning"]
    assert "reasoning_effort" not in kwargs


def test_reasoning_payload_default_disabled():
    client = MagicMock()
    llm = OpenRouterLLM.__new__(OpenRouterLLM)
    llm.client = client
    llm._create(
        "nvidia/nemotron-3.5-super-vl:free",
        [{"role": "user", "content": "hi"}],
        1200,
        0.0,
        enable_reasoning=False,
        reasoning_max_tokens=800,
        seed=0,
    )
    kwargs = client.chat.completions.create.call_args.kwargs
    assert kwargs["extra_body"]["reasoning"]["enabled"] is False


def test_mini_set_no_heldout():
    confirm = set(json.loads((ROOT / "sets/confirm150.json").read_text()))
    val40 = set(json.loads((ROOT / "sets/val40.json").read_text()))
    held = confirm - val40
    mini = json.loads((ROOT / "spec/stages/s12-reader-fix/artifacts/mini-set.json").read_text())
    qids = {it["qid"] for it in mini["items"]}
    assert not (qids & held)


def test_extract_json_from_fence():
    text = "here\n```json\n{\"op\":\"sum\",\"items\":[{\"amount\":2}],\"question_date\":null}\n```\n"
    obj = extract_json_object(text)
    assert obj["op"] == "sum"
