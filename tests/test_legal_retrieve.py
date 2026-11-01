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


def test_overlapping_chunks_do_not_hide_an_uncovered_section():
    gold = [Span("a", 0, 100, "the rest is in Section 9.9 of this clause")]
    chunks = [
        _chunk("a", 0, 60, "Section 9.9"),
        _chunk("a", 0, 60, "Section 9.9"),
    ]
    label = classify(gold, chunks, chunks, recall=0.6, precision=0.5, short_doc=False)
    assert label["class"] == "FC5"


def test_short_doc_flag_survives_the_headline_filter():
    from legal.report import summarize

    rows = [
        {
            "qid": "short",
            "source": "cuad",
            "short_doc": True,
            "failure": {"class": "FC2", "fc8_short_doc": True, "fc9_buried": False},
            "k": {key: {"recall": 0.0, "precision": 0.0, "fully_covered": 0.0, "tokens": 10} for key in ("1", "4", "16", "64")},
        },
        {
            "qid": "long",
            "source": "cuad",
            "short_doc": False,
            "failure": {"class": "ok", "fc8_short_doc": False, "fc9_buried": False},
            "k": {key: {"recall": 1.0, "precision": 0.01, "fully_covered": 1.0, "tokens": 10} for key in ("1", "4", "16", "64")},
        },
    ]
    summary = summarize(rows, drop_short=True)["cuad"]
    assert summary["n"] == 1
    assert summary["flags"]["fc8_short_doc"] == 1
    assert summary["flags"]["excluded_short"] == 1


def test_prediction_row_names_its_index(tmp_path):
    from legal.run import _tag, _write_run

    row = {
        "qid": "q1",
        "source": "cuad",
        "language": "en",
        "short_doc": False,
        "failure": {"class": "ok", "fc8_short_doc": False, "fc9_buried": False},
        "k": {"1": {"recall": 1, "precision": 1, "fully_covered": 1, "tokens": 1},
              "4": {"recall": 1, "precision": 1, "fully_covered": 1, "tokens": 1},
              "16": {"recall": 1, "precision": 1, "fully_covered": 1, "tokens": 1},
              "64": {"recall": 1, "precision": 1, "fully_covered": 1, "tokens": 1}},
    }
    _write_run(tmp_path, {"llm_calls": 0}, _tag([row], "source", "reference"))
    import json
    saved = json.loads((tmp_path / "predictions.jsonl").read_text().splitlines()[0])
    assert saved["index"] == "source"
    assert saved["arm"] == "reference"


def test_section_id_in_another_document_is_not_fc5():
    gold = [Span("a", 0, 100, "see Section 7.1 for the covenant")]
    ranked = [
        _chunk("a", 200, 250, "the company shall notify"),
        _chunk("b", 0, 50, "Section 7.1 of the Agreement"),
    ]
    label = classify(gold, ranked, ranked, recall=0.0, precision=0.0, short_doc=False)
    assert label["class"] == "FC2"


def test_d6_route_uses_the_full_query_and_short_cuts_after_semicolon():
    from legal.arms import ARMS
    from legal.load import Query
    from legal.pipeline import _question_parts, retrieve

    chunks = [
        _chunk("a.txt", 0, 40, "governing law of the master agreement"),
        _chunk("a.txt", 40, 80, "the company shall notify the other party"),
        _chunk("b.txt", 0, 40, "unrelated privacy policy text"),
    ]
    documents = {
        "a.txt": "master agreement governing law of the master agreement the company shall notify",
        "b.txt": "unrelated privacy policy text goes here and continues",
    }
    query = Query(
        qid="q",
        source="cuad",
        text="a.txt contract; governing law",
        language="en",
        file_path="a.txt",
        spans=[Span("a.txt", 0, 40, "governing law of the master agreement")],
        short_doc=False,
    )
    routed = retrieve(chunks, [query], ARMS["D6-route"], "en", k=2, documents=documents)
    shorted = retrieve(chunks, [query], ARMS["D6-short"], "en", k=2, documents=documents)
    assert routed["q"]
    assert shorted["q"]
    hint, short_q = _question_parts(query.text)
    assert hint == "a.txt contract"
    assert short_q == "governing law"


def test_failure_class_wrong_document_and_split():
    gold = [Span("a", 0, 100, "gold text lives here")]
    wrong = classify(gold, [_chunk("b", 0, 50, "other")], [], recall=0.0, precision=0.0, short_doc=False)
    assert wrong["class"] == "FC1"
    chunks = [_chunk("a", 0, 40, "gold"), _chunk("a", 40, 100, "text lives here")]
    split = classify(gold, chunks, chunks, recall=0.4, precision=0.5, short_doc=True)
    assert split["class"] == "FC4"
    assert split["fc8_short_doc"] is True
