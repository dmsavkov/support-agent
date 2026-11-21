"""PLANTED BUG — do not use in production.

Old lock_clean_ids behaviour: raise when a raw session id appears twice.
Calling ``lock_clean_ids_broken`` on m_debug8 qid 3d86fd0a MUST raise.
Production ``lme.data.lock_clean_ids`` is position-based and must NOT raise.
"""
from __future__ import annotations

import copy
from lme.dates import parse_lme_date


def lock_clean_ids_broken(row: dict) -> dict:
    out = copy.deepcopy(row)
    packed = list(
        zip(out["haystack_session_ids"], out["haystack_dates"], out["haystack_sessions"], strict=True)
    )
    ordered = sorted(enumerate(packed), key=lambda item: (parse_lme_date(item[1][1]), item[0]))
    public_of: dict[str, str] = {}
    index_of: dict[str, int] = {}
    for new_index, (_old_index, (session_id, _date_raw, _turns)) in enumerate(ordered):
        if session_id in public_of:
            raise ValueError(f"{out.get('question_id')}: duplicate session id {session_id}")
        public_of[session_id] = f"s{new_index:03d}"
        index_of[session_id] = new_index
    out["public_session_ids"] = [public_of[sid] for sid in out["haystack_session_ids"]]
    out["write_indexes"] = [index_of[sid] for sid in out["haystack_session_ids"]]
    return out
