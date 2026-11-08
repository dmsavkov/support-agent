"""P2: manifest git_dirty is the value captured at start."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from lme import runner as runner_mod

ROOT = Path(__file__).resolve().parents[1]


def test_manifest_git_dirty_uses_start_snapshot(monkeypatch: pytest.MonkeyPatch) -> None:
    smoke = json.loads((ROOT / "sets" / "smoke3.json").read_text(encoding="utf-8"))
    calls = {"n": 0}

    def fake_dirty(_root: Path) -> bool:
        calls["n"] += 1
        # Start snapshot is clean; any later check would look dirty.
        return calls["n"] > 1

    monkeypatch.setattr(runner_mod, "_git_dirty", fake_dirty)
    out = runner_mod.execute(ROOT, "A72", "fake", question_ids=smoke[:1])
    manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    assert (out / "predictions.jsonl").is_file()
    assert manifest["git_dirty"] is False
    assert calls["n"] == 1
