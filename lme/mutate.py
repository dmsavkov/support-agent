"""Rule-based LongMemEval mutations. No LLM calls. Original rows are not edited."""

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
_YMD_SLASH = re.compile(r"\b(\d{4})/(\d{1,2})/(\d{1,2})\b")
_YMD_DASH = re.compile(r"\b(\d{4})-(\d{1,2})-(\d{1,2})\b")
_WEEKDAY = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
_RELATIVE = re.compile(
    r"\b("
    r"yesterday|today|tomorrow|tonight|last night|"
    r"last (week|month|year|monday|tuesday|wednesday|thursday|friday|saturday|sunday)|"
    r"next (week|month|year|monday|tuesday|wednesday|thursday|friday|saturday|sunday)|"
    r"(this|last|next) (spring|summer|autumn|fall|winter)|"
    r"(monday|tuesday|wednesday|thursday|friday|saturday|sunday)|"
    r"(christmas|thanksgiving|halloween|easter|new year'?s?)"
    r")\b",
    re.IGNORECASE,
)
_FILLERS = (
    "hmm okay",
    "got it",
    "sure",
    "alright",
    "yeah",
    "ok thanks",
    "makes sense",
    "right",
)

# Stated before generation. The trial asserts these, then generates.
TRIAL_SEED = 42
DATE_SHIFT_DAYS = 400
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
    "date_shift": {
        "days": DATE_SHIFT_DAYS,
        "shift_question_text": True,
        "shift_evidence_text": True,
        "leave_non_evidence_intext": True,
        "skip_relative_weekday_season_holiday": True,
        "evrec_stop": "mean drop > ~0.15 on debug8 (provisional)",
    },
    "noise": {
        "levels": "L1+L2",
        "typo_rate": 0.02,
        "filler_turns_per_session": (1, 3),
        "evidence_frozen": True,
        "l3": False,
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
    candidate_pool: list[dict] | None = None,
) -> MutationResult:
    """Insert other-type sessions. Survivors keep clean ``sNNN`` and write indexes."""
    source = [copy.deepcopy(row) for row in rows]
    pool = [copy.deepcopy(row) for row in (candidate_pool if candidate_pool is not None else source)]
    by_id = {row["question_id"]: row for row in source}
    kept: list[dict] = []
    log: list[dict] = []
    for qid in sorted(by_id):
        locked = lock_clean_ids(by_id[qid])
        rng = random.Random(f"{seed}:{qid}")
        candidates = _candidate_sessions(pool, locked)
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


def _shift_ymd(match: re.Match[str], days: int, sep: str) -> str:
    year, month, day = int(match.group(1)), int(match.group(2)), int(match.group(3))
    try:
        shifted = datetime(year, month, day) + timedelta(days=days)
    except ValueError:
        return match.group(0)
    return f"{shifted.year:04d}{sep}{shifted.month:02d}{sep}{shifted.day:02d}"


def shift_dmy_phrases(text: str, days: int) -> str:
    """Shift absolute date phrases by ``days``. Relative wording is left alone."""

    def repl_dmy(match: re.Match[str]) -> str:
        day = int(match.group(1))
        month = _MONTH_INDEX[match.group(2).lower()]
        year = int(match.group(3))
        try:
            shifted = datetime(year, month, day) + timedelta(days=days)
        except ValueError:
            return match.group(0)
        return f"{shifted.day} {MONTHS[shifted.month - 1]} {shifted.year}"

    out = _DMY.sub(repl_dmy, text)
    out = _YMD_SLASH.sub(lambda match: _shift_ymd(match, days, "/"), out)
    out = _YMD_DASH.sub(lambda match: _shift_ymd(match, days, "-"), out)
    return out


def evidence_has_relative(row: dict) -> bool:
    evidence = set(row["answer_session_ids"])
    for sid, turns in zip(row["haystack_session_ids"], row["haystack_sessions"], strict=True):
        if sid not in evidence:
            continue
        if _RELATIVE.search(session_text(turns)):
            return True
    return False


def apply_date_shift(
    rows: list[dict],
    *,
    seed: int = TRIAL_SEED,
    days: int = DATE_SHIFT_DAYS,
) -> MutationResult:
    """Shift metadata + absolute dates in evidence, answer, and question text."""
    kept: list[dict] = []
    log: list[dict] = []
    for row in sorted((copy.deepcopy(item) for item in rows), key=lambda item: item["question_id"]):
        locked = lock_clean_ids(row)
        entry = {
            "question_id": locked["question_id"],
            "op": "date_shift",
            "days": days,
            "kept": False,
            "reason": "",
            "n_evidence_dates_shifted": 0,
        }
        if evidence_has_relative(locked):
            entry["reason"] = "relative/weekday/season/holiday in evidence"
            log.append(entry)
            continue
        evidence = set(locked["answer_session_ids"])
        new_sessions = []
        new_dates = []
        shifted_count = 0
        for sid, date_raw, turns in zip(
            locked["haystack_session_ids"], locked["haystack_dates"], locked["haystack_sessions"], strict=True
        ):
            new_dates.append(render_lme_datetime(parse_lme_date(date_raw) + timedelta(days=days)))
            if sid in evidence:
                new_turns = []
                for turn in turns:
                    content = str(turn.get("content") or "")
                    shifted = shift_dmy_phrases(content, days)
                    if shifted != content:
                        shifted_count += 1
                    new_turns.append({"role": turn.get("role") or "user", "content": shifted})
                new_sessions.append(new_turns)
            else:
                new_sessions.append(_strip_turns(turns))
        locked["haystack_dates"] = new_dates
        locked["haystack_sessions"] = new_sessions
        locked["question_date"] = render_lme_datetime(parse_lme_date(row["question_date"]) + timedelta(days=days))
        locked["question"] = shift_dmy_phrases(str(row["question"]), days)
        locked["answer"] = (
            shift_dmy_phrases(str(row["answer"]), days) if row.get("answer") is not None else row["answer"]
        )
        # public_session_ids / write_indexes come from lock_clean_ids on the pre-shift row.
        entry["kept"] = True
        entry["reason"] = "shifted"
        entry["n_evidence_dates_shifted"] = shifted_count
        log.append(entry)
        kept.append(locked)
    return MutationResult(
        rows=kept,
        log=log,
        name="date_shift",
        seed=seed,
        expectations=dict(TRIAL_EXPECTATIONS["date_shift"]),
    )


def _typo_word(word: str, rng: random.Random) -> str:
    letters = [ch for ch in word]
    if len(letters) < 3:
        return word
    index = rng.randrange(1, len(letters) - 1)
    letters[index] = rng.choice("abcdefghijklmnopqrstuvwxyz")
    return "".join(letters)


def _noise_text(text: str, rng: random.Random, *, typo_rate: float) -> str:
    words = re.findall(r"\w+|\W+", text)
    out = []
    for token in words:
        if token.isalpha() and rng.random() < typo_rate:
            out.append(_typo_word(token, rng))
        elif token.isalpha() and rng.random() < 0.05:
            out.append(token.swapcase() if token.islower() or token.isupper() else token)
        else:
            out.append(token)
    joined = "".join(out)
    joined = re.sub(r" {2,}", " ", joined)
    if rng.random() < 0.2 and joined and joined[-1] not in ".!?":
        joined += rng.choice([".", "!", ""]) 
    return joined


def _noise_session(turns: list[dict], rng: random.Random, *, typo_rate: float) -> list[dict]:
    # L1: format noise
    noisy = [
        {"role": turn.get("role") or "user", "content": _noise_text(str(turn.get("content") or ""), rng, typo_rate=typo_rate)}
        for turn in turns
    ]
    # L2: split long turns
    split: list[dict] = []
    for turn in noisy:
        content = turn["content"]
        if len(content) > 120 and " " in content and rng.random() < 0.5:
            mid = content.rfind(" ", 0, len(content) // 2 + 1)
            if mid > 20:
                split.append({"role": turn["role"], "content": content[:mid].strip()})
                split.append({"role": turn["role"], "content": content[mid:].strip()})
                continue
        split.append(turn)
    # L2: merge short neighbours of the same role
    merged: list[dict] = []
    for turn in split:
        if (
            merged
            and merged[-1]["role"] == turn["role"]
            and len(merged[-1]["content"]) < 40
            and len(turn["content"]) < 40
            and rng.random() < 0.5
        ):
            merged[-1]["content"] = f"{merged[-1]['content']} {turn['content']}".strip()
        else:
            merged.append(turn)
    # L2: 1–3 filler turns
    n_fill = rng.randint(1, 3)
    for _ in range(n_fill):
        pos = rng.randrange(0, len(merged) + 1)
        role = rng.choice(["user", "assistant"])
        merged.insert(pos, {"role": role, "content": rng.choice(_FILLERS)})
    return merged


def apply_noise(
    rows: list[dict],
    *,
    seed: int = TRIAL_SEED,
    typo_rate: float = 0.02,
) -> MutationResult:
    """L1+L2 noise on non-evidence sessions. Evidence sessions stay byte-identical."""
    kept: list[dict] = []
    log: list[dict] = []
    for row in sorted((copy.deepcopy(item) for item in rows), key=lambda item: item["question_id"]):
        locked = lock_clean_ids(row)
        evidence = set(locked["answer_session_ids"])
        rng = random.Random(f"{seed}:noise:{locked['question_id']}")
        new_sessions = []
        n_touched = 0
        n_frozen = 0
        for sid, turns in zip(locked["haystack_session_ids"], locked["haystack_sessions"], strict=True):
            if sid in evidence:
                new_sessions.append(_strip_turns(turns))
                n_frozen += 1
            else:
                new_sessions.append(_noise_session(turns, rng, typo_rate=typo_rate))
                n_touched += 1
        locked["haystack_sessions"] = new_sessions
        log.append(
            {
                "question_id": locked["question_id"],
                "op": "noise",
                "kept": True,
                "reason": "L1+L2 on non-evidence",
                "n_noisy_sessions": n_touched,
                "n_frozen_evidence": n_frozen,
            }
        )
        kept.append(locked)
    return MutationResult(
        rows=kept,
        log=log,
        name="noise",
        seed=seed,
        expectations=dict(TRIAL_EXPECTATIONS["noise"]),
    )


def apply_paraphrases(
    rows: list[dict],
    paraphrases: dict[str, str],
    *,
    seed: int = TRIAL_SEED,
) -> MutationResult:
    """Replace the question text from a pre-written map. Same ids and answers."""
    kept: list[dict] = []
    log: list[dict] = []
    for row in sorted((copy.deepcopy(item) for item in rows), key=lambda item: item["question_id"]):
        locked = lock_clean_ids(row)
        qid = locked["question_id"]
        entry = {"question_id": qid, "op": "d12", "kept": False, "reason": "", "original": locked["question"]}
        if qid not in paraphrases:
            entry["reason"] = "no paraphrase"
            log.append(entry)
            continue
        text = paraphrases[qid].strip()
        if not text or text == locked["question"]:
            entry["reason"] = "empty or identical"
            log.append(entry)
            continue
        answer = str(locked.get("answer") or "")
        if answer and contains_answer(answer, text):
            entry["reason"] = "paraphrase contains answer"
            log.append(entry)
            continue
        locked["question"] = text
        entry["kept"] = True
        entry["reason"] = "paraphrased"
        entry["paraphrase"] = text
        log.append(entry)
        kept.append(locked)
    return MutationResult(
        rows=kept,
        log=log,
        name="d12",
        seed=seed,
        expectations={"source": "executor-written", "openrouter_calls": 0},
    )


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
