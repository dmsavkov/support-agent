"""s14 S1f: recall computation (all vs any vs turn) and `_abs` rescoring, on hand-made data."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from lme.prompts import ABSTAIN_TEXT
from scripts.s14_reports import (
    ABS_GROUP,
    ALL_GROUP,
    PredRow,
    aggregate_recall,
    arm_family,
    build_v9,
    check_against_saved,
    group_of,
    matters_at,
    needs_rescore,
    recall_row,
    row_correct,
    select_v9_runs,
    summarize_rows,
)
from scripts.s14_build_ledger import LedgerRow

KS = (1, 2, 3, 5)


def test_all_evidence_needs_every_gold_session_any_needs_one():
    ranked = ["x", "g1", "y", "z", "g2"]
    rr = recall_row(ranked, {"g1", "g2"}, {}, KS)
    assert rr["any"] == {1: False, 2: True, 3: True, 5: True}
    assert rr["all"] == {1: False, 2: False, 3: False, 5: True}


def test_single_gold_session_all_equals_any():
    rr = recall_row(["a", "g", "b"], {"g"}, {}, KS)
    assert rr["all"] == rr["any"] == {1: False, 2: True, 3: True, 5: True}


def test_gold_never_retrieved_is_zero_everywhere():
    rr = recall_row(["a", "b", "c"], {"g"}, {"g": 2}, KS)
    assert not any(rr["all"].values()) and not any(rr["any"].values())
    assert set(rr["turn"].values()) == {0.0}


def test_empty_gold_is_never_a_hit():
    rr = recall_row(["a", "b"], set(), {}, KS)
    assert not any(rr["all"].values()) and not any(rr["any"].values())


def test_turn_recall_is_share_of_has_answer_turns_in_top_k():
    ranked = ["g1", "x", "g2"]
    rr = recall_row(ranked, {"g1", "g2"}, {"g1": 3, "g2": 1}, KS)
    assert rr["turn"][1] == pytest.approx(0.75)
    assert rr["turn"][2] == pytest.approx(0.75)
    assert rr["turn"][3] == pytest.approx(1.0)


def test_turn_recall_is_none_without_labelled_turns():
    rr = recall_row(["g"], {"g"}, {}, KS)
    assert set(rr["turn"].values()) == {None}


def test_duplicate_session_ids_in_ranking_do_not_break_recall():
    rr = recall_row(["g1", "g1", "g2"], {"g1", "g2"}, {}, KS)
    assert rr["all"] == {1: False, 2: False, 3: True, 5: True}


def _rows():
    return [
        ("q1", "multi-session", recall_row(["g1", "x", "g2"], {"g1", "g2"}, {"g1": 1, "g2": 1}, KS)),
        ("q2", "multi-session", recall_row(["x", "g"], {"g"}, {"g": 2}, KS)),
        ("q3_abs", "multi-session", recall_row(["g"], {"g"}, {}, KS)),
        ("q4", "knowledge-update", recall_row(["g"], {"g"}, {}, KS)),
    ]


def test_group_of_separates_abs_from_native_type():
    assert group_of("q3_abs", "multi-session") == ABS_GROUP
    assert group_of("q3", "multi-session") == "multi-session"


def test_aggregate_groups_abs_apart_and_all_counts_everything():
    agg = aggregate_recall(_rows(), KS)
    assert set(agg) == {"multi-session", "knowledge-update", ABS_GROUP, ALL_GROUP}
    ms = agg["multi-session"]
    assert ms["n"] == 2
    assert ms["all"]["2"] == pytest.approx(0.5)
    assert ms["any"]["2"] == pytest.approx(1.0)
    assert agg[ALL_GROUP]["n"] == 4
    assert agg[ALL_GROUP]["all"]["1"] == pytest.approx(0.5)


def test_aggregate_turn_recall_skips_unlabelled_questions():
    agg = aggregate_recall(_rows(), KS)
    assert agg["knowledge-update"]["n_turn"] == 0
    assert agg["knowledge-update"]["turn"]["3"] is None
    assert agg["multi-session"]["n_turn"] == 2
    assert agg["multi-session"]["turn"]["1"] == pytest.approx((0.5 + 0.0) / 2)
    assert agg[ALL_GROUP]["n_turn"] == 2


def test_matters_uses_noise_floor_in_questions():
    agg = {"big": {"n": 100, "all_hits": {"10": 90}}, "small": {"n": 100, "all_hits": {"10": 95}}}
    out = matters_at(agg, 10)
    assert out["big"]["missing"] == 10 and out["big"]["matters"] is True
    assert out["small"]["missing"] == 5 and out["small"]["matters"] is False


def test_check_against_saved_counts_identical_top_k(tmp_path: Path):
    saved = tmp_path / "predictions.jsonl"
    saved.write_text(
        "\n".join(
            json.dumps(r)
            for r in [
                {"question_id": "a", "retrieved_session_ids": ["1", "2", "3"]},
                {"question_id": "b", "retrieved_session_ids": ["1", "3", "2"]},
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    res = check_against_saved({"a": ["1", "2", "3", "9"], "b": ["1", "2", "3"]}, saved, k=3)
    assert (res["compared"], res["identical_top_k"], res["n_differing"]) == (2, 1, 1)


def test_rescore_flips_abstention_on_non_abs_and_credits_abs():
    abstain_nonabs = PredRow(question_id="q1", answer=ABSTAIN_TEXT, abstained=True, judge_label=True)
    abstain_abs = PredRow(question_id="q2_abs", answer=ABSTAIN_TEXT, abstained=True, judge_label=False)
    answered = PredRow(question_id="q3", answer="42", abstained=False, judge_label=True)
    assert row_correct(abstain_nonabs, rescore=False) is True
    assert row_correct(abstain_nonabs, rescore=True) is False
    assert row_correct(abstain_abs, rescore=True) is True
    assert row_correct(answered, rescore=True) is True


def test_rescore_leaves_unrescored_rows_on_logged_label_and_prefers_correct_field():
    row = PredRow(question_id="q", answer="x", judge_label=True, correct=False)
    assert row_correct(row, rescore=False) is False
    assert row_correct(PredRow(question_id="q", answer="x", judge_label=True), rescore=False) is True
    assert row_correct(PredRow(question_id="q", answer="x"), rescore=False) is False


def test_abstention_paraphrase_is_rescored_too():
    row = PredRow(
        question_id="q1",
        answer="I don\u2019t have enough information to answer.",
        abstained=True,
        judge_label=True,
    )
    assert row_correct(row, rescore=True) is False


def test_needs_rescore_only_for_old_rule_with_credited_abstentions():
    assert needs_rescore("old", 3)
    assert not needs_rescore("old", 0)
    assert not needs_rescore("old", None)
    assert not needs_rescore("abs_only", 5)


def _preds():
    return [
        PredRow(question_id="a1", question_type="multi-session", answer=ABSTAIN_TEXT, abstained=True, judge_label=True),
        PredRow(question_id="a2", question_type="multi-session", answer="3", abstained=False, judge_label=True),
        PredRow(question_id="a3", question_type="temporal-reasoning", answer="x", abstained=False, judge_label=False),
        PredRow(question_id="a4_abs", question_type="temporal-reasoning", answer=ABSTAIN_TEXT, abstained=True, judge_label=True),
        PredRow(question_id="a5_abs", question_type="knowledge-update", answer="7", abstained=False, judge_label=False),
    ]


def test_summarize_rows_logged_vs_rescored():
    logged = summarize_rows(_preds(), rescore=False)
    resc = summarize_rows(_preds(), rescore=True)
    assert logged["correct"] == 3 and resc["correct"] == 2
    assert logged["by_type"]["multi-session"] == {"n": 2, "correct": 2}
    assert resc["by_type"]["multi-session"] == {"n": 2, "correct": 1}
    for s in (logged, resc):
        assert (s["abs_n"], s["abs_correct"]) == (2, 1)
        assert s["over_abs"] == 1
        assert s["over_ans"] == 1
        assert s["by_type"]["temporal-reasoning"]["n"] == 1
        assert s["by_type"]["knowledge-update"]["n"] == 0


def test_arm_family_maps_main_arms_only():
    assert arm_family("A72__m_union61") == ("A72", False)
    assert arm_family("A82") == ("A82", False)
    assert arm_family("S13-CUR-RERUN") == ("CUR", False)
    assert arm_family("S13-TEMP-2") == ("TEMP", True)
    assert arm_family("S12-TEMP") == ("TEMP", False)
    assert arm_family("S12-REASON-CUR") is None
    assert arm_family("A74") is None


def _ledger_row(**kw) -> LedgerRow:
    base = dict(
        arch="A72", run="A72/20261101_000000", set="hard30", setting="s", mode="real", status="success",
        replay_only=False, query_method="D-RAW", real_calls=10, validity="VALID", validity_reason="r",
        set_status="selected", set_note=None, n=30, correct=16, accuracy=0.5, judge_rule="old",
        judge_rule_source="x", judge_mode="batch8", abs_credit_rows=1, created="2026-11-01T00:00:00+00:00",
    )
    base.update(kw)
    return LedgerRow(**base)


def test_select_v9_runs_filters_validity_set_arm_and_size():
    rows = [
        _ledger_row(),
        _ledger_row(run="A72/2", validity="INVALID_ACCURACY"),
        _ledger_row(run="A72/3", set="fresh_v1"),
        _ledger_row(run="A72/4", n=8),
        _ledger_row(arch="A74", run="A74/5"),
        _ledger_row(arch="S13-TEMP", run="S13-TEMP__hard30/6", validity="LEGACY_REAL", status=None),
        _ledger_row(run="A72/7", status="validation_failed"),
    ]
    picked = select_v9_runs(rows)
    assert [r.run for r, _, _ in picked] == ["A72/20261101_000000", "S13-TEMP__hard30/6"]


def test_build_v9_rescoring_end_to_end_on_a_synthetic_tree(tmp_path: Path):
    stage = tmp_path / "spec" / "stages" / "s14-closeout"
    stage.mkdir(parents=True)
    run = tmp_path / "results" / "lme" / "A72" / "20261101_000000"
    run.mkdir(parents=True)
    run.joinpath("predictions.jsonl").write_text(
        "\n".join(p.model_dump_json() for p in _preds()) + "\n", encoding="utf-8"
    )
    row = _ledger_row(n=30, correct=3, abs_credit_rows=1)
    ledger = stage / "findings-ledger.json"
    ledger.write_text(json.dumps({"rows": [row.model_dump()]}), encoding="utf-8")
    report = build_v9(tmp_path, ledger)
    (r,) = report["runs"]
    assert r["status"] == "rescored"
    assert (r["correct_as_logged"], r["correct"]) == (3, 2)
    assert r["over_abs"] == 1
