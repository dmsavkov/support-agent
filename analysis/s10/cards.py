"""Build failure cards from saved runs (0 LLM calls)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from analysis.s10.gold_mark import gold_spans_for_row, mark_context
from analysis.s10.inventory import load_predictions, run_dir
from analysis.s10.pins import HARD30, POOL120, VAL40, Pin
from analysis.s10.prompts_extract import load_memories
from lme.data import load_rows
from lme.metrics import failure_class


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _card_id(arm: str, set_name: str, qid: str) -> str:
    return f"{set_name}__{arm}__{qid}"


def _should_emit(pin: Pin, row: dict[str, Any], *, a04_correct_only: bool = True) -> bool:
    ok = row.get("judge_label") is True
    if pin.arch == "A04" and pin.set_name == "hard30":
        return bool(ok) if a04_correct_only else (not ok)
    if pin.role in {"twin", "noise"}:
        return False  # not carded as primary failures
    return not ok


def build_one_card(
    *,
    pin: Pin,
    row: dict[str, Any],
    dataset_row: dict[str, Any] | None,
    memory: str | None,
    unstable_flags: list[str],
) -> dict[str, Any]:
    auto = row.get("failure_class") or failure_class(row)
    context_text = memory or ""
    gold_info: dict[str, Any]
    if dataset_row is None:
        gold_info = {
            "status": "NO_DATASET",
            "gold_pack_status": "ABSENT",
            "spans": [],
            "evidence_ids": row.get("evidence_ids") or [],
            "spans_in_context": 0,
            "spans_total": 0,
        }
    else:
        gold_info = gold_spans_for_row(
            dataset_row,
            reader_context_ids=list(row.get("reader_context_ids") or []),
            ranked_session_ids=list(row.get("ranked_session_ids") or []),
            reader_context_ids_remapped=list(row.get("reader_context_ids_remapped") or []),
        )
    marked = mark_context(context_text, gold_info.get("spans") or []) if context_text else ""
    body = {
        "qid": row["question_id"],
        "arm": pin.arch,
        "set": pin.set_name,
        "run_dir": f"results/lme/{pin.arch}/{pin.ts}",
        "role": pin.role,
        "auto_failure_class": auto,
        "a72_unstable_flags": unstable_flags,
        "a72_stable": len(unstable_flags) == 0,
        "question": row.get("question"),
        "question_date": row.get("question_date"),
        "question_type": row.get("question_type"),
        "ability": row.get("ability"),
        "gold": row.get("gold"),
        "answer": row.get("answer"),
        "reader_raw": row.get("reader_raw"),
        "judge_label": row.get("judge_label"),
        "judge_raw": row.get("judge_raw"),
        "judge_model": row.get("judge_model"),
        "reader_context_ids": row.get("reader_context_ids"),
        "reader_context_ids_remapped": row.get("reader_context_ids_remapped"),
        "ranked_session_ids": (row.get("ranked_session_ids") or [])[:20],
        "ranked_session_ids_n": len(row.get("ranked_session_ids") or []),
        "evidence_ids": row.get("evidence_ids"),
        "recall_at_k": row.get("recall_at_k"),
        "gold_status": gold_info.get("status"),
        "gold_pack_status": gold_info.get("gold_pack_status"),
        "gold_spans": gold_info.get("spans"),
        "spans_in_context": gold_info.get("spans_in_context"),
        "spans_total": gold_info.get("spans_total"),
        "context_text": context_text,
        "context_text_marked": marked,
        "context_hash": _sha(context_text) if context_text else None,
        "reader_raw_hash": _sha(str(row.get("reader_raw") or "")),
        "card_kind": "a04_correct_check" if pin.arch == "A04" and row.get("judge_label") else "failure",
    }
    body["card_hash"] = _sha(json.dumps(body, sort_keys=True, ensure_ascii=False))
    body["card_id"] = _card_id(pin.arch, pin.set_name, row["question_id"])
    return body


def build_cards(
    root: Path,
    *,
    out_dir: Path,
    unstable_by_qid: dict[str, list[str]] | None = None,
) -> dict[str, Any]:
    unstable_by_qid = unstable_by_qid or {}
    dataset = {r["question_id"]: r for r in load_rows(root / "data/longmemeval_s_cleaned.json")}
    out_dir.mkdir(parents=True, exist_ok=True)
    cards_dir = out_dir / "cards"
    cards_dir.mkdir(parents=True, exist_ok=True)

    pins = [p for p in HARD30 + VAL40 + POOL120 if p.role not in {"twin", "noise"}]
    index: list[dict[str, Any]] = []
    by_run: dict[str, int] = {}

    for pin in pins:
        d = run_dir(root, pin)
        memories = load_memories(d)
        preds = load_predictions(d)
        emitted = 0
        for row in preds:
            if not _should_emit(pin, row):
                continue
            qid = row["question_id"]
            card = build_one_card(
                pin=pin,
                row=row,
                dataset_row=dataset.get(qid),
                memory=memories.get(qid),
                unstable_flags=list(unstable_by_qid.get(qid, [])) if pin.set_name == "hard30" else [],
            )
            path = cards_dir / f"{card['card_id']}.json"
            path.write_text(json.dumps(card, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            index.append(
                {
                    "card_id": card["card_id"],
                    "qid": qid,
                    "arm": pin.arch,
                    "set": pin.set_name,
                    "auto_failure_class": card["auto_failure_class"],
                    "gold_status": card["gold_status"],
                    "gold_pack_status": card.get("gold_pack_status"),
                    "card_hash": card["card_hash"],
                    "context_hash": card["context_hash"],
                    "path": str(path.relative_to(root)),
                }
            )
            emitted += 1
        by_run[f"{pin.arch}/{pin.ts}"] = emitted

    index_path = out_dir / "card-index.json"
    summary = {
        "n_cards": len(index),
        "by_run": by_run,
        "cards": index,
    }
    index_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary
