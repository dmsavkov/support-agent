"""Frozen REAL m_union61 run pins for s11 (validity audit #1 — never fake siblings)."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class MPin:
    arch: str
    ts: str
    role: str  # deep | light
    overlay: str = "m_union61"

    @property
    def run_rel(self) -> str:
        return f"results/lme/{self.arch}__{self.overlay}/{self.ts}"


# Deep-code A72 + A82; light-code unique losses of others (plan S7).
M_UNION61: list[MPin] = [
    MPin("A72", "20261121_204850", "deep"),
    MPin("A82", "20261122_000607", "deep"),
    MPin("A75", "20261121_224720", "light"),
    MPin("A81", "20261121_225445", "light"),
    MPin("A05", "20261122_014329", "light"),
    MPin("A47", "20261122_014924", "light"),
    MPin("A48", "20261122_015530", "light"),
    MPin("A62", "20261122_020710", "light"),
    MPin("A63", "20261122_021325", "light"),
    MPin("A64", "20261122_022126", "light"),
    MPin("A30", "20261122_022725", "light"),
    MPin("A74", "20261123_004209", "light"),
    MPin("A50", "20261123_031538", "light"),
    MPin("A78", "20261123_032719", "light"),
    MPin("A76", "20261123_051941", "light"),
]

DEEP_ARMS = ("A72", "A82")
