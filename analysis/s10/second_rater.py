"""Second-rater: Ultra free assigns one primary category per coded row (S5)."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

PRIMARIES = (
    "TEMP",
    "AGG",
    "ASM",
    "OVER-ABS",
    "STALE",
    "OVER-ANS",
    "PREF",
    "Q-MISREAD",
    "GOLD",
)

PROMPT_VERSION = "s10-second-rater@1"


def build_prompt(card: dict[str, Any], taxonomy_defs: str) -> str:
    spans = card.get("gold_spans") or []
    gold_bits = []
    for sp in spans[:4]:
        q = (sp.get("quote") or "")[:240]
        gold_bits.append(f"- {sp.get('remapped_id')}: {q}")
    gold_block = "\n".join(gold_bits) or "(none)"
    return (
        f"You assign exactly one primary failure category.\n"
        f"Allowed: {', '.join(PRIMARIES)}\n\n"
        f"Category definitions:\n{taxonomy_defs}\n\n"
        f"Question: {card.get('question')}\n"
        f"Gold answer: {card.get('gold')}\n"
        f"Model answer: {card.get('answer')}\n"
        f"Reader raw:\n{card.get('reader_raw')}\n\n"
        f"Gold spans (short):\n{gold_block}\n\n"
        f"Reply with two lines:\n"
        f"PRIMARY: <one of the allowed names>\n"
        f"RATIONALE: <one short sentence>\n"
    )


def parse_primary(raw: str) -> str | None:
    m = re.search(r"PRIMARY:\s*([A-Z-]+)", raw or "", re.I)
    if not m:
        return None
    p = m.group(1).upper()
    return p if p in PRIMARIES else None


def cohens_kappa(a: list[str], b: list[str]) -> float:
    assert len(a) == len(b) and a
    labels = sorted(set(a) | set(b))
    n = len(a)
    # confusion
    idx = {l: i for i, l in enumerate(labels)}
    mat = [[0] * len(labels) for _ in labels]
    for x, y in zip(a, b, strict=True):
        mat[idx[x]][idx[y]] += 1
    po = sum(mat[i][i] for i in range(len(labels))) / n
    row = [sum(mat[i][j] for j in range(len(labels))) / n for i in range(len(labels))]
    col = [sum(mat[i][j] for i in range(len(labels))) / n for j in range(len(labels))]
    pe = sum(r * c for r, c in zip(row, col, strict=True))
    if pe == 1:
        return 1.0
    return (po - pe) / (1 - pe)
