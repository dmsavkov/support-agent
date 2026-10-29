"""Aggregate a finished predictions file. Recall excludes abstention items."""

from __future__ import annotations


def recall(evidence_ids: list[str], context_ids: list[str]) -> float | None:
    if not evidence_ids:
        return None
    hit = len(set(evidence_ids) & set(context_ids))
    return hit / len(set(evidence_ids))


def summarize(rows: list[dict], *, context_mode: str | None = None) -> dict:
    n = len(rows)
    scored = [row for row in rows if row.get("error") is None and row.get("judge_label") is not None]
    correct = [row for row in scored if row["judge_label"]]
    n_errors = sum(1 for row in rows if row.get("error"))
    # T20: headline accuracy counts errors as wrong.
    accuracy_all = (len(correct) / n) if n else None
    accuracy_scored = (len(correct) / len(scored)) if scored else None
    by_ability: dict[str, list[bool]] = {}
    recalls: list[float] = []
    retrieval_fail = 0
    reading_fail = 0
    skip_recall = context_mode in {"F-FULL", "F-ORACLE", "F-NONE"}
    for row in rows:
        if row.get("error") is None and row.get("judge_label") is not None:
            by_ability.setdefault(row["ability"], []).append(bool(row["judge_label"]))
        if skip_recall:
            continue
        if row["ability"] == "ABS":
            continue
        r = row.get("recall_at_k")
        if r is not None:
            recalls.append(float(r))
        wrong = row.get("judge_label") is False or row.get("abstained")
        if wrong and row.get("error") is None:
            if r is not None and float(r) >= 1.0:
                reading_fail += 1
            elif r is not None and float(r) < 1.0:
                retrieval_fail += 1
    abilities = {
        name: {
            "n": len(labels),
            "accuracy": (sum(labels) / len(labels)) if labels else None,
        }
        for name, labels in by_ability.items()
    }
    return {
        "n": n,
        "n_scored": len(scored),
        "n_correct": len(correct),
        "accuracy": accuracy_all,
        "accuracy_all": accuracy_all,
        "accuracy_scored": accuracy_scored,
        "n_abstained": sum(1 for row in rows if row.get("abstained")),
        "n_parse_fallback": sum(1 for row in rows if row.get("parse_fallback")),
        "n_errors": n_errors,
        "recall_mean_non_abs": None if skip_recall else ((sum(recalls) / len(recalls)) if recalls else None),
        "retrieval_fail": retrieval_fail,
        "reading_fail": reading_fail,
        "by_ability": abilities,
    }
