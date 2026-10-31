"""Pareto and per-type plots for the report."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from analysis.plot_style import (
    BASELINE_EDGE,
    GREY,
    apply_style,
    marker_for_arch,
    save_svg,
    stable_arch_colors,
)


def _frontier(xs: list[float], ys: list[float]) -> list[tuple[float, float]]:
    pairs = sorted(zip(xs, ys, strict=True), key=lambda p: (p[0], -p[1]))
    out: list[tuple[float, float]] = []
    best_y = -1.0
    for x, y in pairs:
        if y > best_y:
            out.append((x, y))
            best_y = y
    return out


LABEL_PT = 10


def _place_labels(ax, anchors: list[tuple[str, float, float]]) -> None:
    """Annotate points, stacking labels upward when boxes would collide.

    Identical (x, y) points (e.g. every run at 2.0 calls/q, 62.5 %) otherwise
    print on top of each other ("A0705"). Deterministic: anchors sorted.
    """
    ax.figure.canvas.draw()
    px_per_pt = ax.figure.dpi / 72.0
    placed: list[tuple[float, float, float, float]] = []
    for arch, x, y in sorted(anchors, key=lambda a: (a[1], a[2], a[0])):
        dx, dy = 5.0, 4.0
        bx, by = ax.transData.transform((x, y))
        w = 0.62 * LABEL_PT * len(arch) * px_per_pt
        h = LABEL_PT * px_per_pt
        while True:
            left, bottom = bx + dx * px_per_pt, by + dy * px_per_pt
            box = (left, bottom, left + w, bottom + h)
            if not any(box[0] < p[2] and p[0] < box[2] and box[1] < p[3] and p[1] < box[3] for p in placed):
                break
            dy += LABEL_PT + 2
        placed.append(box)
        ax.annotate(arch, (x, y), textcoords="offset points", xytext=(dx, dy), fontsize=LABEL_PT)


def has_spread(values: list[float | None]) -> bool:
    """False when every value is equal; a Pareto axis with one x value is a flat line."""
    present = {round(float(v), 6) for v in values if v is not None}
    return len(present) >= 2


def measured_frontier_arches(points: list[dict], *, x_key: str = "tokens_q") -> list[str]:
    """Arches on the measured-only Pareto frontier (empty if none measured)."""
    measured = [
        p
        for p in points
        if p.get("tokens_source") == "measured"
        and p.get(x_key) is not None
        and p.get("acc") is not None
    ]
    if not measured:
        return []
    xs = [float(p[x_key]) for p in measured]
    ys = [100.0 * float(p["acc"]) for p in measured]
    front = set(_frontier(xs, ys))
    out = []
    for p in measured:
        pt = (float(p[x_key]), 100.0 * float(p["acc"]))
        if pt in front:
            out.append(p["arch"])
    return out


def pareto(
    points: list[dict],
    *,
    out: Path,
    baseline: str | None,
    x_key: str = "tokens_q",
    title: str,
    subtitle: str,
    estimated_marker: bool = True,
    colors: dict[str, str] | None = None,
) -> Path:
    """points: {arch, acc, lo?, hi?, tokens_q|calls_q, tokens_source, labelled}"""
    apply_style()
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    labelled = [p for p in points if p.get("labelled", True)][:8]
    labelled_arches = [p["arch"] for p in labelled]
    if baseline and baseline not in labelled_arches:
        labelled_arches = [baseline] + labelled_arches
    color_map = colors if colors is not None else stable_arch_colors(labelled_arches)
    xs_all, ys_all = [], []
    anchors: list[tuple[str, float, float]] = []
    for p in points:
        x = p.get(x_key)
        y = p.get("acc")
        if x is None or y is None:
            continue
        xs_all.append(float(x))
        ys_all.append(100.0 * float(y))
        arch = p["arch"]
        is_lab = p in labelled or arch == baseline
        color = color_map.get(arch, GREY) if is_lab else GREY
        # Estimated always diamond when estimated_marker; else shape disambiguates colour collisions
        if estimated_marker and p.get("tokens_source") == "estimated":
            marker = "D"
        else:
            marker = marker_for_arch(arch, labelled_arches) if is_lab else "o"
        edge = BASELINE_EDGE if arch == baseline else color
        lw = 1.8 if arch == baseline else 0.8
        y_pct = 100.0 * float(y)
        lo = p.get("lo")
        hi = p.get("hi")
        if lo is not None and hi is not None:
            yerr = np.array([[y_pct - 100.0 * float(lo)], [100.0 * float(hi) - y_pct]])
            ax.errorbar(
                [x],
                [y_pct],
                yerr=yerr,
                fmt=marker,
                color=color,
                ecolor=color,
                elinewidth=1.0,
                capsize=3,
                markersize=7,
                markeredgecolor=edge,
                markeredgewidth=lw,
                zorder=3 if arch == baseline else 2,
                label=arch if is_lab else None,
            )
        else:
            ax.scatter(
                [x],
                [y_pct],
                c=[color],
                edgecolors=edge,
                linewidths=lw,
                marker=marker,
                s=55,
                zorder=3 if arch == baseline else 2,
                label=arch if is_lab else None,
            )
        if is_lab:
            anchors.append((arch, float(x), y_pct))
    # Measured-only frontier (brief: estimated points do not define the winner frontier)
    measured_pts = [
        p
        for p in points
        if p.get("tokens_source") == "measured"
        and p.get(x_key) is not None
        and p.get("acc") is not None
    ]
    caption_extra = ""
    if len(measured_pts) >= 2:
        xs_m = [float(p[x_key]) for p in measured_pts]
        ys_m = [100.0 * float(p["acc"]) for p in measured_pts]
        front = _frontier(xs_m, ys_m)
        if front:
            fx, fy = zip(*front, strict=True)
            ax.step(fx, fy, where="post", color="#374151", linewidth=1.0, zorder=1)
    elif any(p.get("tokens_source") == "estimated" for p in points):
        caption_extra = " · frontier omitted (ESTIMATED only; not used for winners)"
    ax.set_xlabel("tokens / question" if x_key.startswith("tokens") else "calls / question")
    ax.set_ylabel("accuracy (%)")
    ax.set_ylim(0, 100)
    if xs_all and max(xs_all) / max(min(xs_all), 1e-9) > 10:
        ax.set_xscale("log")
    _place_labels(ax, anchors)
    # pad keeps the title clear of the subtitle drawn at axes y=1.02
    ax.set_title(title, pad=22)
    ax.text(
        0.0,
        1.02,
        subtitle + caption_extra,
        transform=ax.transAxes,
        fontsize=10,
        color="#6b7280",
    )
    handles, labels = ax.get_legend_handles_labels()
    if handles:
        ax.legend(frameon=False, loc="center left", bbox_to_anchor=(1.02, 0.5), fontsize=10)
    out.parent.mkdir(parents=True, exist_ok=True)
    save_svg(fig, out)
    plt.close(fig)
    return out


def per_type_dots(
    series: list[dict],
    *,
    out: Path,
    types: list[str],
    title: str,
    subtitle: str,
    colors: dict[str, str] | None = None,
) -> Path:
    """series: {arch, values: {type: (acc, lo, hi)}}"""
    apply_style()
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    n_arch = len(series)
    width = 0.8 / max(n_arch, 1)
    x = np.arange(len(types))
    arches = [s["arch"] for s in series]
    color_map = colors if colors is not None else stable_arch_colors(arches)
    for i, s in enumerate(series):
        arch = s["arch"]
        color = color_map.get(arch, GREY)
        marker = marker_for_arch(arch, arches)
        offsets = x - 0.4 + width / 2 + i * width
        means, los, his = [], [], []
        for t in types:
            acc, lo, hi = s["values"].get(t, (None, None, None))
            means.append(None if acc is None else 100 * acc)
            los.append(None if lo is None else 100 * lo)
            his.append(None if hi is None else 100 * hi)
        y = [m if m is not None else float("nan") for m in means]
        yerr = [
            (
                (m - lo) if m is not None and lo is not None else 0,
                (hi - m) if m is not None and hi is not None else 0,
            )
            for m, lo, hi in zip(means, los, his, strict=True)
        ]
        yerr_arr = np.array([[e[0] for e in yerr], [e[1] for e in yerr]])
        ax.errorbar(
            offsets,
            y,
            yerr=yerr_arr,
            fmt=marker,
            color=color,
            ecolor=color,
            label=arch,
            markersize=5,
            capsize=2,
        )
    ax.set_xticks(x)
    ax.set_xticklabels([t.replace("-", "-\n") for t in types], fontsize=10)
    ax.set_ylabel("accuracy (%)")
    ax.set_ylim(0, 100)
    ax.set_xlabel("question type")
    ax.set_title(title, pad=22)
    ax.text(0.0, 1.02, subtitle, transform=ax.transAxes, fontsize=10, color="#6b7280")
    ax.legend(frameon=False, loc="center left", bbox_to_anchor=(1.02, 0.5), fontsize=10)
    out.parent.mkdir(parents=True, exist_ok=True)
    save_svg(fig, out)
    plt.close(fig)
    return out
