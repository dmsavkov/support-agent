#!/usr/bin/env python3
"""Report unparseable write-cache entries under cache/llm/<setting>/v2/write."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_JSON = re.compile(r"(\{.*\}|\[.*\])", re.DOTALL)


def parseable(text: str) -> bool:
    text = (text or "").strip()
    try:
        json.loads(text)
        return True
    except json.JSONDecodeError:
        match = _JSON.search(text)
        if not match:
            return False
        try:
            json.loads(match.group(1))
            return True
        except json.JSONDecodeError:
            return False


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--setting", default="s")
    args = parser.parse_args()
    folder = args.root / "cache" / "llm" / args.setting / "v2" / "write"
    bad = []
    total = 0
    if folder.exists():
        for path in folder.glob("*.json"):
            total += 1
            data = json.loads(path.read_text())
            if data.get("finish_reason") == "length" or not parseable(data.get("text") or ""):
                bad.append(str(path))
    print(f"setting={args.setting} files={total} unparseable_or_truncated={len(bad)}")
    for path in bad[:20]:
        print(path)
    raise SystemExit(1 if bad else 0)


if __name__ == "__main__":
    main()
