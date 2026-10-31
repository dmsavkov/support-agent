"""A3: fake-run manifest carries real_calls_by_role for all four roles."""

from __future__ import annotations

import json
from pathlib import Path

import yaml

from lme.llm import FakeLLM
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
    rows = [
        {
            "question_id": "mini_0",
            "question_type": "knowledge-update",
            "question": "q",
            "answer": "gold",
            "question_date": "2023/05/30 (Tue) 10:00",
            "answer_session_ids": ["answer_0"],
            "haystack_session_ids": ["answer_0"],
            "haystack_dates": ["2023/04/02 (Sun) 10:00"],
            "haystack_sessions": [[{"role": "user", "content": "said gold", "has_answer": True}]],
        }
    ]
    (tmp_path / "data" / "longmemeval_oracle.json").write_text(json.dumps(rows))
    (tmp_path / "sets" / "debug8.json").write_text(json.dumps(["mini_0"]))
    return tmp_path


def test_fake_manifest_has_role_counts(tmp_path: Path) -> None:
    out = execute(_mini_root(tmp_path), "A02", "fake", llm=FakeLLM())
    m = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    assert m["real_calls_by_role"] == {"write": 0, "query": 0, "read": 0, "judge": 0}
    assert set(m["real_calls_by_role"]) == {"write", "query", "read", "judge"}
