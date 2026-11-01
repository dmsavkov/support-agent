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
    for left, right in zip(cuts, cuts[1:]):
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


def sentence_spans(text: str, n_sentences: int = 3) -> list[tuple[int, int]]:
    """Pack about n_sentences per chunk on '. ' / '? ' / '! ' / newline boundaries."""
    import re

    if not text:
        return []
    cuts = [0]
    for match in re.finditer(r"(?<=[.!?])\s+|\n+", text):
        cuts.append(match.end())
    cuts.append(len(text))
    # Unique sorted cut points.
    points = sorted(set(cuts))
    spans: list[tuple[int, int]] = []
    i = 0
    while i < len(points) - 1:
        start = points[i]
        j = min(i + max(1, n_sentences), len(points) - 1)
        end = points[j]
        if end > start:
            spans.append((start, end))
        i = j if j > i else i + 1
    return spans or [(0, len(text))]


def parent_spans(text: str, child_size: int = 1) -> list[tuple[int, int, int, int]]:
    """Return (index_start, index_end, parent_start, parent_end) for sentence children.

    Parent is the enclosing clause-sized window (± neighbouring sentences, ~500 chars).
    """
    children = sentence_spans(text, n_sentences=max(1, child_size))
    out: list[tuple[int, int, int, int]] = []
    for start, end in children:
        mid = (start + end) // 2
        parent_start = max(0, mid - 250)
        parent_end = min(len(text), mid + 250)
        # Snap parent to sentence boundaries when possible.
        if parent_start > 0:
            snap = text.rfind(". ", 0, parent_start)
            if snap >= 0:
                parent_start = snap + 2
        snap_end = text.find(". ", parent_end)
        if snap_end >= 0 and snap_end + 2 <= len(text):
            parent_end = snap_end + 2
        if parent_end <= parent_start:
            parent_start, parent_end = start, end
        out.append((start, end, parent_start, parent_end))
    return out


def semantic_spans(text: str, size: int = 500, threshold: float = 0.45) -> list[tuple[int, int]]:
    """Split where neighbouring sentence embeddings drop in cosine similarity.

    Falls back to recursive_spans when the embedder is unavailable or the text is short.
    """
    sentences = sentence_spans(text, n_sentences=1)
    if len(sentences) <= 2:
        return recursive_spans(text, size)
    bodies = [text[s:e] for s, e in sentences]
    try:
        from fastembed import TextEmbedding
        import numpy as np

        model = TextEmbedding(model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
        vectors = np.array(list(model.embed(bodies)), dtype=np.float32)
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        vectors = vectors / norms
    except Exception:
        return recursive_spans(text, size)
    spans: list[tuple[int, int]] = []
    buf_s, buf_e = sentences[0]
    for i in range(1, len(sentences)):
        sim = float(vectors[i - 1] @ vectors[i])
        start, end = sentences[i]
        if sim < threshold or (end - buf_s) > size:
            if buf_e > buf_s:
                spans.append((buf_s, buf_e))
            buf_s, buf_e = start, end
        else:
            buf_e = end
    if buf_e > buf_s:
        spans.append((buf_s, buf_e))
    return spans or recursive_spans(text, size)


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
    chunks: list[Chunk] = []
    if kind == "parent":
        # Index short sentences; score/return the parent window.
        for start, end, p_start, p_end in parent_spans(text, child_size=1):
            body = text[p_start:p_end]
            index_body = text[start:end]
            if not body or not index_body:
                continue
            path = path_at(headings, start) if prefix not in {"", "none"} else []
            chunks.append(
                Chunk(
                    chunk_id=f"{file_path}:{p_start}:{p_end}:p{start}",
                    file_path=file_path,
                    start=p_start,
                    end=p_end,
                    text=body,
                    index_text=_prefix(title, path, prefix, index_body),
                )
            )
        return chunks
    if kind == "fixed":
        ranges = fixed_windows(len(text), size, overlap)
    elif kind == "recursive":
        ranges = recursive_spans(text, size)
    elif kind == "clause":
        ranges = _clause_ranges(text, size, headings)
    elif kind == "sentence":
        ranges = sentence_spans(text, n_sentences=max(1, size))
    elif kind == "semantic":
        ranges = semantic_spans(text, size=size)
    else:
        raise ValueError(f"chunk kind {kind!r} is not built")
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
