"""Daily soft/hard caps, approvals, legacy counter adoption, per-run cap."""

import json

import pytest

from lme.budget_day import _today, add_calls, day_file, ensure_room, per_run_cap


def test_soft_cap_needs_approval(tmp_path):
    day = tmp_path / "day.json"
    approvals = tmp_path / "approvals.json"
    add_calls(day, 700)
    with pytest.raises(RuntimeError, match="soft cap 750"):
        ensure_room(day, 950, 100, soft_cap=750, approvals_path=approvals)
    approvals.write_text(json.dumps({_today(): 900}))
    ensure_room(day, 950, 100, soft_cap=750, approvals_path=approvals)
    with pytest.raises(RuntimeError, match="daily cap 900"):
        ensure_room(day, 950, 250, soft_cap=750, approvals_path=approvals)


def test_approval_never_lifts_hard_cap(tmp_path):
    day = tmp_path / "day.json"
    approvals = tmp_path / "approvals.json"
    approvals.write_text(json.dumps({_today(): 2000}))
    add_calls(day, 900)
    with pytest.raises(RuntimeError, match="daily cap 950"):
        ensure_room(day, 950, 100, soft_cap=750, approvals_path=approvals)


def test_day_file_adopts_legacy_cache_count(tmp_path):
    add_calls(tmp_path / "cache" / "budget_day.json", 473)
    path = day_file(tmp_path, {})
    assert path == tmp_path / "results" / "lme" / "_budget" / "budget_day.json"
    assert json.loads(path.read_text())["count"] == 473


def test_per_run_cap_scales_with_estimate():
    assert per_run_cap(20, 4) == 20
    assert per_run_cap(20, 56) == 84
