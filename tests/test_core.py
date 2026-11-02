"""Unit tests for dates, sets, the public view, prompts, parsing, and config."""

import json
from pathlib import Path

import pytest
import yaml

from lme.config import ConfigError, merge_config
from lme.data import to_pair
from lme.dates import parse_lme_date, render_lme_date
from lme.judge_prompts import get_anscheck_prompt
from lme.metrics import recall, summarize
from lme.parse import abstained, judge_label, parse_reader
from lme.prompts import ABSTAIN_TEXT, build_reader_messages
from lme.setsbuild import build_sets
from datetime import datetime

ROOT = Path(__file__).resolve().parents[1]


def test_parse_and_render_date():
    raw = "2023/04/10 (Mon) 23:07"
    assert parse_lme_date(raw) == datetime(2023, 4, 10, 23, 7)
    assert render_lme_date(raw) == "2023-04-10 (Mon)"


def _row(**overrides):
    row = {
        "question_id": "q_abs",
        "question_type": "temporal-reasoning",
        "question": "When did I move?",
        "answer": 3,
        "question_date": "2023/05/30 (Tue) 10:00",
        "answer_session_ids": ["answer_late"],
        "haystack_session_ids": ["answer_late", "answer_early"],
        "haystack_dates": ["2023/04/02 (Sun) 10:00", "2023/03/01 (Wed) 09:00"],
        "haystack_sessions": [
            [{"role": "user", "content": "I moved in April", "has_answer": True}],
            [{"role": "assistant", "content": "Noted in March", "has_answer": False}],
        ],
    }
    row.update(overrides)
    return row


def test_public_view_strips_gold_and_sorts_sessions():
    public, gold = to_pair(_row())
    assert gold.answer == "3"
    assert gold.ability == "ABS"
    assert [session.session_id for session in public.sessions] == ["s000", "s001"]
    assert gold.context_session_ids == ("answer_early", "answer_late")
    blob = json.dumps(public, default=lambda obj: obj.__dict__)
    assert "has_answer" not in blob
    assert "answer_late" not in blob
    assert "question_type" not in blob
    messages = build_reader_messages(public)
    user = messages[1]["content"]
    assert user.endswith("Question: When did I move?")
    assert "Correct Answer:" not in user
    assert "<memory>" in user
    assert "Current date: 2023-05-30 (Tue)" in user
    assert recall(["answer_late"], list(gold.context_session_ids)) == 1.0


def test_parse_reader_and_judge_label():
    answer, cited, fallback = parse_reader("notes\nANSWER: blue bike\nEVIDENCE: s000")
    assert (answer, cited, fallback) == ("blue bike", "s000", False)
    answer, cited, fallback = parse_reader("ANSWER: line one\nline two\nEVIDENCE: s000")
    assert (answer, cited, fallback) == ("line one\nline two", "s000", False)
    answer, _cited, fallback = parse_reader("no label here")
    assert answer == "no label here" and fallback is True
    assert judge_label("Yes") is True
    assert judge_label("no") is False
    assert abstained(ABSTAIN_TEXT) is True


def test_judge_templates_cover_each_task():
    base = get_anscheck_prompt("multi-session", "Q", "A", "R", abstention=False)
    assert "Correct Answer:" in base and "off-by-one" not in base
    temporal = get_anscheck_prompt("temporal-reasoning", "Q", "A", "R", False)
    assert "off-by-one" in temporal
    update = get_anscheck_prompt("knowledge-update", "Q", "A", "R", False)
    assert "updated answer" in update
    pref = get_anscheck_prompt("single-session-preference", "Q", "A", "R", False)
    assert "Rubric:" in pref
    abstention = get_anscheck_prompt("temporal-reasoning", "Q", "A", "R", True)
    assert "unanswerable" in abstention
    with pytest.raises(NotImplementedError):
        get_anscheck_prompt("other", "Q", "A", "R", False)


def test_config_rejects_unknown_keys_and_same_model():
    base = yaml.safe_load((ROOT / "configs" / "base.yaml").read_text())
    arch = yaml.safe_load((ROOT / "configs" / "archs" / "A02.yaml").read_text())
    merged = merge_config(base, arch)
    assert merged["arch"] == "A02"
    assert merged["reader"]["model"] != merged["judge"]["model"]
    assert merged["prediction"]
    assert merged["data"]["setting"] == "oracle"
    assert base["judge"]["model"] == "nvidia/nemotron-3-ultra-550b-a55b:free"
    assert base["judge"]["fallbacks"][0] == "nvidia/nemotron-3-ultra-550b-a55b"
    assert base["reader"]["model"] == "nvidia/nemotron-3.5-super-vl:free"
    assert base["writer"]["model"] == "nvidia/nemotron-3.5-super-vl:free"
    assert base["reader"]["fallbacks"][0] == "nvidia/nemotron-3-ultra-550b-a55b"
    assert base["writer"]["fallbacks"][0] == "nvidia/nemotron-3-ultra-550b-a55b"
    assert "gemma" not in base["judge"]["model"].lower()
    assert ":free" not in base["reader"]["fallbacks"][0]
    with pytest.raises(ConfigError):
        merge_config(base, {"arch": "A02", "prediction": "x", "methods": {}, "nope": 1})
    same = dict(arch)
    same["judge"] = {"model": base["reader"]["model"]}
    with pytest.raises(ConfigError):
        merge_config(base, same)


def test_cache_key_prefix_includes_setting():
    from lme.runner import cache_key_prefix

    cfg = {
        "arch": "A05",
        "data": {"setting": "s", "version": "cleaned-2025-09"},
    }
    assert "setting=s" in cache_key_prefix(cfg)
    cfg["data"]["setting"] = "oracle"
    assert "setting=oracle" in cache_key_prefix(cfg)


def _corpus():
    rows = []
    plan = {
        "single-session-user": 19,
        "single-session-assistant": 17,
        "single-session-preference": 9,
        "multi-session": 36,
        "knowledge-update": 22,
        "temporal-reasoning": 38,
    }
    for task, count in plan.items():
        for index in range(count):
            rows.append({"question_id": f"{task}-{index:03d}", "question_type": task})
    for index in range(9):
        rows.append({"question_id": f"abs-{index:03d}_abs", "question_type": "temporal-reasoning"})
    return rows


def test_synthetic_sets_are_nested_and_sized():
    sets = build_sets(_corpus(), seed=42)
    assert list(map(len, (sets["debug8"], sets["val40"], sets["confirm150"], sets["full500"]))) == [8, 40, 150, 150]
    assert set(sets["debug8"]) <= set(sets["val40"]) <= set(sets["confirm150"])
    again = build_sets(_corpus(), seed=42)
    assert again == sets


def test_metrics_skip_empty_evidence_recall():
    rows = [
        {"ability": "IE", "judge_label": True, "recall_at_k": 1.0, "abstained": False, "parse_fallback": False, "error": None},
        {"ability": "ABS", "judge_label": False, "recall_at_k": None, "abstained": True, "parse_fallback": False, "error": None},
    ]
    summary = summarize(rows)
    assert summary["accuracy"] == 0.5
    assert summary["recall_mean_non_abs"] == 1.0
    assert summary["n_abstained"] == 1


def test_oracle_sets_match_committed_files():
    oracle_path = ROOT / "data" / "longmemeval_oracle.json"
    if not oracle_path.exists():
        pytest.skip("oracle file is local")
    oracle = json.loads(oracle_path.read_text())
    built = build_sets(oracle)
    for name in ("debug8", "val40", "confirm150", "full500"):
        committed = json.loads((ROOT / "sets" / f"{name}.json").read_text())
        assert committed == built[name]
    by_id = {row["question_id"]: row for row in oracle}
    abilities = []
    ie_types = []
    for qid in built["debug8"]:
        row = by_id[qid]
        abilities.append("ABS" if qid.endswith("_abs") else {
            "single-session-user": "IE",
            "single-session-assistant": "IE",
            "single-session-preference": "IE",
            "multi-session": "MS",
            "knowledge-update": "KU",
            "temporal-reasoning": "TR",
        }[row["question_type"]])
        if not qid.endswith("_abs") and row["question_type"].startswith("single-session"):
            ie_types.append(row["question_type"])
    assert abilities == ["IE", "IE", "IE", "MS", "KU", "TR", "ABS", "MS"]
    assert len(set(ie_types)) == 3
