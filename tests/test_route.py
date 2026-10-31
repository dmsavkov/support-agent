from lme.route import apply_route, classify_rules, gold_to_route_label
from analysis.report import _claim_ok, _is_oracle_routing


def test_gold_to_route_and_rules() -> None:
    assert gold_to_route_label("temporal-reasoning") == "temporal"
    assert gold_to_route_label("multi-session") == "multi-session"
    assert classify_rules("How many weeks had passed since I recovered?") == "temporal"
    assert classify_rules("How many plants did I plant in total?") == "multi-session"
    assert classify_rules("Where did I meet Sophia?") == "single-session-user"


def test_apply_route_temporal() -> None:
    out = apply_route({"k": 5, "answer": "G-DIRECT", "store": "C-HYBRID"}, "temporal")
    assert out["answer"] == "G-TEMPORAL"
    assert out["order"] == "chrono"
    assert out["route_label"] == "temporal"
    assert "question_type" not in out


def test_oracle_tag_not_claimable() -> None:
    assert _is_oracle_routing({"source_tag": "ORACLE"})
    assert not _claim_ok({"mode": "real", "setting": "s", "source_tag": "ORACLE"})
