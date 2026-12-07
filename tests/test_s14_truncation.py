"""s14 V6 / V7: the truncation audit flags over-window units; the D2 rebuild flags empty session text."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str):
    spec = importlib.util.spec_from_file_location(f"{name}_t", ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


trunc = _load("s14_truncation_audit")
d2 = _load("s14_d2_rebuild")


def _count(text: str) -> int:
    return len(text.split())


def test_unit_over_512_is_flagged_not_silently_cut():
    res = trunc.audit_units(["w " * 513], _count)
    assert res["n_over"] == 1
    assert res["flagged"] == [{"index": 0, "tokens": 513, "cut_tokens": 1}]
    assert res["cut_tokens"] == 1
    assert res["cut_share_token_weighted"] == pytest.approx(1 / 513)


def test_unit_at_512_is_not_flagged():
    res = trunc.audit_units(["w " * 512], _count)
    assert res["n_over"] == 0
    assert res["flagged"] == []
    assert res["cut_tokens"] == 0
    assert res["share_over"] == 0.0


def test_summary_statistics_and_arm_flag():
    texts = ["w " * 100, "w " * 200, "w " * 1024]
    res = trunc.audit_units(texts, _count)
    assert res["n_units"] == 3
    assert res["median_tokens"] == 200
    assert res["n_over"] == 1
    assert res["cut_share_token_weighted"] == pytest.approx(512 / 1324)
    assert trunc.arm_flag(res)
    assert not trunc.arm_flag(trunc.audit_units(["w " * 10] * 5, _count))


def test_empty_input_is_zero_not_an_error():
    assert trunc.audit_token_counts([])["n_units"] == 0


def _d2_tree(tmp_path: Path, body: str) -> tuple[Path, "d2.D2Row", dict]:
    ctx = tmp_path / "results/lme/CTX/1"
    ctx.mkdir(parents=True)
    (ctx / "prompts.md").write_text(
        f"## q1\n\n<memory>\n[id=s000 | 2023-05-20 (Sat)]\n{body}\n</memory>\n", encoding="utf-8"
    )
    pred = {
        "question_id": "q1", "question_date": "2023-05-30 (Tue)", "reader_context_ids": ["g1"],
        "ranked_session_ids": ["g1"], "reader_context_ids_remapped": ["s000"],
    }
    (ctx / "predictions.jsonl").write_text(json.dumps(pred) + "\n", encoding="utf-8")
    row = {
        "question_id": "q1", "question_type": "single-session-user", "question": "Who?",
        "question_date": "2023/05/30 (Tue) 23:14", "answer": "x", "answer_session_ids": ["g1"],
        "haystack_session_ids": ["g1"], "haystack_dates": ["2023/05/20 (Sat) 10:00"],
        "haystack_sessions": [[{"role": "user", "content": "hello there friend", "has_answer": True}]],
    }
    saved = d2.D2Row(
        question_id="q1", question="Who?", context_run="results/lme/CTX/1", notes=d2.NONE_NOTES,
        n_extract_calls=1, extract_tokens_out=[3], extract_prompt_sha256="0",
    )
    return tmp_path, saved, row


def test_d2_rebuild_nonempty_session_has_gold(tmp_path):
    root, saved, row = _d2_tree(tmp_path, "User: hello there friend")
    res = d2.rebuild_qid(root, saved, row)
    assert not res["empty"]
    assert res["gold_present"]
    assert res["input_chars_total"] > len("User: hello there friend")


def test_d2_rebuild_empty_session_text_is_flagged(tmp_path):
    root, saved, row = _d2_tree(tmp_path, "")
    res = d2.rebuild_qid(root, saved, row)
    assert res["empty"]
    assert res["empty_session_ids"] == ["s000"]
    assert not res["gold_present"]
