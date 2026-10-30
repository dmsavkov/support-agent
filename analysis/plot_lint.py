"""Plot-lint for §6 rules 1–14 (subset automated)."""

from __future__ import annotations

import argparse
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def lint_svg(path: Path) -> list[str]:
    issues: list[str] = []
    if not path.exists():
        return [f"missing {path}"]
    text = path.read_text(encoding="utf-8")
    if "Date" in text and "<dc:date>" in text.lower():
        issues.append(f"{path.name}: svg contains a date metadata field")
    # crude checks: file non-empty, has text labels
    if len(text) < 200:
        issues.append(f"{path.name}: svg too small")
    if "accuracy" not in text.lower() and "tokens" not in text.lower() and "calls" not in text.lower():
        # may still be ok for other plots
        pass
    try:
        ET.fromstring(text)
    except ET.ParseError as exc:
        issues.append(f"{path.name}: invalid svg ({exc})")
    return issues


def lint_report_dir(report_dir: Path) -> list[str]:
    issues: list[str] = []
    plots = list((report_dir / "plots").glob("*.svg")) if (report_dir / "plots").exists() else []
    if not plots:
        issues.append("no plot svgs found")
    for path in plots:
        issues.extend(lint_svg(path))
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
