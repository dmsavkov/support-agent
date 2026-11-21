"""s11 pre filter: hybrid top-P slice for retrieve-then-write."""

from __future__ import annotations

from lme.pre_filter import apply_pre_filter
from lme.types import PublicInstance, Session, Turn


def _instance(n: int = 6) -> PublicInstance:
    sessions = []
    for i in range(n):
        sessions.append(
            Session(
                session_id=f"s{i:03d}",
                date_raw=f"2023/01/{i + 1:02d} (Sun) 10:00",
                date_label=f"2023-01-{i + 1:02d}",
                turns=(
                    Turn(role="user", content=f"topic-{i} unique-token-{i}"),
                    Turn(role="assistant", content=f"reply about topic-{i}"),
                ),
            )
        )
    return PublicInstance(
        qid="pre_q",
        question="unique-token-4 topic-4",
        question_date_raw="2023/01/10 (Tue) 12:00",
        question_date_label="2023-01-10",
        sessions=tuple(sessions),
    )


def test_pre_filter_keeps_at_most_p_sessions() -> None:
    inst = _instance(6)
    methods = {"pre_top_p": 3, "dense_backend": "hash256", "pool": 50, "rrf_k": 60}
    filtered, ranked = apply_pre_filter(inst, methods, root=None)
    assert len(filtered.sessions) <= 3
    assert len(ranked) <= 3
    assert set(s.session_id for s in filtered.sessions) <= set(ranked)
    # Chronological order preserved among kept.
    ids = [s.session_id for s in filtered.sessions]
    assert ids == sorted(ids)


def test_pre_filter_noop_without_flag() -> None:
    inst = _instance(4)
    filtered, ranked = apply_pre_filter(inst, {}, root=None)
    assert len(filtered.sessions) == 4
    assert len(ranked) == 4
