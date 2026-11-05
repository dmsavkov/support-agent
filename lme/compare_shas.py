"""Warn when compared runs were produced on different commits."""

from __future__ import annotations

from pathlib import Path


def warn_sha_mismatch(manifests: list[dict], *, label: str = "runs") -> list[str]:
    """Return warning strings when git_sha values differ across manifests."""
    shas = sorted({str(m.get("git_sha") or "") for m in manifests if m})
    shas = [s for s in shas if s]
    if len(shas) <= 1:
        return []
    return [
        f"{label}: compared runs span multiple git_sha values: {', '.join(shas)}. "
        "Do not treat accuracy deltas as same-commit noise."
    ]


def load_manifest(path: Path) -> dict:
    import json

    return json.loads(path.read_text(encoding="utf-8"))
