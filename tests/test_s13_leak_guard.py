"""Leak guard: fresh sets must be disjoint (by question id) from every development set and the held-out 110."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

from lme import leak_guard as lg

ROOT = Path(__file__).resolve().parents[1]

SYNTH = {
    "pool120": {"a", "b_abs"},
    "hard30": {"c"},
    "mini": set(),
    "val40": {"d"},
    "union61": {"d", "e"},
    "heldout110": {"f"},
}


def test_base_id_strips_only_trailing_abs():
    assert lg.base_id("abc_abs") == "abc"
    assert lg.base_id("abc") == "abc"
    assert lg.base_id("abs_x") == "abs_x"


def test_exact_overlap_flagged_per_ban_set():
    found = lg.overlaps({"a", "d", "z"}, SYNTH)
    assert found["exact"] == {"pool120": ["a"], "val40": ["d"], "union61": ["d"]}
    assert found["twin"] == {}


def test_twin_overlap_flagged_when_only_base_id_shared():
    # b_abs is banned; b shares its haystack. A banned twin of a fresh qid is a leak too.
    found = lg.overlaps({"b", "c_abs"}, SYNTH)
    assert found["exact"] == {}
    assert found["twin"] == {"pool120": ["b"], "hard30": ["c_abs"]}


def test_assert_disjoint_passes_and_refuses():
    lg.assert_disjoint({"x", "y"}, "ok", SYNTH)
    with pytest.raises(SystemExit, match="leak guard"):
        lg.assert_disjoint({"x", "f"}, "bad", SYNTH)
    with pytest.raises(SystemExit, match="leak guard"):
        lg.assert_disjoint({"b"}, "twin", SYNTH)


def test_real_ban_sets_shape():
    bans = lg.ban_sets()
    assert {k: len(v) for k, v in bans.items()} == {
        "pool120": 120, "hard30": 30, "mini": 29, "val40": 40, "union61": 61, "heldout110": 110, "fresh_v1": 40, "fresh_v2": 70,
    }
    assert not bans["heldout110"] & bans["val40"]
    # pool120 was drawn from full500 - confirm150, so it cannot touch the held-out 110.
    assert not bans["pool120"] & bans["heldout110"]


def test_fresh40_is_the_s12_development_set_and_is_refused():
    """Regression for s13 C1: all 40 'fresh' qids were inside pool120."""
    qids = lg.load_qids(lg.FRESH40)
    found = lg.overlaps(qids)
    assert len(found["exact"]["pool120"]) == 40
    assert "heldout110" not in found["exact"]
    with pytest.raises(SystemExit, match="leak guard"):
        lg.assert_disjoint(qids, "fresh40")


def test_every_known_set_loads_and_is_not_heldout():
    held = lg.ban_sets()["heldout110"]
    for name, path in lg.known_sets().items():
        qids = lg.load_qids(path)
        assert qids, name
        assert not set(qids) & held, f"{name} touches the held-out 110"


def _load_replay():
    spec = importlib.util.spec_from_file_location("s13_replay_guard", ROOT / "scripts" / "s13_replay.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["s13_replay_guard"] = mod
    spec.loader.exec_module(mod)
    return mod


def test_replay_refuses_fresh40_before_any_call(monkeypatch):
    replay = _load_replay()
    called = []
    monkeypatch.setattr(replay, "run_arm", lambda *a, **k: called.append(1))
    monkeypatch.setattr(sys, "argv", ["s13_replay.py", "--arm", "CUR-RERUN", "--set", "fresh40", "--allow-fresh40"])
    with pytest.raises(SystemExit, match="leak guard"):
        replay.main()
    assert not called
