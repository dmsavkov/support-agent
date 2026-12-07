"""fresh_v2 (V10): frozen, guard-clean, 35 S + 35 M disjoint, all clean `_abs` included, reproducible."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys

import pytest

from lme import leak_guard as lg

ART = lg.ROOT / "spec/stages/s14-closeout/artifacts"
CHECKS = lg.ROOT / "spec/stages/s14-closeout/checks"


def _ids(name):
    return json.loads((ART / name).read_text())


def test_sizes_split_and_disjoint_settings():
    all_ids, s, m = _ids("fresh_v2_qids.json"), _ids("fresh_v2_s.json"), _ids("fresh_v2_m.json")
    assert len(all_ids) == 70 and len(s) == 35 and len(m) == 35
    assert not set(s) & set(m) and set(s) | set(m) == set(all_ids)
    noise = _ids("fresh_v2_noise40.json")
    assert len(noise) == 40 and set(noise) <= set(all_ids)
    assert sum(q in set(s) for q in noise) == 20


def test_guard_passes_against_every_other_ban_set_and_no_twins_inside():
    qids = _ids("fresh_v2_qids.json")
    lg.assert_disjoint(qids, "fresh_v2", exclude={"fresh_v2"})
    assert len({lg.base_id(q) for q in qids}) == len(qids)


def test_fresh_v2_is_now_on_the_ban_list_and_refuses_itself():
    bans = lg.ban_sets()
    assert len(bans["fresh_v2"]) == 70
    with pytest.raises(SystemExit):
        lg.assert_disjoint(_ids("fresh_v2_qids.json"), "reuse")


def test_all_clean_abs_questions_are_included():
    qids = set(_ids("fresh_v2_qids.json"))
    full = lg.load_qids(lg.ROOT / "sets/full500.json")
    bans = {k: v for k, v in lg.ban_sets().items() if k != "fresh_v2"}
    clean_abs = [
        q for q in full if q.endswith("_abs") and not lg.overlaps([q], bans)["exact"] and not lg.overlaps([q], bans)["twin"]
    ]
    assert len(clean_abs) == 5 and set(clean_abs) <= qids


def test_twin_of_a_banned_id_is_refused():
    banned = sorted(lg.ban_sets()["val40"])[0]
    twin = banned[:-4] if banned.endswith("_abs") else banned + "_abs"
    with pytest.raises(SystemExit):
        lg.assert_disjoint([twin], "x", exclude={"fresh_v2"})


def test_require_guard_covers_every_fresh_name():
    with pytest.raises(SystemExit):
        lg.require_guard("fresh_x", sorted(lg.ban_sets()["pool120"])[:3])
    lg.require_guard("fresh_v2", _ids("fresh_v2_qids.json"))
    lg.require_guard("not-a-fresh-set", sorted(lg.ban_sets()["pool120"])[:3])


def test_require_guard_refuses_retired_name_and_non_subset_fresh_v2():
    ids = _ids("fresh_v2_qids.json")
    with pytest.raises(SystemExit):
        lg.require_guard("fresh_v1_s", ids)
    with pytest.raises(SystemExit):
        lg.require_guard("fresh_v2_s", ids[:3] + sorted(lg.ban_sets()["pool120"])[:1])
    lg.require_guard("fresh_v2_s", ids[:5])


def test_files_match_recorded_sha_and_selection_reproduces():
    rep = json.loads((CHECKS / "fresh-v2-selection.json").read_text())
    for name, sha in rep["sha256"].items():
        assert hashlib.sha256((ART / name).read_bytes()).hexdigest() == sha
    out = subprocess.run(
        [sys.executable, "scripts/s14_build_fresh_v2.py", "--check"], cwd=lg.ROOT, capture_output=True, text=True
    )
    assert out.returncode == 0, out.stderr[-500:]
