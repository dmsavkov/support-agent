"""s14 0-call pack builder (A8): NoLLM equals saved pack; any chat call raises; oracle-at-k holds its contract."""

from __future__ import annotations

from pathlib import Path

import pytest

from analysis.s10.prompts_extract import load_memories
from lme.pipeline import run_pipeline
from lme.s14_packs import (
    NoLLM,
    NoLLMCalled,
    build_method_pack,
    expand_pack,
    load_pairs,
    methods_for,
    noise_pack,
    noise_random_pack,
    oracle_at_k,
    sweep_pack,
)

ROOT = Path(__file__).resolve().parents[1]
SAVED = ROOT / "results/lme/A72/20261105_131455"
pytestmark = pytest.mark.skipif(
    not (ROOT / "data/longmemeval_s_cleaned.json").exists() or not SAVED.exists(), reason="needs the S data file and the saved A72 run"
)


@pytest.fixture(scope="module")
def packs():
    saved = load_memories(SAVED)
    qids = list(saved)[:3]
    cfg, methods = methods_for(ROOT, "S14-PACK-A72-S")
    out = [build_method_pack(cfg, methods, r, p, g) for r, p, g in load_pairs(ROOT, cfg, qids)]
    return saved, out


def test_nollm_pack_equals_saved_pack(packs):
    saved, built = packs
    assert len(built) == 3
    for p in built:
        assert p.memory_text == saved[p.qid]


def test_any_chat_call_raises():
    with pytest.raises(NoLLMCalled):
        NoLLM().chat([], model="m", max_tokens=1, role="read")


def test_arch_that_needs_an_llm_cannot_be_pack_built():
    cfg, methods = methods_for(ROOT, "S14-PACK-A72-S")
    rows = load_pairs(ROOT, cfg, list(load_memories(SAVED))[:1])
    _row, public, gold = rows[0]
    with pytest.raises(NoLLMCalled):
        run_pipeline(NoLLM(), public, gold, {**methods, "compact": True}, reader_model="r", write_model="w", max_tokens=10, temperature=0)


def test_oracle_pack_holds_every_gold_session_and_method_k(packs):
    _saved, built = packs
    for p in built:
        o = oracle_at_k(p)
        if p.qid.endswith("_abs"):
            assert o["oracle_kind"] == "method_pack" and o["memory_text"] == p.memory_text
            continue
        assert set(p.gold.answer_session_ids) <= set(o["oracle_pack_ids"])
        assert len(o["oracle_pack_ids"]) >= len(p.session_ids_remapped)
        assert o["n_gold_in_method_pack"] <= len(p.gold.answer_session_ids)
        assert o["matched"] == (abs(o["token_ratio"] - 1.0) <= 0.05)


def test_noise_pack_adds_only_non_gold_after_gold(packs):
    _saved, built = packs
    p = next(x for x in built if not x.qid.endswith("_abs"))
    base = oracle_at_k(p)
    noisy = noise_pack(p, 20_000)
    assert noisy["oracle_pack_ids"][: len(base["oracle_pack_ids"])] == base["oracle_pack_ids"]
    assert set(p.gold.answer_session_ids) <= set(noisy["oracle_pack_ids"])
    assert noisy["added_chars"] >= 20_000 or noisy["exhausted"]
    assert noisy["distractor_kind"] == "ranked"


def test_noise_random_pack_matches_ranked_budget_and_keeps_gold_prefix(packs):
    _saved, built = packs
    p = next(x for x in built if not x.qid.endswith("_abs"))
    base = oracle_at_k(p)
    ranked = noise_pack(p, 20_000)
    rnd = noise_random_pack(p, ranked["added_chars"], seed=20261206)
    assert rnd["oracle_pack_ids"][: len(base["oracle_pack_ids"])] == base["oracle_pack_ids"]
    assert set(p.gold.answer_session_ids) <= set(rnd["oracle_pack_ids"])
    assert rnd["distractor_kind"] == "random"
    # Same target; session granularity can overshoot equally on both sides.
    assert abs(rnd["added_chars"] - ranked["added_chars"]) <= max(ranked["added_chars"] * 0.15, 500) or rnd["exhausted"]
    # Different filler order on a large enough budget (hard negatives ≠ random).
    if ranked["added_chars"] >= 5_000 and not ranked["exhausted"]:
        assert rnd["oracle_pack_ids"] != ranked["oracle_pack_ids"]


def test_expand_pack_keeps_method_prefix_and_grows(packs):
    _saved, built = packs
    p = next(x for x in built if not x.qid.endswith("_abs"))
    big = expand_pack(p, 2.0)
    assert big["session_ids"][: len(p.session_ids_remapped)] == list(p.session_ids_remapped)
    assert big["token_ratio"] >= 1.5 or big["exhausted"]
    assert big["method_chars"] == len(p.memory_text)


def test_sweep_pack_appends_new_sessions_and_keeps_method_text(packs):
    _saved, built = packs
    for p in built:
        v = sweep_pack(p)
        assert v["memory_text"].startswith(p.memory_text)
        assert v["session_ids"][: len(p.session_ids_remapped)] == list(p.session_ids_remapped)
        added = v["session_ids"][len(p.session_ids_remapped):]
        assert len(added) <= 3 and not set(added) & set(p.session_ids_remapped)
        assert v["added_chars"] == len(v["memory_text"]) - len(p.memory_text)
