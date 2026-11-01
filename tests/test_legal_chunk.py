"""Chunk offsets stay on the raw string."""

from legal.chunk import fixed_windows, make_chunks, recursive_spans
from legal.structure import headings_of, path_at


def test_fixed_windows_cover_without_overlap():
    spans = fixed_windows(1200, 500, 0)
    assert spans == [(0, 500), (500, 1000), (1000, 1200)]


def test_recursive_keeps_a_short_paragraph():
    text = "alpha\n\nbeta\n\ngamma"
    spans = recursive_spans(text, 6)
    pieces = [text[start:end] for start, end in spans]
    assert "alpha" in pieces[0]
    assert all(len(piece) <= 6 or "\n" not in piece for piece in pieces)


def test_clause_span_includes_the_heading():
    text = "Preamble stays here.\n\nARTICLE I\nDeal terms live in this article.\n\n1.2 Price\nThe price is ten."
    headings = headings_of(text)
    assert [heading.title for heading in headings] == ["ARTICLE I", "1.2 Price"]
    chunks = make_chunks("doc.txt", text, "Doc", {"kind": "clause", "size": 2000, "overlap": 0}, "none", headings)
    assert any(chunk.text.startswith("ARTICLE I") for chunk in chunks)
    assert path_at(headings, text.index("The price"))[-1] == "1.2 Price"


def test_sentence_and_parent_kinds():
    from legal.chunk import make_chunks

    text = "First sentence here. Second sentence follows. Third one ends."
    sent = make_chunks("a.txt", text, "A", {"kind": "sentence", "size": 2, "overlap": 0}, "none")
    assert sent
    assert all(chunk.end <= len(text) for chunk in sent)
    parent = make_chunks("a.txt", text, "A", {"kind": "parent", "size": 500, "overlap": 0}, "none")
    assert parent
    assert all(chunk.text for chunk in parent)


def test_prefix_does_not_move_the_raw_span():
    text = "ARTICLE I\nBody of the article is long enough."
    chunks = make_chunks("doc.txt", text, "Merger", {"kind": "fixed", "size": 500, "overlap": 0}, "both")
    assert chunks[0].text == text
    assert chunks[0].index_text.startswith("Doc: Merger")
    assert "ARTICLE I" in chunks[0].index_text
