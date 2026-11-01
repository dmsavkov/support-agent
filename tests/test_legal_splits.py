"""Split derivation is deterministic and disjoint."""

import json

from legal.paths import SOURCES, SPLITS
from legal.splits import derive, ru_ids

SIZES = {"smoke4": 1, "debug16": 4, "val80": 20, "confirm200": 50}


def _mini():
    return {source: [f"{source}-{index:03d}" for index in range(80)] for source in SOURCES}


def test_derive_is_disjoint_and_stratified():
    mini = _mini()
    derived = derive(mini)
    seen = []
    for name, size in SIZES.items():
        ids = derived[name]
        assert len(ids) == size * len(SOURCES)
        seen.extend(ids)
        for source in SOURCES:
            assert sum(item.startswith(source) for item in ids) == size
    assert len(seen) == len(set(seen))
    again = derive(mini)
    assert again == derived


def test_russian_slice_counts():
    mini = _mini()
    derived = derive(mini)
    assert len(ru_ids(derived["smoke4"], mini)) == 2
    assert len(ru_ids(derived["val80"], mini)) == 40


def test_committed_splits_match_derive():
    mini_path = SPLITS / "mini.json"
    if not mini_path.is_file():
        return
    mini = json.loads(mini_path.read_text(encoding="utf-8"))["sources"]
    derived = derive(mini)
    for name, ids in derived.items():
        stored = json.loads((SPLITS / f"{name}.json").read_text(encoding="utf-8"))["ids"]
        assert stored == ids
