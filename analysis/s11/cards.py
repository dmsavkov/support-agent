"""Build M failure cards from pinned real m_union61 runs (0 LLM)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from analysis.s10.gold_mark import gold_spans_for_row, mark_context
from analysis.s10.inventory import load_predictions
from analysis.s10.prompts_extract import load_memories
from analysis.s11.pins import DEEP_ARMS, M_UNION61, MPin
from lme.data import load_rows
from lme.metrics import failure_class


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _card_id(arm: str, qid: str) -> str:
    return f"m_union61__{arm}__{qid}"


def build_one_m_card(
    *,
    pin: MPin,
    row: dict[str, Any],
    dataset_row: dict[str, Any] | None,
    memory: str | None,
    card_kind: str,
) -> dict[str, Any]:
    auto = row.get("failure_class") or failure_class(row)
    context_text = memory or ""
    if dataset_row is None:
        gold_info: dict[str, Any] = {
            "status": "NO_DATASET",
            "spans": [],
            "evidence_ids": row.get("evidence_ids") or [],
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
        "set": "m_union61",
        "run_dir": pin.run_rel,
        "role": pin.role,
        "card_kind": card_kind,
        "auto_failure_class": auto,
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
        "gold_spans": gold_info.get("spans"),
        "context_text": context_text,
        "context_text_marked": marked,
        "context_hash": _sha(context_text) if context_text else None,
        "reader_raw_hash": _sha(str(row.get("reader_raw") or "")),
    }
    body["card_hash"] = _sha(json.dumps(body, sort_keys=True, ensure_ascii=False))
    body["card_id"] = _card_id(pin.arch, row["question_id"])
    return body


def _fail_qids(root: Path, pin: MPin) -> set[str]:
    preds = load_predictions(root / pin.run_rel)
    return {r["question_id"] for r in preds if r.get("judge_label") is not True}


def build_m_cards(root: Path, *, out_dir: Path) -> dict[str, Any]:
    """Deep-code all A72/A82 fails; light-code unique losses vs A72∪A82 for other arms."""
    dataset = {r["question_id"]: r for r in load_rows(root / "data/bench/m_union61.json")}
    out_dir.mkdir(parents=True, exist_ok=True)
    cards_dir = out_dir / "cards"
    cards_dir.mkdir(parents=True, exist_ok=True)

    deep_fail: set[str] = set()
    for pin in M_UNION61:
        if pin.arch in DEEP_ARMS:
            deep_fail |= _fail_qids(root, pin)

    index: list[dict[str, Any]] = []
    by_run: dict[str, int] = {}

    for pin in M_UNION61:
        d = root / pin.run_rel
        man = json.loads((d / "manifest.json").read_text(encoding="utf-8"))
        if man.get("mode") != "real" or man.get("status") != "success":
            raise RuntimeError(f"pin {pin.run_rel} is not a successful real run")
        memories = load_memories(d)
        preds = load_predictions(d)
        emitted = 0
        for row in preds:
            if row.get("judge_label") is True:
                continue
            qid = row["question_id"]
            if pin.role == "light" and qid in deep_fail:
                continue  # covered by deep arms
            card_kind = "deep_failure" if pin.role == "deep" else "unique_light_failure"
            card = build_one_m_card(
                pin=pin,
                row=row,
                dataset_row=dataset.get(qid),
                memory=memories.get(qid),
                card_kind=card_kind,
            )
            path = cards_dir / f"{card['card_id']}.json"
            path.write_text(json.dumps(card, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            index.append(
                {
                    "card_id": card["card_id"],
                    "qid": qid,
                    "arm": pin.arch,
                    "role": pin.role,
                    "card_kind": card_kind,
                    "auto_failure_class": card["auto_failure_class"],
                    "gold_status": card["gold_status"],
                    "card_hash": card["card_hash"],
                    "path": str(path.relative_to(root)),
                }
            )
            emitted += 1
        by_run[pin.run_rel] = emitted

    summary = {
        "n_cards": len(index),
        "by_run": by_run,
        "deep_fail_qid_n": len(deep_fail),
        "cards": index,
        "note": "REAL m_union61 pins only; light cards are unique vs A72∪A82 fails.",
    }
    (out_dir / "card-index.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary
