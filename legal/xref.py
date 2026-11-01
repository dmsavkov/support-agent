"""C4 cross-reference edges and F1 expand. Rule-based; 0 LLM calls."""

from __future__ import annotations

import re
from collections import defaultdict

from legal.chunk import Chunk
from legal.structure import Heading, headings_of

_REF = re.compile(
    r"(?i)\b(?:section|статья|раздел|пункт)\s+(\d+(?:\.\d+)*)|\b(\d+\.\d+(?:\.\d+)*)\b"
)


def refs_in(text: str) -> set[str]:
    found: set[str] = set()
    for match in _REF.finditer(text):
        raw = match.group(1) or match.group(2)
        if raw:
            found.add(raw.rstrip("."))
    return found


def _heading_id(title: str) -> str | None:
    match = re.search(r"(\d+(?:\.\d+)*)", title)
    return match.group(1) if match else None


def section_index(documents: dict[str, str]) -> dict[tuple[str, str], tuple[int, int]]:
    """Map (file_path, section_id) → (start, end) covering that heading's body."""
    out: dict[tuple[str, str], tuple[int, int]] = {}
    for path, text in documents.items():
        heads = headings_of(text)
        starts = [h.start for h in heads]
        for i, heading in enumerate(heads):
            sid = _heading_id(heading.title)
            if not sid:
                continue
            stop = starts[i + 1] if i + 1 < len(starts) else len(text)
            out[(path, sid)] = (heading.start, stop)
    return out


def expand_xref(
    ranked: list[tuple[Chunk, float]],
    documents: dict[str, str],
    all_chunks: list[Chunk],
    hops: int = 1,
    max_add: int = 4,
) -> list[tuple[Chunk, float]]:
    """Add chunks that cover section ids mentioned in the current top hits."""
    sections = section_index(documents)
    by_file_id = {(chunk.file_path, chunk.start, chunk.end): chunk for chunk in all_chunks}
    seen = {chunk.chunk_id for chunk, _ in ranked}
    added: list[tuple[Chunk, float]] = []
    frontier = list(ranked[:16])
    for _hop in range(max(1, hops)):
        next_frontier: list[tuple[Chunk, float]] = []
        for chunk, score in frontier:
            for sid in refs_in(chunk.text):
                key = (chunk.file_path, sid)
                if key not in sections:
                    continue
                start, end = sections[key]
                # Prefer an existing indexed chunk that overlaps the section body.
                candidates = [
                    other
                    for other in all_chunks
                    if other.file_path == chunk.file_path
                    and other.start < end
                    and other.end > start
                ]
                if not candidates:
                    body = documents[chunk.file_path][start:end]
                    synth = Chunk(
                        chunk_id=f"{chunk.file_path}:{start}:{end}:xref",
                        file_path=chunk.file_path,
                        start=start,
                        end=end,
                        text=body,
                        index_text=body,
                    )
                    candidates = [synth]
                for other in candidates[:1]:
                    if other.chunk_id in seen:
                        continue
                    seen.add(other.chunk_id)
                    pair = (other, score * 0.5)
                    added.append(pair)
                    next_frontier.append(pair)
                    if len(added) >= max_add:
                        return ranked + added
        frontier = next_frontier
        if not frontier:
            break
    return ranked + added
