"""Load the oracle file. Methods receive PublicInstance only."""

from __future__ import annotations

import json
from pathlib import Path

from lme.dates import parse_lme_date, render_lme_date
from lme.setsbuild import ability_of
from lme.types import Gold, PublicInstance, Session, Turn


def load_rows(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError(f"{path} is not a JSON array")
    return data


def load_id_list(path: Path) -> list[str]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list) or not all(isinstance(item, str) for item in data):
        raise ValueError(f"{path} must be a JSON list of question ids")
    if len(data) != len(set(data)):
        raise ValueError(f"{path} contains duplicate ids")
    return data


def _as_answer(value: object) -> str:
    if value is None:
        return ""
    return str(value)


def to_pair(row: dict) -> tuple[PublicInstance, Gold]:
    packed = list(
        zip(row["haystack_session_ids"], row["haystack_dates"], row["haystack_sessions"], strict=True)
    )
    ordered = sorted(enumerate(packed), key=lambda item: (parse_lme_date(item[1][1]), item[0]))
    sessions: list[Session] = []
    original_ids: list[str] = []
    for new_index, (_old_index, (session_id, date_raw, turns)) in enumerate(ordered):
        public_turns = tuple(Turn(role=turn["role"], content=turn["content"]) for turn in turns)
        sessions.append(
            Session(
                session_id=f"s{new_index:03d}",
                date_raw=date_raw,
                date_label=render_lme_date(date_raw),
                turns=public_turns,
            )
        )
        original_ids.append(session_id)
    public = PublicInstance(
        qid=row["question_id"],
        question=row["question"],
        question_date_raw=row["question_date"],
        question_date_label=render_lme_date(row["question_date"]),
        sessions=tuple(sessions),
    )
    gold = Gold(
        qid=row["question_id"],
        question_type=row["question_type"],
        ability=ability_of(row["question_id"], row["question_type"]),
        answer=_as_answer(row["answer"]),
        answer_session_ids=tuple(row["answer_session_ids"]),
        context_session_ids=tuple(original_ids),
    )
    return public, gold


def load_split(oracle_path: Path, id_list: list[str]) -> list[tuple[PublicInstance, Gold]]:
    rows = {row["question_id"]: row for row in load_rows(oracle_path)}
    missing = [qid for qid in id_list if qid not in rows]
    if missing:
        raise KeyError(f"ids missing from {oracle_path}: {missing}")
    return [to_pair(rows[qid]) for qid in id_list]
