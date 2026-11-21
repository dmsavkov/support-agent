"""s12 mechanical tests: abstention rule, gold pack status, A02 date overlay."""

from __future__ import annotations

from pathlib import Path

import pytest

from analysis.s10.gold_mark import gold_spans_for_row
from lme.data import overlay_cleaned_dates, to_pair
from lme.parse import abstention_rule_label
from lme.prompts import ABSTAIN_TEXT

ROOT = Path(__file__).resolve().parents[1]


def test_abstention_rule_non_abs_is_wrong():
    assert abstention_rule_label("67e0d0f2", ABSTAIN_TEXT) is False


def test_abstention_rule_abs_is_correct():
    assert abstention_rule_label("gpt4_fe651585_abs", ABSTAIN_TEXT) is True


def test_abstention_rule_passthrough_when_not_abstaining():
    assert abstention_rule_label("67e0d0f2", "20") is None
    assert abstention_rule_label("q_abs", "something else") is None


def test_gold_pack_status_all_partial_absent():
    row = {
        "question_id": "q1",
        "question_type": "multi-session",
        "question": "Q?",
        "answer": "20",
        "question_date": "2023/05/30 (Tue) 10:00",
        "answer_session_ids": ["a", "b"],
        "haystack_session_ids": ["a", "b", "c"],
        "haystack_dates": [
            "2023/04/02 (Sun) 10:00",
            "2023/04/03 (Mon) 10:00",
            "2023/04/04 (Tue) 10:00",
        ],
        "haystack_sessions": [
            [{"role": "user", "content": "twelve", "has_answer": True}],
            [{"role": "user", "content": "eight", "has_answer": True}],
            [{"role": "user", "content": "noise", "has_answer": False}],
        ],
    }
    all_hit = gold_spans_for_row(row, reader_context_ids=["a", "b"], ranked_session_ids=["a", "b"])
    assert all_hit["status"] == "GOLD_PRESENT"
    assert all_hit["gold_pack_status"] == "ALL"

    partial = gold_spans_for_row(row, reader_context_ids=["a"], ranked_session_ids=["a", "b"])
    assert partial["status"] == "GOLD_PRESENT"
    assert partial["gold_pack_status"] == "PARTIAL"

    absent = gold_spans_for_row(row, reader_context_ids=["c"], ranked_session_ids=["c", "a"])
    assert absent["status"] == "GOLD_ABSENT"
    assert absent["gold_pack_status"] == "ABSENT"


def test_overlay_cleaned_dates_by_session_id():
    oracle = {
        "question_id": "q_date",
        "question_type": "temporal-reasoning",
        "question": "When?",
        "answer": "3",
        "question_date": "2023/05/01 (Mon) 10:00",
        "answer_session_ids": ["sess_a"],
        "haystack_session_ids": ["sess_a", "sess_b"],
        "haystack_dates": ["2023/04/01 (Sat) 10:00", "2023/04/02 (Sun) 10:00"],
        "haystack_sessions": [
            [{"role": "user", "content": "A", "has_answer": True}],
            [{"role": "user", "content": "B", "has_answer": False}],
        ],
    }
    cleaned = {
        **oracle,
        "question_date": "2023/05/30 (Tue) 12:00",
        "haystack_dates": ["2023/04/10 (Mon) 09:00", "2023/04/11 (Tue) 09:00"],
    }
    over = overlay_cleaned_dates(oracle, cleaned)
    assert over["question_date"] == cleaned["question_date"]
    assert over["haystack_dates"] == cleaned["haystack_dates"]
    # content unchanged
    assert over["haystack_sessions"] == oracle["haystack_sessions"]
    public, _gold = to_pair(over)
    assert public.question_date_label.startswith("2023-05-30")
    assert public.sessions[0].date_label.startswith("2023-04-10")
    assert public.sessions[1].date_label.startswith("2023-04-11")


def test_overlay_missing_session_raises():
    oracle = {
        "question_id": "q_miss",
        "haystack_session_ids": ["only_in_oracle"],
        "haystack_dates": ["2023/04/01 (Sat) 10:00"],
        "question_date": "2023/05/01 (Mon) 10:00",
    }
    cleaned = {
        "question_id": "q_miss",
        "haystack_session_ids": ["other"],
        "haystack_dates": ["2023/04/10 (Mon) 09:00"],
        "question_date": "2023/05/30 (Tue) 12:00",
    }
    with pytest.raises(KeyError):
        overlay_cleaned_dates(oracle, cleaned)


def test_a02_config_enables_overlay_s_dates():
    import yaml

    arch = yaml.safe_load((ROOT / "configs" / "archs" / "A02.yaml").read_text())
    assert arch["methods"].get("overlay_s_dates") is True
