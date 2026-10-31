"""Rule-based LongMemEval mutations. No LLM calls. Original rows are not edited.

The mini-trial covers deletion and simple-safe distractors. Date shift here is
only the text shifter plus a BM25 probe; the full date-shift variant is later.
"""

from __future__ import annotations

import copy
import json
import random
import re
from dataclasses import dataclass, field
from datetime import datetime, timedelta

from lme.data import lock_clean_ids, to_pair
from lme.dates import parse_lme_date
from lme.prompts import ABSTAIN_TEXT
from lme.types import WRITE_INDEX_SUFFIX

MONTHS = (
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
)
_MONTH_INDEX = {name.lower(): index for index, name in enumerate(MONTHS, start=1)}
_DMY = re.compile(
    r"\b(\d{1,2}) (" + "|".join(MONTHS) + r") (\d{4})\b",
    re.IGNORECASE,
)
_WEEKDAY = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")

# Stated before generation. The trial asserts these, then generates.
TRIAL_SEED = 42
TRIAL_EXPECTATIONS = {
    "seed": TRIAL_SEED,
    "deletion": {
        "question_ids_unchanged": True,
        "no_abs_suffix_added": True,
        "gold_answer": ABSTAIN_TEXT,
        "evidence_ids_kept": True,
        "evrec": 0.0,
        "drop_when_answer_remains": True,
    },
    "distractors": {
        "n_insert": 1,
        "other_question_type_only": True,
        "reject_answer_string": True,
        "survivor_ids_stable": True,
        "new_ids_fresh": True,
    },
    "date_shift_stop": "provisional; set from the BM25 probe, not from any nonzero delta",
}


@dataclass
class MutationResult:
    rows: list[dict]
    log: list[dict]
    name: str
    seed: int
    expectations: dict = field(default_factory=dict)

    def dumps(self) -> str:
        return json.dumps(self.rows, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def render_lme_datetime(value: datetime) -> str:
    return f"{value:%Y/%m/%d} ({_WEEKDAY[value.weekday()]}) {value:%H:%M}"


def contains_answer(answer: str, text: str) -> bool:
    needle = str(answer).strip()
    if not needle:
        return False
    return re.search(rf"(?<!\w){re.escape(needle)}(?!\w)", text, flags=re.IGNORECASE) is not None


def session_text(turns: list[dict]) -> str:
    return "\n".join(str(turn.get("content") or "") for turn in turns)


def _near_overlap(answer: str, text: str) -> str | None:
    if contains_answer(answer, text):
        return "answer string"
    for number in re.findall(r"\d{2,}", str(answer)):
        if re.search(rf"(?<!\d){re.escape(number)}(?!\d)", text):
            return f"number {number}"
    answer_fold = str(answer).lower()
    text_fold = text.lower()
    for month in MONTHS:
        if month.lower() in answer_fold and month.lower() in text_fold:
            return f"month {month}"
    return None


def _strip_turns(turns: list[dict]) -> list[dict]:
    return [{"role": turn.get("role") or "user", "content": str(turn.get("content") or "")} for turn in turns]


def _next_public_id(existing: list[str]) -> str:
    nums = [int(match.group(1)) for pid in existing if (match := re.fullmatch(r"s(\d+)", pid))]
    nxt = (max(nums) + 1) if nums else 0
    return f"s{nxt:03d}"


def _drop_parallel(row: dict, keep: list[int]) -> None:
    for key in ("haystack_session_ids", "haystack_dates", "haystack_sessions", "public_session_ids", "write_indexes"):
        row[key] = [row[key][index] for index in keep]


def deletion_leak(row: dict, answer: str) -> bool:
    """True when ``answer`` still appears in a session that was not removed."""
    return any(contains_answer(answer, session_text(turns)) for turns in row["haystack_sessions"])


def apply_deletion(rows: list[dict], *, seed: int = TRIAL_SEED) -> MutationResult:
    """Remove gold evidence sessions. Keep the question id. Gold becomes abstention.

    ``answer_session_ids`` stay so evidence recall is 0 rather than null.
    Items whose answer string survives in the remaining history are dropped.
    """
    # Deletion does not use the seed. It is still recorded so the log contract matches the other mutations.
    source = [copy.deepcopy(row) for row in rows]
    kept: list[dict] = []
    log: list[dict] = []
    for row in sorted(source, key=lambda item: item["question_id"]):
        original_answer = row.get("answer")
        locked = lock_clean_ids(row)
        evidence = set(locked["answer_session_ids"])
        keep_at = [index for index, sid in enumerate(locked["haystack_session_ids"]) if sid not in evidence]
        removed = [sid for sid in locked["haystack_session_ids"] if sid in evidence]
        _drop_parallel(locked, keep_at)
        entry = {
            "question_id": locked["question_id"],
            "op": "deletion",
            "source_answer": original_answer if isinstance(original_answer, str) else str(original_answer),
            "removed_session_ids": removed,
            "kept": False,
            "reason": "",
        }
        if not locked["haystack_sessions"]:
            entry["reason"] = "no sessions left"
            log.append(entry)
            continue
        if deletion_leak(locked, entry["source_answer"]):
            entry["reason"] = "answer string in remaining history"
            log.append(entry)
            continue
        locked["answer"] = ABSTAIN_TEXT
        locked["expect_abstain"] = True
        entry["kept"] = True
        entry["reason"] = "evidence removed; answer absent from the rest"
        log.append(entry)
        kept.append(locked)
    return MutationResult(
        rows=kept,
        log=log,
        name="deletion",
        seed=seed,
        expectations=dict(TRIAL_EXPECTATIONS["deletion"]),
    )


def _candidate_sessions(rows: list[dict], target: dict) -> list[tuple[str, str, list[dict]]]:
    """(source_qid, source_sid, turns) from a different question type, filter-clean."""
    found: list[tuple[str, str, list[dict]]] = []
    answer = target.get("answer")
    answer_text = answer if isinstance(answer, str) else str(answer)
    for other in rows:
        if other["question_id"] == target["question_id"]:
            continue
        if other["question_type"] == target["question_type"]:
            continue
        for sid, turns in zip(other["haystack_session_ids"], other["haystack_sessions"], strict=True):
            text = session_text(turns)
            if _near_overlap(answer_text, text):
                continue
            found.append((other["question_id"], sid, _strip_turns(turns)))
    found.sort(key=lambda item: (item[0], item[1]))
    return found


def _insert_dates(row: dict, n_insert: int, rng: random.Random) -> list[datetime]:
    dates = [parse_lme_date(value) for value in row["haystack_dates"]]
    order = sorted(range(len(dates)), key=lambda index: (dates[index], index))
    ordered_dates = [dates[index] for index in order]
    evidence = set(row["answer_session_ids"])
    gold_dates = [dates[index] for index, sid in enumerate(row["haystack_session_ids"]) if sid in evidence]
    forbidden = None
    if row["question_type"] == "temporal-reasoning" and gold_dates:
        forbidden = (min(gold_dates), max(gold_dates))
    gaps: list[datetime] = []
    for left, right in zip(ordered_dates, ordered_dates[1:], strict=False):
        if right <= left:
            continue
        mid = left + (right - left) / 2
        if forbidden is not None and forbidden[0] < mid < forbidden[1]:
            continue
        gaps.append(mid)
    rng.shuffle(gaps)
    return gaps[:n_insert]


def apply_distractors(
    rows: list[dict],
    *,
    seed: int = TRIAL_SEED,
    n_insert: int = 1,
) -> MutationResult:
    """Insert other-type sessions. Survivors keep clean ``sNNN`` and write indexes."""
    source = [copy.deepcopy(row) for row in rows]
    by_id = {row["question_id"]: row for row in source}
    kept: list[dict] = []
    log: list[dict] = []
    for qid in sorted(by_id):
        locked = lock_clean_ids(by_id[qid])
        rng = random.Random(f"{seed}:{qid}")
        candidates = _candidate_sessions(source, locked)
        rng.shuffle(candidates)
        gaps = _insert_dates(locked, n_insert, random.Random(f"{seed}:{qid}:gap"))
        inserted = []
        for gap, candidate in zip(gaps, candidates, strict=False):
            source_qid, source_sid, turns = candidate
            public_id = _next_public_id(locked["public_session_ids"])
            write_index = WRITE_INDEX_SUFFIX + len(inserted)
            new_sid = f"dist-{source_qid}-{source_sid}-{len(inserted)}"
            locked["haystack_session_ids"].append(new_sid)
            locked["haystack_dates"].append(render_lme_datetime(gap))
            locked["haystack_sessions"].append(turns)
            locked["public_session_ids"].append(public_id)
            locked["write_indexes"].append(write_index)
            inserted.append(
                {
                    "public_session_id": public_id,
                    "source_qid": source_qid,
                    "source_session_id": source_sid,
                    "date": locked["haystack_dates"][-1],
                    "write_index": write_index,
                }
            )
        reason = "inserted" if inserted else "no eligible gap or candidate"
        log.append(
            {
                "question_id": qid,
                "op": "distractors",
                "kept": True,
                "reason": reason,
                "n_inserted": len(inserted),
                "inserted": inserted,
            }
        )
        kept.append(locked)
    return MutationResult(
        rows=kept,
        log=log,
        name="distractors",
        seed=seed,
        expectations={"n_insert": n_insert, **TRIAL_EXPECTATIONS["distractors"]},
    )


def shift_dmy_phrases(text: str, days: int) -> str:
    """Shift ``D Month YYYY`` phrases by ``days``. Other text stays."""

    def repl(match: re.Match[str]) -> str:
        day = int(match.group(1))
        month = _MONTH_INDEX[match.group(2).lower()]
        year = int(match.group(3))
        try:
            shifted = datetime(year, month, day) + timedelta(days=days)
        except ValueError:
            return match.group(0)
        return f"{shifted.day} {MONTHS[shifted.month - 1]} {shifted.year}"

    return _DMY.sub(repl, text)


def renumber_public_ids(row: dict) -> dict:
    """Control: reassign ``sNNN`` by date order. This is the cache miss we reject."""
    out = copy.deepcopy(row)
    packed = list(
        zip(
            out["haystack_session_ids"],
            out["haystack_dates"],
            out["public_session_ids"],
            out["write_indexes"],
            strict=True,
        )
    )
    ordered = sorted(enumerate(packed), key=lambda item: (parse_lme_date(item[1][1]), item[0]))
    public_of: dict[str, str] = {}
    index_of: dict[str, int] = {}
    for new_index, (_old, (sid, _date, _public, _write)) in enumerate(ordered):
        public_of[sid] = f"s{new_index:03d}"
        index_of[sid] = new_index
    out["public_session_ids"] = [public_of[sid] for sid in out["haystack_session_ids"]]
    out["write_indexes"] = [index_of[sid] for sid in out["haystack_session_ids"]]
    return out


def survivor_ids(clean_row: dict, mutated_row: dict) -> dict[str, str]:
    """Original haystack id → public id, for sessions present in both."""
    clean = lock_clean_ids(clean_row)
    clean_map = dict(zip(clean["haystack_session_ids"], clean["public_session_ids"], strict=True))
    mutated_map = dict(zip(mutated_row["haystack_session_ids"], mutated_row["public_session_ids"], strict=True))
    return {sid: mutated_map[sid] for sid in clean_map if sid in mutated_map and mutated_map[sid] == clean_map[sid]}


def load_pairs_ok(row: dict) -> bool:
    public, _gold = to_pair(row)
    return bool(public.qid)
