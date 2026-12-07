"""Leak guard: an eval set claimed as fresh must be disjoint, by question ID, from every set that
fed development or selection (pool120, hard30, mini, val40, union61, fresh_v1 once retired) and from the held-out 110.

Why this exists: s13 C1 used a "fresh40" set that was a subset of s12 pool120, the set on which
TEMP had been selected. The earlier check excluded only hard30/mini/val40/held-out and missed it.

Two kinds of overlap are reported:
- exact: the same question id appears in both sets.
- twin: only the base id is shared (``X`` vs ``X_abs``). The two questions share one haystack, so a
  twin is treated as a leak for a fresh-set claim.

Held-out 110 = confirm150 - val40 (the same definition scripts/s13_replay.py enforces).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable

from loguru import logger

ROOT = Path(__file__).resolve().parents[1]
MINI = ROOT / "spec/stages/s12-reader-fix/artifacts/mini-set.json"
FRESH40 = ROOT / "spec/stages/s13-reader-robustness/artifacts/fresh40.json"
DEEP_GOLD = ROOT / "spec/stages/s13-reader-robustness/artifacts/deep_gold_a75.json"
# fresh_v1 (s13 close-out, SC8) was used once for confirmation and is retired here: it is development data from now on.
FRESH_V1 = ROOT / "spec/stages/s13-reader-robustness/artifacts/fresh_v1_qids.json"

# fresh_v2 (s14 V10) is added to the ban list once its selection is frozen; its file is the frozen selection.
FRESH_V2 = ROOT / "spec/stages/s14-closeout/artifacts/fresh_v2_qids.json"

BAN_NAMES = ("pool120", "hard30", "mini", "val40", "union61", "heldout110", "fresh_v1", "fresh_v2")


def base_id(qid: str) -> str:
    return qid[: -len("_abs")] if qid.endswith("_abs") else qid


def load_qids(path: Path) -> list[str]:
    """Read qids from the list / {items|ids|question_ids} shapes used across this repo."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if isinstance(data, dict):
        data = data.get("items") or data.get("ids") or data.get("question_ids") or []
    return [x["qid"] if isinstance(x, dict) else x for x in data]


def ban_sets(root: Path = ROOT) -> dict[str, set[str]]:
    sets_dir = root / "sets"
    val40 = set(load_qids(sets_dir / "val40.json"))
    confirm150 = set(load_qids(sets_dir / "confirm150.json"))
    mini_path = root / MINI.relative_to(ROOT)
    fresh_v2_path = root / FRESH_V2.relative_to(ROOT)
    bans = {
        "pool120": set(load_qids(sets_dir / "s08_pool120.json")),
        "hard30": set(load_qids(sets_dir / "lme-hard30.json")),
        "mini": set(load_qids(mini_path)),
        "val40": val40,
        "union61": set(load_qids(sets_dir / "m_union61.json")),
        "heldout110": confirm150 - val40,
        "fresh_v1": set(load_qids(root / FRESH_V1.relative_to(ROOT))),
    }
    if fresh_v2_path.exists():
        bans["fresh_v2"] = set(load_qids(fresh_v2_path))
    return bans


def known_sets(root: Path = ROOT) -> dict[str, Path]:
    """Every eval set used in s12-s13 (for the --all report)."""
    sets_dir = root / "sets"
    return {
        "smoke3": sets_dir / "smoke3.json",
        "debug8": sets_dir / "debug8.json",
        "val40": sets_dir / "val40.json",
        "hard30": sets_dir / "lme-hard30.json",
        "mini": root / MINI.relative_to(ROOT),
        "pool120": sets_dir / "s08_pool120.json",
        "union61": sets_dir / "m_union61.json",
        "deep_gold_a75": root / DEEP_GOLD.relative_to(ROOT),
        "fresh40": root / FRESH40.relative_to(ROOT),
        "fresh_v1": root / FRESH_V1.relative_to(ROOT),
        **({"fresh_v2": root / FRESH_V2.relative_to(ROOT)} if (root / FRESH_V2.relative_to(ROOT)).exists() else {}),
    }


def overlaps(qids: Iterable[str], bans: dict[str, set[str]] | None = None) -> dict[str, dict[str, list[str]]]:
    """Return {"exact": {ban: [ids]}, "twin": {ban: [ids]}}; empty lists are omitted."""
    bans = bans if bans is not None else ban_sets()
    qids = set(qids)
    exact: dict[str, list[str]] = {}
    twin: dict[str, list[str]] = {}
    for name, ban in bans.items():
        hit = sorted(qids & ban)
        if hit:
            exact[name] = hit
        ban_bases = {base_id(q) for q in ban}
        # a twin is a shared base id that is not already an exact hit
        twin_hit = sorted(q for q in qids if base_id(q) in ban_bases and q not in ban)
        if twin_hit:
            twin[name] = twin_hit
    return {"exact": exact, "twin": twin}


def assert_disjoint(
    qids: Iterable[str],
    label: str,
    bans: dict[str, set[str]] | None = None,
    exclude: Iterable[str] = (),
) -> None:
    """Raise SystemExit when ``qids`` overlaps any ban set (exact or twin). Call before scoring a fresh set.

    ``exclude`` names ban sets to skip: a frozen fresh set is checked against every *other* ban set,
    not against its own ban entry (it would always fail against itself).
    """
    qids = list(qids)
    bans = dict(bans if bans is not None else ban_sets())
    for name in exclude:
        bans.pop(name, None)
    found = overlaps(qids, bans)
    if found["exact"] or found["twin"]:
        detail = {
            kind: {name: len(ids) for name, ids in per.items()} for kind, per in found.items() if per
        }
        logger.error("leak guard: {} is not disjoint from the ban sets: {}", label, detail)
        raise SystemExit(f"leak guard: {label} overlaps {detail}; a fresh-set run is refused")
    logger.info("leak guard: {} ({} qids) is disjoint from {}", label, len(qids), ", ".join(BAN_NAMES))


def require_guard(set_name: str, qids: Iterable[str]) -> None:
    """Every ``fresh*`` set name is guarded before scoring (s13 kept this only in scripts/s13_replay.py)."""
    if set_name.startswith("fresh"):
        retired = [n for n in BAN_NAMES if n.startswith("fresh") and n != "fresh_v2" and set_name.startswith(n)]
        if retired:
            raise SystemExit(f"{set_name!r} uses retired name {retired[0]!r}: retired sets are development data, never 'fresh'")
        if set_name.startswith("fresh_v2"):
            frozen = set(json.loads(FRESH_V2.read_text(encoding="utf-8")))
            stray = sorted(set(qids) - frozen)
            if stray:
                raise SystemExit(f"{set_name!r} carries {len(stray)} qids outside the frozen fresh_v2 selection: {stray[:3]}")
        # Derived names (fresh_v2_s, fresh_v2_noise40, ...) share their family's ban entry with the frozen parent set.
        family = {n for n in BAN_NAMES if set_name.startswith(n)} | {set_name}
        assert_disjoint(qids, set_name, exclude=family)
