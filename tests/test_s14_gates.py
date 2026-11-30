"""s14 run_arm gates (audit r1 #9): dirty tree, held-out ids, fresh guard, quota stop, live-draw check."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

import scripts.s14_replay as rp
from lme import leak_guard as lg
from lme.llm import BudgetExhausted, FakeLLM, Budget
from tests.test_s14_ernie import _pack

PACKS = Path(__file__).resolve().parents[1]


def _args(tmp_path, **over):
    base = dict(
        model_label="NEM", arm="CUR", pack_run=over.get("pack_run") or _pack(tmp_path), set_name="devx", set_status="diagnostic",
        replicate=1, qids=None, fake=False, limit=None,
    )
    return {**base, **over}


class FakeWithBudget(FakeLLM):
    def __init__(self):
        super().__init__()
        self.budget = Budget(100)


@pytest.fixture(autouse=True)
def _root(monkeypatch, tmp_path):
    monkeypatch.setattr(rp, "ROOT", tmp_path)
    monkeypatch.delenv("LME_REPLAY", raising=False)


def test_real_run_refuses_dirty_tracked_tree(monkeypatch, tmp_path):
    monkeypatch.setattr(rp, "_dirty_tracked", lambda: True)
    with pytest.raises(SystemExit, match="tracked files are modified"):
        rp.run_arm(**_args(tmp_path))


def test_real_run_refuses_replay_mode(monkeypatch, tmp_path):
    monkeypatch.setenv("LME_REPLAY", "1")
    with pytest.raises(SystemExit, match="LME_REPLAY"):
        rp.run_arm(**_args(tmp_path))


def test_heldout_qid_refused(monkeypatch, tmp_path):
    held = sorted(lg.ban_sets()["heldout110"])[0]
    pack = _pack(tmp_path)
    row = json.loads((pack / "predictions.jsonl").read_text())
    row["question_id"] = held
    (pack / "predictions.jsonl").write_text(json.dumps(row) + "\n")
    with pytest.raises(SystemExit, match="held-out"):
        rp.run_arm(**_args(tmp_path, pack_run=pack, fake=True))


def test_fresh_name_runs_the_leak_guard(tmp_path):
    pack = _pack(tmp_path)
    pooled = sorted(lg.ban_sets()["pool120"])[0]
    row = json.loads((pack / "predictions.jsonl").read_text())
    row["question_id"] = pooled
    (pack / "predictions.jsonl").write_text(json.dumps(row) + "\n")
    with pytest.raises(SystemExit):
        rp.run_arm(**_args(tmp_path, pack_run=pack, set_name="fresh_x", fake=True))


class Exhausted(FakeLLM):
    def __init__(self):
        super().__init__()
        self.budget = Budget(100)

    def chat(self, *a, **k):
        raise BudgetExhausted("run cap")


def test_budget_exhaustion_writes_quota_stopped_manifest(monkeypatch, tmp_path):
    monkeypatch.setattr(rp, "_make_llm", lambda fake, est, ns: Exhausted())
    with pytest.raises(SystemExit) as exc:
        rp.run_arm(**_args(tmp_path, fake=True))
    assert exc.value.code == 3
    run = next((tmp_path / "results/lme").glob("S14-NEM-CUR*/*"))
    assert json.loads((run / "manifest.json").read_text())["status"] == "quota_stopped"


def test_manifest_records_git_sha_and_cache_hits(monkeypatch, tmp_path):
    monkeypatch.setattr(rp, "_make_llm", lambda fake, est, ns: FakeWithBudget())
    out = rp.run_arm(**_args(tmp_path, fake=True))
    man = json.loads((Path(out["out"]) / "manifest.json").read_text())
    assert man["cache_hits"] == 0 and "git_sha" in man and man["pack_prompts_sha256"]


class RecordingLLM(FakeWithBudget):
    def __init__(self):
        super().__init__()
        self.calls = []

    def chat(self, *a, **k):
        self.calls.append(k)
        return super().chat(*a, **k)


def test_probe_sends_four_requests_with_attempt_cap(monkeypatch, tmp_path):
    llm = RecordingLLM()
    monkeypatch.setattr(rp, "_make_llm", lambda fake, est, ns: llm)
    out = rp.probe(_pack(tmp_path), ["qtest1", "ignored"], fake=True)
    assert len(out["rows"]) == 4 and len(llm.calls) == 4
    assert {c["model"] for c in llm.calls} == {rp.NEM_ID, rp.ERN_ID}
    assert all(c["max_attempts"] == rp.PROBE_MAX_ATTEMPTS for c in llm.calls)


def test_probe_refuses_heldout(tmp_path):
    held = sorted(lg.ban_sets()["heldout110"])[0]
    pack = _pack(tmp_path)
    row = json.loads((pack / "predictions.jsonl").read_text())
    row["question_id"] = held
    (pack / "predictions.jsonl").write_text(json.dumps(row) + "\n")
    with pytest.raises(SystemExit, match="held-out"):
        rp.probe(pack, [held], fake=True)


def test_attempts_cap_stops_a_real_arm(monkeypatch, tmp_path):
    from lme import s14_budget

    class Storm(FakeWithBudget):
        def chat(self, *a, **k):
            self.budget.attempts += 100
            return super().chat(*a, **k)

    monkeypatch.setattr(rp, "_make_llm", lambda fake, est, ns: Storm())
    monkeypatch.setattr(rp, "_dirty_tracked", lambda: False)
    monkeypatch.setattr(s14_budget, "check", lambda *a, **k: {})
    monkeypatch.setattr(s14_budget, "remote_used", lambda: None)
    pack = _pack(tmp_path)
    row = json.loads((pack / "predictions.jsonl").read_text())
    rows = [{**row, "question_id": f"qtest{i}"} for i in range(1, 4)]
    (pack / "predictions.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    text = (pack / "prompts.md").read_text()
    (pack / "prompts.md").write_text(text + "\n".join(f"\n## qtest{i}\n\n<memory>\nm\n</memory>\n" for i in (2, 3)))
    with pytest.raises(SystemExit) as exc:
        rp.run_arm(**_args(tmp_path, pack_run=pack, fake=False))
    assert exc.value.code == 3
    run = next((tmp_path / "results/lme").glob("S14-NEM-CUR*/*"))
    man = json.loads((run / "manifest.json").read_text())
    assert man["status"] == "quota_stopped" and man["stop_reason"] == "attempts_cap"
