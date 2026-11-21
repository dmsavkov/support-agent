#!/usr/bin/env python3
"""Create throwaway planted-bug card copy for mechanics auditor."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from analysis.s10.planted_bugs import plant_mechanics


def main() -> int:
    artifacts = ROOT / "spec/stages/s10-error-analysis/artifacts"
    dest = ROOT / "spec/stages/s10-error-analysis/.planted-mechanics"
    manifest = plant_mechanics(ROOT, artifacts, dest)
    print(json.dumps(manifest, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
