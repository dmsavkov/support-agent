"""Aggregate a finished predictions file. Recall excludes abstention items."""

from __future__ import annotations

import math


def wilson_interval(k: int, n: int, *, z: float = 1.96) -> tuple[float, float] | None:
    """Wilson score interval for k successes in n trials. Returns (lo, hi) or None if n=0."""
    if n <= 0:
        return None
    if k < 0 or k > n:
        raise ValueError(f"k={k} out of range for n={n}")
    phat = k / n
    z2 = z * z
    denom = 1.0 + z2 / n
    centre = phat + z2 / (2.0 * n)
    margin = z * math.sqrt((phat * (1.0 - phat) + z2 / (4.0 * n)) / n)
    lo = (centre - margin) / denom
    hi = (centre + margin) / denom
    return max(0.0, lo), min(1.0, hi)


def recall(evidence_ids: list[str], context_ids: list[str]) -> float | None:
    if not evidence_ids:
        return None
    hit = len(set(evidence_ids) & set(context_ids))
    return hit / len(set(evidence_ids))


def _id_spaces_compatible(a: set[str], b: set[str]) -> bool:
    """True when sets look comparable (share a member, or either empty)."""
    if not a or not b:
        return True
    if a & b:
        return True
    # Heuristic for historical s02 rows: answer_* evidence vs sNNN remapped context
    a_ans = any(str(x).startswith("answer_") for x in a)
    b_ans = any(str(x).startswith("answer_") for x in b)
    a_s = any(str(x).startswith("s") and str(x)[1:].isdigit() for x in a)
    b_s = any(str(x).startswith("s") and str(x)[1:].isdigit() for x in b)
    if (a_ans and b_s) or (b_ans and a_s):
        return False
    return True


def _from_recall(recall_v: float) -> str:
    if recall_v >= 1.0:
        return "evidence_present_wrong"
    if recall_v <= 0.0:
        return "retrieval_miss"
    return "retrieval_partial"


def failure_class(row: dict) -> str | None:
    """Deterministic failure class for a wrong/failed row. First match wins.

    Returns None for correct rows. Without ``ranked_session_ids``, never emits
    ``assembly_drop``. When evidence and context id spaces diverge (historical
    remapped context vs original evidence), prefers ``recall_at_k`` or
    ``unknown`` over a false ``retrieval_miss``.
    """
    # One definition of correct: the judge accepted the answer (incl. judged-correct abstention).
    ok = row.get("error") is None and row.get("judge_label") is True
    if ok:
        return None

    if row.get("error") is not None:
        return "infra_error"
    # Canonical abstention sentence is abstained=true; do not call it infra via parse_fallback.
    if row.get("parse_fallback") and not row.get("abstained"):
        return "infra_error"
    if _abstention_mismatch(row):
        return "abstention_error"

    evidence = set(row.get("evidence_ids") or [])
    if not evidence:
        return "unknown"

    context = set(row.get("reader_context_ids") or row.get("retrieved_session_ids") or [])
    ranked = row.get("ranked_session_ids")
    recall_v = row.get("recall_at_k")
    recall_f = float(recall_v) if recall_v is not None else None

    if ranked is not None:
        ranked_set = set(ranked)
        if not ranked_set and recall_f is not None:
            return _from_recall(recall_f)
        if not (evidence & ranked_set):
            # Ranked in a different id space than evidence → fall back
            if not _id_spaces_compatible(evidence, ranked_set):
                if recall_f is not None:
                    return _from_recall(recall_f)
                return "unknown"
            return "retrieval_miss"
        if not (evidence <= ranked_set):
            if _id_spaces_compatible(evidence, context) and any(
                eid in ranked_set and eid not in context for eid in evidence
            ):
                return "assembly_drop"
            return "retrieval_partial"
        # All evidence ranked; check assembly vs present
        if _id_spaces_compatible(evidence, context):
            if any(eid in ranked_set and eid not in context for eid in evidence):
                return "assembly_drop"
            return "evidence_present_wrong"
        if recall_f is not None:
            return _from_recall(recall_f)
        return "evidence_present_wrong"

    history = set(row.get("history_session_ids") or [])

    # No ranked list: compare evidence to context when id spaces match
    if _id_spaces_compatible(evidence, context):
        if not (evidence & context):
            # Brief: without ranked, do not invent assembly_drop; empty ∩ is miss
            # unless recall says otherwise (legacy remapped rows)
            if recall_f is not None and recall_f > 0:
                return _from_recall(recall_f)
            return "retrieval_miss"
        if evidence <= context:
            return "evidence_present_wrong"
        return "retrieval_partial"

    # Divergent id spaces, no ranked: prefer recall, else original-space history
    if recall_f is not None:
        return _from_recall(recall_f)
    if history and _id_spaces_compatible(evidence, history):
        if evidence <= history:
            return "evidence_present_wrong"
        if evidence & history:
            return "retrieval_partial"
        return "retrieval_miss"
    return "unknown"


def _expects_abstention(row: dict) -> bool:
    """True when gold is abstention: legacy ``*_abs`` ids or s05 deletion rows."""
    qid = str(row.get("question_id") or "")
    if qid.endswith("_abs"):
        return True
    if row.get("deletion_abstention"):
        return True
    if row.get("expect_abstain"):
        return True
    return False


def _abstention_mismatch(row: dict) -> bool:
    expects = _expects_abstention(row)
    did_abstain = bool(row.get("abstained"))
    if expects and not did_abstain:
        return True
    if (not expects) and did_abstain:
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
    n_abstained_but_correct = 0
    skip_recall = context_mode in {"F-FULL", "F-ORACLE", "F-NONE"}
    for row in rows:
        if row.get("error") is None and row.get("judge_label") is not None:
            by_ability.setdefault(row["ability"], []).append(bool(row["judge_label"]))
            qtype = row.get("question_type") or "unknown"
            by_question_type.setdefault(qtype, []).append(bool(row["judge_label"]))
        fc = failure_class(row)
        if fc is None:
            # One definition of correct: judged true and no abstention mismatch.
            failure_counts["correct"] = failure_counts.get("correct", 0) + 1
            if row.get("abstained") and row.get("judge_label") is True:
                n_abstained_but_correct += 1
        else:
            failure_counts[fc] = failure_counts.get(fc, 0) + 1
        if skip_recall:
            continue
        if row["ability"] == "ABS":
            continue
        r = row.get("recall_at_k")
        if r is not None:
            recalls.append(float(r))
        # Expected abstention (ABS / deletion) is not a retrieval/reading failure.
        wrong = row.get("judge_label") is False or (
            row.get("abstained") and not _expects_abstention(row)
        )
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
        "n_abstained_but_correct": n_abstained_but_correct,
        "n_parse_fallback": sum(1 for row in rows if row.get("parse_fallback")),
        "n_errors": n_errors,
        "recall_mean_non_abs": None if skip_recall else ((sum(recalls) / len(recalls)) if recalls else None),
        "retrieval_fail": retrieval_fail,
        "reading_fail": reading_fail,
        "by_ability": abilities,
        "by_question_type": types,
        "failure_class_counts": failure_counts,
    }
