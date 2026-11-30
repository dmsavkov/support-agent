import json

import pytest

from scripts import s14_summarize as sm


def row(qid, correct, **kw):
    base = {"question_id": qid, "correct": correct, "answer": "ab", "gold": "ab", "question_type": "knowledge-update",
            "text_source": "content", "abstained": False, "parse_fallback": False, "gold_pack_status": "ALL", "tokens_in": 100}
    return {**base, **kw}


PAIR_DEFAULTS = {"set": "s", "set_status": "clean", "judge": "j", "pack_prompts_sha256": "abc", "qids_sha256": "q", "prompt": "direct", "reasoning": False}


def make_run(tmp_path, name, rows, status="success", mode="real", **extra):
    d = tmp_path / name
    d.mkdir()
    (d / "manifest.json").write_text(json.dumps({"arch": name, "status": status, "mode": mode, "model_label": "ERN", **PAIR_DEFAULTS, **extra}))
    (d / "predictions.jsonl").write_text("\n".join(json.dumps(r) for r in rows))
    calls = [{"role": "read", "real_call": True, "tokens_in": 100, "tokens_out": 5, "latency_ms": 10.0, "finish_reason": "stop", "reasoning_tokens": None}]
    (d / "calls.jsonl").write_text("\n".join(json.dumps(c) for c in calls))
    return d


def test_invalid_model_refused(tmp_path):
    with pytest.raises(SystemExit):
        sm.load_run(make_run(tmp_path, "bad", [row("a", True)], status="INVALID_MODEL"))


def test_fake_refused_unless_allowed(tmp_path):
    d = make_run(tmp_path, "f", [row("a", True)], mode="fake")
    with pytest.raises(SystemExit):
        sm.load_run(d)
    assert sm.load_run(d, allow_fake=True)["rows"]


def test_reasoning_fallback_rows_excluded_from_accuracy():
    acc = sm.std_acc([row("a", True), row("b", True, text_source="reasoning_fallback")])
    assert acc["n"] == 1 and acc["correct"] == 1 and acc["excluded_reasoning_fallback"] == 1


def test_abs_rules_and_cost_none_reasoning(tmp_path):
    rows = [row("x_abs", False, abstained=False), row("y", False, abstained=True), row("z", True)]
    acc = sm.std_acc(rows)
    assert acc["over_ans_on_abs"] == 1 and acc["over_abs"] == 1 and acc["abs_n"] == 1
    run = sm.load_run(make_run(tmp_path, "r", rows))
    cost = sm.summarise(run)["STD-COST"]
    assert cost["reasoning_tokens_total"] is None and cost["reasoning_tokens_reported"] == 0


def test_paired_vs_baseline(tmp_path):
    base = sm.load_run(make_run(tmp_path, "b", [row("a", False), row("b", True)]))
    arm = sm.load_run(make_run(tmp_path, "a", [row("a", True), row("b", True)]))
    assert sm.summarise(arm, base)["paired_vs_baseline"]["wins"] == 1


def test_method_status_flags_missing_id():
    from scripts import s14_method_status as ms

    methods = "### V1 — a\n### V2 — b\n### X8 — c\n### G1a — d\n"
    ok = "## F. t\n| V1–V2 | x |\n| X8, G1a | y |\n\n## G. z\n"
    assert ms.missing(methods, ok) == []
    assert ms.missing(methods, ok.replace("G1a", "G1b")) == ["G1a"]
    assert ms.missing(methods, ok.replace("V1–V2", "V1")) == ["V2"]


def test_method_status_real_files():
    from scripts import s14_method_status as ms

    assert ms.main() == 0


def test_cost_reports_failed_and_discarded_attempts_separately():
    calls = [
        {"role": "read", "real_call": True, "ok": True, "tokens_in": 10, "tokens_out": 5, "finish_reason": "stop"},
        {"role": "read", "real_call": False, "ok": False, "http_status": 429, "flags": ["http_429"]},
        {"role": "read", "real_call": False, "ok": False, "http_status": 200, "tokens_out": 40, "finish_reason": "length", "tokens_in": 900,
         "flags": ["discarded:reasoning_only_length"]},
        {"role": "read", "real_call": False, "ok": False, "http_status": 500, "flags": ["http_500"]},
    ]
    cost = sm.std_cost([{"tokens_in": 10}], calls)
    assert cost["failed_attempts"] == 1 and cost["attempts_429"] == 1 and cost["discarded_attempts"] == 1
    assert cost["discarded_tokens_out"] == 40 and cost["discarded_tokens_in"] == 900 and cost["cap_hits"] == 1
    assert cost["usable_calls"] == 1 and cost["failed_attempts"] == 1


def test_partial_and_absent_rows_never_count_as_reader_gain(tmp_path):
    base = sm.load_run(make_run(tmp_path, "b2", [row("a", False), row("b", False, gold_pack_status="PARTIAL"), row("c", False, gold_pack_status="ABSENT")]))
    arm = sm.load_run(make_run(tmp_path, "a2", [row("a", True), row("b", True, gold_pack_status="PARTIAL"), row("c", True, gold_pack_status="ABSENT")]))
    out = sm.summarise(arm, base)
    assert out["paired_vs_baseline"]["wins"] == 3
    assert out["paired_vs_baseline_all_gold"]["wins"] == 1


def test_paired_table_refuses_mixed_set_status(tmp_path):
    base = sm.load_run(make_run(tmp_path, "b3", [row("a", False)], set_status="clean"))
    arm = sm.load_run(make_run(tmp_path, "a3", [row("a", True)], set_status="selected"))
    with pytest.raises(SystemExit):
        sm.summarise(arm, base)


def test_non_success_status_refused_unless_allowed(tmp_path):
    for i, st in enumerate(("quota_stopped", "invalid_cache_hits", "infra_error")):
        d = make_run(tmp_path, f"ns{i}", [row("a", True)], status=st)
        with pytest.raises(SystemExit):
            sm.load_run(d)
        assert sm.load_run(d, allow_partial=True)["rows"]


def test_pairing_refuses_different_pack_sha_and_missing_fields(tmp_path):
    base = sm.load_run(make_run(tmp_path, "b4", [row("a", False)]))
    arm = sm.load_run(make_run(tmp_path, "a4", [row("a", True)], pack_prompts_sha256="other"))
    with pytest.raises(SystemExit, match="pack_prompts_sha256"):
        sm.summarise(arm, base)
    bare = sm.load_run(make_run(tmp_path, "c4", [row("a", True)]))
    del bare["manifest"]["judge"]
    with pytest.raises(SystemExit, match="missing"):
        sm.summarise(bare, base)


def test_prompt_or_reasoning_difference_needs_allow_ablation(tmp_path):
    base = sm.load_run(make_run(tmp_path, "b5", [row("a", False)]))
    arm = sm.load_run(make_run(tmp_path, "a5", [row("a", True)], prompt="temp_noabs"))
    with pytest.raises(SystemExit, match="prompt"):
        sm.summarise(arm, base)
    assert sm.summarise(arm, base, allow_ablation=True)["paired_vs_baseline"]["wins"] == 1


def test_all_gold_rows_must_be_all_gold_in_both_runs(tmp_path):
    base = sm.load_run(make_run(tmp_path, "b6", [row("a", False, gold_pack_status="PARTIAL")]))
    arm = sm.load_run(make_run(tmp_path, "a6", [row("a", True)]))
    assert sm.summarise(arm, base)["paired_vs_baseline_all_gold"]["wins"] == 0


def test_pairing_refuses_different_qid_sets(tmp_path):
    base = sm.load_run(make_run(tmp_path, "b", [row("a", True)], qids_sha256="q1"))
    other = sm.load_run(make_run(tmp_path, "o", [row("a", True)], qids_sha256="q2"))
    with pytest.raises(SystemExit, match="qids_sha256"):
        sm.summarise(other, base)
