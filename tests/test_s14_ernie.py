"""s14 Ernie rules: no fallbacks, served-model check, paid calls refused (A7, A14, plant 4)."""

from __future__ import annotations

import dataclasses
import json
from pathlib import Path

import pytest

from lme.config import load_run_config
from lme.llm import FakeLLM, LLMCallError, Budget, OpenRouterLLM
from lme.s14_log import enter_s14_mode

ROOT = Path(__file__).resolve().parents[1]


def _pack(tmp_path: Path) -> Path:
    from lme.prompts import SYSTEM_READER_V1

    d = tmp_path / "pack"
    d.mkdir()
    (d / "prompts.md").write_text(
        "# Reader prompts\n\nSystem prompt:\n" + SYSTEM_READER_V1 + "\n\n## qtest1\n\n<memory>\nsession text\n</memory>\n",
        encoding="utf-8",
    )
    row = {"question_id": "qtest1", "question": "q?", "question_date": "2024/01/01", "question_type": "single-session-user", "gold": "x", "setting": "s", "gold_pack_status": "ALL"}
    (d / "predictions.jsonl").write_text(json.dumps(row) + "\n", encoding="utf-8")
    return d


class ServedAs(FakeLLM):
    def __init__(self, served: str):
        super().__init__()
        self.served = served
        self.budget = Budget(100)

    def chat(self, *a, **k):
        res = super().chat(*a, **k)
        return dataclasses.replace(res, model=self.served) if k.get("role") == "read" else res


def _run(monkeypatch, tmp_path, served, label="ERN"):
    import scripts.s14_replay as rp

    monkeypatch.setattr(rp, "_make_llm", lambda fake, est, ns: ServedAs(served))
    monkeypatch.setattr(rp, "ROOT", tmp_path)
    return rp.run_arm(
        model_label=label, arm="CUR", pack_run=_pack(tmp_path), set_name="devx", set_status="diagnostic",
        replicate=1, qids=None, fake=True, limit=None,
    )


def test_ern_and_nem_arch_have_no_fallbacks():
    for arch in ("S14-READ-ERN", "S14-READ-NEM"):
        cfg = load_run_config(ROOT, arch)
        assert cfg["reader"]["fallbacks"] == [] and cfg["writer"]["fallbacks"] == []
    assert load_run_config(ROOT, "S14-READ-ERN")["reader"]["model"].startswith("baidu/ernie-5.5-flash-preview")


def test_ern_row_served_by_another_model_is_invalid(monkeypatch, tmp_path):
    with pytest.raises(SystemExit) as exc:
        _run(monkeypatch, tmp_path, "nvidia/nemotron-3.5-super-vl:free")
    assert exc.value.code == 2
    run = next((tmp_path / "results/lme").glob("S14-ERN-CUR*/*"))
    assert json.loads((run / "manifest.json").read_text())["status"] == "INVALID_MODEL"
    assert (run / "predictions.jsonl").read_text() == ""


def test_ern_row_served_by_ernie_is_accepted(monkeypatch, tmp_path):
    out = _run(monkeypatch, tmp_path, "baidu/ernie-5.5-flash-preview-20260101:free")
    assert out["metrics"]["status"] == "success" and out["metrics"]["n"] == 1
    assert out["rows"][0]["served_model"].startswith("baidu/ernie-5.5-flash-preview")


def test_nem_label_does_not_require_ernie_stem(monkeypatch, tmp_path):
    assert _run(monkeypatch, tmp_path, "nvidia/nemotron-3.5-super-vl:free", label="NEM")["metrics"]["n"] == 1


def test_paid_flag_refuses_the_s14_runner(monkeypatch):
    monkeypatch.setenv("LME_ALLOW_PAID", "1")
    with pytest.raises(SystemExit):
        enter_s14_mode()


def test_client_refuses_paid_in_s14_mode(monkeypatch, tmp_path):
    monkeypatch.setenv("LME_S14", "1")
    monkeypatch.setenv("LME_ALLOW_PAID", "1")
    with pytest.raises(LLMCallError):
        OpenRouterLLM(api_key="x", budget=Budget(5), temperature=0.0, cache_dir=tmp_path, setting="s")


def test_replay_env_refuses_a_real_run(monkeypatch, tmp_path):
    import scripts.s14_replay as rp

    monkeypatch.setenv("LME_REPLAY", "1")
    with pytest.raises(SystemExit, match="LME_REPLAY"):
        rp.run_arm(
            model_label="NEM", arm="CUR", pack_run=_pack(tmp_path), set_name="devx", set_status="diagnostic",
            replicate=1, qids=None, fake=False, limit=None,
        )
