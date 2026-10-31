"""Thin LoCoMo → LongMemEval-shaped adapter. Official GitHub file only."""

from __future__ import annotations

import json
from pathlib import Path

from lme.prompts import ABSTAIN_TEXT

# Official eval-code mapping (repo issues #6, #29). Not the paper prose order.
LOCOMO_CATEGORY = {
    1: "multi-hop",
    2: "temporal",
    3: "open-domain",
    4: "single-hop",
    5: "adversarial",
}

# Speaker role mapping (approved default).
SPEAKER_ROLE = {"a": "user", "b": "assistant"}


def _parse_locomo_datetime(value: str) -> str:
    """Map ``1:56 pm on 8 May, 2023`` → LongMemEval ``YYYY/MM/DD (Wkd) HH:MM``."""
    from datetime import datetime

    text = (value or "").strip()
    for fmt in (
        "%I:%M %p on %d %B, %Y",
        "%I:%M %p on %d %b, %Y",
        "%H:%M on %d %B, %Y",
    ):
        try:
            dt = datetime.strptime(text, fmt)
            wkd = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")[dt.weekday()]
            return f"{dt:%Y/%m/%d} ({wkd}) {dt:%H:%M}"
        except ValueError:
            continue
    # Fallback: keep a stable sortable placeholder; log via caller.
    return "2023/01/01 (Sun) 00:00"


def _session_turns(session: list[dict], speaker_a: str, speaker_b: str) -> list[dict]:
    turns = []
    for turn in session:
        speaker = turn.get("speaker") or ""
        if speaker == speaker_a:
            role = SPEAKER_ROLE["a"]
        elif speaker == speaker_b:
            role = SPEAKER_ROLE["b"]
        else:
            role = "user"
        parts = []
        text = turn.get("text")
        if text:
            parts.append(str(text))
        caption = turn.get("blip_caption")
        if caption:
            parts.append(f"[image: {caption}]")
        if not parts:
            continue
        # Keep speaker name in text (approved).
        content = f"{speaker}: " + " ".join(parts)
        turns.append({"role": role, "content": content})
    return turns


def convert_locomo(path: Path) -> tuple[list[dict], dict]:
    """Return (rows, meta). Never copies session_summary / event_summary / observation."""
    raw = json.loads(path.read_text(encoding="utf-8"))
    rows: list[dict] = []
    meta = {
        "source": str(path),
        "category_mapping": dict(LOCOMO_CATEGORY),
        "speaker_roles": dict(SPEAKER_ROLE),
        "image_turns": "blip_caption included as text",
        "leaks_excluded": ["session_summary", "event_summary", "observation"],
        "n_conversations": len(raw),
        "n_questions": 0,
        "by_category": {name: 0 for name in LOCOMO_CATEGORY.values()},
    }
    for conv_index, item in enumerate(raw):
        # Official file nests dialogue under ``conversation``. Summaries stay at the top level.
        dialogue = item.get("conversation") if isinstance(item.get("conversation"), dict) else item
        speaker_a = dialogue.get("speaker_a") or item.get("speaker_a") or "Speaker A"
        speaker_b = dialogue.get("speaker_b") or item.get("speaker_b") or "Speaker B"
        # Collect sessions in numeric order. Never read summary/observation fields.
        session_keys = []
        for key in dialogue:
            if not key.startswith("session_"):
                continue
            if key.endswith("_date_time"):
                continue
            suffix = key.split("_", 1)[1]
            if not suffix.isdigit():
                continue
            session_keys.append(key)
        session_keys.sort(key=lambda key: int(key.split("_")[1]))
        haystack_ids = []
        haystack_dates = []
        haystack_sessions = []
        for key in session_keys:
            date_key = f"{key}_date_time"
            turns = _session_turns(dialogue[key], speaker_a, speaker_b)
            if not turns:
                continue
            sid = f"c{conv_index:02d}-{key}"
            haystack_ids.append(sid)
            haystack_dates.append(_parse_locomo_datetime(dialogue.get(date_key) or ""))
            haystack_sessions.append(turns)
        if not haystack_ids:
            continue
        question_date = haystack_dates[-1]
        for qa_index, qa in enumerate(item.get("qa") or []):
            cat = int(qa.get("category") or 0)
            cat_name = LOCOMO_CATEGORY.get(cat, f"unknown-{cat}")
            evidence_dias = list(qa.get("evidence") or [])
            # Map dia_ids like D1:3 → session ids (session level for EVREC).
            evidence_sessions = []
            for dia in evidence_dias:
                if not isinstance(dia, str) or ":" not in dia:
                    continue
                sess_num = dia.split(":", 1)[0].lstrip("D")
                sid = f"c{conv_index:02d}-session_{sess_num}"
                if sid in haystack_ids and sid not in evidence_sessions:
                    evidence_sessions.append(sid)
            if cat == 5:
                answer = ABSTAIN_TEXT
                expect_abstain = True
                # Harness judge uses LME types; adversarial → abstention rubric via expect_abstain.
                harness_type = "single-session-user"
                # Cat 5 is abstention, not evidence recall. Clearing evidence ids so
                # proxy EVREC excludes these rows (trap-session hits must not score 1).
                evidence_sessions = []
            else:
                answer = qa.get("answer")
                if answer is None:
                    answer = qa.get("adversarial_answer") or ""
                expect_abstain = False
                harness_type = {
                    1: "multi-session",
                    2: "temporal-reasoning",
                    3: "multi-session",
                    4: "single-session-user",
                }.get(cat, "single-session-user")
            qid = f"locomo_c{conv_index:02d}_q{qa_index:04d}"
            row = {
                "question_id": qid,
                "question_type": harness_type,
                "question": qa.get("question") or "",
                "answer": answer,
                "question_date": question_date,
                "answer_session_ids": evidence_sessions,
                "haystack_session_ids": list(haystack_ids),
                "haystack_dates": list(haystack_dates),
                "haystack_sessions": [list(turns) for turns in haystack_sessions],
                "expect_abstain": expect_abstain,
                "locomo": {
                    "conversation_index": conv_index,
                    "category": cat,
                    "category_name": cat_name,
                    "evidence_dia_ids": evidence_dias,
                },
            }
            rows.append(row)
            meta["by_category"][cat_name] = meta["by_category"].get(cat_name, 0) + 1
    meta["n_questions"] = len(rows)
    return rows, meta


def build_locomo_ladders(rows: list[dict], *, seed: int = 42) -> dict[str, list[str]]:
    """smoke3 / debug10 / val100 id lists. Fixed seeds. Stratify where required.

    val100: 10 per conversation and ≥15 per category when the corpus allows.
    debug10: one id per conversation covering all five categories when possible.
    """
    import random
    from collections import Counter, defaultdict

    by_conv: dict[int, list[dict]] = defaultdict(list)
    by_cat: dict[int, list[dict]] = defaultdict(list)
    for row in rows:
        by_conv[int(row["locomo"]["conversation_index"])].append(row)
        by_cat[int(row["locomo"]["category"])].append(row)

    rng = random.Random(seed)

    # smoke3: first conversation, up to 3 distinct categories
    smoke3: list[str] = []
    cats_seen: set[int] = set()
    for row in sorted(by_conv[0], key=lambda item: item["question_id"]):
        cat = int(row["locomo"]["category"])
        if cat in cats_seen:
            continue
        smoke3.append(row["question_id"])
        cats_seen.add(cat)
        if len(smoke3) >= 3:
            break
    while len(smoke3) < 3:
        for row in sorted(by_conv[0], key=lambda item: item["question_id"]):
            if row["question_id"] not in smoke3:
                smoke3.append(row["question_id"])
            if len(smoke3) >= 3:
                break

    # debug10: one per conversation; force category coverage 1–5 first, then fill
    debug10: list[str] = []
    used: set[str] = set()
    for cat in sorted(LOCOMO_CATEGORY):
        pool = list(by_cat.get(cat) or [])
        rng.shuffle(pool)
        for row in pool:
            if row["question_id"] in used:
                continue
            debug10.append(row["question_id"])
            used.add(row["question_id"])
            break
    for conv_index in sorted(by_conv):
        if len(debug10) >= 10:
            break
        pool = list(by_conv[conv_index])
        rng.shuffle(pool)
        for row in pool:
            if row["question_id"] in used:
                continue
            # prefer conversations not already represented
            if any(
                next(r for r in rows if r["question_id"] == qid)["locomo"]["conversation_index"] == conv_index
                for qid in debug10
            ):
                continue
            debug10.append(row["question_id"])
            used.add(row["question_id"])
            break
    for row in rows:
        if len(debug10) >= 10:
            break
        if row["question_id"] not in used:
            debug10.append(row["question_id"])
            used.add(row["question_id"])

    # val100: 10 per conversation with global per-category floor (~15)
    target_per_cat = 15
    val_selected: list[dict] = []
    selected_ids: set[str] = set()
    cat_counts: Counter[int] = Counter()
    # Pass 1: take category-starved items first within each conversation budget
    for conv_index in sorted(by_conv):
        pool = list(by_conv[conv_index])
        rng_c = random.Random(f"{seed}:{conv_index}")
        rng_c.shuffle(pool)
        picked: list[dict] = []
        # Prefer categories still under target
        pool.sort(
            key=lambda row: (
                0 if cat_counts[int(row["locomo"]["category"])] < target_per_cat else 1,
                int(row["locomo"]["category"]),
                row["question_id"],
            )
        )
        for row in pool:
            if len(picked) >= 10:
                break
            picked.append(row)
            selected_ids.add(row["question_id"])
            cat_counts[int(row["locomo"]["category"])] += 1
        val_selected.extend(picked)
    # Pass 2: if any category still short, swap within conversations
    for cat in sorted(LOCOMO_CATEGORY):
        while cat_counts[cat] < target_per_cat:
            donor = None
            for row in by_cat.get(cat) or []:
                if row["question_id"] in selected_ids:
                    continue
                donor = row
                break
            if donor is None:
                break
            conv_index = int(donor["locomo"]["conversation_index"])
            # replace a surplus-category item from the same conversation when possible
            replace_at = None
            for index, row in enumerate(val_selected):
                if int(row["locomo"]["conversation_index"]) != conv_index:
                    continue
                other_cat = int(row["locomo"]["category"])
                if other_cat != cat and cat_counts[other_cat] > target_per_cat:
                    replace_at = index
                    break
            if replace_at is None:
                # allow replacing any non-cat item in that conversation
                for index, row in enumerate(val_selected):
                    if int(row["locomo"]["conversation_index"]) == conv_index and int(row["locomo"]["category"]) != cat:
                        replace_at = index
                        break
            if replace_at is None:
                break
            old = val_selected[replace_at]
            selected_ids.remove(old["question_id"])
            cat_counts[int(old["locomo"]["category"])] -= 1
            val_selected[replace_at] = donor
            selected_ids.add(donor["question_id"])
            cat_counts[cat] += 1

    val100 = [row["question_id"] for row in sorted(val_selected, key=lambda row: row["question_id"])]
    return {"smoke3": smoke3, "debug10": debug10[:10], "val100": val100}
