"""s13 mechanics: replay arms, held-out refusal, parse_fail wiring, 0 retrieval; summariser frozen rule."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


replay = _load("s13_replay")
summ = _load("s13_summarize")


def test_arm_table_reasoning_only_reason_cue():
    on = {a for a, s in replay.ARMS.items() if s["reasoning"]}
    assert on == {"REASON-CUE"}
    assert {a for a, s in replay.ARMS.items() if s["mode"] != "instr"} == {"E2", "D2"}
    assert replay.ARMS["CUR-RERUN"]["mode"] == "instr"  # CUR-RERUN is a fresh read


def test_every_pack_set_has_own_pin():
    for name in replay.SET_FILES:
        if name not in {"fresh40", "fresh_v1"}:  # fresh sets carry context_run per item
            assert name in replay.A72_PINS


def test_budget_estimate_enforces_reserve():
    assert replay.DAY_PLAN_CAP == 900
    assert replay.CALLS_PER_QID_EST >= 1.8


def _cleanup(out: str) -> None:
    import shutil

    shutil.rmtree(out, ignore_errors=True)


def test_fake_run_zero_real_calls_and_heldout_refused():
    held = sorted(set(json.load(open(ROOT / "sets/confirm150.json"))) - set(json.load(open(ROOT / "sets/val40.json"))))[0]
    items = replay._load_set("smoke3")[:1]
    items.append({"qid": held, "bucket": "scored", "set": "smoke3", "context_run": items[0]["context_run"]})
    res = replay.run_arm("CUR-RERUN", "smoke3", items, fake=True, dry_run=False, limit=None)
    try:
        m = res["metrics"]
        assert m["real_calls"] == 0
        assert m["skipped_heldout"] == 1
        assert m["n"] == 1
        calls = [json.loads(x) for x in (Path(res["out"]) / "calls.jsonl").read_text().splitlines()]
        assert all(c["retrieve"] is False and c["role"] in {"read", "judge"} for c in calls)
        row = res["rows"][0]
        assert {"finish_reason", "tokens_in", "prompt_sha256", "parse_fallback"} <= set(row)
    finally:
        _cleanup(res["out"])


def test_parse_fail_counted(monkeypatch):
    monkeypatch.setattr(replay, "parse_reader", lambda raw: ("junk", [], True))
    items = replay._load_set("smoke3")[:1]
    res = replay.run_arm("CUR-RERUN", "smoke3", items, fake=True, dry_run=False, limit=None)
    try:
        assert res["metrics"]["parse_fail"] == 1
        assert res["rows"][0]["parse_fallback"] is True
    finally:
        _cleanup(res["out"])


def test_fresh40_needs_explicit_flag(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["s13_replay.py", "--arm", "TEMP", "--set", "fresh40", "--dry-run"])
    with pytest.raises(SystemExit):
        replay.main()


def test_abstain_curly_apostrophe_and_hedge_flag():
    from lme.parse import abstained

    assert abstained("I don\u2019t have enough information in our past conversations")


def test_sign_test():
    assert summ.sign_test_p(0, 0) == 1.0
    assert summ.sign_test_p(5, 0) == pytest.approx(0.0625)
    assert summ.sign_test_p(3, 3) == 1.0


def _arm(net: int, ratio: float, over_ans: int) -> dict:
    return {
        "all40": {"over_ans": over_ans},
        "allgold": {"median_len_ratio": ratio},
        "allgold_paired": {"net": net},
    }


def test_winner_guard_and_tiebreak():
    base = {"all40": {"over_ans": 1}}
    s = {"CUR-RERUN": base, "A": _arm(5, 2.0, 1), "B": _arm(4, 1.0, 1), "C": _arm(9, 1.0, 4)}
    w = summ.pick_winner(s)
    assert s["C"]["guard_ok"] is False  # OVER-ANS 4 > 1 + 1 → ineligible despite best net
    assert w["winner"] == "B" and w["status"] == "WIN-BY-LENGTH-TIEBREAK"  # within ±1 net → shorter wins


def test_winner_exact_tie_and_clear_win():
    base = {"all40": {"over_ans": 0}}
    tie = summ.pick_winner({"CUR-RERUN": base, "A": _arm(3, 1.0, 0), "B": _arm(3, 1.0, 0)})
    assert tie["status"] == "TIE" and tie["winner"] is None
    win = summ.pick_winner({"CUR-RERUN": base, "A": _arm(6, 1.5, 0), "B": _arm(2, 1.0, 0)})
    assert win["winner"] == "A" and win["status"] == "WIN"


def test_no_gain_is_not_a_win():
    base = {"all40": {"over_ans": 0}}
    w = summ.pick_winner({"CUR-RERUN": base, "A": _arm(0, 1.0, 0), "B": _arm(-2, 0.5, 0)})
    assert w["winner"] is None and w["status"] == "NO-GAIN"


def test_selection_overlap_contains_hard30_movers():
    val = summ.set_qids("val40")
    ov = summ.selection_overlap(val)
    assert "67e0d0f2" in ov and len(ov) == 9


def test_summarize_rejects_fake_and_mismatched_runs(tmp_path, monkeypatch):
    monkeypatch.setattr(summ, "ROOT", tmp_path)
    run = tmp_path / "results/lme/S13-CUR-RERUN__debug8/20260101_000000"
    run.mkdir(parents=True)
    (run / "predictions.jsonl").write_text(json.dumps({"question_id": "q1"}) + "\n")
    (run / "manifest.json").write_text(json.dumps({"fake": True}))
    with pytest.raises(SystemExit):
        summ.latest_rows("CUR-RERUN", "debug8", ["q1"])
    (run / "manifest.json").write_text(json.dumps({"fake": False}))
    with pytest.raises(SystemExit):  # qids differ from the set file
        summ.latest_rows("CUR-RERUN", "debug8", ["q1", "q2"])
    rows, rd = summ.latest_rows("CUR-RERUN", "debug8", ["q1"])
    assert list(rows) == ["q1"] and rd.startswith("results/lme/S13-CUR-RERUN__debug8")


def test_board_asm_uses_pack_status():
    rows = [
        {"question_id": "q1", "correct": False, "answer": "x", "gold": "y"},
        {"question_id": "q2", "correct": False, "answer": "x", "gold": "y"},
        {"question_id": "q3_abs", "correct": False, "answer": "42", "gold": "n/a", "abstained": False},
    ]
    b = summ.board(rows, {"q1": "ALL", "q2": "PARTIAL"})
    assert b["asm"] == 2  # q2 (PARTIAL) and q3_abs (no status) are not ALL-gold
    assert b["over_ans"] == 1 and b["wrong"] == 3
