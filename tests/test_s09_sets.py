"""P1: hard-set hashes, membership, overlaps; runner refuses mutated hard30."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from lme.config import ConfigError
from lme.data import load_id_list, load_rows
from lme.runner import FROZEN_SET_HASHES, _check_frozen_set, _set_id_hash
from legal.paths import S09_SPLITS
from legal.splits import FROZEN_SPLIT_HASHES, read_ids, set_id_hash

ROOT = Path(__file__).resolve().parents[1]


def test_hard_set_hashes_and_sizes() -> None:
    hard30 = load_id_list(ROOT / "sets" / "lme-hard30.json")
    hard40 = read_ids("legal-hard40")
    miss9 = read_ids("legal-route-miss9")
    assert len(hard30) == 30 == len(set(hard30))
    assert len(hard40) == 40 == len(set(hard40))
    assert len(miss9) == 9 == len(set(miss9))
    assert _set_id_hash(hard30) == "19457d1e27a623c6"
    assert set_id_hash(hard40) == "f68974c2a829d3bb"
    assert set_id_hash(miss9) == "4ddc17c4aa2f0dba"
    assert FROZEN_SET_HASHES["sets/lme-hard30.json"] == "19457d1e27a623c6"
    assert FROZEN_SPLIT_HASHES["legal-hard40"] == "f68974c2a829d3bb"
    assert FROZEN_SPLIT_HASHES["legal-route-miss9"] == "4ddc17c4aa2f0dba"


def test_hard30_overlaps_and_membership() -> None:
    hard30 = set(load_id_list(ROOT / "sets" / "lme-hard30.json"))
    val40 = set(load_id_list(ROOT / "sets" / "val40.json"))
    confirm150 = set(load_id_list(ROOT / "sets" / "confirm150.json"))
    held = confirm150 - val40
    assert hard30.isdisjoint(held)
    meta = json.loads((ROOT / "sets" / "lme-hard30.meta.json").read_text(encoding="utf-8"))
    movers = set(meta["movers"])
    pool_errors = set(meta["pool_errors"])
    guards = set(meta["guards"])
    assert len(movers) == 9 and len(pool_errors) == 17 and len(guards) == 4
    assert movers | pool_errors | guards == hard30
    assert movers == hard30 & val40
    rows = {row["question_id"] for row in load_rows(ROOT / "data" / "longmemeval_s_cleaned.json")}
    assert hard30 <= rows


def test_legal_overlaps_and_subgroups() -> None:
    hard40 = set(read_ids("legal-hard40"))
    miss9 = set(read_ids("legal-route-miss9"))
    val80 = set(read_ids("val80"))
    confirm200 = set(read_ids("confirm200"))
    assert hard40 <= val80
    assert miss9 <= val80
    assert hard40.isdisjoint(confirm200)
    assert miss9.isdisjoint(hard40)
    assert miss9.isdisjoint(confirm200)
    meta = json.loads((S09_SPLITS / "legal-hard40.meta.json").read_text(encoding="utf-8"))
    hard = set(meta["hard"])
    guards = set(meta["guards"])
    assert len(hard) == 36 and len(guards) == 4
    assert hard | guards == hard40
    assert set(meta["route_miss"]) == miss9


def test_runner_refuses_mutated_hard30() -> None:
    ids = load_id_list(ROOT / "sets" / "lme-hard30.json")
    mutated = list(ids)
    mutated[0] = "not-a-real-id-zzzz"
    with pytest.raises(ConfigError, match="frozen set hash mismatch"):
        _check_frozen_set("sets/lme-hard30.json", mutated)
