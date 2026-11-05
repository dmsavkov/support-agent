"""calls.jsonl, usage_captured, judge temperature, failure_class on fake runs."""

from __future__ import annotations

import json
from pathlib import Path

import yaml

from lme.llm import FakeLLM
from lme.metrics import failure_class
from lme.runner import execute

ROOT = Path(__file__).resolve().parents[1]


def _mini_root(tmp_path: Path) -> Path:
    (tmp_path / "configs" / "archs").mkdir(parents=True)
    (tmp_path / "data").mkdir()
    (tmp_path / "sets").mkdir()
    base = yaml.safe_load((ROOT / "configs" / "base.yaml").read_text())
    base["budget"]["max_calls"] = 8
    base["data"]["setting"] = "oracle"
    (tmp_path / "configs" / "base.yaml").write_text(yaml.safe_dump(base, sort_keys=False))
    arch = {
        "arch": "A02",
        "parent": None,
        "prediction": "most should pass",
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


def test_fake_run_writes_calls_and_usage_flag(tmp_path):
    root = _mini_root(tmp_path)
    out = execute(root, "A02", "fake", llm=FakeLLM())
    calls = [json.loads(l) for l in (out / "calls.jsonl").read_text().splitlines()]
    assert calls
    assert {c["stage"] for c in calls} >= {"read", "judge"}
    assert all(c["question_id"] for c in calls)
    manifest = json.loads((out / "manifest.json").read_text())
    assert manifest["usage_captured"] is True
    assert "config_hash" in manifest
    assert "split_sha256" in manifest
    assert "git_dirty" in manifest
    rows = [json.loads(l) for l in (out / "predictions.jsonl").read_text().splitlines()]
    assert "ranked_session_ids" in rows[0]
    assert "failure_class" in rows[0]
    assert "calls" in rows[0]


def test_assembly_drop_needs_ranked():
    row = {
        "question_id": "x",
        "error": None,
        "judge_label": False,
        "abstained": False,
        "parse_fallback": False,
        "evidence_ids": ["e1"],
        "ranked_session_ids": ["e1", "e2"],
        "reader_context_ids": ["e2"],
    }
    assert failure_class(row) == "assembly_drop"
    row2 = dict(row)
    del row2["ranked_session_ids"]
    row2["reader_context_ids"] = ["e1"]
    assert failure_class(row2) == "evidence_present_wrong"


def test_failure_class_remapped_context_uses_recall():
    """Historical rows: original evidence_ids vs remapped sNNN context."""
    row = {
        "question_id": "0a995998",
        "error": None,
        "judge_label": False,
        "abstained": False,
        "parse_fallback": False,
        "evidence_ids": ["answer_afa9873b_1", "answer_afa9873b_2"],
        "reader_context_ids": ["s030", "s019", "s001"],
        "recall_at_k": 1.0,
    }
    assert failure_class(row) == "evidence_present_wrong"
    row0 = dict(row)
    row0["recall_at_k"] = 0.0
    assert failure_class(row0) == "retrieval_miss"
    row_u = dict(row)
    del row_u["recall_at_k"]
    assert failure_class(row_u) == "unknown"


def test_deletion_abstention_not_abstention_error():
    """s05 deletion keeps the id; correct abstention is not a failure_class."""
    from lme.metrics import _abstention_mismatch, summarize

    row = {
        "question_id": "3d86fd0a",
        "ability": "IE",
        "question_type": "single-session-user",
        "error": None,
        "judge_label": True,
        "abstained": True,
        "deletion_abstention": True,
        "parse_fallback": False,
        "evidence_ids": ["answer_19c24c11"],
        "reader_context_ids": [],
        "ranked_session_ids": [],
        "recall_at_k": 0.0,
    }
    assert _abstention_mismatch(row) is False
    assert failure_class(row) is None
    summary = summarize([row])
    assert summary["failure_class_counts"] == {"correct": 1}
    assert summary["n_abstained_but_correct"] == 1
    assert summary["retrieval_fail"] == 0
    assert summary["n_abstained"] == 1
