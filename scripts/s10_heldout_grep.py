#!/usr/bin/env python3
"""Exact held-out id check on stage outputs (avoids _abs substring false positives)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def held_out() -> set[str]:
    confirm = set(json.loads((ROOT / "sets/confirm150.json").read_text(encoding="utf-8")))
    val40 = set(json.loads((ROOT / "sets/val40.json").read_text(encoding="utf-8")))
    return confirm - val40


def main() -> int:
    hold = held_out()
    stage = ROOT / "spec/stages/s10-error-analysis"
    hits: list[str] = []
    for path in stage.rglob("*"):
        if not path.is_file():
            continue
        if path.suffix not in {".json", ".jsonl", ".md"}:
            continue
        if any(part.startswith(".planted") or part.startswith(".cards-") for part in path.parts):
            continue
        if path.name.endswith(".gitkeep"):
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except Exception:
            continue
        # Exact JSON string match: "ID"
        for hid in hold:
            needle = f'"{hid}"'
            if needle in text:
                hits.append(f"{path.relative_to(ROOT)}: {hid}")
    report = {"n_hits": len(hits), "hits": hits[:50]}
    out = stage / "checks/heldout-grep.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 1 if hits else 0


if __name__ == "__main__":
    raise SystemExit(main())
