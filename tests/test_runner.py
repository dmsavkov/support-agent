"""Fake runs, the real-run gate, and oracle prompts for the committed 8."""

import json
from pathlib import Path

import pytest
import yaml

from lme.config import ConfigError
from lme.llm import Budget, BudgetExhausted, FakeLLM
from lme.prompts import build_reader_messages
from lme.runner import execute
from lme.data import load_split

ROOT = Path(__file__).resolve().parents[1]


def _mini_root(tmp_path: Path, *, prediction: str = "most should pass") -> Path:
    (tmp_path / "configs" / "archs").mkdir(parents=True, exist_ok=True)
    (tmp_path / "data").mkdir(exist_ok=True)
    (tmp_path / "sets").mkdir(exist_ok=True)
    base = yaml.safe_load((ROOT / "configs" / "base.yaml").read_text())
    base["budget"]["max_calls"] = 4
    base["data"]["setting"] = "oracle"
    (tmp_path / "configs" / "base.yaml").write_text(yaml.safe_dump(base, sort_keys=False))
    arch = {
        "arch": "A02",
        "parent": None,
        "prediction": prediction,
        "data": {"setting": "oracle"},
        "methods": {"context": "F-ORACLE", "dates": "F-DATES", "order": "chrono", "answer": "G-DIRECT"},
    }
    (tmp_path / "configs" / "archs" / "A02.yaml").write_text(yaml.safe_dump(arch, sort_keys=False))
    rows = []
    for index, abs_flag in enumerate((False, True)):
        qid = f"mini_{index}_abs" if abs_flag else f"mini_{index}"
        rows.append(
            {
                "question_id": qid,
                "question_type": "knowledge-update",
                "question": f"question {index}",
                "answer": f"gold {index}",
                "question_date": "2023/05/30 (Tue) 10:00",
                "answer_session_ids": [f"answer_{index}"],
                "haystack_session_ids": [f"answer_{index}"],
                "haystack_dates": ["2023/04/02 (Sun) 10:00"],
                "haystack_sessions": [[{"role": "user", "content": f"said gold {index}", "has_answer": True}]],
            }
        )
    (tmp_path / "data" / "longmemeval_oracle.json").write_text(json.dumps(rows))
    (tmp_path / "sets" / "debug8.json").write_text(json.dumps([row["question_id"] for row in rows]))
    return tmp_path


def test_fake_run_writes_a_successful_folder(tmp_path):
    root = _mini_root(tmp_path)
    out = execute(root, "A02", "fake", llm=FakeLLM())
    manifest = json.loads((out / "manifest.json").read_text())
    assert manifest["status"] == "success"
    assert manifest["mode"] == "fake"
    assert manifest["real_calls"] == 0
    rows = [json.loads(line) for line in (out / "predictions.jsonl").read_text().splitlines()]
    assert [row["answer"] for row in rows] == ["fake", "fake"]
    assert all(row["judge_label"] is True for row in rows)
    assert "Correct Answer:" not in (out / "prompts.md").read_text()
    assert "gold 0" in (out / "prompts.md").read_text()  # said inside the evidence session


def test_real_run_refuses_without_fake_or_prediction(tmp_path):
    root = _mini_root(tmp_path, prediction="   ")
    with pytest.raises(ConfigError, match="prediction"):
        execute(root, "A02", "real", llm=FakeLLM())
    root = _mini_root(tmp_path)
    with pytest.raises(ConfigError, match="fake"):
        execute(root, "A02", "real", llm=FakeLLM())
    execute(root, "A02", "fake", llm=FakeLLM())
    out = execute(root, "A02", "real", llm=FakeLLM())
    manifest = json.loads((out / "manifest.json").read_text())
    assert manifest["mode"] == "real"
    assert manifest["real_calls"] == 0


def test_budget_blocks_the_call_before_it_is_spent():
    budget = Budget(1)
    budget.before_call()
    budget.after_call()
    with pytest.raises(BudgetExhausted):
        budget.before_call()


def test_debug8_prompts_keep_gold_labels_out_of_the_reader():
    oracle = ROOT / "data" / "longmemeval_oracle.json"
    ids_path = ROOT / "sets" / "debug8.json"
    if not oracle.exists() or not ids_path.exists():
        pytest.skip("oracle or sets missing")
    ids = json.loads(ids_path.read_text())
    pairs = load_split(oracle, ids)
    assert len(pairs) == 8
    for public, gold in pairs:
        user = build_reader_messages(public)[1]["content"]
        assert "Correct Answer:" not in user
        assert "has_answer" not in user
        expected_tail = f"\n\nCurrent date: {public.question_date_label}\nQuestion: {public.question}"
        assert user.endswith(expected_tail)
        assert set(gold.answer_session_ids) <= set(gold.context_session_ids)
