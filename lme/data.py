"""Load the oracle file. Methods receive PublicInstance only."""

from __future__ import annotations

import copy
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


def _parallel_haystack(row: dict) -> list[tuple]:
    ids = list(row["haystack_session_ids"])
    dates = list(row["haystack_dates"])
    sessions = list(row["haystack_sessions"])
    n = len(ids)
    if len(dates) != n or len(sessions) != n:
        raise ValueError(f"{row.get('question_id')}: haystack arrays differ in length")
    public = list(row.get("public_session_ids") or [None] * n)
    indexes = list(row.get("write_indexes") or [None] * n)
    if len(public) != n or len(indexes) != n:
        raise ValueError(f"{row.get('question_id')}: public id lock has the wrong length")
    return list(zip(ids, dates, sessions, public, indexes, strict=True))


def lock_clean_ids(row: dict) -> dict:
    """Copy ``row`` with the ``sNNN`` ids ``to_pair`` would assign on the clean file.

    Survivors of a later mutation keep these ids. The clean file itself is not
    required to store them; the loader assigns ``sNNN`` when the lock is absent.

    LongMemEval-M haystacks can repeat the same raw session id at more than one
    index (content-equal duplicates). Assign public/write indexes by sorted
    *position*, matching ``to_pair``, instead of raising — writers and mutation
    locks must accept those rows (s11 A6).
    """
    out = copy.deepcopy(row)
    packed = list(
        zip(out["haystack_session_ids"], out["haystack_dates"], out["haystack_sessions"], strict=True)
    )
    ordered = sorted(enumerate(packed), key=lambda item: (parse_lme_date(item[1][1]), item[0]))
    public_ids: list[str | None] = [None] * len(packed)
    write_indexes: list[int | None] = [None] * len(packed)
    for new_index, (old_index, (_session_id, _date_raw, _turns)) in enumerate(ordered):
        public_ids[old_index] = f"s{new_index:03d}"
        write_indexes[old_index] = new_index
    out["public_session_ids"] = public_ids
    out["write_indexes"] = write_indexes
    return out


def to_pair(row: dict) -> tuple[PublicInstance, Gold]:
    packed = _parallel_haystack(row)
    ordered = sorted(enumerate(packed), key=lambda item: (parse_lme_date(item[1][1]), item[0]))
    sessions: list[Session] = []
    original_ids: list[str] = []
    for new_index, (_old_index, (session_id, date_raw, turns, public_id, write_index)) in enumerate(ordered):
        public_turns = tuple(Turn(role=turn["role"], content=turn["content"]) for turn in turns)
        sessions.append(
            Session(
                session_id=public_id or f"s{new_index:03d}",
                date_raw=date_raw,
                date_label=render_lme_date(date_raw),
                turns=public_turns,
                write_index=write_index,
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
        expect_abstain=bool(row.get("expect_abstain")),
    )
    return public, gold


def overlay_cleaned_dates(oracle_row: dict, cleaned_row: dict) -> dict:
    """Overlay cleaned-S ``haystack_dates`` / ``question_date`` onto an oracle row.

    Matches by original ``haystack_session_ids``. Session content stays oracle;
    only dates are replaced so A02/F-ORACLE packing matches official S dates
    (s12 A3). Raises if a session id is missing from the cleaned row.
    """
    out = copy.deepcopy(oracle_row)
    cmap = dict(zip(cleaned_row["haystack_session_ids"], cleaned_row["haystack_dates"], strict=True))
    new_dates: list[str] = []
    missing: list[str] = []
    for sid in out["haystack_session_ids"]:
        if sid not in cmap:
            missing.append(sid)
            continue
        new_dates.append(cmap[sid])
    if missing:
        raise KeyError(
            f"{out.get('question_id')}: cleaned S missing session ids for date overlay: {missing}"
        )
    out["haystack_dates"] = new_dates
    out["question_date"] = cleaned_row["question_date"]
    return out


def load_split(
    oracle_path: Path,
    id_list: list[str],
    *,
    cleaned_dates_path: Path | None = None,
) -> list[tuple[PublicInstance, Gold]]:
    rows = {row["question_id"]: row for row in load_rows(oracle_path)}
    missing = [qid for qid in id_list if qid not in rows]
    if missing:
        raise KeyError(f"ids missing from {oracle_path}: {missing}")
    cleaned: dict[str, dict] | None = None
    if cleaned_dates_path is not None:
        cleaned = {row["question_id"]: row for row in load_rows(cleaned_dates_path)}
    out: list[tuple[PublicInstance, Gold]] = []
    for qid in id_list:
        row = rows[qid]
        if cleaned is not None:
            if qid not in cleaned:
                raise KeyError(f"ids missing from {cleaned_dates_path}: {[qid]}")
            row = overlay_cleaned_dates(row, cleaned[qid])
        out.append(to_pair(row))
    return out
