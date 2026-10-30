"""Frozen matplotlib style, arch colours, and number formatters."""

from __future__ import annotations

import matplotlib as mpl

# Okabe–Ito-ish, colour-blind safe. Index by arch ordinal when unmapped.
_PALETTE = [
    "#000000",
    "#E69F00",
    "#56B4E9",
    "#009E73",
    "#F0E442",
    "#0072B2",
    "#D55E00",
    "#CC79A7",
]

# Stable arch → colour. A01–A46 covered; extras fall back by hash.
# Within any single figure, use ``unique_arch_colors`` so ≤8 labelled
# series never share a fill (palette length == max labelled count).
ARCH_COLORS: dict[str, str] = {
    f"A{i:02d}": _PALETTE[(i - 1) % len(_PALETTE)] for i in range(1, 47)
}
ARCH_COLORS["A01"] = "#0072B2"
ARCH_COLORS["A04"] = "#CC79A7"  # was #000000; free black for A09 / baseline edge
ARCH_COLORS["A07"] = "#009E73"
ARCH_COLORS["A09"] = "#000000"
ARCH_COLORS["A43"] = "#D55E00"

GREY = "#9ca3af"
BASELINE_EDGE = "#111827"


def apply_style() -> None:
    mpl.rcParams.update(
        {
            "figure.dpi": 120,
            "savefig.dpi": 120,
            "font.size": 11,
            "axes.titlesize": 12,
            "axes.labelsize": 11,
            "legend.fontsize": 10,
            "xtick.labelsize": 10,
            "ytick.labelsize": 10,
            "svg.hashsalt": "fixed",
            "axes.spines.top": False,
            "axes.spines.right": False,
        }
    )


def arch_color(arch: str) -> str:
    if arch in ARCH_COLORS:
        return ARCH_COLORS[arch]
    return _PALETTE[sum(ord(c) for c in arch) % len(_PALETTE)]


def stable_arch_colors(arches: list[str]) -> dict[str, str]:
    """Frozen arch→colour map (rule 4). Never remaps — same arch, every report."""
    return {a: arch_color(a) for a in dict.fromkeys(arches)}


def unique_arch_colors(arches: list[str]) -> dict[str, str]:
    """Deprecated alias: prefer ``stable_arch_colors`` for cross-report identity.

    Kept for tests; now identical to ``stable_arch_colors`` (no per-set remap).
    Within-plot collisions are disambiguated by marker shape in ``plots.py``.
    """
    return stable_arch_colors(arches)


_MARKERS = ["o", "s", "^", "D", "v", "P", "X", "*"]


def marker_for_arch(arch: str, arches: list[str]) -> str:
    """Distinct marker among arches that share this arch's colour."""
    color = arch_color(arch)
    same = [a for a in dict.fromkeys(arches) if arch_color(a) == color]
    if arch not in same:
        return "o"
    return _MARKERS[same.index(arch) % len(_MARKERS)]


def fmt_acc(x: float | None) -> str:
    if x is None:
        return "—"
    return f"{100.0 * x:.1f} %"


def fmt_delta_pt(x: float | None) -> str:
    if x is None:
        return "—"
    return f"{100.0 * x:+.1f} pt"


def fmt_p(p: float | None) -> str:
    if p is None:
        return "—"
    if p < 0.001:
        return "<0.001"
    return f"{p:.2f}"


def fmt_tokens(x: float | None) -> str:
    if x is None:
        return "—"
    if x >= 1000:
        return f"{x / 1000:.1f}k"
    return f"{x:.0f}"


def fmt_calls(x: float | None) -> str:
    if x is None:
        return "—"
    return f"{x:.1f}"


def save_svg(fig, path) -> None:
    fig.savefig(path, format="svg", metadata={"Date": None}, bbox_inches="tight")
