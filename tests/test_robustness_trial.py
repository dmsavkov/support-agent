"""Mini-trial: deletion and simple-safe distractors on synthetic rows.

Expectations are the constants in ``lme.mutate.TRIAL_EXPECTATIONS``, stated
before ``apply_*`` runs. No OpenRouter calls. No original-dataset files.
"""

from __future__ import annotations

import copy
import json
from datetime import datetime
from pathlib import Path

import yaml

from lme.data import lock_clean_ids, to_pair
from lme.llm import Budget, FakeLLM, OpenRouterLLM
from lme.mutate import (
    TRIAL_EXPECTATIONS,
    TRIAL_SEED,
    MutationResult,
    apply_deletion,
    apply_distractors,
    deletion_leak,
    renumber_public_ids,
    shift_dmy_phrases,
    survivor_ids,
)
from lme.prompts import ABSTAIN_TEXT
from lme.retrieve import ItemIndex
from lme.runner import cache_key_prefix, execute
from lme.types import MemoryItem
from lme.write import iter_batch_windows, render_batch_prompt, render_extract_prompt

ROOT = Path(__file__).resolve().parents[1]
BATCH_N = 10  # A59's batch size. The trial does not launch A59's embedder.


def _turns(text: str) -> list[dict]:
    return [{"role": "user", "content": text}]


def fixture_rows() -> list[dict]:
    return [
        {
            "question_id": "q_kettle",
            "question_type": "single-session-user",
            "question": "What color was the kettle?",
            "answer": "red kettle",
            "question_date": "2023/06/01 (Thu) 12:00",
            "answer_session_ids": ["k_gold"],
            "haystack_session_ids": ["k_early", "k_gold", "k_late"],
            "haystack_dates": [
                "2023/04/01 (Sat) 09:00",
                "2023/04/10 (Mon) 11:00",
                "2023/05/01 (Mon) 11:00",
            ],
            "haystack_sessions": [
                _turns("We talked about the weather."),
                _turns("I bought a red kettle."),
                _turns("The cat sat on the mat."),
            ],
        },
        {
            "question_id": "q_span",
            "question_type": "temporal-reasoning",
            "question": "Where did the April trip start?",
            "answer": "Oslo trip",
            "question_date": "2023/06/01 (Thu) 12:00",
            "answer_session_ids": ["t_start", "t_end"],
            "haystack_session_ids": ["t_start", "t_mid", "t_end"],
            "haystack_dates": [
                "2023/04/01 (Sat) 09:00",
                "2023/04/15 (Sat) 09:00",
                "2023/05/20 (Sat) 09:00",
            ],
            "haystack_sessions": [
                _turns("The Oslo trip started with a train."),
                _turns("I watered the plants."),
                _turns("The Oslo trip ended at home."),
            ],
        },
        {
            "question_id": "q_leak",
            "question_type": "multi-session",
            "question": "How many plants did I mention?",
            "answer": "two plants",
            "question_date": "2023/06/01 (Thu) 12:00",
            "answer_session_ids": ["p_gold"],
            "haystack_session_ids": ["p_gold", "p_other"],
            "haystack_dates": ["2023/04/02 (Sun) 10:00", "2023/04/20 (Thu) 10:00"],
            "haystack_sessions": [
                _turns("I planted two plants on the balcony."),
                _turns("Later I still had two plants by the window."),
            ],
        },
    ]


def _fingerprint(rows: list[dict]) -> str:
    return json.dumps(rows, ensure_ascii=False, sort_keys=True)


def _by_id(result: MutationResult) -> dict[str, dict]:
    return {row["question_id"]: row for row in result.rows}


def _log(result: MutationResult) -> dict[str, dict]:
    return {entry["question_id"]: entry for entry in result.log}


def test_expectations_are_stated_before_generation() -> None:
    assert TRIAL_EXPECTATIONS["seed"] == TRIAL_SEED == 42
    assert TRIAL_EXPECTATIONS["deletion"]["evrec"] == 0.0
    assert TRIAL_EXPECTATIONS["deletion"]["gold_answer"] == ABSTAIN_TEXT
    assert TRIAL_EXPECTATIONS["deletion"]["no_abs_suffix_added"] is True
    assert "provisional" in TRIAL_EXPECTATIONS["date_shift_stop"]


def test_originals_unchanged_and_regenerate() -> None:
    rows = fixture_rows()
    before = _fingerprint(rows)
    first = apply_deletion(rows, seed=TRIAL_SEED)
    second = apply_deletion(rows, seed=TRIAL_SEED)
    distract = apply_distractors(rows, seed=TRIAL_SEED, n_insert=1)
    again = apply_distractors(rows, seed=TRIAL_SEED, n_insert=1)
    assert _fingerprint(rows) == before
    assert first.dumps() == second.dumps()
    assert first.log == second.log
    assert distract.dumps() == again.dumps()
    assert distract.log == again.log


def test_deletion_labels_and_planted_leak() -> None:
    rows = fixture_rows()
    result = apply_deletion(rows, seed=TRIAL_SEED)
    log = _log(result)
    assert log["q_leak"]["kept"] is False
    assert log["q_leak"]["reason"] == "answer string in remaining history"
    assert "q_leak" not in _by_id(result)
    for qid in ("q_kettle", "q_span"):
        row = _by_id(result)[qid]
        assert row["question_id"] == qid
        assert not row["question_id"].endswith("_abs")
        assert row["answer"] == ABSTAIN_TEXT
        assert row["expect_abstain"] is True
        assert row["answer_session_ids"] == next(item for item in rows if item["question_id"] == qid)["answer_session_ids"]
        assert deletion_leak(row, log[qid]["source_answer"]) is False
        public, gold = to_pair(row)
        assert gold.expect_abstain is True
        assert not public.qid.endswith("_abs")
        assert gold.answer_session_ids == tuple(row["answer_session_ids"])
    planted = copy.deepcopy(_by_id(result)["q_kettle"])
    planted["haystack_sessions"][0][0]["content"] += " red kettle"
    assert deletion_leak(planted, "red kettle") is True


def test_survivor_ids_stable_and_batch_prompts() -> None:
    rows = fixture_rows()
    clean = {row["question_id"]: lock_clean_ids(row) for row in rows}
    deleted = apply_deletion(rows, seed=TRIAL_SEED)
    kettle = _by_id(deleted)["q_kettle"]
    kept = survivor_ids(next(row for row in rows if row["question_id"] == "q_kettle"), kettle)
    assert kept["k_early"] == "s000"
    assert kept["k_late"] == "s002"
    assert "k_gold" not in kept
    span = _by_id(deleted)["q_span"]
    assert survivor_ids(next(row for row in rows if row["question_id"] == "q_span"), span)["t_mid"] == "s001"

    clean_sessions = list(to_pair(clean["q_kettle"])[0].sessions)
    deleted_sessions = list(to_pair(kettle)[0].sessions)
    clean_by_id = {session.session_id: session for session in clean_sessions}
    for session in deleted_sessions:
        assert render_extract_prompt(session) == render_extract_prompt(clean_by_id[session.session_id])
    assert render_batch_prompt(iter_batch_windows(deleted_sessions, BATCH_N)[0]) != render_batch_prompt(
        iter_batch_windows(clean_sessions, BATCH_N)[0]
    )

    renumbered = list(to_pair(renumber_public_ids(kettle))[0].sessions)
    assert [session.session_id for session in renumbered] == ["s000", "s001"]
    assert render_batch_prompt(iter_batch_windows(renumbered, BATCH_N)[0]) != render_batch_prompt(
        iter_batch_windows(deleted_sessions, BATCH_N)[0]
    )

    distract = _by_id(apply_distractors(rows, seed=TRIAL_SEED, n_insert=1))["q_kettle"]
    distract_sessions = list(to_pair(distract)[0].sessions)
    windows = iter_batch_windows(distract_sessions, BATCH_N)
    assert len(windows) == 2
    assert render_batch_prompt(windows[0]) == render_batch_prompt(iter_batch_windows(clean_sessions, BATCH_N)[0])
    assert all(session.write_index is not None and session.write_index >= 1_000_000 for session in windows[1])


def test_temporal_distractor_not_between_gold() -> None:
    rows = fixture_rows()
    result = apply_distractors(rows, seed=TRIAL_SEED, n_insert=1)
    span = _log(result)["q_span"]
    assert span["n_inserted"] == 0
    assert span["reason"] == "no eligible gap or candidate"
    kettle = _log(result)["q_kettle"]
    assert kettle["n_inserted"] == 1
    inserted = kettle["inserted"][0]
    assert inserted["source_qid"] != "q_kettle"
    source = next(row for row in rows if row["question_id"] == inserted["source_qid"])
    assert source["question_type"] != "single-session-user"


def test_cache_key_ignores_variant_and_keeps_setting() -> None:
    base = {"arch": "A72", "data": {"setting": "s", "version": "cleaned-2025-09"}}
    variant = {
        "arch": "A72",
        "data": {
            "setting": "s",
            "version": "cleaned-2025-09",
            "variant": "distractors",
            "history_path": "data/bench/distractors.json",
        },
    }
    other_setting = {"arch": "A72", "data": {"setting": "mut_noise", "version": "cleaned-2025-09"}}
    assert cache_key_prefix(base) == cache_key_prefix(variant)
    assert "distractors" not in cache_key_prefix(variant)
    assert cache_key_prefix(base) != cache_key_prefix(other_setting)
    llm = OpenRouterLLM(
        api_key="unused",
        budget=Budget(8),
        temperature=0.0,
        cache_dir=Path("/tmp/s05-trial-cache"),
        setting="s",
        prompt_version="v1",
    )
    messages = [{"role": "user", "content": "same session text"}]
    same = llm._cache_path(
        model="m",
        role="write",
        messages=messages,
        max_tokens=10,
        temperature=0.0,
        prompt_version="v1",
        setting="s",
    )
    again = llm._cache_path(
        model="m",
        role="write",
        messages=messages,
        max_tokens=10,
        temperature=0.0,
        prompt_version="v1",
        setting="s",
    )
    other = llm._cache_path(
        model="m",
        role="write",
        messages=messages,
        max_tokens=10,
        temperature=0.0,
        prompt_version="v1",
        setting="mut_noise",
    )
    assert same == again
    assert same != other


def test_canary_arms_are_a72_and_a59() -> None:
    a72 = yaml.safe_load((ROOT / "configs" / "archs" / "A72.yaml").read_text())
    a59 = yaml.safe_load((ROOT / "configs" / "archs" / "A59.yaml").read_text())
    assert a72["methods"]["write"] == "B-STOREALL"
    assert a72["data"]["setting"] == "s"
    assert a59["methods"]["write"] == "B-EXTRACT"
    assert a59["methods"]["batch_n"] == BATCH_N
    assert a59["data"]["setting"] == "s"


def _run_proxy(tmp_path: Path, rows: list[dict], ids: list[str], *, variant: str, write: str) -> Path:
    arch = "AT"
    (tmp_path / "configs" / "archs").mkdir(parents=True)
    (tmp_path / "data").mkdir()
    (tmp_path / "sets").mkdir()
    base = yaml.safe_load((ROOT / "configs" / "base.yaml").read_text())
    base["budget"]["max_calls"] = 8
    base["data"]["setting"] = "s"
    base["data"]["s_path"] = "data/longmemeval_s_cleaned.json"
    (tmp_path / "configs" / "base.yaml").write_text(yaml.safe_dump(base, sort_keys=False))
    (tmp_path / "data" / "longmemeval_s_cleaned.json").write_text("[]")
    hist = tmp_path / "data" / f"{variant}.json"
    hist.write_text(json.dumps(rows))
    (tmp_path / "sets" / "trial.json").write_text(json.dumps(ids))
    methods = {
        "context": "F-RETRIEVE",
        "unit": "A-SESSION",
        "write": write,
        "store": "C-BM25",
        "rank": "E-TOPK",
        "k": 5,
        "order": "relevance",
        "answer": "G-DIRECT",
        "dense_backend": "hash256",
    }
    if write == "B-EXTRACT":
        methods["batch"] = True
        methods["batch_n"] = BATCH_N
        methods["unit"] = "A-FACT"
    arch_cfg = {
        "arch": arch,
        "parent": None,
        "prediction": "robustness trial",
        "set": "sets/trial.json",
        "data": {"setting": "s", "history_path": f"data/{variant}.json", "variant": variant},
        "methods": methods,
    }
    (tmp_path / "configs" / "archs" / f"{arch}.yaml").write_text(yaml.safe_dump(arch_cfg, sort_keys=False))
    execute(tmp_path, arch, "fake", llm=FakeLLM())
    return execute(tmp_path, arch, "proxy", llm=FakeLLM())


def test_proxy_deletion_evrec_is_zero(tmp_path: Path) -> None:
    deleted = apply_deletion(fixture_rows(), seed=TRIAL_SEED)
    ids = [row["question_id"] for row in deleted.rows]
    out = _run_proxy(tmp_path, deleted.rows, ids, variant="deletion", write="B-STOREALL")
    manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    metrics = json.loads((out / "metrics.json").read_text(encoding="utf-8"))
    assert manifest["real_calls"] == 0
    assert manifest["setting"] == "s"
    assert manifest["variant"] == "deletion"
    assert manifest["history_path"] == "data/deletion.json"
    assert manifest["source_tag"] == "EVREC"
    assert metrics["accuracy"] is None
    assert metrics["evidence_recall"] == 0.0
    preds = [json.loads(line) for line in (out / "predictions.jsonl").read_text().splitlines()]
    assert preds
    for row in preds:
        assert row["deletion_abstention"] is True
        assert not row["question_id"].endswith("_abs")
        assert row["recall_at_k"] == 0.0
        assert row["judge_label"] is False


def test_proxy_writer_arm_is_degraded_and_free(tmp_path: Path) -> None:
    deleted = apply_deletion(fixture_rows(), seed=TRIAL_SEED)
    ids = [row["question_id"] for row in deleted.rows]
    out = _run_proxy(tmp_path, deleted.rows, ids, variant="deletion", write="B-EXTRACT")
    manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["real_calls"] == 0
    assert manifest["source_tag"] == "EVREC-degraded"
    assert manifest["setting"] == "s"


def test_proxy_empty_abstention_excluded_from_evrec_denominator(tmp_path: Path) -> None:
    """LoCoMo cat-5 style: expect_abstain + empty evidence → skip, not a scored miss."""
    rows = fixture_rows()
    rows.append(
        {
            "question_id": "q_adv",
            "question_type": "single-session-user",
            "question": "Did I say the sky is green?",
            "answer": ABSTAIN_TEXT,
            "question_date": "2023/06/01 (Thu) 12:00",
            "answer_session_ids": [],
            "expect_abstain": True,
            "haystack_session_ids": ["a_trap"],
            "haystack_dates": ["2023/04/01 (Sat) 09:00"],
            "haystack_sessions": [_turns("The sky is green today.")],
        }
    )
    ids = [row["question_id"] for row in rows]
    out = _run_proxy(tmp_path, rows, ids, variant="locomo_like", write="B-STOREALL")
    metrics = json.loads((out / "metrics.json").read_text(encoding="utf-8"))
    preds = [json.loads(line) for line in (out / "predictions.jsonl").read_text().splitlines()]
    skipped = [row for row in preds if row["question_id"] == "q_adv"]
    assert len(skipped) == 1
    assert skipped[0]["judge_label"] is None
    scored = [row for row in preds if row["judge_label"] is not None]
    assert len(scored) == 3
    assert all(row["judge_label"] is True for row in scored)
    # Exclude skipped from denom: 3/3, not 3/4.
    assert metrics["evidence_recall"] == 1.0
    assert metrics.get("n_evrec_scored") == 3
    assert metrics["accuracy"] is None


def test_date_shift_probe_ranks() -> None:
    """Question text left unshifted drops the gold session. Shifting it keeps gold first.

    Offset is 400 days: 10 April 2023 → 14 May 2024. Non-evidence text is not shifted.
    """
    days = 400
    question = "What did I buy on 10 April 2023?"
    gold = "On 10 April 2023 I bought a red kettle."
    other = "On 10 April 2023 I bought a blue mug."
    gold_shifted = shift_dmy_phrases(gold, days)
    question_shifted = shift_dmy_phrases(question, days)
    assert gold_shifted == "On 14 May 2024 I bought a red kettle."
    assert "April 2023" in other
    assert "April" not in gold_shifted

    def order(query: str) -> list[str]:
        items = [
            _memory("gold", gold_shifted),
            _memory("other", other),
        ]
        ranked = ItemIndex(items).bm25(query)
        return [item_id for item_id, _score in ranked]

    unshifted_question = order(question)
    shifted_question = order(question_shifted)
    assert unshifted_question[0] == "other"
    assert shifted_question[0] == "gold"


def _memory(item_id: str, text: str) -> MemoryItem:
    return MemoryItem(
        item_id=item_id,
        session_id=item_id,
        round_idx=None,
        date=datetime(2023, 4, 10, 10, 0),
        date_label="2023-04-10 (Mon)",
        key=text,
        value=text,
        source_turn_ids=(),
        kind="session",
        original_session_id=item_id,
    )


def test_stability_matrix_deletion_prefers_recall_at_k(tmp_path: Path) -> None:
    """Proxy evidence_recall can be >0 on *_abs; matrix must headline mean recall_at_k."""
    from analysis.stability_matrix import _deletion_headline_evrec, render_matrix

    run = tmp_path / "run"
    run.mkdir()
    (run / "predictions.jsonl").write_text(
        "\n".join(
            json.dumps({"question_id": f"q{i}", "recall_at_k": 0.0}) for i in range(4)
        )
        + "\n",
        encoding="utf-8",
    )
    row = {
        "variant": "deletion_debug8",
        "n": 4,
        "evidence_recall": 0.25,
        "out": str(run),
    }
    ev, note = _deletion_headline_evrec(row, tmp_path)
    assert ev == 0.0
    assert "recall_at_k=0.000" in note
    assert "0.25" in note

    evrec = tmp_path / "evrec"
    evrec.mkdir()
    (evrec / "deletion_debug8.json").write_text(
        json.dumps({**row, "recall_at_k_mean": 0.0}) + "\n", encoding="utf-8"
    )
    (evrec / "clean_debug8.json").write_text(
        json.dumps(
            {
                "variant": "clean_debug8",
                "n": 8,
                "evidence_recall": 0.875,
            }
        )
        + "\n",
        encoding="utf-8",
    )
    md = render_matrix(evrec, tmp_path)
    assert "| deletion_debug8 |" in md
    for line in md.splitlines():
        if "| deletion_debug8 |" in line:
            cells = [c.strip() for c in line.split("|")]
            assert cells[4] == "0.000"
            assert cells[5] == ""  # no Δ vs clean for deletion
            break
    else:
        raise AssertionError("deletion_debug8 row missing")
