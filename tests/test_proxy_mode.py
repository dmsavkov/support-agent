"""A5: P-PROXY / EVREC sanity — oracle sessions → 1.0 non-ABS; closed book → 0.0 non-ABS."""

from __future__ import annotations

import json
from pathlib import Path

import yaml

from lme.llm import FakeLLM
from lme.pipeline import proxies_for
from lme.runner import execute

ROOT = Path(__file__).resolve().parents[1]


def _root(tmp_path: Path, *, context: str, arch: str = "AX") -> Path:
    (tmp_path / "configs" / "archs").mkdir(parents=True)
    (tmp_path / "data").mkdir()
    (tmp_path / "sets").mkdir()
    (tmp_path / "results" / "lme" / arch).mkdir(parents=True)
    base = yaml.safe_load((ROOT / "configs" / "base.yaml").read_text())
    base["budget"]["max_calls"] = 8
    base["data"]["setting"] = "s"
    # Point S path at our tiny fixture file.
    base["data"]["s_path"] = "data/longmemeval_s_cleaned.json"
    (tmp_path / "configs" / "base.yaml").write_text(yaml.safe_dump(base, sort_keys=False))
    methods = {
        "context": context,
        "unit": "A-SESSION",
        "write": "B-STOREALL",
        "store": "C-BM25",
        "rank": "E-TOPK",
        "k": 5,
        "order": "relevance",
        "answer": "G-DIRECT",
        "dense_backend": "hash256",
    }
    if context == "F-ORACLE":
        methods = {"context": "F-ORACLE", "answer": "G-DIRECT"}
    if context == "F-NONE":
        methods = {"context": "F-NONE", "answer": "G-DIRECT"}
    arch_cfg = {
        "arch": arch,
        "parent": None,
        "prediction": "proxy sanity",
        "data": {"setting": "s"},
        "methods": methods,
    }
    (tmp_path / "configs" / "archs" / f"{arch}.yaml").write_text(yaml.safe_dump(arch_cfg, sort_keys=False))
    rows = [
        {
            "question_id": "q_non",
            "question_type": "single-session-user",
            "question": "what did I say?",
            "answer": "gold answer",
            "question_date": "2023/05/30 (Tue) 10:00",
            "answer_session_ids": ["sess_ans"],
            "haystack_session_ids": ["sess_ans", "sess_other"],
            "haystack_dates": ["2023/04/02 (Sun) 10:00", "2023/04/03 (Mon) 10:00"],
            "haystack_sessions": [
                [{"role": "user", "content": "I said gold answer", "has_answer": True}],
                [{"role": "user", "content": "unrelated chat", "has_answer": False}],
            ],
        },
        {
            "question_id": "q_abs",
            "question_type": "single-session-user",
            "question": "did I mention mars?",
            "answer": "not mentioned",
            "question_date": "2023/05/30 (Tue) 10:00",
            "answer_session_ids": [],
            "haystack_session_ids": ["sess_other2"],
            "haystack_dates": ["2023/04/02 (Sun) 10:00"],
            "haystack_sessions": [[{"role": "user", "content": "talk about earth", "has_answer": False}]],
        },
    ]
    (tmp_path / "data" / "longmemeval_s_cleaned.json").write_text(json.dumps(rows))
    (tmp_path / "sets" / "debug8.json").write_text(json.dumps(["q_non", "q_abs"]))
    # Fake success prerequisite for proxy.
    fake = execute(tmp_path, arch, "fake", llm=FakeLLM())
    assert (fake / "manifest.json").exists()
    return tmp_path


def test_proxy_oracle_and_closed_book(tmp_path: Path) -> None:
    root_oracle = _root(tmp_path / "oracle", context="F-ORACLE", arch="AO")
    out_o = execute(root_oracle, "AO", "proxy", llm=FakeLLM())
    m_o = json.loads((out_o / "manifest.json").read_text(encoding="utf-8"))
    assert m_o["source_tag"] == "EVREC"
    assert m_o["real_calls"] == 0
    rows_o = [json.loads(l) for l in (out_o / "predictions.jsonl").read_text().splitlines()]
    non = next(r for r in rows_o if r["question_id"] == "q_non")
    abs_row = next(r for r in rows_o if r["question_id"] == "q_abs")
    assert non["judge_label"] is True
    assert abs_row["judge_label"] is True  # no gold evidence → abstention correct

    root_none = _root(tmp_path / "none", context="F-NONE", arch="AN")
    out_n = execute(root_none, "AN", "proxy", llm=FakeLLM())
    rows_n = [json.loads(l) for l in (out_n / "predictions.jsonl").read_text().splitlines()]
    non_n = next(r for r in rows_n if r["question_id"] == "q_non")
    abs_n = next(r for r in rows_n if r["question_id"] == "q_abs")
    assert non_n["judge_label"] is False
    assert abs_n["judge_label"] is True


def test_a47_config_has_no_standin_label() -> None:
    import yaml

    cfg = yaml.safe_load((ROOT / "configs" / "archs" / "A47.yaml").read_text())
    assert proxies_for(cfg["methods"]) == []
    cfg72 = yaml.safe_load((ROOT / "configs" / "archs" / "A72.yaml").read_text())
    assert proxies_for(cfg72["methods"]) == []
    cfg48 = yaml.safe_load((ROOT / "configs" / "archs" / "A48.yaml").read_text())
    assert proxies_for(cfg48["methods"]) == []
