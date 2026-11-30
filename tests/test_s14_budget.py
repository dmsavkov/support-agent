"""s14 budget protocol: reserve, soft cap/approvals, attempts ledger (A14)."""

from __future__ import annotations

import json

import pytest

from lme import s14_budget as sb


def _root(tmp_path, usable=0, approvals=None, attempts=()):
    b = tmp_path / "results/lme/_budget"
    b.mkdir(parents=True)
    (b / "budget_day.json").write_text(json.dumps({"day": sb.today(), "count": usable}))
    (b / "approvals.json").write_text(json.dumps(approvals or {}))
    for a, a429, u in attempts:
        sb.record_attempts(tmp_path, arm="x", qid="q", attempts=a, attempts_429=a429, usable=u)
    return tmp_path


def test_refuses_when_estimate_crosses_cap_minus_reserve(tmp_path):
    root = _root(tmp_path, usable=850, approvals={sb.today(): 1000})
    assert sb.check(root, "ok", 50)["remaining"] == 50
    with pytest.raises(RuntimeError, match="limit 900"):
        sb.check(root, "too-big", 51)


def test_entry_required_above_soft_cap(tmp_path):
    root = _root(tmp_path, usable=700)
    with pytest.raises(RuntimeError, match="approvals.json"):
        sb.check(root, "step", 100)
    low = _root(tmp_path / "low", usable=500)
    assert sb.check(low, "small", 20)["cap"] == 750


def test_attempts_ledger_counts_failed_attempts_but_not_429s(tmp_path):
    root = _root(tmp_path, usable=20, approvals={sb.today(): 1000}, attempts=[(50, 10, 20)])
    s = sb.spent_today(root)
    assert s["spent"] == 40
    with pytest.raises(RuntimeError):
        sb.check(root, "step", 861)


def test_usable_counter_wins_when_larger(tmp_path):
    root = _root(tmp_path, usable=100, approvals={sb.today(): 1000}, attempts=[(10, 0, 10)])
    assert sb.spent_today(root)["spent"] == 100


def test_remote_counter_raises_spent_and_can_refuse(tmp_path):
    root = _root(tmp_path, usable=10, approvals={sb.today(): 1000})
    rec = sb.check(root, "r", 5, remote=700)
    assert rec["spent"] == 700 and rec["remote_used"] == 700
    with pytest.raises(RuntimeError, match="limit 900"):
        sb.check(root, "r", 250, remote=700)
    assert sb.check(root, "r", 250, remote=None)["spent"] == 10


def test_remote_used_none_without_key(monkeypatch):
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    assert sb.remote_used() is None
