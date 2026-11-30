import json

import pytest

from scripts import s14_summarize as sm


def row(qid, correct, **kw):
    base = {"question_id": qid, "correct": correct, "answer": "ab", "gold": "ab", "question_type": "knowledge-update",
            "text_source": "content", "abstained": False, "parse_fallback": False, "gold_pack_status": "ALL", "tokens_in": 100}
    return {**base, **kw}


def make_run(tmp_path, name, rows, status="ok", mode="real"):
    d = tmp_path / name
    d.mkdir()
    (d / "manifest.json").write_text(json.dumps({"arch": name, "status": status, "mode": mode, "model_label": "ERN"}))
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
