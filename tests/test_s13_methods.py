"""s13 E2/D2: pack splitting, compose isolation, call counts, saved-data-only (planted-bug tests)."""

from __future__ import annotations

import importlib.util
import json
import shutil
import sys
from pathlib import Path

import pytest

from lme.s13_methods import (
    Session,
    compose_messages,
    extract_one_messages,
    notes_block,
    split_sessions,
)

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("s13_replay", ROOT / "scripts/s13_replay.py")
replay = importlib.util.module_from_spec(spec)
sys.modules["s13_replay"] = replay
spec.loader.exec_module(replay)

PACK = "[id=s1 | 2023-01-01 (Sun)]\nUser: I bought SENTINEL-A\n[id=s2 | 2023-01-02 (Mon)]\nUser: hello\n"


def test_split_roundtrip_and_ids():
    ss = split_sessions(PACK)
    assert [s.sid for s in ss] == ["s1", "s2"]
    assert "".join(s.text for s in ss) == PACK


def test_split_rejects_headerless_pack():
    with pytest.raises(ValueError):
        split_sessions("no header here")


def test_extract_one_sees_only_its_session():
    s1, s2 = split_sessions(PACK)
    user = extract_one_messages(s1, "q?", "2023-02-01")[-1]["content"]
    assert "SENTINEL-A" in user and "hello" not in user


def test_compose_never_sees_raw_pack():
    user = compose_messages("[id=s1 | d]\nfact", "q?", "2023-02-01")[-1]["content"]
    assert "fact" in user and "SENTINEL-A" not in user


def test_notes_block_drops_none():
    s1, s2 = split_sessions(PACK)
    assert "s2" not in notes_block([(s1, "bought X"), (s2, "NONE.")])
    assert "no relevant notes" in notes_block([(s1, "NONE"), (s2, "")])


@pytest.fixture(autouse=True)
def _tmp_out(monkeypatch, tmp_path):
    def out_dir(arm, set_name, ts):
        d = tmp_path / f"S13-{arm}__{set_name}" / ts
        d.mkdir(parents=True, exist_ok=True)
        return d

    monkeypatch.setattr(replay, "_out_dir", out_dir)


class _RecordingFake(replay.FakeLLM):
    """FakeLLM that counts each call in budget.real_calls so per-qid caps are testable."""

    log: list[tuple[str, str]] = []

    def chat(self, messages, **kw):
        type(self).log.append((kw["role"], messages[-1]["content"]))
        self.budget.real_calls += 1
        return super().chat(messages, **kw)


@pytest.mark.parametrize("arm,expected_reads", [("E2", 2), ("D2", 11)])
def test_call_counts_and_saved_data_only(monkeypatch, arm, expected_reads):
    monkeypatch.setattr(replay, "FakeLLM", _RecordingFake)
    _RecordingFake.log = []
    items = replay._load_set("deep_gold_a75")[:1]
    res = replay.run_arm(arm, "deep_gold_a75", items, fake=True, dry_run=False, limit=None)
    try:
        reads = [m for r, m in _RecordingFake.log if r in ("read", "extract")]
        assert len(reads) == expected_reads
        assert [r for r, _ in _RecordingFake.log].count("extract") == expected_reads - 1  # extraction never uses role=read
        row = res["rows"][0]
        assert row["n_extract_calls"] == expected_reads - 1
        assert "notes" in row
        # compose call's memory is exactly the extracted notes, never the raw pack
        compose_memory = reads[-1].split("<memory>\n")[1].split("\n</memory>")[0]
        assert compose_memory == row["notes"]
        calls = [json.loads(x) for x in (Path(res["out"]) / "calls.jsonl").read_text().splitlines()]
        assert all(c["retrieve"] is False for c in calls)
        assert {c["role"] for c in calls} <= {"read", "extract", "judge"}
    finally:
        shutil.rmtree(res["out"], ignore_errors=True)  # already under tmp_path


def test_d2_per_qid_cap_trips(monkeypatch):
    class Over(_RecordingFake):
        def chat(self, messages, **kw):
            self.budget.real_calls += 3  # planted bug: each call bills 4 requests
            return super().chat(messages, **kw)

    monkeypatch.setattr(replay, "FakeLLM", Over)
    items = replay._load_set("deep_gold_a75")[:1]
    with pytest.raises(SystemExit):
        replay.run_arm("D2", "deep_gold_a75", items, fake=True, dry_run=False, limit=None)


def test_deep_gold_set_is_subset_of_a75_non_abs():
    ids = json.loads((ROOT / "spec/stages/s13-reader-robustness/artifacts/deep_gold_a75.json").read_text())["items"]
    assert ids and not any(q.endswith("_abs") for q in ids)
    held = set(json.load(open(ROOT / "sets/confirm150.json"))) - set(json.load(open(ROOT / "sets/val40.json")))
    assert not set(ids) & held


def test_truncated_extraction_is_kept_not_retried(monkeypatch, tmp_path):
    """role=extract must return a length-truncated body after ONE request (audit r3 #2)."""
    from types import SimpleNamespace

    from lme.llm import Budget, OpenRouterLLM

    llm = OpenRouterLLM(api_key="x", budget=Budget(5), temperature=0.0, cache_dir=tmp_path, setting="s")
    calls = []

    def fake_create(self, model, messages, max_tokens, temperature, **kw):
        calls.append(1)
        msg = SimpleNamespace(content="[id=s1 | d] long note cut off", reasoning=None)
        return SimpleNamespace(
            choices=[SimpleNamespace(message=msg, finish_reason="length")],
            model=model,
            usage=SimpleNamespace(prompt_tokens=10, completion_tokens=600),
        )

    monkeypatch.setattr(OpenRouterLLM, "_create", fake_create)
    res = replay._chat(llm, [{"role": "user", "content": "x"}], "t", 600, role="extract")
    assert len(calls) == 1 and res.finish_reason == "length"
    assert llm.budget.real_calls == 1
