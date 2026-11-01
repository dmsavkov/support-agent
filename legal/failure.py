"""Rule-assigned failure classes FC1–FC9.

Primary label, first match: FC1, FC3, FC5, FC6, FC2, FC4, partial, ok.
FC7 is a comparison of an English run and a Russian run, not a single-run label.
FC8 (short Russian document) and FC9 (gold found but buried) are flags.
FC9 is not the primary label: at k=64 and 500-character chunks, precision is
about 1% for every hit, so using it as the class would hide the misses.
"""

from __future__ import annotations

import re

from legal.chunk import Chunk
from legal.metric import Span
from legal.tokenize import raw_tokens

_SECTION = re.compile(
    r"(?i)\b(?:section|статья|раздел|пункт)\s+\d+(?:\.\d+)*|\b\d+\.\d+(?:\([a-z0-9]+\))?"
)
_DEFINITION = re.compile(
    r'(?i)["“][^"”]{1,80}["”]\s+(?:means|shall mean)|означает|под .{1,80} понимается'
)
_JACCARD = 0.8


def _jaccard(left: str, right: str) -> float:
    a = set(raw_tokens(left))
    b = set(raw_tokens(right))
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def _covered_len(span: Span, chunks: list[Chunk]) -> int:
    """Characters of span covered by the union of chunks. Overlaps count once."""
    ranges: list[tuple[int, int]] = []
    for chunk in chunks:
        if chunk.file_path != span.file_path:
            continue
        start = max(chunk.start, span.start)
        end = min(chunk.end, span.end)
        if end > start:
            ranges.append((start, end))
    ranges.sort()
    total = 0
    cur_s: int | None = None
    cur_e = 0
    for start, end in ranges:
        if cur_s is None:
            cur_s, cur_e = start, end
        elif start <= cur_e:
            cur_e = max(cur_e, end)
        else:
            total += cur_e - cur_s
            cur_s, cur_e = start, end
    if cur_s is not None:
        total += cur_e - cur_s
    return total


def _ids(text: str) -> set[str]:
    return {match.group(0).lower() for match in _SECTION.finditer(text or "")}


def classify(
    gold: list[Span],
    ranked: list[Chunk],
    chunks_for_gold_doc: list[Chunk],
    *,
    recall: float,
    precision: float,
    short_doc: bool,
) -> dict:
    gold_files = {span.file_path for span in gold}
    retrieved_files = {chunk.file_path for chunk in ranked}
    gold_text = "\n".join(span.text for span in gold)
    top = ranked[0] if ranked else None
    top_jaccard = _jaccard(top.text, gold_text) if top is not None else 0.0
    crosses = False
    for span in gold:
        inside = any(
            chunk.start <= span.start and span.end <= chunk.end for chunk in chunks_for_gold_doc
        )
        if not inside:
            crosses = True
            break
    gold_ids = set()
    for span in gold:
        # Uncovered when the span is not fully inside the union of retrieved ranges.
        length = span.end - span.start
        if length and _covered_len(span, ranked) < length:
            gold_ids |= _ids(span.text)
    retrieved_ids: set[str] = set()
    for chunk in ranked:
        # A section number in some other document is not the gold section.
        if chunk.file_path not in gold_files:
            continue
        retrieved_ids |= _ids(chunk.text)
    mentioned = bool(gold_ids & retrieved_ids)
    definition = bool(_DEFINITION.search(gold_text))

    if not gold_files <= retrieved_files:
        primary = "FC1"
    elif recall <= 0.0 and top_jaccard >= _JACCARD:
        primary = "FC3"
    elif recall <= 0.0 and mentioned:
        primary = "FC5"
    elif recall < 0.95 and definition and recall <= 0.0:
        primary = "FC6"
    elif recall <= 0.0:
        primary = "FC2"
    elif mentioned and recall < 0.95:
        primary = "FC5"
    elif definition and recall < 0.95:
        primary = "FC6"
    elif crosses and 0.0 < recall < 0.95:
        primary = "FC4"
    elif recall < 0.95:
        primary = "partial"
    else:
        primary = "ok"

    return {
        "class": primary,
        "fc8_short_doc": bool(short_doc),
        "fc9_buried": bool(recall >= 0.95 and precision < 0.05),
        "jaccard_top": top_jaccard,
        "crosses_boundary": crosses,
    }
