from lme.s14_stats import (
    above_floor,
    exclude_non_all_gold,
    floor_n,
    label,
    paired,
    saturation_cell,
    sign_test_p,
    upper_bound_p,
)


def test_floor_anchors_match_brief():
    assert floor_n(61) > 4.9 and above_floor(6, 61) and not above_floor(5, 61)
    assert above_floor(3, 35) and not above_floor(2, 35)
    assert above_floor(6, 70) and not above_floor(5, 70)


def test_sign_test_matches_s13_value():
    assert abs(sign_test_p(2, 9) - 0.0654296875) < 1e-9
    assert sign_test_p(0, 0) == 1.0


def test_paired_dedupes_twins():
    base = {"a": False, "a_abs": False, "b": True}
    arm = {"a": True, "a_abs": True, "b": False}
    assert paired(base, arm)["wins"] == 2
    assert paired(base, arm, dedupe_base_id=True)["wins"] == 1


def test_labels():
    assert label(net=2, n=35, p=0.5) == "refuted"
    assert label(net=8, n=61, p=0.04, replicate_nets=[5, 6]) == "confirmed"
    assert label(net=8, n=61, p=0.04, replicate_nets=[5, 6], set_status="selected") == "directional"
    assert label(net=8, n=61, p=0.04, replicate_nets=[5, -1]) == "directional"
    assert label(net=8, n=61, p=0.04, replicate_nets=[5, 6], abs_over_ans_regression=2) == "directional"


def test_partial_and_absent_gold_rows_are_excluded():
    rows = [
        {"qid": "1", "gold_pack_status": "ALL"},
        {"qid": "2", "gold_pack_status": "PARTIAL"},
        {"qid": "3", "gold_pack_status": "ABSENT"},
    ]
    assert [r["qid"] for r in exclude_non_all_gold(rows)] == ["1"]


def test_upper_bound_is_conservative():
    assert upper_bound_p(0, 10) < 0.30
    assert upper_bound_p(5, 10) > 0.5


def test_saturation_needs_ceiling():
    n = 70
    oracle = {f"q{i}": i < 40 for i in range(n)}
    method = dict(oracle)
    all_gold = {q: True for q in oracle}
    cell = saturation_cell(oracle, method, all_gold)
    assert cell["saturated"] and cell["ceiling_limited"]
    gappy = {q: i % 2 == 0 for i, q in enumerate(oracle)}
    none_gold = {q: False for q in oracle}
    cell2 = saturation_cell(oracle, gappy, none_gold)
    assert not cell2["ceiling_limited"]


def test_joint_bound_is_positive_with_zero_discordant_pairs():
    from lme.s14_stats import joint_net_upper, saturation_cell

    assert 0.5 < joint_net_upper(0, 0, 23) < 3.0
    # with 0 disagreements the conditional bound is 0, so only the joint bound can refuse "saturated" (audit p1b #2)
    ids = [f"q{i}" for i in range(23)]
    same = {q: True for q in ids}
    cell = saturation_cell(same, same, {q: True for q in ids})
    assert cell["net_upper90"] == 0 and cell["net_upper90_joint"] > 0
    assert cell["saturated"] is (cell["net_upper90_joint"] <= cell["floor"])
