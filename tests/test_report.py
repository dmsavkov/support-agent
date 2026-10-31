"""Report generator invariants on fixtures."""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

from analysis.report import build_report, _load_bundle

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "tests" / "fixtures" / "runs"


def _bundles(arch_ts: list[tuple[str, str]]):
    return [_load_bundle(FIX / a / t) for a, t in arch_ts]


def test_report_byte_identical(tmp_path):
    bundles = _bundles([("A07", "20260101_000007"), ("A01", "20260101_000001"), ("A05", "20260101_000005")])
    out1 = tmp_path / "r1"
    out2 = tmp_path / "r2"
    build_report(root=ROOT, bundles=bundles, baseline_arch="A07", mode="group", out_dir=out1)
    build_report(root=ROOT, bundles=bundles, baseline_arch="A07", mode="group", out_dir=out2)
    # HTML embeds SVGs; matplotlib may still vary. Compare data.json strictly.
    d1 = (out1 / "data.json").read_text()
    d2 = (out2 / "data.json").read_text()
    assert d1 == d2
    assert (out1 / "index.html").exists()


def test_baseline_override_named_in_data(tmp_path):
    bundles = _bundles([("A07", "20260101_000007"), ("A01", "20260101_000001")])
    out = tmp_path / "headline"
    data = build_report(root=ROOT, bundles=bundles, baseline_arch="A01", mode="compare", out_dir=out)
    assert data["baseline"] == "A01"
    assert "A01" in (out / "index.html").read_text()


def test_group_exports_mcnemar_and_holm(tmp_path):
    bundles = _bundles([("A07", "20260101_000007"), ("A01", "20260101_000001"), ("A05", "20260101_000005")])
    out = tmp_path / "holm"
    data = build_report(root=ROOT, bundles=bundles, baseline_arch="A07", mode="group", out_dir=out)
    assert data["comparisons"]
    for _arch, cmp in data["comparisons"].items():
        assert "p" in cmp
        assert "delta_lo" in cmp and "delta_hi" in cmp
        if "PROXY" not in cmp["tags"]:
            assert "p_holm" in cmp
    html = (out / "index.html").read_text()
    assert "Holm" in html
    assert "p (McNemar, Holm)" in html
    # data.json carries CIs / failures used in HTML
    assert data["runs"][0]["lo"] is not None or data["runs"][0]["accuracy"] is not None
    assert "failure_class_counts" in data["runs"][0]


def test_proxy_and_fake_excluded_from_claims(tmp_path):
    bundles = _bundles(
        [
            ("A07", "20260101_000007"),
            ("A02", "20260101_000002"),
            ("A99", "20260101_000099"),
        ]
    )
    out = tmp_path / "mix"
    data = build_report(root=ROOT, bundles=bundles, baseline_arch="A07", mode="group", out_dir=out)
    claim = [r for r in data["runs"] if r["claim_ok"]]
    assert all(r["arch"] != "A02" for r in claim)
    assert all(r["arch"] != "A99" for r in claim)
    assert any(r["arch"] == "A07" for r in claim)
    html = (out / "index.html").read_text()
    assert "Proxy / replay" in html


def test_evrec_mode_excluded_from_claims() -> None:
    from analysis.report import _claim_ok, _is_evrec

    assert _is_evrec({"mode": "proxy", "source_tag": "EVREC"})
    assert _is_evrec({"mode": "real", "source_tag": "EVREC-degraded"})
    assert not _claim_ok({"mode": "proxy", "setting": "s"})
    assert _claim_ok({"mode": "real", "setting": "s", "source_tag": None})


def test_label_notes_excl_present(tmp_path):
    bundles = _bundles([("A07", "20260101_000007")])
    out = tmp_path / "one"
    data = build_report(root=ROOT, bundles=bundles, baseline_arch="A07", mode="run", out_dir=out)
    assert "370a8ff4" in data["label_notes"]
    assert data["runs"][0]["excl_label_notes"]["n"] == 6


def test_correct_abs_abstention_not_in_cards(tmp_path):
    """Correct _abs abstention must not appear as a failure card."""
    from lme.metrics import failure_class

    bundles = _bundles([("A07", "20260101_000007")])
    # Inject a correct ABS abstention into the fixture bundle
    row = {
        "question_id": "f4f1d8a4_abs",
        "question_type": "single-session-user",
        "question": "abs?",
        "gold": "unanswerable",
        "answer": "I don't know",
        "judge_label": True,
        "abstained": True,
        "error": None,
        "evidence_ids": [],
        "reader_context_ids": [],
    }
    assert failure_class(row) is None
    bundles[0]["rows"] = list(bundles[0]["rows"]) + [row]
    out = tmp_path / "abs"
    data = build_report(root=ROOT, bundles=bundles, baseline_arch="A07", mode="run", out_dir=out)
    html = (out / "index.html").read_text()
    assert "f4f1d8a4_abs" not in html
    assert "cards" in data
    assert all(c["question_id"] != "f4f1d8a4_abs" for c in data["cards"])
    # Every HTML card qid is present in data.json with class/recall
    for c in data["cards"]:
        assert c["question_id"] in html
        assert c["arches"]
        assert "failure_class" in c["arches"][0]
        assert "recall_at_k" in c["arches"][0]
    assert json.loads((out / "data.json").read_text())["cards"] == data["cards"]


def test_replay_miss_raises(tmp_path, monkeypatch):
    pytest.importorskip("openai")
    from lme.llm import Budget, OpenRouterLLM, ReplayMiss

    monkeypatch.setenv("LME_REPLAY", "1")
    cache = tmp_path / "cache"
    llm = OpenRouterLLM(
        api_key="sk-test",
        budget=Budget(5),
        temperature=0,
        cache_dir=cache,
        setting="s",
    )
    with pytest.raises(ReplayMiss):
        llm.chat(
            [{"role": "user", "content": "hi"}],
            # Must be a :free id — unpaid gate runs before replay miss.
            model="x:free",
            max_tokens=10,
            role="read",
            temperature=0,
        )


def test_analysis_imports_no_openai():
    import analysis.report as report
    import analysis.registry as registry
    import analysis.stats as stats

    for mod in (report, registry, stats):
        src = Path(mod.__file__).read_text(encoding="utf-8")
        assert "import openai" not in src
        assert "from openai" not in src
        assert "lme.llm" not in src or mod is report  # report must not
    assert "lme.llm" not in Path(report.__file__).read_text(encoding="utf-8")
    assert "lme.runner" not in Path(report.__file__).read_text(encoding="utf-8")
