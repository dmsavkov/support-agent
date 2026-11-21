"""Frozen run pins for s10 (plan.md). Do not redraw."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Pin:
    arch: str
    ts: str
    set_name: str  # hard30 | val40 | pool120
    role: str  # baseline | twin | deep | light | sanity | noise


# hard30 full n=30 real runs
HARD30: list[Pin] = [
    Pin("A72", "20261106_100918", "hard30", "baseline"),
    Pin("A72", "20261105_153035", "hard30", "twin"),
    Pin("A62", "20261105_153352", "hard30", "deep"),
    Pin("A63", "20261105_153805", "hard30", "light"),
    Pin("A38", "20261105_154246", "hard30", "light"),
    Pin("A41", "20261105_154631", "hard30", "light"),
    Pin("A64", "20261105_155056", "hard30", "light"),
    Pin("A80", "20261105_155453", "hard30", "light"),
    Pin("A79", "20261105_160149", "hard30", "light"),
    Pin("A75", "20261106_101245", "hard30", "light"),
    Pin("A76", "20261106_101612", "hard30", "light"),
    Pin("A47", "20261106_102151", "hard30", "light"),
    Pin("A77", "20261106_102511", "hard30", "light"),
    Pin("A78", "20261106_103027", "hard30", "light"),
    Pin("A73", "20261106_103556", "hard30", "light"),
    Pin("A59", "20261106_103913", "hard30", "deep"),
    Pin("A01", "20261107_105746", "hard30", "deep"),
    Pin("A02", "20261107_110429", "hard30", "deep"),
    Pin("A03", "20261107_110717", "hard30", "deep"),
    Pin("A04", "20261107_111405", "hard30", "sanity"),
    Pin("A48", "20261107_111629", "hard30", "light"),
    Pin("A50", "20261107_111944", "hard30", "light"),
    Pin("A81", "20261107_113423", "hard30", "light"),
    Pin("A82", "20261107_113702", "hard30", "deep"),
    Pin("A74", "20261107_114548", "hard30", "light"),
    Pin("A61", "20261107_114847", "hard30", "light"),
]

VAL40: list[Pin] = [
    Pin("A72", "20261101_163235", "val40", "baseline"),
    Pin("A72", "20261105_133045", "val40", "noise"),
    Pin("A72", "20261105_134602", "val40", "noise"),
]

POOL120: list[Pin] = [
    Pin("A72", "20261105_131455", "pool120", "baseline"),
]

PINS: list[Pin] = HARD30 + VAL40 + POOL120

BASELINE_A72_HARD30 = "results/lme/A72/20261106_100918"
EXPECTED_DATA_SHA256 = "d6f21ea9d60a0d56f34a05b609c79c88a451d2ae03597821ea3d5a9678c3a442"
HARD30_HASH = "19457d1e27a623c6"
SPOTCHECK_ARMS = ("A02", "A82", "A01", "A03", "A62", "A59", "A75", "A63")
DEEP_ARMS_HARD30 = ("A72", "A02", "A82", "A01")
