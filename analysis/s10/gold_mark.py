"""Locate gold spans from dataset has_answer turns."""

from __future__ import annotations

from typing import Any

from lme.data import to_pair
from lme.dates import render_lme_date


def _session_maps(row: dict) -> tuple[dict[str, str], dict[str, str], dict[str, dict]]:
    """original_id -> remapped, remapped -> original, original -> session meta."""
    public, gold = to_pair(row)
    orig_to_pub: dict[str, str] = {}
    pub_to_orig: dict[str, str] = {}
    meta: dict[str, dict] = {}
    for session, orig in zip(public.sessions, gold.context_session_ids, strict=True):
        orig_to_pub[orig] = session.session_id
        pub_to_orig[session.session_id] = orig
        meta[orig] = {
            "remapped_id": session.session_id,
            "date_label": session.date_label,
            "date_raw": session.date_raw,
            "turns": [{"role": t.role, "content": t.content} for t in session.turns],
        }
    # has_answer from raw row (stripped in Session)
    for orig, dates, turns in zip(
        row["haystack_session_ids"], row["haystack_dates"], row["haystack_sessions"], strict=True
    ):
        if orig not in meta:
            continue
        meta[orig]["has_answer_turns"] = [
            {
                "role": t["role"],
                "content": t["content"],
                "date_label": render_lme_date(dates),
            }
            for t in turns
            if t.get("has_answer")
        ]
    return orig_to_pub, pub_to_orig, meta


def _reader_remap(
    reader_context_ids: list[str] | None,
    reader_context_ids_remapped: list[str] | None,
) -> dict[str, str]:
    """Map original session id → id as shown in the assembled reader context.

    Prefer the prediction's paired remapped list (compact s000… for A02, etc.).
    Full-haystack remaps from the dataset are wrong for arms that re-number only
    the selected sessions.
    """
    orig = list(reader_context_ids or [])
    remapped = list(reader_context_ids_remapped or [])
    if not orig or len(orig) != len(remapped):
        return {}
    # First occurrence wins when the same orig id appears twice.
    out: dict[str, str] = {}
    for o, r in zip(orig, remapped, strict=True):
        if o not in out:
            out[o] = r
    return out


def gold_spans_for_row(
    dataset_row: dict,
    *,
    reader_context_ids: list[str] | None,
    ranked_session_ids: list[str] | None,
    reader_context_ids_remapped: list[str] | None = None,
) -> dict[str, Any]:
    """Return gold span records and whether any gold session is in context."""
    evidence = list(dataset_row.get("answer_session_ids") or [])
    orig_to_pub, _pub_to_orig, meta = _session_maps(dataset_row)
    reader_map = _reader_remap(reader_context_ids, reader_context_ids_remapped)
    context = set(reader_context_ids or [])
    ranked = list(ranked_session_ids or [])

    spans: list[dict[str, Any]] = []
    present_any = False
    for eid in evidence:
        info = meta.get(eid) or {}
        # Reader-visible id first; fall back to full-haystack public id only if
        # the evidence session is not among the assembled context ids.
        remapped = reader_map.get(eid) or orig_to_pub.get(eid) or info.get("remapped_id")
        in_context = eid in context
        if in_context:
            present_any = True
        rank = ranked.index(eid) + 1 if eid in ranked else None
        ha = info.get("has_answer_turns") or []
        if ha:
            for turn in ha:
                spans.append(
                    {
                        "session_id": eid,
                        "remapped_id": remapped,
                        "date": turn.get("date_label") or info.get("date_label"),
                        "quote": turn["content"],
                        "role": turn["role"],
                        "has_answer": True,
                        "in_context": in_context,
                        "rank_in_ranked": rank,
                    }
                )
        else:
            # fallback: first user turn of the gold session
            turns = info.get("turns") or []
            quote = ""
            role = ""
            for t in turns:
                if t["role"] == "user":
                    quote = t["content"]
                    role = "user"
                    break
            if not quote and turns:
                quote = turns[0]["content"]
                role = turns[0]["role"]
            spans.append(
                {
                    "session_id": eid,
                    "remapped_id": remapped,
                    "date": info.get("date_label"),
                    "quote": quote,
                    "role": role,
                    "has_answer": False,
                    "in_context": in_context,
                    "rank_in_ranked": rank,
                    "note": "no has_answer turn; used session fallback",
                }
            )

    status = "GOLD_PRESENT" if present_any else "GOLD_ABSENT"
    if not evidence:
        status = "NO_EVIDENCE_IDS"
    # s12: pack completeness over answer-bearing spans (beside any-hit GOLD_PRESENT).
    n_spans = len(spans)
    n_in = sum(1 for s in spans if s.get("in_context"))
    if n_spans == 0 or n_in == 0:
        pack_status = "ABSENT"
    elif n_in == n_spans:
        pack_status = "ALL"
    else:
        pack_status = "PARTIAL"
    return {
        "status": status,
        "gold_pack_status": pack_status,
        "spans": spans,
        "evidence_ids": evidence,
        "spans_in_context": n_in,
        "spans_total": n_spans,
    }


def mark_context(context_text: str, spans: list[dict[str, Any]]) -> str:
    """Insert «GOLD» markers around the first verbatim occurrence of each in-context quote."""
    marked = context_text
    for span in spans:
        if not span.get("in_context"):
            continue
        quote = span.get("quote") or ""
        if not quote or quote not in marked:
            continue
        # mark first occurrence only
        marked = marked.replace(quote, f"«GOLD»{quote}«/GOLD»", 1)
    return marked
