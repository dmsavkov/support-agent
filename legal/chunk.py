"""Chunkers. Offsets are half-open indexes into the raw document string."""

from __future__ import annotations

from dataclasses import dataclass

from legal.structure import Heading, headings_of, path_at


@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    file_path: str
    start: int
    end: int
    text: str
    index_text: str


def fixed_windows(n_chars: int, size: int, overlap: int = 0) -> list[tuple[int, int]]:
    if size <= 0:
        raise ValueError("chunk size must be positive")
    step = size - overlap
    if step <= 0:
        raise ValueError("overlap must be smaller than size")
    spans: list[tuple[int, int]] = []
    i = 0
    while i < n_chars:
        j = min(i + size, n_chars)
        if j > i:
            spans.append((i, j))
        if j >= n_chars:
            break
        i += step
    return spans


def recursive_spans(text: str, size: int, start: int = 0, end: int | None = None) -> list[tuple[int, int]]:
    """Split on paragraph, line, sentence, then word, then a hard window."""
    if end is None:
        end = len(text)
    if end <= start:
        return []
    return _recursive(text, start, end, size, 0)


_SEPS = ("\n\n", "\n", ". ", " ")


def _recursive(text: str, start: int, end: int, size: int, sep_i: int) -> list[tuple[int, int]]:
    if end - start <= size or sep_i >= len(_SEPS):
        if end - start <= size:
            return [(start, end)]
        spans = []
        i = start
        while i < end:
            j = min(i + size, end)
            spans.append((i, j))
            i = j
        return spans
    sep = _SEPS[sep_i]
    region = text[start:end]
    cuts = [start]
    pos = 0
    while True:
        found = region.find(sep, pos)
        if found < 0:
            break
        cuts.append(start + found + len(sep))
        pos = found + len(sep)
    cuts.append(end)
    if len(cuts) == 2:
        return _recursive(text, start, end, size, sep_i + 1)
    pieces: list[tuple[int, int]] = []
    for left, right in zip(cuts, cuts[1:], strict=True):
        if right > left:
            pieces.append((left, right))
    return _merge_pieces(text, pieces, size, sep_i)


def _merge_pieces(
    text: str,
    pieces: list[tuple[int, int]],
    size: int,
    sep_i: int,
) -> list[tuple[int, int]]:
    spans: list[tuple[int, int]] = []
    buf_s: int | None = None
    buf_e: int | None = None
    for start, end in pieces:
        if end - start > size:
            if buf_s is not None:
                spans.append((buf_s, buf_e))  # type: ignore[arg-type]
                buf_s = buf_e = None
            spans.extend(_recursive(text, start, end, size, sep_i + 1))
            continue
        if buf_s is None:
            buf_s, buf_e = start, end
            continue
        if end - buf_s <= size:
            buf_e = end
            continue
        spans.append((buf_s, buf_e))  # type: ignore[arg-type]
        buf_s, buf_e = start, end
    if buf_s is not None:
        spans.append((buf_s, buf_e))  # type: ignore[arg-type]
    return spans


def _prefix(title: str, path: list[str], mode: str, body: str) -> str:
    if mode in {"", "none"}:
        return body
    parts: list[str] = []
    if mode in {"title", "both"}:
        parts.append(title)
    if mode in {"path", "both"} and path:
        parts.extend(path)
    if not parts:
        return body
    return "Doc: " + " › ".join(parts) + "\n" + body


def make_chunks(
    file_path: str,
    text: str,
    title: str,
    spec: dict,
    prefix: str,
    headings: list[Heading] | None = None,
) -> list[Chunk]:
    kind = spec["kind"]
    size = int(spec["size"])
    overlap = int(spec.get("overlap", 0))
    if headings is None and (kind == "clause" or prefix not in {"", "none"}):
        headings = headings_of(text)
    headings = headings or []
    if kind == "fixed":
        ranges = fixed_windows(len(text), size, overlap)
    elif kind == "recursive":
        ranges = recursive_spans(text, size)
    elif kind == "clause":
        ranges = _clause_ranges(text, size, headings)
    else:
        raise ValueError(f"chunk kind {kind!r} is not built (wave 2 or later)")
    chunks: list[Chunk] = []
    for start, end in ranges:
        body = text[start:end]
        if not body:
            continue
        path = path_at(headings, start) if prefix not in {"", "none"} or kind == "clause" else []
        index_text = _prefix(title, path, prefix, body)
        chunks.append(
            Chunk(
                chunk_id=f"{file_path}:{start}:{end}",
                file_path=file_path,
                start=start,
                end=end,
                text=body,
                index_text=index_text,
            )
        )
    return chunks


def _clause_ranges(text: str, size: int, headings: list[Heading]) -> list[tuple[int, int]]:
    if not headings:
        return recursive_spans(text, size)
    starts = [h.start for h in headings]
    ranges: list[tuple[int, int]] = []
    if starts[0] > 0:
        ranges.extend(recursive_spans(text, size, 0, starts[0]))
    for i, heading in enumerate(headings):
        stop = starts[i + 1] if i + 1 < len(starts) else len(text)
        if stop - heading.start <= size:
            ranges.append((heading.start, stop))
        else:
            ranges.extend(recursive_spans(text, size, heading.start, stop))
    return ranges
