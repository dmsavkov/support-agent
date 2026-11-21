"""s11 A6: lock_clean_ids accepts M-style duplicate raw session ids."""

from __future__ import annotations

import copy

from lme.data import lock_clean_ids, to_pair


def _row_with_dup() -> dict:
    """Minimal row: one raw id appears twice with equal content."""
    turns_a = [{"role": "user", "content": "hello"}, {"role": "assistant", "content": "hi"}]
    turns_b = [{"role": "user", "content": "other"}, {"role": "assistant", "content": "ok"}]
    return {
        "question_id": "dup_q",
        "question": "q?",
        "question_type": "single-session-user",
        "question_date": "2023/01/03 (Tue) 12:00",
        "answer": "a",
        "answer_session_ids": ["keep"],
        "haystack_session_ids": ["dup", "keep", "dup"],
        "haystack_dates": [
            "2023/01/01 (Sun) 10:00",
            "2023/01/02 (Mon) 10:00",
            "2023/01/01 (Sun) 10:00",
        ],
        "haystack_sessions": [turns_a, turns_b, copy.deepcopy(turns_a)],
    }


def test_lock_clean_ids_allows_duplicate_raw_ids_positionally() -> None:
    row = _row_with_dup()
    locked = lock_clean_ids(row)
    assert len(locked["public_session_ids"]) == 3
    assert len(set(locked["public_session_ids"])) == 3
    assert locked["public_session_ids"][0] != locked["public_session_ids"][2]
    assert sorted(locked["write_indexes"]) == [0, 1, 2]
    # to_pair still loads (retrieval path unchanged).
    public, gold = to_pair(locked)
    assert len(public.sessions) == 3
    assert gold.qid == "dup_q"


def test_lock_clean_ids_unique_ids_still_stable() -> None:
    row = _row_with_dup()
    row["haystack_session_ids"] = ["a", "b", "c"]
    row["haystack_dates"] = [
        "2023/01/01 (Sun) 10:00",
        "2023/01/02 (Mon) 10:00",
        "2023/01/03 (Tue) 10:00",
    ]
    row["haystack_sessions"] = [
        [{"role": "user", "content": "1"}, {"role": "assistant", "content": "1"}],
        [{"role": "user", "content": "2"}, {"role": "assistant", "content": "2"}],
        [{"role": "user", "content": "3"}, {"role": "assistant", "content": "3"}],
    ]
    locked = lock_clean_ids(row)
    assert locked["public_session_ids"] == ["s000", "s001", "s002"]
    assert locked["write_indexes"] == [0, 1, 2]
