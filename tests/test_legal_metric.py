"""Union metric versus the official LegalBench-RAG loop."""

from legal.metric import Span, char_scores, official_char_scores


def test_known_case_matches_official_when_chunks_do_not_overlap():
    gold = [Span("a", 0, 10, "x" * 10), Span("a", 20, 30, "y" * 10)]
    retrieved = [Span("a", 0, 10), Span("a", 25, 35)]
    union = char_scores(gold, retrieved)
    official = official_char_scores(gold, retrieved)
    assert union["precision"] == official["precision"] == 0.75
    assert union["recall"] == official["recall"] == 0.75
    assert union["fully_covered"] == 0.0


def test_overlapping_chunks_count_once():
    gold = [Span("a", 0, 20)]
    retrieved = [Span("a", 0, 15), Span("a", 5, 20)]
    union = char_scores(gold, retrieved)
    official = official_char_scores(gold, retrieved)
    assert union["recall"] == 1.0
    assert union["precision"] == 1.0
    assert official["recall"] == 1.5
    assert official["precision"] == 1.0


def test_partial_coverage_and_wrong_document():
    gold = [Span("a", 0, 100)]
    partial = char_scores(gold, [Span("a", 0, 40)])
    assert partial["recall"] == 0.4
    assert partial["fully_covered"] == 0.0
    wrong = char_scores(gold, [Span("b", 0, 40)])
    assert wrong["recall"] == 0.0
    assert wrong["precision"] == 0.0


def test_empty_retrieval():
    scores = char_scores([Span("a", 0, 10)], [])
    assert scores["precision"] == 0.0
    assert scores["recall"] == 0.0
