"""s14 V1/V2/V3 ledger and V5 fallback counter on a tiny synthetic results tree (no real run folder is read)."""

from __future__ import annotations

import json
from pathlib import Path

from scripts.s14_build_ledger import (
    EXCLUDED,
    INVALID,
    LEGACY,
    VALID,
    LedgerRow,
    accuracy_table_rows,
    build_ledger,
    render_md,
    write_outputs,
)
from scripts.s14_fallback_count import band, build_report, count_run, QueryRow, PredInfo, rule_status

RULE_ROWS = [
    {"question_id": "q1", "abstained": True, "judge_label": False, "judge_model": "rule:abstention", "judge_raw": "rule:abstention:no"},
    {"question_id": "q2", "abstained": False, "judge_label": True, "judge_model": "ultra"},
]
OLD_ROWS = [
    {"question_id": "q1", "abstained": True, "judge_label": True, "judge_model": "ultra"},
    {"question_id": "q2", "abstained": False, "judge_label": True, "judge_model": "ultra"},
]
PLAIN_ROWS = [{"question_id": "q1", "abstained": False, "judge_label": True, "judge_model": "ultra"}]


def make_run(root: Path, arch: str, ts: str, manifest: dict, *, metrics=None, preds=None, config=None, query=None) -> Path:
    run = root / "results" / "lme" / arch / ts
    run.mkdir(parents=True)
    (run / "manifest.json").write_text(json.dumps({"arch": arch, **manifest}), encoding="utf-8")
    if metrics is not None:
        (run / "metrics.json").write_text(json.dumps(metrics), encoding="utf-8")
    if preds is not None:
        (run / "predictions.jsonl").write_text("\n".join(json.dumps(r) for r in preds) + "\n", encoding="utf-8")
    if config is not None:
        (run / "config.yaml").write_text(config, encoding="utf-8")
    if query is not None:
        (run / "query.jsonl").write_text("\n".join(json.dumps(r) for r in query) + "\n", encoding="utf-8")
    return run


def fake_tree(tmp_path: Path) -> Path:
    m = {"n": 8, "n_scored": 8, "n_correct": 5, "accuracy": 5 / 8}
    real = {"mode": "real", "setting": "s", "set": "sets/debug8.json", "created_at": "2026-11-01T10:00:00+00:00"}
    make_run(tmp_path, "A72", "20261101_100000", {**real, "mode": "fake", "real_calls": 0}, metrics=m, preds=OLD_ROWS)
    make_run(tmp_path, "A73", "20261101_100001", {**real, "real_calls": 0}, metrics=m, preds=OLD_ROWS)
    make_run(tmp_path, "A74", "20261101_100002", {**real, "mode": "pack-only", "real_calls": 0}, metrics=m, preds=OLD_ROWS)
    make_run(tmp_path, "A61-pre__m_debug8", "20261101_100003", {**real, "real_calls": 64, "set": "sets/m_debug8.json"}, metrics=m, preds=OLD_ROWS)
    make_run(tmp_path, "A72", "20261101_100004", {**real, "real_calls": 18}, metrics=m, preds=OLD_ROWS)
    make_run(
        tmp_path,
        "S12-TEMP__hard30",
        "20261124_010000",
        {"set": "hard30", "setting": "s", "replay_only": True, "real_calls": 54, "ts": "20261124_010000"},
        metrics={"n": 30, "n_correct": 21, "accuracy": 0.7},
        preds=RULE_ROWS,
    )
    make_run(
        tmp_path,
        "A28",
        "20261101_100005",
        {**real, "real_calls": 16},
        metrics=m,
        preds=PLAIN_ROWS,
        config="methods:\n  query: D-TIME\n",
    )
    make_run(tmp_path, "A05", "20261101_100006", {"real_calls": 3, "created_at": "2026-11-01T10:00:00+00:00"}, metrics=m, preds=[{**PLAIN_ROWS[0], "set": "val40"}])
    return tmp_path


def by_run(ledger: dict) -> dict[str, dict]:
    return {r["run"]: r for r in ledger["rows"]}


def test_validity_classes(tmp_path):
    rows = by_run(build_ledger(fake_tree(tmp_path)))
    assert rows["A72/20261101_100000"]["validity"] == EXCLUDED
    assert rows["A73/20261101_100001"]["validity"] == EXCLUDED
    assert rows["A74/20261101_100002"]["validity"] == EXCLUDED
    assert rows["A61-pre__m_debug8/20261101_100003"]["validity"] == INVALID
    assert rows["A72/20261101_100004"]["validity"] == VALID
    assert rows["S12-TEMP__hard30/20261124_010000"]["validity"] == LEGACY
    assert rows["A28/20261101_100005"]["validity"] == INVALID
    assert rows["A05/20261101_100006"]["validity"] == LEGACY


def test_zero_call_run_never_reaches_accuracy_table(tmp_path):
    ledger = build_ledger(fake_tree(tmp_path))
    table = {r.run for r in accuracy_table_rows(LedgerRow.model_validate(r) for r in ledger["rows"])}
    assert table == {"A72/20261101_100004", "S12-TEMP__hard30/20261124_010000", "A05/20261101_100006"}
    md = render_md(ledger)
    for excluded in ("100000", "100001", "100002"):
        assert excluded not in md
    rows = by_run(ledger)
    for run in ("A72/20261101_100000", "A73/20261101_100001", "A74/20261101_100002"):
        assert rows[run]["n"] is None and rows[run]["correct"] is None


def test_invalid_accuracy_keeps_cost_and_hides_number(tmp_path):
    rows = by_run(build_ledger(fake_tree(tmp_path)))
    a61 = rows["A61-pre__m_debug8/20261101_100003"]
    assert a61["arch"] == "A61-pre" and a61["real_calls"] == 64
    assert a61["n"] is None and a61["correct"] is None
    assert rows["A28/20261101_100005"]["query_method"] == "D-TIME"


def test_every_number_has_a_judge_rule_tag(tmp_path):
    ledger = build_ledger(fake_tree(tmp_path))
    numbered = [r for r in ledger["rows"] if r["n"] is not None]
    assert len(numbered) == 3
    assert all(r["judge_rule"] in {"old", "abs_only", "unknown"} for r in numbered)
    assert all(r["judge_mode"] in {"single", "batch8"} for r in numbered)
    rows = by_run(ledger)
    assert rows["A72/20261101_100004"]["judge_rule"] == "old"
    assert rows["A72/20261101_100004"]["abs_credit_rows"] == 1
    assert rows["S12-TEMP__hard30/20261124_010000"]["judge_rule"] == "abs_only"
    assert all(r["judge_rule"] == "n/a" for r in ledger["rows"] if r["n"] is None)


def test_set_names_and_status(tmp_path):
    rows = by_run(build_ledger(fake_tree(tmp_path)))
    assert rows["S12-TEMP__hard30/20261124_010000"]["set"] == "hard30"
    assert rows["S12-TEMP__hard30/20261124_010000"]["set_status"] == "selected"
    assert rows["A05/20261101_100006"]["set"] == "val40"
    assert rows["A72/20261101_100004"]["set"] == "debug8"


def test_pin_check_flags_non_real_pin(tmp_path):
    fake_tree(tmp_path)
    (tmp_path / "results/lme/gate_s02.json").write_text(json.dumps({"A72": "20261101_100000", "A73": "20261101_100004", "A99": "20260101_000000"}))
    pins = build_ledger(tmp_path)["pins"]
    states = {p["key"]: p["state"] for p in pins["checked"]}
    assert states["A72"] == "not_real:fake"
    assert states["A73"] == "missing"
    assert states["A99"] == "missing"
    assert pins["n_not_real"] == 3


def test_write_outputs_roundtrip(tmp_path):
    ledger = build_ledger(fake_tree(tmp_path))
    jpath, mpath = write_outputs(ledger, tmp_path / "out")
    assert json.loads(jpath.read_text())["summary"]["n_runs"] == 8
    assert "## 1. Runs by validity class" in mpath.read_text()


def test_band_thresholds():
    assert band(0.25) == "INVALID"
    assert band(0.249) == "PARTIALLY_RUN"
    assert band(0.10) == "PARTIALLY_RUN"
    assert band(0.099) == "KEEP_WITH_NOTE"
    assert rule_status(0.05, exact=False).startswith("KEEP_WITH_NOTE (upper bound")
    assert rule_status(0.30, exact=False).startswith("UNDETERMINED")


def test_count_run_decomp_on_synthetic_log():
    rows = [
        QueryRow(qid="a", queries=["q a"]),
        QueryRow(qid="b", queries=["sub", "q b"]),
        QueryRow(qid="c", queries=["q c", "q c"]),
        QueryRow(qid="d", queries=["s1", "s2", "q d"]),
    ]
    preds = {k: PredInfo(question_id=k, question=f"q {k}") for k in "abcd"}
    out = count_run("D-DECOMP", rows, preds)
    assert out["fallback_n"] == 1 and out["fallback_rate"] == 0.25
    assert out["noop_plan_n"] == 2
    assert band(out["fallback_rate"]) == "INVALID"


def test_count_run_dtime_default_window():
    rows = [
        QueryRow(qid="a", queries=["q"], date_range=["2023-05-02", "2023-05-30"]),
        QueryRow(qid="b", queries=["q"], date_range=["2023-04-01", "2023-04-15"]),
        QueryRow(qid="c", queries=["q"], date_range=None),
    ]
    preds = {
        "a": PredInfo(question_id="a", question_date="2023-05-30 (Tue)"),
        "b": PredInfo(question_id="b", question_date="2023-05-30 (Tue)"),
        "c": PredInfo(question_id="c", question_date="2023-05-30 (Tue)"),
    }
    assert count_run("D-TIME", rows, preds)["fallback_n"] == 2


def test_fallback_report_on_synthetic_tree(tmp_path):
    real = {"mode": "real", "set": "sets/debug8.json", "real_calls": 10}
    preds = [{"question_id": k, "question": f"q {k}", "question_date": "2023-05-30"} for k in "abcd"]
    decomp_log = [
        {"qid": "a", "queries": ["q a"], "date_range": None, "hyde_texts": []},
        {"qid": "b", "queries": ["x", "q b"], "date_range": None, "hyde_texts": []},
        {"qid": "c", "queries": ["x", "q c"], "date_range": None, "hyde_texts": []},
        {"qid": "d", "queries": ["x", "q d"], "date_range": None, "hyde_texts": []},
    ]
    make_run(tmp_path, "A30", "20261101_100000", real, preds=preds, config="methods:\n  query: D-DECOMP\n", query=decomp_log)
    make_run(tmp_path, "A30", "20261101_100001", {**real, "mode": "fake", "real_calls": 0}, preds=preds, config="methods:\n  query: D-DECOMP\n", query=decomp_log)
    make_run(tmp_path, "A30", "20261028_100000", real, preds=preds, config="methods:\n  query: D-DECOMP\n")
    make_run(
        tmp_path,
        "A29",
        "20261029_100000",
        real,
        preds=preds,
        config="methods:\n  query: D-HYDE\n",
        query=[{"qid": "a", "queries": ["q a"], "date_range": None}],
    )
    make_run(
        tmp_path,
        "A27",
        "20261101_100002",
        real,
        preds=preds,
        config="methods:\n  query: D-REWRITE\n",
        query=[{"qid": "a", "queries": ["q a", "q a"], "date_range": None}, {"qid": "b", "queries": ["rewrite b", "q b"], "date_range": None}],
    )
    report = build_report(tmp_path)
    by = {(r["method"], r["run"]): r for r in report["runs"]}
    counted = by[("D-DECOMP", "A30/20261101_100000")]
    assert counted["status"] == "counted" and counted["fallback_rate"] == 0.25
    assert counted["rule_status"] == "INVALID"
    assert by[("D-DECOMP", "A30/20261101_100001")]["status"] == "excluded_not_real"
    assert by[("D-DECOMP", "A30/20261028_100000")]["status"] == "not_recoverable"
    assert by[("D-HYDE", "A29/20261029_100000")]["status"] == "not_recoverable"
    rewrite = by[("D-REWRITE", "A27/20261101_100002")]
    assert rewrite["exact"] is False and rewrite["fallback_n"] == 1
    assert rewrite["rule_status"].startswith("UNDETERMINED")
    assert report["methods"]["D-DECOMP"]["pooled_rows"] == 4
