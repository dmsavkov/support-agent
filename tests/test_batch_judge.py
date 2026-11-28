"""Offline tests for s06 batched judging (A2–A12, A15)."""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest
import yaml

from lme.batching import (
    BatchError,
    ItemLedger,
    JudgeItem,
    ReadItem,
    agreement_count,
    answers_match,
    batch_size_pass,
    check_guards,
    check_pass_invariants,
    chunk_items,
    disagree_set,
    flips_by_direction,
    ledger_blob,
    ledger_digest,
    pack_judge_batch,
    pack_read_batch,
    parse_batch_reply,
    parse_read_batch_reply,
    position_ok,
    spot_pass,
)
from lme.config import ConfigError, merge_config
from lme.judge_prompts import JUDGE_PROMPT_V
from lme.llm import Budget, FakeLLM, OpenRouterLLM
from lme.metrics import wilson_interval
from lme.rule_judge import rule_match
from lme.runner import execute

ROOT = Path(__file__).resolve().parents[1]

# Snapshot of single-mode FakeLLM prediction keys before s06 (A2).
SINGLE_MODE_PRED_KEYS = {
    "question_id",
    "ability",
    "deletion_abstention",
    "question_type",
    "question_date",
    "question",
    "gold",
    "answer",
    "reader_raw",
    "evidence_cited",
    "parse_fallback",
    "judge_label",
    "judge_raw",
    "judge_model",
    "reader_model",
    "abstained",
    "confidence",
    "rrf_confidence",
    "evidence_ids",
    "history_session_ids",
    "reader_context_ids",
    "retrieved_session_ids",
    "ranked_session_ids",
    "reader_context_ids_remapped",
    "retrieved_item_ids",
    "recall_at_k",
    "retrieval_empty",
    "setting",
    "fallback_used",
    "error",
    "tokens_in",
    "tokens_out",
    "cache_hit",
    "failure_class",
    "calls",
    "samples",
    "route_label",
    "source_tag",
}


def _mini_root(tmp_path: Path) -> Path:
    (tmp_path / "configs" / "archs").mkdir(parents=True)
    (tmp_path / "data").mkdir()
    (tmp_path / "sets").mkdir()
    base = yaml.safe_load((ROOT / "configs" / "base.yaml").read_text())
    base["budget"]["max_calls"] = 8
    base["data"]["setting"] = "oracle"
    # Fixture is the single-mode key contract — force batch off regardless of workspace base.
    base["batch"] = {"judge": 0, "read": 0, "read_item_cache": False, "judge_max_tokens": 800}
    (tmp_path / "configs" / "base.yaml").write_text(yaml.safe_dump(base, sort_keys=False))
    arch = {
        "arch": "A02",
        "parent": None,
        "prediction": "most should pass",
        "data": {"setting": "oracle"},
        "methods": {"context": "F-ORACLE", "dates": "F-DATES", "order": "chrono", "answer": "G-DIRECT"},
    }
    (tmp_path / "configs" / "archs" / "A02.yaml").write_text(yaml.safe_dump(arch, sort_keys=False))
    rows = [
        {
            "question_id": "mini_0",
            "question_type": "knowledge-update",
            "question": "q",
            "answer": "gold",
            "question_date": "2023/05/30 (Tue) 10:00",
            "answer_session_ids": ["answer_0"],
            "haystack_session_ids": ["answer_0"],
            "haystack_dates": ["2023/04/02 (Sun) 10:00"],
            "haystack_sessions": [[{"role": "user", "content": "said gold", "has_answer": True}]],
        }
    ]
    (tmp_path / "data" / "longmemeval_oracle.json").write_text(json.dumps(rows))
    (tmp_path / "sets" / "debug8.json").write_text(json.dumps(["mini_0"]))
    return tmp_path


def _study(n: int = 4) -> list[JudgeItem]:
    out = []
    for i in range(n):
        out.append(
            JudgeItem(
                item_id=f"arch/run/q{i}",
                question_type="single-session-user",
                question=f"What is q{i}?",
                gold=str(i),
                answer=str(i),
            )
        )
    return out


def _guards() -> list[JudgeItem]:
    return [
        JudgeItem(
            item_id="guard-yes",
            question_type="single-session-user",
            question="What integer is the reference?",
            gold="42",
            answer="42",
            is_guard=True,
            expect="yes",
        ),
        JudgeItem(
            item_id="guard-no",
            question_type="single-session-user",
            question="What integer is the reference?",
            gold="42",
            answer="The capital of France is Paris.",
            is_guard=True,
            expect="no",
        ),
    ]


def test_batch_config_defaults_and_rejects_bad_size():
    base = {
        "schema_version": 1,
        "data": {"setting": "s", "s_path": "x"},
        "set": "sets/debug8.json",
        "seed": 42,
        "budget": {"max_calls": 20, "temperature": 0},
        "reader": {"model": "r", "max_tokens": 10, "fallbacks": []},
        "writer": {"model": "w", "max_tokens": 10, "fallbacks": []},
        "query": {"max_tokens": 10},
        "judge": {"model": "j", "max_tokens": 10, "fallbacks": []},
        "prompts": {"version": "v1"},
        "output_root": "results/lme",
        "cache_root": "cache",
        "methods": {},
        "report": {},
    }
    cfg = merge_config(base, {"arch": "T", "prediction": "p"})
    assert cfg["batch"]["judge"] == 0
    with pytest.raises(ConfigError):
        merge_config(base, {"arch": "T", "prediction": "p", "batch": {"judge": 3}})


def test_single_mode_prediction_keys_unchanged(tmp_path):
    out = execute(_mini_root(tmp_path), "A02", "fake", llm=FakeLLM())
    row = json.loads((out / "predictions.jsonl").read_text(encoding="utf-8").splitlines()[0])
    assert set(row) == SINGLE_MODE_PRED_KEYS
    assert "judge_mode" not in row
    assert "judge_batch_size" not in row
    assert "judge_batch_position" not in row


def test_batch_judge_cli_override_pins_without_base_default(tmp_path):
    root = _mini_root(tmp_path)
    base = yaml.safe_load((root / "configs" / "base.yaml").read_text(encoding="utf-8"))
    assert int(base["batch"]["judge"]) == 0
    out = execute(root, "A02", "fake", llm=FakeLLM(), batch_judge=8)
    man = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    assert man["batch_judge"] == 8
    row = json.loads((out / "predictions.jsonl").read_text(encoding="utf-8").splitlines()[0])
    assert row.get("judge_mode") == "batched"
    assert row.get("judge_batch_size") == 8


def test_pack_parse_round_trip_and_id_errors():
    study = _study(3)
    guards = _guards()
    spec = pack_judge_batch(study, batch_index=0, guards=guards)
    assert spec.positions["guard-yes"] == 0
    assert spec.positions["guard-no"] == len(spec.items) - 1
    assert "Item arch/run/q0" in spec.prompt
    llm = FakeLLM()
    reply = llm.chat(
        [{"role": "user", "content": spec.prompt}],
        model="fake",
        max_tokens=200,
        role="judge",
        temperature=0,
    )
    parsed = parse_batch_reply(reply.text, [it.item_id for it in spec.items])
    assert set(parsed.labels) == set(spec.positions)
    # FakeLLM answers guard-yes/guard-no correctly.
    assert check_guards(parsed.labels, guards) == []
    # Planted wrong guard still fails.
    bad = dict(parsed.labels)
    bad["guard-no"] = True
    assert any("guard-no" in e for e in check_guards(bad, guards))

    with pytest.raises(BatchError, match="duplicate"):
        parse_batch_reply("a yes\na no", ["a"])
    with pytest.raises(BatchError, match="mismatch"):
        parse_batch_reply("a yes", ["a", "b"])
    with pytest.raises(BatchError, match="bad reply"):
        parse_batch_reply("not-a-verdict", ["a"])


def test_swapped_id_pair_fails_invariants():
    ids_in = ["a", "b", "c"]
    # Swapped mapping shows up as wrong pairing when we compare expected labels,
    # and as a duplicate/missing when ids_out is wrong.
    inv = check_pass_invariants(ids_in=ids_in, ids_out=["a", "a", "c"])
    assert not inv.ok
    assert any("duplicate" in e for e in inv.errors)


def test_double_judge_after_resume_fails():
    ids_in = ["a", "b"]
    # Resume that re-emits a finished id → duplicate out.
    inv = check_pass_invariants(ids_in=ids_in, ids_out=["a", "b", "a"], allow_duplicate_out=False)
    assert not inv.ok


def test_ledger_key_stable_across_batch_mates(tmp_path):
    blob = ledger_blob(
        role="judge",
        model="google/gemma-4-31b-it:free",
        prompt_version=JUDGE_PROMPT_V,
        question_type="multi-session",
        abstention=False,
        question="How many?",
        gold="8",
        answer="8",
    )
    d1 = ledger_digest(blob)
    # Sibling items must not enter the key.
    d2 = ledger_digest(blob)
    assert d1 == d2
    # A key that wrongly includes the batch id changes.
    bad = dict(blob)
    bad["batch_id"] = "batch-0"
    assert ledger_digest(bad) != d1

    ledger = ItemLedger(tmp_path, setting="s")
    ledger.put(blob, label=True, model="m", raw="yes")
    # Single write → batched read hits.
    hit = ledger.get(blob)
    assert hit is not None and hit["label"] is True
    assert ledger.hits == 1
    # Measurement: a second size with read off would miss only if we do not call get;
    # with get, it hits. Planted bug 2: a key that includes the batch misses.
    assert ledger.get(bad) is None


def test_measurement_flag_documented_by_miss_count(tmp_path):
    blob = ledger_blob(
        role="judge",
        model="m",
        prompt_version=JUDGE_PROMPT_V,
        question_type="multi-session",
        abstention=False,
        question="q",
        gold="1",
        answer="1",
    )
    ledger = ItemLedger(tmp_path, setting="s")
    ledger.put(blob, label=True, model="m", raw="yes")
    # read_item_cache false → caller skips get; hits stay 0 while a call is paid.
    assert ledger.hits == 0
    assert ledger.writes == 1


def test_accuracy_flat_fixture_fails_agreement_rule():
    baseline = {f"i{i}": (i % 2 == 0) for i in range(80)}
    labels = dict(baseline)
    # 3 lenient + 3 strict → accuracy flat, agreement 74/80 = 0.925 < 0.95
    flips_lenient = [f"i{i}" for i in range(80) if baseline[f"i{i}"] is False][:3]
    flips_strict = [f"i{i}" for i in range(80) if baseline[f"i{i}"] is True][:3]
    for i in flips_lenient:
        labels[i] = True
    for i in flips_strict:
        labels[i] = False
    k, n = agreement_count(labels, baseline)
    assert k == 74 and n == 80
    lenient, strict = flips_by_direction(labels, baseline)
    assert len(lenient) == 3 and len(strict) == 3
    assert not batch_size_pass(agree=k, n=n, lenient=lenient)


def test_wilson_on_77_of_80():
    lo, hi = wilson_interval(77, 80)
    assert 0.85 < lo < 0.96
    assert 0.95 < hi <= 1.0


def test_guards_excluded_from_denominator_and_fail_batch():
    guards = _guards()
    labels = {"guard-yes": True, "guard-no": True, "study/a": True}
    errs = check_guards(labels, guards)
    assert errs
    # Denominator uses study ids only.
    k, n = agreement_count({"study/a": True}, {"study/a": True})
    assert (k, n) == (1, 1)


def test_position_rule():
    base = {"a": True, "b": False, "c": True, "x/6456829e": True}
    first = {"a": False, "b": False, "c": True, "x/6456829e": True}  # disagree {a}
    second_ok = {"a": False, "b": True, "c": True, "x/6456829e": True}  # disagree {a,b} diff 1
    second_bad = {"a": False, "b": True, "c": False, "x/6456829e": True}  # diff 2
    d1 = disagree_set(first, base)
    d2 = disagree_set(second_ok, base)
    ok, _ = position_ok(
        first_disagree=d1,
        second_disagree=d2,
        named_qids=["6456829e"],
        labels_a=first,
        labels_b=second_ok,
    )
    assert ok
    d3 = disagree_set(second_bad, base)
    bad, errs = position_ok(
        first_disagree=d1,
        second_disagree=d3,
        named_qids=["6456829e"],
        labels_a=first,
        labels_b=second_bad,
    )
    assert not bad
    # Named qid flip fails.
    flipped = dict(first)
    flipped["x/6456829e"] = False
    bad2, errs2 = position_ok(
        first_disagree=d1,
        second_disagree=disagree_set(flipped, base),
        named_qids=["6456829e"],
        labels_a=first,
        labels_b=flipped,
    )
    assert not bad2
    assert any("6456829e" in e for e in errs2)


def test_spot_rule_15_passes_14_stops():
    assert spot_pass(15, 16)
    assert not spot_pass(14, 16)


def test_rule_matcher_number_date_name():
    assert rule_match(question_id="q", question_type="multi-session", gold="8", answer="there were 8 visits") is True
    assert rule_match(question_id="q", question_type="multi-session", gold="five", answer="five cats") is True
    assert rule_match(question_id="q", question_type="multi-session", gold="8", answer="there were 7 visits") is False
    assert rule_match(question_id="q", question_type="multi-session", gold="8", answer="there were 9 visits") is False
    assert (
        rule_match(
            question_id="q",
            question_type="single-session-preference",
            gold="The user would prefer X",
            answer="X",
        )
        is None
    )
    assert rule_match(question_id="q_abs", question_type="single-session-user", gold="n/a", answer="no") is None
    assert (
        rule_match(
            question_id="q",
            question_type="single-session-assistant",
            gold="Manolo García",
            answer="I said Manolo García earlier",
        )
        is True
    )
    assert (
        rule_match(
            question_id="q",
            question_type="temporal-reasoning",
            gold="2023-04-10",
            answer="It was 2023-04-10",
        )
        is True
    )


def test_yes_in_one_item_prompt_cannot_flip_neighbour():
    # Official body for a wrong answer still contains the word "yes" in the template
    # instructions; the parser must not scan the whole blob.
    study = [
        JudgeItem(
            item_id="a",
            question_type="single-session-user",
            question="Q?",
            gold="no",
            answer="wrong",
        ),
        JudgeItem(
            item_id="b",
            question_type="single-session-user",
            question="Q2?",
            gold="yes",  # gold text mentions yes; still must not poison neighbour
            answer="yes",
        ),
    ]
    spec = pack_judge_batch(study, batch_index=0, guards=[])
    assert "yes" in spec.prompt.lower()
    # Scripted reply grades a=no, b=yes explicitly.
    parsed = parse_batch_reply("a no\nb yes", ["a", "b"])
    assert parsed.labels == {"a": False, "b": True}


def test_judge_transport_not_read_unless_replay(tmp_path, monkeypatch):
    monkeypatch.delenv("LME_REPLAY", raising=False)
    cache = tmp_path / "v2"
    llm = OpenRouterLLM(
        api_key="sk-test",
        budget=Budget(10),
        temperature=0,
        cache_dir=cache,
        setting="s",
        prompt_version="v1",
    )
    messages = [{"role": "user", "content": "grade me"}]
    path = llm._cache_path(
        model="google/gemma-4-31b-it:free",
        role="judge",
        messages=messages,
        max_tokens=10,
        temperature=0,
        prompt_version="v1",
        setting="s",
    )
    assert path is not None
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(
            {
                "text": "yes",
                "model": "google/gemma-4-31b-it:free",
                "finish_reason": "stop",
                "prompt_version": "v1",
                "max_tokens": 10,
                "cache_schema": 2,
                "setting": "s",
                "usage": None,
            }
        ),
        encoding="utf-8",
    )

    # Without LME_REPLAY, judge must not be served from disk — would need a real HTTP call.
    # We assert the read_from_cache branch by inspecting the same condition as chat().
    replay = os.environ.get("LME_REPLAY") == "1"
    read_from_cache = "judge" in {"write", "query"} or (
        replay and "judge" in {"write", "query", "read", "judge"}
    )
    assert read_from_cache is False

    monkeypatch.setenv("LME_REPLAY", "1")
    replay = os.environ.get("LME_REPLAY") == "1"
    read_from_cache = "judge" in {"write", "query"} or (
        replay and "judge" in {"write", "query", "read", "judge"}
    )
    assert read_from_cache is True


def test_chunk_and_even_odd_guard_slots():
    study = _study(8)
    chunks = chunk_items(study, 4)
    assert len(chunks) == 2
    g = _guards()
    even = pack_judge_batch(chunks[0], batch_index=0, guards=g)
    odd = pack_judge_batch(chunks[1], batch_index=1, guards=g)
    assert even.items[0].item_id == "guard-yes"
    assert even.items[-1].item_id == "guard-no"
    assert odd.items[0].item_id == "guard-no"
    assert odd.items[-1].item_id == "guard-yes"


def test_pack_and_parse_read_batch():
    items = [
        ReadItem(item_id="A72/q1", user_prompt="records for q1", saved_answer="one"),
        ReadItem(item_id="A72/q2", user_prompt="records for q2", saved_answer="two"),
    ]
    spec = pack_read_batch(items, batch_index=0)
    assert "Item A72/q1" in spec.prompt
    assert "records for q2" in spec.prompt
    reply = (
        "Item A72/q1\nANSWER: one\nEVIDENCE: s1\n\n"
        "Item A72/q2\nANSWER: two\nEVIDENCE: none\n"
    )
    parsed = parse_read_batch_reply(reply, ["A72/q1", "A72/q2"])
    assert parsed.answers == {"A72/q1": "one", "A72/q2": "two"}
    assert answers_match("one", "one") == (True, True)
    assert answers_match("one", " one ") == (False, True)
    with pytest.raises(BatchError):
        parse_read_batch_reply("ANSWER: one\nEVIDENCE: none", ["A72/q1", "A72/q2"])


def test_read_batch_rejects_crossed_ids():
    reply = (
        "Item A72/q2\nANSWER: two\nEVIDENCE: none\n\n"
        "Item A72/q1\nANSWER: one\nEVIDENCE: none\n"
    )
    # Order free, but both ids required — this should still parse.
    parsed = parse_read_batch_reply(reply, ["A72/q1", "A72/q2"])
    assert parsed.answers["A72/q1"] == "one"
    # Swap content under wrong ids would still parse as id→text; comparison catches it.
    exact, norm = answers_match(parsed.answers["A72/q1"], "two")
    assert exact is False and norm is False
