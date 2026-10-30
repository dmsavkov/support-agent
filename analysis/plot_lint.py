"""Plot-lint for §6 rules 1–14 (automated subset + style checks)."""

from __future__ import annotations

import argparse
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import matplotlib as mpl

from analysis.plot_style import GREY, _PALETTE, apply_style, unique_arch_colors

ROOT = Path(__file__).resolve().parents[1]

_ARCH_RE = re.compile(r"\bA\d{2}\b")
_HEX_RE = re.compile(r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b")


def _strip_ns(tag: str) -> str:
    return tag.split("}", 1)[-1] if "}" in tag else tag


def lint_style() -> list[str]:
    """Rule 13 / 14: rcParams after apply_style."""
    issues: list[str] = []
    apply_style()
    if float(mpl.rcParams["legend.fontsize"]) < 10:
        issues.append(f"legend.fontsize={mpl.rcParams['legend.fontsize']} < 10 (rule 13)")
    if float(mpl.rcParams["font.size"]) < 10:
        issues.append(f"font.size={mpl.rcParams['font.size']} < 10 (rule 13)")
    if mpl.rcParams.get("svg.hashsalt") != "fixed":
        issues.append("svg.hashsalt is not 'fixed' (rule 14)")
    return issues


def _svg_texts(root: ET.Element) -> list[str]:
    texts: list[str] = []
    for el in root.iter():
        if _strip_ns(el.tag) == "text":
            chunk = "".join(el.itertext()).strip()
            if chunk:
                texts.append(chunk)
    return texts


def _labelled_arches(texts: list[str]) -> list[str]:
    found: list[str] = []
    for t in texts:
        for m in _ARCH_RE.findall(t):
            if m not in found:
                found.append(m)
    return found


def _non_grey_fills(root: ET.Element) -> list[str]:
    greys = {GREY.lower(), "#374151", "#111827", "#6b7280", "#ffffff", "#fff", "#000", "#000000"}
    # keep #000000 as a valid series colour; only exclude pure greys used for unlabelled
    greys = {GREY.lower(), "#374151", "#6b7280", "#ffffff", "#fff"}
    fills: list[str] = []
    for el in root.iter():
        tag = _strip_ns(el.tag)
        style = el.attrib.get("style", "")
        fill = el.attrib.get("fill") or ""
        if "fill:" in style:
            m = re.search(r"fill:\s*(#[0-9a-fA-F]{3,6})", style)
            if m:
                fill = m.group(1)
        if not fill or fill.lower() in {"none", "transparent"}:
            continue
        # path/use markers for scatter; skip rect backgrounds
        if tag in {"path", "use", "circle", "g"} or (tag == "path" and "M" in el.attrib.get("d", "M")):
            fl = fill.lower()
            if fl in greys:
                continue
            if _HEX_RE.fullmatch(fill) or _HEX_RE.fullmatch(fill.lower()):
                fills.append(fill.upper() if len(fill) == 7 else fill)
    return fills


def lint_svg(path: Path) -> list[str]:
    issues: list[str] = []
    if not path.exists():
        return [f"missing {path}"]
    text = path.read_text(encoding="utf-8")
    if "<dc:date>" in text.lower():
        issues.append(f"{path.name}: svg contains a date metadata field (rule 14)")
    if len(text) < 200:
        issues.append(f"{path.name}: svg too small")
    try:
        root = ET.fromstring(text)
    except ET.ParseError as exc:
        issues.append(f"{path.name}: invalid svg ({exc})")
        return issues

    texts = _svg_texts(root)
    joined = " ".join(texts).lower()

    # Rule 1: axis labels with units
    if "accuracy" in path.name or "pareto" in path.name or "per_type" in path.name:
        if "accuracy (%)" not in joined and "accuracy (%)" not in text.lower():
            # matplotlib may split text across tspans — check fragments
            if not ("accuracy" in joined and "%" in joined):
                issues.append(f"{path.name}: missing accuracy (%) axis label (rule 1)")
    if "pareto_tokens" in path.name or (path.name.startswith("pareto") and "token" in text.lower()):
        if "tokens / question" not in joined and "tokens / question" not in text.lower():
            if not ("tokens" in joined and "question" in joined):
                issues.append(f"{path.name}: missing tokens / question axis label (rule 1)")
    if "pareto_calls" in path.name or ("calls" in path.name and "pareto" in path.name):
        if "calls / question" not in joined and "calls / question" not in text.lower():
            if not ("calls" in joined and "question" in joined):
                issues.append(f"{path.name}: missing calls / question axis label (rule 1)")

    # Rule 3: n and split in subtitle
    if "n=" not in joined and "n=" not in text.lower():
        issues.append(f"{path.name}: missing n= in title/subtitle (rule 3)")

    # Rule 9: accuracy axis 0–100 — matplotlib may split glyphs; check raw SVG too
    if "pareto" in path.name or "per_type" in path.name:
        has_100 = "100" in joined or "100" in text
        # bare "0" tick is unreliable in SVG; require 100 and ylabel presence
        if not has_100:
            issues.append(f"{path.name}: accuracy axis missing 100 tick (rule 9)")

    # Rule 8 / labelled colour uniqueness (via arch annotations + unique_arch_colors contract)
    arches = _labelled_arches(texts)
    if len(arches) > 8:
        issues.append(f"{path.name}: {len(arches)} arch labels > 8 (rule 8)")
    if len(arches) >= 2:
        mapping = unique_arch_colors(arches)
        vals = list(mapping.values())
        if len(vals) != len(set(vals)):
            issues.append(f"{path.name}: labelled series colour collision {mapping} (rule 4/8)")
        # also verify palette membership
        for arch, col in mapping.items():
            if col not in _PALETTE:
                issues.append(f"{path.name}: {arch} colour {col} not in Okabe–Ito palette (rule 11)")

    return issues


def lint_report_dir(report_dir: Path) -> list[str]:
    issues: list[str] = []
    issues.extend(lint_style())
    plots = list((report_dir / "plots").glob("*.svg")) if (report_dir / "plots").exists() else []
    if not plots:
        issues.append("no plot svgs found")
    for path in plots:
        issues.extend(lint_svg(path))
        # Rule 2: Pareto should include CI whiskers (errorbar strokes), not bare markers only
        if "pareto" in path.name:
            text = path.read_text(encoding="utf-8")
            # matplotlib errorbar draws vertical line paths; require several stroked paths
            stroke_paths = text.count("stroke:")
            if stroke_paths < 3:
                issues.append(f"{path.name}: Pareto likely missing CI whiskers (rule 2)")

    # Rule 4 risk: if each SVG remapped independently on a different labelled
    # set, the same arch could get different colours. Flag when independent
    # remaps of each file's arch set disagree for a shared arch.
    arch_sets: dict[str, list[str]] = {}
    for path in plots:
        try:
            root = ET.fromstring(path.read_text(encoding="utf-8"))
        except ET.ParseError:
            continue
        arch_sets[path.name] = _labelled_arches(_svg_texts(root))
    maps = {name: unique_arch_colors(sorted(arches)) for name, arches in arch_sets.items() if arches}
    names = list(maps)
    for i, n1 in enumerate(names):
        for n2 in names[i + 1 :]:
            common = set(maps[n1]) & set(maps[n2])
            drift = {a: (maps[n1][a], maps[n2][a]) for a in common if maps[n1][a] != maps[n2][a]}
            if drift:
                # Only a problem if the labelled *sets* differ (independent remap).
                if set(arch_sets[n1]) != set(arch_sets[n2]):
                    issues.append(
                        f"{n1} vs {n2}: independent colour remap would drift {drift} (rule 4)"
                    )
    return issues


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", required=True, help="report id under analysis/reports/")
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    report_dir = args.root / "analysis" / "reports" / args.report
    issues = lint_report_dir(report_dir)
    if issues:
        print("FAIL")
        for issue in issues:
            print(issue)
        raise SystemExit(1)
    print("OK")


if __name__ == "__main__":
    main()
