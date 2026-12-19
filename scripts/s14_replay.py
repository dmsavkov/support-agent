#!/usr/bin/env python3
"""s14 reader-only arms on saved packs (plan.md section 7: R1, R1-rep, S2, S3, R2, P6 headline).

No retrieval and no memory rebuild: the pack comes from a `results/lme/S14-PACK-*` run folder (scripts/s14_pack_builder.py)
or any saved run with `prompts.md`. Scoring: the `_abs`-only rule first (abstention_rule_label), then Ultra free as judge (`--judge vl` is a same-day fallback).

  python3 scripts/s14_replay.py run --model ERN --arm CUR --pack-run <dir> --set-name fresh_v2_s_pack --replicate 1
  python3 scripts/s14_replay.py probe --pack-run <dir> --qids q1                 # R3: {NEM, ERN} x {reasoning off, on}, 4 requests

Invariants (each one has a test in tests/test_s14_ernie.py / tests/test_s14_budget.py):
- ERN reads have no fallbacks; a read whose `model_served` does not start with the ERN stem marks the run
  `INVALID_MODEL` and stops (a non-ERN row is never labelled ERN).
- `LME_ALLOW_PAID` truthy refuses to start (`enter_s14_mode`); `LME_REPLAY=1` refuses (scored runs hit the live model).
- Sets named `fresh*` pass the leak guard first; held-out 110 ids are refused.
- Replicates use their own cache namespace (`setting`), so replicate 2 is a fresh draw, not a cache hit.
- Every HTTP attempt goes to calls.jsonl (section 4 schema); attempts and 429s go to the attempts ledger.
- Real runs refuse a dirty tracked tree; the checkpoint file lets an interrupted arm resume where it stopped.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from loguru import logger

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from analysis.s10.prompts_extract import load_memories  # noqa: E402
from lme import leak_guard as lg  # noqa: E402
from lme import s14_budget  # noqa: E402
from lme.budget_day import add_calls, day_file  # noqa: E402
from lme.judge_prompts import JUDGE_PROMPT_V, get_anscheck_prompt  # noqa: E402
from lme.llm import Budget, BudgetExhausted, FakeLLM, LLMCallError, OpenRouterLLM  # noqa: E402
from lme.parse import ABSTAIN_TEXT, abstained, abstention_rule_label, judge_label, parse_reader  # noqa: E402
from lme.prompts import (  # noqa: E402
    INSTR_DIRECT_V1,
    INSTR_FREE_COT_LONG_V1,
    INSTR_FREE_COT_V1,
    INSTR_SCRATCH_ONLY_V1,
    INSTR_TEMP_WORDS_ONLY_V1,
    INSTR_TEMPORAL_NOABS_V1,
    READER_USER_TEMPLATE_V1,
    SYSTEM_READER_V1,
)
from lme.s14_log import enter_s14_mode, write_calls_jsonl  # noqa: E402

STAGE = ROOT / "spec/stages/s14-closeout"
NEM_ID = "nvidia/nemotron-3.5-super-vl:free"
ERN_ID = "baidu/ernie-5.5-flash-preview:free"
ERN_STEM = "baidu/ernie-5.5-flash-preview"
JUDGE_ID = "nvidia/nemotron-3-ultra-550b-a55b:free"
# Same-day fallback when the Ultra free route is degraded. Reader stays NEM/VL.
JUDGE_FALLBACK_VL = NEM_ID
JUDGES = {"ultra": JUDGE_ID, "vl": JUDGE_FALLBACK_VL}
MODELS = {"NEM": NEM_ID, "ERN": ERN_ID}
ARMS: dict[str, dict[str, Any]] = {
    "CUR": {"instr": INSTR_DIRECT_V1, "prompt": "direct"},
    "TEMP": {"instr": INSTR_TEMPORAL_NOABS_V1, "prompt": "temp_noabs"},
    # s15 B3 ablation (existing s13 prompt strings; CUR/TEMP text unchanged)
    "SCRATCH": {"instr": INSTR_SCRATCH_ONLY_V1, "prompt": "scratch_only"},
    "WORDS": {"instr": INSTR_TEMP_WORDS_ONLY_V1, "prompt": "temp_words_only"},
    # s16 Phase 3: brief CoT rival to TEMP listing (CUR/TEMP text unchanged)
    "FREECOT": {"instr": INSTR_FREE_COT_V1, "prompt": "free_cot"},
    # s16 wrap-up: length-matched CoT (~TEMP tok_out); does not edit FREECOT_V1
    "FREECOTLONG": {"instr": INSTR_FREE_COT_LONG_V1, "prompt": "free_cot_long"},
}
READER_MAX_TOKENS = 1200
REASONING_MAX_TOKENS = 800  # R4-low default; pass reasoning_max_tokens=3000 for R4-high (NEM)
CALLS_PER_QID = 2.0  # read + judge; _abs rows are rule-judged so the true mean is a little lower
R4_HIGH_MAX_TOKENS = 3000
# An arm stops (status quota_stopped) once its HTTP attempts pass this multiple of its estimate: a 429/5xx storm must
# not drain the day's quota inside one arm (audit r1 #3).
ATTEMPTS_CAP_FACTOR = 1.5
PROBE_MAX_ATTEMPTS = 2  # R3 is approved for 2-4 requests; a retry storm must not multiply that
REMOTE_CHECK_EVERY = 10  # questions between provider-counter budget re-checks


LONG_READ_CHARS = 250_000
LONG_READ_TIMEOUT_S = 600.0


class InvalidModel(RuntimeError):
    """A read labelled ERN was served by another model id."""


def served_ok(model_label: str, served: str | None) -> bool:
    if model_label != "ERN":
        return True
    return bool(served) and str(served).startswith(ERN_STEM)


def _utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _load_preds(run: Path) -> dict[str, dict]:
    out = {}
    for line in (run / "predictions.jsonl").read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            out[row["question_id"]] = row
    return out


def _messages(question: str, qdate: str, memory: str, instr: str) -> list[dict]:
    user = READER_USER_TEMPLATE_V1.format(instructions=instr, memory=memory, current_date=qdate, question=question)
    return [{"role": "system", "content": SYSTEM_READER_V1}, {"role": "user", "content": user}]


def _sha256(path: Path) -> str | None:
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None


def _git_sha() -> str:
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def _count_cached(calls_path: Path) -> int:
    if not calls_path.exists():
        return 0
    return sum(1 for line in calls_path.read_text(encoding="utf-8").splitlines() if line.strip() and json.loads(line).get("cached"))


# The budget ledgers are tracked and rewritten after every question, so they must not block a mid-arm --resume.
LEDGER_FILES = ("results/lme/_budget/budget_day.json",)


def _dirty_tracked() -> bool:
    out = subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], cwd=ROOT, capture_output=True, text=True)
    dirty = [ln[3:] for ln in out.stdout.splitlines() if ln.strip()]
    return any(p not in LEDGER_FILES and not (p.startswith("spec/stages/s14-closeout/checks/attempts-") and p.endswith(".jsonl")) for p in dirty)


def _make_llm(fake: bool, est: int, replicate_ns: str):
    if fake:
        llm = FakeLLM()
        llm.budget = Budget(10_000)  # type: ignore[attr-defined]
        return llm
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        raise SystemExit("OPENROUTER_API_KEY required for real runs")
    return OpenRouterLLM(
        api_key=key,
        budget=Budget(est + 10),
        temperature=0.0,
        cache_dir=ROOT / "cache" / "llm" / "s14" / "v2",
        setting=replicate_ns,
    )


def _judge(llm, *, qid, qtype, question, gold, answer, expect_abstain, setting, judge_id=JUDGE_ID):
    rule = abstention_rule_label(qid, answer)
    if rule is not None:
        return rule, f"rule:abstention:{'yes' if rule else 'no'}", "rule:abstention"
    prompt = get_anscheck_prompt(qtype, question, gold, answer, abstention=expect_abstain)
    judged = llm.chat(
        [{"role": "user", "content": prompt}],
        model=judge_id,
        max_tokens=200,
        role="judge",
        temperature=0,
        fallbacks=[],
        prompt_version=JUDGE_PROMPT_V,
        setting=setting,
    )
    return judge_label(judged.text), judged.text, judged.model


def _flush_events(llm, out: Path, run_id: str) -> None:
    events = getattr(llm, "attempt_events", [])
    if events:
        write_calls_jsonl(events, out / "calls.jsonl", run_id)
        llm.attempt_events.clear()


def _checkpoint(out: Path, arm: str, run_id: str, done: list[str], todo: list[str]) -> None:
    nxt = next((q for q in todo if q not in set(done)), None)
    (out / "checkpoint.json").write_text(
        json.dumps({"arm": arm, "run_id": run_id, "completed_qids": done, "next_qid": nxt}, indent=1) + "\n",
        encoding="utf-8",
    )


def run_arm(
    *,
    model_label: str,
    arm: str,
    pack_run: Path,
    set_name: str,
    set_status: str,
    replicate: int,
    qids: list[str] | None,
    fake: bool,
    limit: int | None,
    resume: Path | None = None,
    reasoning: bool = False,
    tag: str = "",
    reasoning_max_tokens: int | None = None,
    judge_id: str = JUDGE_ID,
) -> dict:
    spec = ARMS[arm]
    reader_id = MODELS[model_label]
    rmax = REASONING_MAX_TOKENS if reasoning_max_tokens is None else int(reasoning_max_tokens)
    preds = _load_preds(pack_run)
    mems = load_memories(pack_run, set(preds))
    todo = [q for q in (qids or list(preds)) if q in preds]
    if limit is not None:
        todo = todo[:limit]
    if set_name.startswith("fresh"):
        lg.require_guard("fresh_v2" if set_name.startswith("fresh_v2") else set_name, todo)
    held = lg.ban_sets()["heldout110"]
    if any(q in held for q in todo):
        raise SystemExit("held-out qids refused (never read)")
    arm_label = f"S14-{model_label}-{arm}{tag}"
    ns = f"s14-{model_label}-{arm}{tag}-rep{replicate}-{set_name}"
    run_id = f"{arm_label}__{set_name}__rep{replicate}"
    ident = {
        "arch": arm_label, "model_label": model_label, "set": set_name, "set_status": set_status, "replicate": replicate,
        "pack_prompts_sha256": _sha256(pack_run / "prompts.md"), "prompt": spec["prompt"], "reasoning": reasoning,
        "reasoning_max_tokens": rmax if reasoning else 0,
        "qids_sha256": hashlib.sha256("\n".join(todo).encode()).hexdigest(),
        "judge": judge_id,
    }
    if resume:
        old_path = resume / "manifest.json"
        old = json.loads(old_path.read_text(encoding="utf-8")) if old_path.exists() else {}
        bad = {k: (old.get(k), v) for k, v in ident.items() if old.get(k) != v}
        if bad:
            raise SystemExit(f"--resume refused: folder identity differs from this invocation: {bad}")
    resumed = []
    if resume and (resume / "predictions.jsonl").exists():
        resumed = [json.loads(line)["question_id"] for line in (resume / "predictions.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    # On --resume only the unfinished questions are budgeted; the attempts cap is per session.
    est = int((len(todo) - len(set(resumed) & set(todo))) * CALLS_PER_QID + 0.999)
    if not fake:
        if os.environ.get("LME_REPLAY") == "1":
            raise SystemExit("LME_REPLAY=1: scored s14 runs must hit the live model")
        if _dirty_tracked():
            raise SystemExit("real run refused: tracked files are modified (commit first; plan.md section 5 item 3)")
        s14_budget.check(ROOT, run_id, est, remote=s14_budget.remote_used())
    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    out = resume or (ROOT / "results/lme" / f"S14-{model_label}-{arm}{tag}__{set_name}__rep{replicate}" / ts)
    out.mkdir(parents=True, exist_ok=True)
    prior = json.loads((out / "manifest.json").read_text(encoding="utf-8")) if resume else {}
    sessions = list(prior.get("sessions") or []) + [{"git_sha": _git_sha(), "ts": ts, "start": _utc()}]
    if not resume:
        # A "running" stub makes a killed arm identifiable and resumable (audit r3 #1).
        (out / "manifest.json").write_text(json.dumps({**ident, "status": "running", "mode": "fake" if fake else "real", "tag": "s14", "sessions": sessions}, indent=2) + "\n", encoding="utf-8")
    t_start = time.perf_counter()
    pred_path = out / "predictions.jsonl"
    done: list[str] = list(resumed)
    if resumed:
        logger.info("resuming {}: {} done", out, len(done))

    llm = _make_llm(fake, est, ns)
    rows, status = [], "success"
    real_calls = 0
    stop_reason = None
    mode = "a" if resume else "w"
    with pred_path.open(mode, encoding="utf-8") as fh:
        for qid in todo:
            if qid in done:
                continue
            if not fake and (llm.budget.attempts - llm.budget.attempts_429) > ATTEMPTS_CAP_FACTOR * est:
                logger.error("{}: {} non-429 attempts passed {}x the estimate {}; stopping the arm", arm_label, llm.budget.attempts - llm.budget.attempts_429, ATTEMPTS_CAP_FACTOR, est)
                status, stop_reason = "quota_stopped", "attempts_cap"
                break
            if not fake and rows and len(rows) % REMOTE_CHECK_EVERY == 0:
                try:
                    s14_budget.check(ROOT, run_id, int((len(todo) - len(done)) * CALLS_PER_QID), remote=s14_budget.remote_used())
                except RuntimeError as exc:
                    logger.error("{}: mid-arm budget check refused: {}", arm_label, exc)
                    status, stop_reason = "quota_stopped", "mid_arm_budget_check"
                    break
            pred = preds[qid]
            memory = mems.get(qid)
            if memory is None:
                logger.error("MISSING memory for {} in {}", qid, pack_run)
                status = "missing_context"
                continue
            question, qdate = pred["question"], pred.get("question_date") or ""
            qtype, gold = pred.get("question_type") or "", str(pred.get("gold") or "")
            expect_abs = qid.endswith("_abs") or bool(pred.get("deletion_abstention"))
            msgs = _messages(question, qdate, memory, spec["instr"])
            llm.tag = {"arm": arm_label, "qid": qid, "step": 0}
            before = llm.budget.real_calls
            before_att, before_429 = llm.budget.attempts, llm.budget.attempts_429
            try:
                # OpenRouter max_tokens budgets the whole completion (reasoning + answer).
                # R4-high sets reasoning.max_tokens=3000; with READER_MAX_TOKENS=1200 alone the
                # model fills the cap with reasoning and every retry dies as reasoning-only/length.
                read_max = READER_MAX_TOKENS + (rmax if reasoning else 0)
                read = llm.chat(
                    msgs,
                    model=reader_id,
                    max_tokens=read_max,
                    role="read",
                    temperature=0,
                    fallbacks=[],
                    prompt_version=f"s14-{spec['prompt']}",
                    setting=ns,
                    enable_reasoning=reasoning,
                    reasoning_max_tokens=rmax,
                    # Noise100k reads are ~100k+ tokens; the 120 s client default is untested at that size (audit S3 #2).
                    timeout_s=LONG_READ_TIMEOUT_S if len(memory) > LONG_READ_CHARS else None,
                )
                if not served_ok(model_label, read.model):
                    status = "INVALID_MODEL"
                    raise InvalidModel(f"{qid}: labelled ERN but served by {read.model!r}")
                answer, _cited, fb = parse_reader(read.text)
                correct, judge_raw, judge_model = _judge(
                    llm, qid=qid, qtype=qtype, question=question, gold=gold, answer=answer, expect_abstain=expect_abs, setting=ns,
                    judge_id=judge_id,
                )
            except (LLMCallError, InvalidModel, BudgetExhausted) as exc:
                logger.error("{} {}: {}", arm_label, qid, exc)
                if status != "INVALID_MODEL":
                    status = "quota_stopped" if isinstance(exc, BudgetExhausted) else "infra_error"
                    if isinstance(exc, BudgetExhausted):
                        stop_reason = "run_call_cap" if str(exc).startswith("real call cap") else "provider_daily_limit"
                    else:
                        stop_reason = "llm_call_error"
                _flush_events(llm, out, run_id)
                if not fake:
                    n = llm.budget.real_calls - before
                    real_calls += n
                    add_calls(day_file(ROOT, {"day_file": s14_budget.DAY_FILE}), n)
                    s14_budget.record_attempts(
                        ROOT, arm=arm_label, qid=qid, attempts=llm.budget.attempts - before_att,
                        attempts_429=llm.budget.attempts_429 - before_429, usable=n,
                    )
                break
            q_real = llm.budget.real_calls - before
            real_calls += q_real
            rec = {
                "arm": arm_label,
                "question_id": qid,
                "replicate": replicate,
                "model_label": model_label,
                "set": set_name,
                "set_status": set_status,
                "setting": pred.get("setting"),
                "gold_pack_status": pred.get("gold_pack_status"),
                "question": question,
                "question_type": qtype,
                "gold": gold,
                "answer": answer,
                "abstained": abstained(answer),
                "abstain_long": bool(abstained(answer)) and len(answer) > 2 * len(ABSTAIN_TEXT),
                "parse_fallback": bool(fb),
                "judge_label": correct,
                "correct": correct,
                "reader_model": read.model,
                "served_model": read.model,
                "judge_model": judge_model,
                "reasoning_tokens": read.reasoning_tokens,
                "text_source": read.text_source,
                "finish_reason": read.finish_reason,
                "tokens_in": read.tokens_in,
                "tokens_out": read.tokens_out,
                "reasoning_requested": read.reasoning_requested,
                "reasoning_body_dropped": read.reasoning_body_dropped,
                "prompt": spec["prompt"],
                "prompt_sha256": hashlib.sha256(msgs[-1]["content"].encode("utf-8")).hexdigest(),
                "judge_raw": (judge_raw or "")[:500],
                "reader_raw": (read.text or "")[:4000],
                "pack_run": str(pack_run.relative_to(ROOT)) if pack_run.is_relative_to(ROOT) else str(pack_run),
                "real_calls": q_real,
                "ts": _utc(),
            }
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            fh.flush()
            rows.append(rec)
            done.append(qid)
            _flush_events(llm, out, run_id)
            _checkpoint(out, arm_label, run_id, done, todo)
            logger.info("{} {} correct={} real={}", arm_label, qid, correct, q_real)
            if not fake:
                add_calls(day_file(ROOT, {"day_file": s14_budget.DAY_FILE}), q_real)
                s14_budget.record_attempts(
                    ROOT, arm=arm_label, qid=qid, attempts=llm.budget.attempts - before_att,
                    attempts_429=llm.budget.attempts_429 - before_429, usable=q_real,
                )
    rows = [json.loads(line) for line in pred_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    served_models = sorted({r.get("served_model") for r in rows})
    if not fake and len(served_models) > 1 and status == "success":
        logger.error("{}: mixed served models in one arm: {}", arm_label, served_models)
        status = "invalid_mixed_served_models"
    cache_hits = _count_cached(out / "calls.jsonl")
    if not fake and cache_hits and status == "success":
        logger.error("{}: {} cached rows in a real run; scored runs must be live draws", arm_label, cache_hits)
        status = "invalid_cache_hits"
    metrics = {
        "arm": arm_label,
        "run_id": run_id,
        "status": status,
        "n": len(rows),
        "n_correct": sum(1 for r in rows if r["correct"] is True),
        "real_calls": sum(r.get("real_calls", 0) for r in rows),
        "text_source_reasoning_fallback": sum(1 for r in rows if r["text_source"] == "reasoning_fallback"),
        "fake": fake,
    }
    sessions[-1].update({"stop_reason": stop_reason, "wall_s": round(time.perf_counter() - t_start, 1)})
    manifest = {
        **ident,
        "mode": "fake" if fake else "real",
        "tag": "s14",
        "status": status,
        "stop_reason": stop_reason,
        "reader_requested": reader_id,
        "judge": judge_id,
        "replay_only": True,
        "real_calls": metrics["real_calls"],
        "n": len(rows),
        "served_models": served_models,
        "wall_s": round(sum(x.get("wall_s", 0) for x in sessions), 1),
        "sessions": sessions,
        "pack_run": str(pack_run),
        "git_sha": sessions[0]["git_sha"],
        "cache_hits": cache_hits,
        "ts": sessions[0]["ts"],
    }
    (out / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    logger.info("done {}", metrics)
    if status == "INVALID_MODEL":
        raise SystemExit(2)
    if status == "quota_stopped":
        raise SystemExit(3)
    if status != "success":
        raise SystemExit(4)
    return {"metrics": metrics, "out": str(out), "rows": rows}


def probe(pack_run: Path, qids: list[str], fake: bool, models: tuple[str, ...] = ("NEM", "ERN")) -> dict:
    """R3: {NEM, ERN} x {reasoning off, on} on one qid (4 reads, no judge)."""
    preds = _load_preds(pack_run)
    mems = load_memories(pack_run, set(preds))
    enter_s14_mode()
    qids = qids[:1]
    held = lg.ban_sets()["heldout110"]
    if any(q in held for q in qids):
        raise SystemExit("held-out qids refused (never read)")
    if not fake and os.environ.get("LME_REPLAY") == "1":
        raise SystemExit("LME_REPLAY=1: the R3 probe must hit the live model")
    est = len(qids) * 2 * len(models)
    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    out = ROOT / "results/lme/S14-R3-probe" / ts
    out.mkdir(parents=True, exist_ok=True)
    if not fake:
        if _dirty_tracked():
            raise SystemExit("real run refused: tracked files are modified")
        s14_budget.check(ROOT, "R3", est, remote=s14_budget.remote_used())
    llm = _make_llm(fake, est, "s14-R3")
    rows = []
    for label in models:
        for reasoning in (False, True):
            for qid in qids:
                p = preds[qid]
                msgs = _messages(p["question"], p.get("question_date") or "", mems[qid], INSTR_DIRECT_V1)
                llm.tag = {"arm": f"S14-R3-{label}", "qid": qid, "step": int(reasoning)}
                before, b_att, b_429 = llm.budget.real_calls, llm.budget.attempts, llm.budget.attempts_429
                try:
                    r = llm.chat(
                        msgs, model=MODELS[label], max_tokens=READER_MAX_TOKENS, role="read", temperature=0,
                        fallbacks=[], prompt_version="s14-r3", setting="s14-R3", max_attempts=PROBE_MAX_ATTEMPTS,
                        enable_reasoning=reasoning, reasoning_max_tokens=REASONING_MAX_TOKENS,
                    )
                    row = {
                        "model": label, "reasoning": reasoning, "qid": qid, "served": r.model,
                        "reasoning_tokens": r.reasoning_tokens, "text_source": r.text_source,
                        "finish_reason": r.finish_reason, "tokens_out": r.tokens_out, "raw_usage": r.raw_usage,
                        "body_dropped": r.reasoning_body_dropped, "answer_chars": len(r.text or ""), "answer_head": (r.text or "")[:160],
                    }
                except (LLMCallError, BudgetExhausted) as exc:
                    row = {"model": label, "reasoning": reasoning, "qid": qid, "error": str(exc)[:300]}
                rows.append(row)
                _flush_events(llm, out, "S14-R3")
                if not fake:
                    n = llm.budget.real_calls - before
                    add_calls(day_file(ROOT, {"day_file": s14_budget.DAY_FILE}), n)
                    s14_budget.record_attempts(
                        ROOT, arm=f"S14-R3-{label}", qid=qid, attempts=llm.budget.attempts - b_att,
                        attempts_429=llm.budget.attempts_429 - b_429, usable=n,
                    )
    (out / "probe.json").write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
    (out / "manifest.json").write_text(json.dumps({"arch": "S14-R3-probe", "mode": "fake" if fake else "real", "tag": "s14", "real_calls": llm.budget.real_calls, "models": list(models), "git_sha": _git_sha(), "ts": ts}, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(rows, indent=1))
    return {"rows": rows, "out": str(out)}


def main() -> None:
    try:  # the key normally comes from the cloud secret; .env is a local-run convenience
        from dotenv import load_dotenv

        load_dotenv(ROOT / ".env")
    except ImportError:
        pass
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--model", required=True, choices=sorted(MODELS))
    r.add_argument("--arm", required=True, choices=sorted(ARMS))
    r.add_argument("--pack-run", required=True, type=Path)
    r.add_argument("--set-name", required=True)
    r.add_argument("--set-status", required=True, choices=["clean", "selected", "diagnostic", "retired"])
    r.add_argument("--replicate", type=int, default=1)
    r.add_argument("--qids", nargs="*")
    r.add_argument("--limit", type=int)
    r.add_argument("--fake", action="store_true")
    r.add_argument("--resume", type=Path)
    r.add_argument("--reasoning", action="store_true")
    r.add_argument(
        "--reasoning-max-tokens",
        type=int,
        default=None,
        help="NEM reasoning.max_tokens override (default 800 low / pass 3000 for high)",
    )
    r.add_argument("--tag", default="")
    r.add_argument(
        "--judge",
        default="ultra",
        choices=sorted(JUDGES),
        help="ultra (default protocol) or vl fallback when Ultra free is degraded",
    )
    p = sub.add_parser("probe")
    p.add_argument("--pack-run", required=True, type=Path)
    p.add_argument("--qids", nargs=1, required=True)
    p.add_argument("--fake", action="store_true")
    p.add_argument("--models", nargs="+", choices=sorted(MODELS), default=["NEM", "ERN"], help="re-run only the cells that failed")
    args = ap.parse_args()
    enter_s14_mode()
    pack = args.pack_run if args.pack_run.is_absolute() else ROOT / args.pack_run
    if args.cmd == "probe":
        probe(pack, args.qids, args.fake, tuple(args.models))
        return
    run_arm(
        model_label=args.model, arm=args.arm, pack_run=pack, set_name=args.set_name, set_status=args.set_status,
        replicate=args.replicate, qids=args.qids, fake=args.fake, limit=args.limit,
        resume=args.resume, reasoning=args.reasoning, tag=args.tag,
        reasoning_max_tokens=args.reasoning_max_tokens,
        judge_id=JUDGES[args.judge],
    )


if __name__ == "__main__":
    main()
