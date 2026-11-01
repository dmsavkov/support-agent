"""E2 template / defined-term query expansion. 0 LLM calls."""

from __future__ import annotations

import json
from pathlib import Path

from legal.paths import SPLITS
from legal.splits import template_of
from legal.terms import Definition, terms_in_query

# Hand expansions for frequent CUAD/ContractNLI question stems.
# Keys are lowercase substrings of the template (text after ";").
_HAND: list[tuple[str, list[str]]] = [
    ("anti-assignment", ["assignment", "assign", "transfer", "successors and assigns"]),
    ("non-compete", ["non-compete", "noncompete", "competitive", "restrain", "solicit"]),
    ("exclusivity", ["exclusive", "exclusivity", "sole"]),
    ("most favored", ["most favored", "most favoured", "mfn", "no less favorable"]),
    ("change of control", ["change of control", "change in control", "acquisition of"]),
    ("governing law", ["governing law", "laws of", "construed in accordance"]),
    ("termination", ["terminate", "termination", "expire", "expiration"]),
    ("indemnif", ["indemnify", "indemnification", "hold harmless"]),
    ("confidential", ["confidential", "non-disclosure", "proprietary information"]),
    ("audit rights", ["audit", "inspect", "books and records"]),
    ("insurance", ["insurance", "insured", "coverage"]),
    ("warranty", ["warrant", "warranty", "representation"]),
    ("license", ["license", "licence", "licensed"]),
    ("revenue or profit-sharing", ["revenue share", "profit share", "royalty"]),
    ("irrevocable or perpetual", ["irrevocable", "perpetual", "non-terminable"]),
    ("definition of", ["means", "shall mean", "definition"]),
]


def heldout_templates(root: Path = SPLITS) -> set[str]:
    path = root / "cuad_templates_heldout.json"
    if not path.exists():
        return set()
    data = json.loads(path.read_text(encoding="utf-8"))
    return set(data.get("held_out") or [])


def expand_query(text: str, definitions: list[Definition] | None = None) -> str:
    """Append expansion terms. Keeps the original query first."""
    template = template_of(text).lower()
    extras: list[str] = []
    for needle, words in _HAND:
        if needle in template:
            extras.extend(words)
    if definitions:
        for definition in terms_in_query(text, definitions):
            extras.append(definition.term)
            extras.append(definition.text[:120])
    if not extras:
        return text
    # De-dupe while preserving order.
    seen: set[str] = set()
    kept: list[str] = []
    for word in extras:
        key = word.lower()
        if key in seen:
            continue
        seen.add(key)
        kept.append(word)
    return text + " " + " ".join(kept)


def seen_unseen(query_text: str, source: str, held: set[str]) -> str:
    if source != "cuad":
        return "na"
    return "unseen" if template_of(query_text) in held else "seen"
