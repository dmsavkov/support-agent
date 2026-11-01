"""Character-span precision and recall.

Reported scores use the union of retrieved spans, so overlapping chunks count
once. ``official_char_scores`` mirrors LegalBench-RAG ``QAResult.precision``
and ``recall`` (``run_benchmark.py``), which adds every chunk's overlap
separately and can push recall above 1 when chunks overlap. On retrievals
whose spans do not overlap, the two functions agree.
"""

from __future__ import annotations

from dataclasses import dataclass

FULLY_COVERED = 0.95


@dataclass(frozen=True)
class Span:
    file_path: str
    start: int
    end: int
    text: str = ""

    def __post_init__(self) -> None:
        if self.end < self.start:
            raise ValueError(f"negative span {self.file_path} {self.start}:{self.end}")


def _merge(spans: list[tuple[int, int]]) -> list[tuple[int, int]]:
    if not spans:
        return []
    ordered = sorted(spans)
    out: list[list[int]] = [[ordered[0][0], ordered[0][1]]]
    for start, end in ordered[1:]:
        if start <= out[-1][1]:
            out[-1][1] = max(out[-1][1], end)
        else:
            out.append([start, end])
    return [(start, end) for start, end in out]


def _overlap_len(left: list[tuple[int, int]], right: list[tuple[int, int]]) -> int:
    aa = sorted(left)
    bb = sorted(right)
    i = j = 0
    total = 0
    while i < len(aa) and j < len(bb):
        start = max(aa[i][0], bb[j][0])
        end = min(aa[i][1], bb[j][1])
        if end > start:
            total += end - start
        if aa[i][1] <= bb[j][1]:
            i += 1
        else:
            j += 1
    return total


def _by_file(spans: list[Span]) -> dict[str, list[tuple[int, int]]]:
    grouped: dict[str, list[tuple[int, int]]] = {}
    for span in spans:
        grouped.setdefault(span.file_path, []).append((span.start, span.end))
    return grouped


def char_scores(gold: list[Span], retrieved: list[Span]) -> dict[str, float]:
    """Union metric. Overlapping retrieved chunks count once. Gold is summed as given."""
    gold_groups = _by_file(gold)
    ret_groups = _by_file(retrieved)
    gold_chars = sum(end - start for spans in gold_groups.values() for start, end in spans)
    overlap = 0
    retrieved_chars = 0
    for file_path, spans in ret_groups.items():
        merged = _merge(spans)
        retrieved_chars += sum(end - start for start, end in merged)
        if file_path in gold_groups:
            overlap += _overlap_len(merged, gold_groups[file_path])
    precision = overlap / retrieved_chars if retrieved_chars else 0.0
    recall = overlap / gold_chars if gold_chars else 0.0
    return {
        "precision": precision,
        "recall": recall,
        "overlap_chars": float(overlap),
        "gold_chars": float(gold_chars),
        "retrieved_chars": float(retrieved_chars),
        "fully_covered": 1.0 if recall >= FULLY_COVERED else 0.0,
    }


def official_char_scores(gold: list[Span], retrieved: list[Span]) -> dict[str, float]:
    """LegalBench-RAG QAResult, including double-counted overlap."""
    gold_chars = sum(span.end - span.start for span in gold)
    retrieved_chars = sum(span.end - span.start for span in retrieved)
    overlap = 0
    for snippet in retrieved:
        for truth in gold:
            if snippet.file_path != truth.file_path:
                continue
            start = max(snippet.start, truth.start)
            end = min(snippet.end, truth.end)
            if end > start:
                overlap += end - start
    precision = overlap / retrieved_chars if retrieved_chars else 0.0
    recall = overlap / gold_chars if gold_chars else 0.0
    return {
        "precision": precision,
        "recall": recall,
        "overlap_chars": float(overlap),
        "gold_chars": float(gold_chars),
        "retrieved_chars": float(retrieved_chars),
    }
