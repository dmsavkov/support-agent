"""Read run folders under results/lme/<arch>/<timestamp>/."""

from __future__ import annotations

import json
from pathlib import Path


def list_run_dirs(root: Path) -> list[Path]:
    base = root / "results" / "lme"
    if not base.exists():
        return []
    found = [path.parent for path in base.glob("*/*/manifest.json")]
    return sorted(found)


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def read_jsonl(path: Path) -> list[dict]:
    rows = []
    if not path.exists():
        return rows
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def load_run(path: Path) -> dict:
    manifest = read_json(path / "manifest.json")
    metrics_path = path / "metrics.json"
    metrics = read_json(metrics_path) if metrics_path.exists() else {}
    return {
        "dir": str(path),
        "arch": path.parent.name,
        "timestamp": path.name,
        "manifest": manifest,
        "metrics": metrics,
        "rows": read_jsonl(path / "predictions.jsonl"),
    }


def find_fake_success(root: Path, arch: str) -> Path | None:
    for path in list_run_dirs(root):
        if path.parent.name != arch:
            continue
        manifest = read_json(path / "manifest.json")
        if manifest.get("mode") == "fake" and manifest.get("status") == "success":
            return path
    return None
