"""Frozen, disjoint, stratified id lists. Seed 42. Never redrawn after this file exists."""

from __future__ import annotations

import json
import random
from pathlib import Path

from legal.paths import RU_SOURCES, SOURCES, SPLITS

SEED = 42
SIZES = (("smoke4", 1), ("debug16", 4), ("val80", 20), ("confirm200", 50))
TEMPLATE_HOLDOUT = 0.20


def derive(mini_ids: dict[str, list[str]], seed: int = SEED) -> dict[str, list[str]]:
    rng = random.Random(seed)
    out = {name: [] for name, _size in SIZES}
    for source in SOURCES:
        pool = sorted(mini_ids[source])
        rng.shuffle(pool)
        cursor = 0
        for name, size in SIZES:
            take = pool[cursor : cursor + size]
            if len(take) != size:
                raise ValueError(f"{source} {name} needs {size} ids, has {len(take)}")
            out[name].extend(take)
            cursor += size
    for name in out:
        out[name] = sorted(out[name])
    return out


def ru_ids(ids: list[str], mini_ids: dict[str, list[str]]) -> list[str]:
    allowed = {qid for source in RU_SOURCES for qid in mini_ids[source]}
    return [qid for qid in ids if qid in allowed]


def template_of(query_text: str) -> str:
    parts = query_text.split(";", 1)
    return parts[1].strip() if len(parts) == 2 else query_text.strip()


def holdout_templates(templates: list[str], seed: int = SEED, fraction: float = TEMPLATE_HOLDOUT) -> dict:
    unique = sorted(set(templates))
    rng = random.Random(seed)
    n_hold = max(1, round(len(unique) * fraction)) if unique else 0
    held = sorted(rng.sample(unique, n_hold)) if n_hold else []
    held_set = set(held)
    return {"seed": seed, "fraction": fraction, "held_out": held, "seen": [item for item in unique if item not in held_set]}


def write_splits(mini_ids: dict[str, list[str]], templates: list[str], root: Path = SPLITS) -> dict[str, list[str]]:
    root.mkdir(parents=True, exist_ok=True)
    derived = derive(mini_ids)
    mini_path = root / "mini.json"
    payload = {"seed_note": "mini membership is the official sampler, not this seed", "sources": mini_ids}
    _dump(mini_path, payload)
    for name, ids in derived.items():
        _dump(
            root / f"{name}.json",
            {
                "seed": SEED,
                "algorithm": "sort mini ids per source, Random(42).shuffle, contiguous disjoint slices, then sort the stored list",
                "per_source": dict(SIZES),
                "ids": ids,
            },
        )
    _dump(root / "cuad_templates_heldout.json", holdout_templates(templates))
    return derived


def read_ids(name: str, root: Path = SPLITS) -> list[str]:
    return json.loads((root / f"{name}.json").read_text(encoding="utf-8"))["ids"]


def read_mini(root: Path = SPLITS) -> dict[str, list[str]]:
    return json.loads((root / "mini.json").read_text(encoding="utf-8"))["sources"]


def _dump(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
