"""A tiny BM25 index ranks the chunk that contains the query term."""

from legal.bm25 import BM25Index
from legal.chunk import Chunk
from legal.failure import classify
from legal.metric import Span
from legal.tokenize import Stemmer


def _chunk(path, start, end, text):
    return Chunk(f"{path}:{start}:{end}", path, start, end, text, text)


def test_bm25_ranks_the_matching_chunk_first():
    chunks = [
        _chunk("a", 0, 20, "the supplier shall deliver widgets"),
        _chunk("a", 20, 40, "governing law is delaware"),
    ]
    ranked = BM25Index(chunks, Stemmer("snowball", "en")).query("delaware law", 2)
    assert ranked[0][0].text.startswith("governing law")


def test_e5_prefix_is_applied_once():
    from legal.dense import apply_prefix

    assert apply_prefix("indemnity", "query: ") == "query: indemnity"
    assert apply_prefix("query: indemnity", "query: ") == "query: indemnity"
    assert apply_prefix("passage: clause", "passage: ") == "passage: clause"
    assert apply_prefix("clause", "") == "clause"


def test_failure_class_wrong_document_and_split():
    gold = [Span("a", 0, 100, "gold text lives here")]
    wrong = classify(gold, [_chunk("b", 0, 50, "other")], [], recall=0.0, precision=0.0, short_doc=False)
    assert wrong["class"] == "FC1"
    chunks = [_chunk("a", 0, 40, "gold"), _chunk("a", 40, 100, "text lives here")]
    split = classify(gold, chunks, chunks, recall=0.4, precision=0.5, short_doc=True)
    assert split["class"] == "FC4"
    assert split["fc8_short_doc"] is True
