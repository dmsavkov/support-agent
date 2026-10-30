"""Aggregate a finished predictions file. Recall excludes abstention items."""

from __future__ import annotations


def recall(evidence_ids: list[str], context_ids: list[str]) -> float | None:
    if not evidence_ids:
        return None
    hit = len(set(evidence_ids) & set(context_ids))
    return hit / len(set(evidence_ids))


def failure_class(row: dict) -> str | None:
    """Deterministic failure class for a wrong/failed row. First match wins.

    Returns None for correct rows. Without ``ranked_session_ids``, never emits
    ``assembly_drop`` (uses context-based miss/partial/present instead).
    """
    ok = (
        row.get("error") is None
        and row.get("judge_label") is True
        and not _abstention_mismatch(row)
    )
    if ok:
        return None

    if row.get("error") is not None or row.get("parse_fallback"):
        return "infra_error"
    if _abstention_mismatch(row):
        return "abstention_error"

    evidence = set(row.get("evidence_ids") or [])
    if not evidence:
        return "unknown"

    context = set(row.get("reader_context_ids") or row.get("retrieved_session_ids") or [])
    ranked = row.get("ranked_session_ids")
    if ranked is None:
        if not (evidence & context):
            return "retrieval_miss"
        if evidence <= context:
            return "evidence_present_wrong"
        return "retrieval_partial"

    ranked_set = set(ranked)
    if not (evidence & ranked_set):
        return "retrieval_miss"
    if not (evidence <= ranked_set):
        if any(eid in ranked_set and eid not in context for eid in evidence):
            return "assembly_drop"
        return "retrieval_partial"
    if any(eid in ranked_set and eid not in context for eid in evidence):
        return "assembly_drop"
    return "evidence_present_wrong"


def _abstention_mismatch(row: dict) -> bool:
    qid = str(row.get("question_id") or "")
    is_abs = qid.endswith("_abs")
    did_abstain = bool(row.get("abstained"))
    if is_abs and not did_abstain:
        return True
    if (not is_abs) and did_abstain:
        return True
    return False


def summarize(rows: list[dict], *, context_mode: str | None = None) -> dict:
    n = len(rows)
    scored = [row for row in rows if row.get("error") is None and row.get("judge_label") is not None]
    correct = [row for row in scored if row["judge_label"]]
    n_errors = sum(1 for row in rows if row.get("error"))
    # T20: headline accuracy counts errors as wrong.
    accuracy_all = (len(correct) / n) if n else None
    accuracy_scored = (len(correct) / len(scored)) if scored else None
    by_ability: dict[str, list[bool]] = {}
    by_question_type: dict[str, list[bool]] = {}
    recalls: list[float] = []
    retrieval_fail = 0
    reading_fail = 0
    failure_counts: dict[str, int] = {}
    skip_recall = context_mode in {"F-FULL", "F-ORACLE", "F-NONE"}
    for row in rows:
        if row.get("error") is None and row.get("judge_label") is not None:
            by_ability.setdefault(row["ability"], []).append(bool(row["judge_label"]))
            qtype = row.get("question_type") or "unknown"
            by_question_type.setdefault(qtype, []).append(bool(row["judge_label"]))
        fc = failure_class(row)
        if fc:
            failure_counts[fc] = failure_counts.get(fc, 0) + 1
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
    types = {
        name: {
            "n": len(labels),
            "accuracy": (sum(labels) / len(labels)) if labels else None,
        }
        for name, labels in by_question_type.items()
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
        "by_question_type": types,
        "failure_class_counts": failure_counts,
    }
