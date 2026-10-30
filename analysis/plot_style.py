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


def unique_arch_colors(arches: list[str]) -> dict[str, str]:
    """Assign distinct palette colours to a labelled set (≤ len(_PALETTE)).

    Prefers each arch's ``ARCH_COLORS`` entry when free; otherwise the next
    unused Okabe–Ito swatch. Collision remaps are **sorted by arch id** so the
    same labelled set always yields the same map regardless of caller order.
    Callers that draw multiple figures must pass one shared map (union of
    labelled arches) so rule 4 holds across plots.
    """
    ordered = sorted(dict.fromkeys(arches))
    if len(ordered) > len(_PALETTE):
        # Keep baseline-ish early ids when truncating: sort already alphabetical.
        ordered = ordered[: len(_PALETTE)]
    used: set[str] = set()
    out: dict[str, str] = {}
    for arch in ordered:
        preferred = arch_color(arch)
        if preferred not in used:
            out[arch] = preferred
            used.add(preferred)
            continue
        for cand in _PALETTE:
            if cand not in used:
                out[arch] = cand
                used.add(cand)
                break
    return out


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
