"""Aggregate a finished predictions file. Recall excludes abstention items."""

from __future__ import annotations


def recall(evidence_ids: list[str], context_ids: list[str]) -> float | None:
    if not evidence_ids:
        return None
    hit = len(set(evidence_ids) & set(context_ids))
    return hit / len(set(evidence_ids))


def summarize(rows: list[dict]) -> dict:
    scored = [row for row in rows if row.get("error") is None and row.get("judge_label") is not None]
    correct = [row for row in scored if row["judge_label"]]
    by_ability: dict[str, list[bool]] = {}
    recalls: list[float] = []
    for row in scored:
        by_ability.setdefault(row["ability"], []).append(bool(row["judge_label"]))
        if row["ability"] != "ABS" and row.get("recall_at_k") is not None:
            recalls.append(float(row["recall_at_k"]))
    abilities = {
        name: {
            "n": len(labels),
            "accuracy": (sum(labels) / len(labels)) if labels else None,
        }
        for name, labels in by_ability.items()
    }
    return {
        "n": len(rows),
        "n_scored": len(scored),
        "n_correct": len(correct),
        "accuracy": (len(correct) / len(scored)) if scored else None,
        "n_abstained": sum(1 for row in rows if row.get("abstained")),
        "n_parse_fallback": sum(1 for row in rows if row.get("parse_fallback")),
        "n_errors": sum(1 for row in rows if row.get("error")),
        "recall_mean_non_abs": (sum(recalls) / len(recalls)) if recalls else None,
        "by_ability": abilities,
    }
