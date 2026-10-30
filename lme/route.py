"""H-CLS-RULES and H-ROUTE branch overlays (D5). Methods never read gold question_type."""

from __future__ import annotations

import re
from copy import deepcopy

# Gold LongMemEval tags → route labels used in METHODS H-ROUTE.
GOLD_TO_ROUTE = {
    "temporal-reasoning": "temporal",
    "multi-session": "multi-session",
    "knowledge-update": "knowledge-update",
    "single-session-preference": "preference",
    "single-session-user": "single-session-user",
    "single-session-assistant": "single-session-assistant",
}

ROUTE_LABELS = (
    "temporal",
    "multi-session",
    "knowledge-update",
    "preference",
    "single-session-user",
    "single-session-assistant",
)

# First-match keyword rules (METHODS H-CLS-RULES). Question text only.
_RULES: list[tuple[str, re.Pattern[str]]] = [
    (
        "temporal",
        re.compile(
            r"\b(when|how long ago|how many (days|weeks|months)|before|after|first|last time)\b",
            re.I,
        ),
    ),
    (
        "multi-session",
        re.compile(r"\b(how many|in total|total|all the|altogether)\b", re.I),
    ),
    (
        "knowledge-update",
        re.compile(r"\b(currently|now|latest|still|most recent)\b", re.I),
    ),
    (
        "preference",
        re.compile(r"\b(recommend|suggest|what should I|any tips)\b", re.I),
    ),
    (
        "single-session-assistant",
        re.compile(r"\byou (said|told|recommended|suggested)\b", re.I),
    ),
]


def gold_to_route_label(question_type: str) -> str:
    return GOLD_TO_ROUTE.get(question_type or "", "single-session-user")


def classify_rules(question: str) -> str:
    """H-CLS-RULES: ordered regex on question text → route label."""
    text = question or ""
    for label, pattern in _RULES:
        if pattern.search(text):
            return label
    return "single-session-user"


def branch_overrides(route_label: str) -> dict:
    """Method overlays for H-ROUTE (applied on top of the parent arch)."""
    label = route_label or "single-session-user"
    if label == "temporal":
        return {
            "k": 5,
            "order": "chrono",
            "dates": "F-DATES",
            "answer": "G-TEMPORAL",
        }
    if label == "multi-session":
        return {
            "k": 20,
            "order": "relevance",
            "answer": "G-AGG",
            "dedupe_session": True,
        }
    if label == "knowledge-update":
        return {
            "order": "newest",
            "answer": "G-KU",
        }
    if label == "preference":
        return {
            "user_turns_only": True,
            "answer": "G-PREF",
        }
    # single-session-* → parent unchanged
    return {}


def apply_route(methods: dict, route_label: str | None) -> dict:
    """Return a shallow-copied methods dict with branch overlays (no gold fields)."""
    out = deepcopy(methods)
    if not route_label:
        return out
    out["route_label"] = route_label
    for key, value in branch_overrides(route_label).items():
        out[key] = value
    return out
