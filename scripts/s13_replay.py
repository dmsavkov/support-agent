#!/usr/bin/env python3
"""s13-reader-robustness: reader-only replay on saved A72 / M packs.

No retrieval, no memory rebuild. Missing context → skip + list (never retrieve).
Score with abstention_rule_label before the LLM judge. LME_ALLOW_PAID=0.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
import hashlib
import math
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from analysis.s10.prompts_extract import load_memories  # noqa: E402
from lme.budget_day import add_calls, day_file, ensure_room, load_day_count  # noqa: E402
from lme.judge_prompts import JUDGE_PROMPT_V, get_anscheck_prompt  # noqa: E402
from lme.llm import Budget, FakeLLM, LLMCallError, OpenRouterLLM  # noqa: E402
from lme.parse import ABSTAIN_TEXT, abstained, abstention_rule_label, judge_label, parse_reader  # noqa: E402
from lme.prompts import (  # noqa: E402
    INSTR_ABS_SOFT_V1,
    INSTR_COMB_V1,
    INSTR_CON_NOABS_V1,
    INSTR_DIRECT_V1,
    INSTR_SCRATCH_SOFT_V1,
    INSTR_TEMPORAL_NOABS_V1,
    INSTR_SCRATCH_ONLY_V1,
    INSTR_TEMP_WORDS_ONLY_V1,
    READER_USER_TEMPLATE_V1,
    SYSTEM_READER_V1,
    instructions_for,
)
from lme.s13_methods import (  # noqa: E402
    COMPOSE_INSTR,
    EXTRACT_ALL_INSTR,
    EXTRACT_ONE_INSTR,
    compose_messages,
    extract_all_messages,
    extract_one_messages,
    notes_block,
    split_sessions,
)
from lme.route import apply_route, classify_rules, gold_to_route_label  # noqa: E402

STAGE = ROOT / "spec/stages/s13-reader-robustness"
LEDGER = STAGE / "checks" / "budget-s13.jsonl"
# Canonical A72 saved-context pins (brief / s10).
A72_PINS = {
    "val40": ROOT / "results/lme/A72/20261101_163235",
    "smoke3": ROOT / "results/lme/A72/20261101_163235",
    "debug8": ROOT / "results/lme/A72/20261101_163235",
    "pool120": ROOT / "results/lme/A72/20261105_131455",
    "m_union61": ROOT / "results/lme/A72__m_union61/20261121_204850",
    "m_union61_a75": ROOT / "results/lme/A75__m_union61/20261121_224720",
    "m_union61_a82": ROOT / "results/lme/A82__m_union61/20261122_000607",
    "deep_gold_a75": ROOT / "results/lme/A75__m_union61/20261121_224720",
}
SET_FILES = {
    "smoke3": ROOT / "sets/smoke3.json",
    "debug8": ROOT / "sets/debug8.json",
    "val40": ROOT / "sets/val40.json",
    "fresh40": STAGE / "artifacts/fresh40.json",
    "fresh_v1": STAGE / "artifacts/fresh_v1.json",
    "m_union61": ROOT / "sets/m_union61.json",
    "m_union61_a75": ROOT / "sets/m_union61.json",
    "m_union61_a82": ROOT / "sets/m_union61.json",
    "deep_gold_a75": STAGE / "artifacts/deep_gold_a75.json",
}

# Brief A11: ~1000 req/UTC day with a 100-call reserve → never plan past 900.
DAY_RESERVE = 100
DAY_PLAN_CAP = 1000 - DAY_RESERVE
# Measured s13/s12 cost: reader + judge per qid (≈1.8 after rule-judged _abs rows); 2.0 is the safe estimate.
CALLS_PER_QID_EST = 2.0

NEMOTRON = "nvidia/nemotron-3.5-super-vl:free"
JUDGE = "nvidia/nemotron-3-ultra-550b-a55b:free"
REASONING_MAX_TOKENS = 800

# Arm → (instr_or_mode, reasoning_on, json_calc, routing)
# routing: None | "oracle" | "rules"
ARMS: dict[str, dict[str, Any]] = {
    # Phase A — CUR-RERUN is a fresh direct read (not saved-answer reuse).
    "CUR-RERUN": {"mode": "instr", "instr": INSTR_DIRECT_V1, "prompt": "direct", "reasoning": False},
    "TEMP": {"mode": "instr", "instr": INSTR_TEMPORAL_NOABS_V1, "prompt": "temp_noabs", "reasoning": False},
    # fresh-v1 ablation (SC8) and replicate runs. "-2" arms repeat the same spec on the same packs to measure reader noise;
    # they need their own names because the summariser and output dirs key on the arm name.
    "CUR-RERUN-2": {"mode": "instr", "instr": INSTR_DIRECT_V1, "prompt": "direct", "reasoning": False},
    "TEMP-2": {"mode": "instr", "instr": INSTR_TEMPORAL_NOABS_V1, "prompt": "temp_noabs", "reasoning": False},
    "SCRATCH-ONLY": {"mode": "instr", "instr": INSTR_SCRATCH_ONLY_V1, "prompt": "scratch_only", "reasoning": False},
    "TEMP-WORDS-ONLY": {"mode": "instr", "instr": INSTR_TEMP_WORDS_ONLY_V1, "prompt": "temp_words_only", "reasoning": False},
    "SCRATCH-SOFT": {"mode": "instr", "instr": INSTR_SCRATCH_SOFT_V1, "prompt": "scratch_soft", "reasoning": False},
    "REASON-CUE": {"mode": "instr", "instr": INSTR_ABS_SOFT_V1, "prompt": "abs_soft", "reasoning": True},
    "CON": {"mode": "instr", "instr": INSTR_CON_NOABS_V1, "prompt": "con_noabs", "reasoning": False},
    "COMB": {"mode": "instr", "instr": INSTR_COMB_V1, "prompt": "comb", "reasoning": False},
    # Phase B — extract-then-compose on the saved pack (lme/s13_methods.py). calls_per_qid is the
    # budget estimate: E2 = extract + compose + judge; D2 = one call per packed session (10) + compose + judge.
    "E2": {"mode": "e2", "instr": COMPOSE_INSTR, "prompt": "e2", "reasoning": False, "calls_per_qid": 3.0},
    "D2": {"mode": "d2", "instr": COMPOSE_INSTR, "prompt": "d2", "reasoning": False, "calls_per_qid": 13.0},
}
# 600 (not 300): a truncated extraction is kept as-is (audit r3 #2) but notes quoting exact values need room.
D2_EXTRACT_MAX_TOKENS = 600


def _utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _persist_calls(arm: str, set_name: str, qid: str, n: int, *, partial: bool = False) -> None:
    """Add n real calls to the UTC-day counter and the s13 ledger.

    ``partial`` rows are written when a question fails after some calls already hit the
    provider (audit r1 #2d): those calls still burn quota and must not vanish from the count.
    """
    if n <= 0:
        return
    add_calls(day_file(ROOT, {"day_file": "results/lme/_budget/budget_day.json"}), n)
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    with LEDGER.open("a", encoding="utf-8") as led:
        led.write(
            json.dumps(
                {"tag": "s13", "arm": arm, "set": set_name, "qid": qid, "real_calls": n,
                 "partial": partial, "ts": _utc()}
            )
            + "\n"
        )


def _load_set(name: str) -> list[dict[str, Any]]:
    path = SET_FILES[name]
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, dict) and "items" in data:
        # fresh40 / future artifact shape: [{qid, context_run?}, ...]
        items = []
        for it in data["items"]:
            qid = it["qid"] if isinstance(it, dict) else it
            run = ROOT / it["context_run"] if isinstance(it, dict) and it.get("context_run") else A72_PINS[name]
            items.append({
                "qid": qid,
                "bucket": "abs_guard" if str(qid).endswith("_abs") else "scored",
                "set": name,
                "context_run": str(Path(run).relative_to(ROOT)) if Path(run).is_absolute() else str(run),
            })
        return items
    qids = data if isinstance(data, list) else data.get("ids") or data.get("question_ids")
    # No silent fallback: a set without its own pin must fail loudly (audit r1 #5).
    run = A72_PINS[name]
    return [
        {
            "qid": qid,
            "bucket": "abs_guard" if str(qid).endswith("_abs") else "scored",
            "set": name,
            "context_run": str(run.relative_to(ROOT)),
        }
        for qid in qids
    ]


def _load_preds(run: Path) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for line in (run / "predictions.jsonl").read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            out[row["question_id"]] = row
    return out


def _messages(question: str, question_date: str, memory: str, instr: str) -> list[dict]:
    user = READER_USER_TEMPLATE_V1.format(
        instructions=instr,
        memory=memory,
        current_date=question_date,
        question=question,
    )
    return [
        {"role": "system", "content": SYSTEM_READER_V1},
        {"role": "user", "content": user},
    ]


def _route_instr(question: str, question_type: str, routing: str) -> tuple[str, str]:
    if routing == "oracle":
        label = gold_to_route_label(question_type)
    else:
        label = classify_rules(question)
    methods = apply_route({"answer": "G-DIRECT", "no_illegal_abs": True, "temporal_always": True}, label)
    return instructions_for(methods, question_type=question_type), label


def _judge(
    llm: OpenRouterLLM | FakeLLM,
    *,
    qid: str,
    question_type: str,
    question: str,
    gold: str,
    answer: str,
    expect_abstain: bool,
) -> tuple[bool | None, str, str]:
    rule = abstention_rule_label(qid, answer)
    if rule is not None:
        return rule, f"rule:abstention:{'yes' if rule else 'no'}", "rule:abstention"
    prompt = get_anscheck_prompt(
        question_type, question, gold, answer, abstention=expect_abstain
    )
    judged = llm.chat(
        [{"role": "user", "content": prompt}],
        model=JUDGE,
        max_tokens=200,
        role="judge",
        temperature=0,
        fallbacks=[],
        prompt_version=JUDGE_PROMPT_V,
        setting="s",
    )
    return judge_label(judged.text), judged.text, judged.model


def _chat(llm: OpenRouterLLM | FakeLLM, msgs: list[dict], prompt_version: str, max_tokens: int, role: str = "read"):
    # Extraction calls use role="extract": the llm layer's reader-only "length without ANSWER:" retry loop
    # (10 uncounted requests, then abort) must not apply to notes that never contain ANSWER: (audit r3 #2).
    return llm.chat(
        msgs,
        model=NEMOTRON,
        max_tokens=max_tokens,
        role=role,
        temperature=0,
        fallbacks=[],
        prompt_version=prompt_version,
        setting="s",
    )


def _out_dir(arm: str, set_name: str, ts: str) -> Path:
    d = ROOT / "results" / "lme" / f"S13-{arm}__{set_name}" / ts
    d.mkdir(parents=True, exist_ok=True)
    return d


def run_arm(
    arm: str,
    set_name: str,
    items: list[dict],
    *,
    fake: bool,
    dry_run: bool,
    limit: int | None,
) -> dict[str, Any]:
    spec = ARMS[arm]
    if limit is not None:
        items = items[:limit]
    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    out = _out_dir(arm, set_name, ts)
    pred_path = out / "predictions.jsonl"
    calls_path = out / "calls.jsonl"
    missing: list[str] = []
    skipped_heldout = 0

    held = set(json.load(open(ROOT / "sets/confirm150.json"))) - set(
        json.load(open(ROOT / "sets/val40.json"))
    )

    llm: OpenRouterLLM | FakeLLM | None = None
    if not dry_run and not (spec["mode"] == "reuse" and not fake):
        # reuse still may need judge for non-abstain; always build llm unless dry
        pass
    if not dry_run:
        if fake:
            llm = FakeLLM()
            # FakeLLM has no Budget; give a stub so real_calls diffs stay 0.
            llm.budget = Budget(10_000)  # type: ignore[attr-defined]
        else:
            # room check for estimate
            day_path = day_file(ROOT, {"day_file": "results/lme/_budget/budget_day.json"})
            est = math.ceil(len(items) * spec.get("calls_per_qid", CALLS_PER_QID_EST))
            ensure_room(
                day_path,
                DAY_PLAN_CAP,
                est,
                soft_cap=750,
                approvals_path=ROOT / "results/lme/_budget/approvals.json",
            )
            key = os.environ.get("OPENROUTER_API_KEY")
            if not key:
                raise SystemExit("OPENROUTER_API_KEY required for real runs")
            os.environ["LME_ALLOW_PAID"] = "0"
            # CUR-RERUN must be a fresh live read; LME_REPLAY=1 would serve it from the s12 cache.
            if os.environ.get("LME_REPLAY") == "1":
                raise SystemExit("LME_REPLAY=1 is set: scored s13 runs must hit the live reader")
            llm = OpenRouterLLM(
                api_key=key,
                budget=Budget(est + 10),
                temperature=0.0,
                cache_dir=ROOT / "cache" / "llm" / "s" / "v2",
                setting="s",
            )

    if dry_run:
        return {
            "arm": arm,
            "set": set_name,
            "n": len(items),
            "dry_run": True,
            "mode": spec["mode"],
            "reasoning": spec.get("reasoning"),
        }

    assert llm is not None
    real_calls = 0
    rows: list[dict] = []
    parse_fail = 0
    truncated = 0

    # Cache preds/memories per context run
    preds_cache: dict[str, dict[str, dict]] = {}
    mem_cache: dict[str, dict[str, str]] = {}

    with pred_path.open("w", encoding="utf-8") as fh, calls_path.open(
        "w", encoding="utf-8"
    ) as calls_fh:
        for item in items:
            qid = item["qid"]
            if qid in held:
                skipped_heldout += 1
                print(f"HELD-OUT refuse {qid}", flush=True)
                continue
            run = ROOT / item["context_run"]
            key = str(run)
            if key not in preds_cache:
                preds_cache[key] = _load_preds(run)
                mem_cache[key] = load_memories(run)
            pred = preds_cache[key].get(qid)
            memory = mem_cache[key].get(qid)
            if pred is None or memory is None:
                missing.append(qid)
                print(f"MISSING context {qid} in {item['context_run']} — skip (no retrieve)", flush=True)
                continue

            question = pred["question"]
            qdate = pred.get("question_date") or ""
            qtype = pred.get("question_type") or ""
            gold = str(pred.get("gold") if pred.get("gold") is not None else "")
            expect_abs = qid.endswith("_abs") or bool(pred.get("deletion_abstention"))
            route_label = None
            reader_meta: dict[str, Any] = {}
            parse_fallback = False
            before = llm.budget.real_calls

            if spec["mode"] == "reuse":
                answer = pred.get("answer") or ""
                reader_raw = pred.get("reader_raw") or ""
                reader_model = "saved:A72"
                rule = abstention_rule_label(qid, answer)
                if rule is not None:
                    correct, judge_raw, judge_model = (
                        rule,
                        f"rule:abstention:{'yes' if rule else 'no'}",
                        "rule:abstention",
                    )
                elif fake:
                    correct = pred.get("judge_label")
                    judge_raw, judge_model = "reuse:saved", "saved"
                else:
                    # Non-abstain: re-apply current judge (batched path may differ).
                    correct, judge_raw, judge_model = _judge(
                        llm,
                        qid=qid,
                        question_type=qtype,
                        question=question,
                        gold=gold,
                        answer=answer,
                        expect_abstain=expect_abs,
                    )
            else:
                if spec["mode"] == "route":
                    instr, route_label = _route_instr(question, qtype, spec["routing"])
                else:
                    instr = spec["instr"]
                msgs = _messages(question, qdate, memory, instr)
                try:
                    if spec["mode"] in ("e2", "d2"):
                        # Extraction calls read only this qid's saved pack; compose sees the notes alone.
                        sessions = split_sessions(memory)
                        if spec["mode"] == "e2":
                            ext = _chat(llm, extract_all_messages(memory, question, qdate), f"s13-{spec['prompt']}-ext", 1200, role="extract")
                            exts = [ext]
                            notes = ext.text.strip() or "(no relevant notes were extracted)"
                        else:
                            exts = [
                                _chat(llm, extract_one_messages(sess, question, qdate), f"s13-{spec['prompt']}-ext", D2_EXTRACT_MAX_TOKENS, role="extract")
                                for sess in sessions
                            ]
                            notes = notes_block([(sess, e.text) for sess, e in zip(sessions, exts, strict=True)])
                            if llm.budget.real_calls - before > len(sessions) + 1:
                                if not fake:
                                    _persist_calls(arm, set_name, qid, llm.budget.real_calls - before, partial=True)
                                raise SystemExit(f"D2 per-qid call cap exceeded on {qid}")
                        for e in exts:
                            calls_fh.write(json.dumps({"role": "extract", "qid": qid, "model": e.model,
                                                       "real": bool(getattr(e, "real", True)), "retrieve": False,
                                                       "ts": _utc()}) + "\n")
                        reader_meta["extract_truncated"] = sum(1 for e in exts if e.finish_reason == "length")
                        reader_meta["n_extract_calls"] = len(exts)
                        reader_meta["extract_finish"] = [e.finish_reason for e in exts]
                        reader_meta["extract_tokens_out"] = [e.tokens_out for e in exts]
                        reader_meta["extract_prompt_sha256"] = hashlib.sha256(
                            (EXTRACT_ALL_INSTR if spec["mode"] == "e2" else EXTRACT_ONE_INSTR).encode("utf-8")
                        ).hexdigest()
                        reader_meta["notes"] = notes[:4000]
                        msgs = compose_messages(notes, question, qdate)
                        read = _chat(llm, msgs, f"s12-{spec['prompt']}", 1200)
                    else:
                        read = llm.chat(
                            msgs,
                            model=NEMOTRON,
                            max_tokens=1200,
                            role="read",
                            temperature=0,
                            fallbacks=[],
                            prompt_version=f"s12-{spec['prompt']}",
                            setting="s",
                            enable_reasoning=bool(spec.get("reasoning")),
                            reasoning_max_tokens=REASONING_MAX_TOKENS,
                        )
                except LLMCallError as exc:
                    print(f"INFRA ERROR reader {qid}: {exc}", flush=True)
                    if not fake:
                        _persist_calls(arm, set_name, qid, llm.budget.real_calls - before, partial=True)
                    raise
                reader_raw = read.text
                reader_model = read.model
                reader_meta = {
                    **reader_meta,
                    "finish_reason": read.finish_reason,
                    "tokens_in": read.tokens_in,
                    "tokens_out": read.tokens_out,
                    "prompt_sha256": hashlib.sha256(msgs[-1]["content"].encode("utf-8")).hexdigest(),
                }
                calls_fh.write(
                    json.dumps(
                        {
                            "role": "read",
                            "qid": qid,
                            "model": reader_model,
                            "real": bool(getattr(read, "real", True)),
                            "retrieve": False,
                            "ts": _utc(),
                        },
                        ensure_ascii=False,
                    )
                    + "\n"
                )
                answer, _cited, _fb = parse_reader(reader_raw)
                parse_fallback = bool(_fb)
                try:
                    correct, judge_raw, judge_model = _judge(
                        llm,
                        qid=qid,
                        question_type=qtype,
                        question=question,
                        gold=gold,
                        answer=answer,
                        expect_abstain=expect_abs,
                    )
                except LLMCallError as exc:
                    print(f"INFRA ERROR judge {qid}: {exc}", flush=True)
                    if not fake:
                        _persist_calls(arm, set_name, qid, llm.budget.real_calls - before, partial=True)
                    raise

            after = llm.budget.real_calls
            q_real = after - before
            real_calls += q_real
            if parse_fallback:
                parse_fail += 1
            if reader_meta.get("finish_reason") == "length":
                truncated += 1
            rec = {
                "arm": f"S13-{arm}",
                "question_id": qid,
                "bucket": item.get("bucket"),
                "set": set_name,
                "question": question,
                "question_type": qtype,
                "gold": gold,
                "answer": answer,
                "abstained": abstained(answer),
                # Hedged abstention (sentence buried in a long answer) is still scored as abstention;
                # flagged so the validity audit can review it (audit r1 #4).
                "abstain_long": bool(abstained(answer)) and len(answer) > 2 * len(ABSTAIN_TEXT),
                "parse_fallback": parse_fallback,
                **reader_meta,
                "judge_label": correct,
                "correct": correct,
                "reader_model": reader_model,
                "judge_model": judge_model,
                "judge_raw": (judge_raw or "")[:500],
                "reader_raw": (reader_raw or "")[:4000],
                "prompt": spec["prompt"],
                "reasoning": bool(spec.get("reasoning")),
                "route_label": route_label,
                "context_run": item["context_run"],
                "real_calls": q_real,
                "ts": _utc(),
            }
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            fh.flush()
            # Positive call log: read|judge only — never query/retrieve on replay path.
            if judge_model and judge_model != "saved":
                calls_fh.write(
                    json.dumps(
                        {
                            "role": "judge",
                            "qid": qid,
                            "model": judge_model,
                            "retrieve": False,
                            "ts": _utc(),
                        },
                        ensure_ascii=False,
                    )
                    + "\n"
                )
            calls_fh.flush()
            rows.append(rec)
            print(
                f"S13-{arm} {qid} correct={correct} abs={rec['abstained']} real={q_real}",
                flush=True,
            )
            if q_real and not fake:
                _persist_calls(arm, set_name, qid, q_real)

    metrics = {
        "n": len(rows),
        "n_correct": sum(1 for r in rows if r.get("correct") is True),
        "n_abstained": sum(1 for r in rows if r.get("abstained")),
        "accuracy": (
            sum(1 for r in rows if r.get("correct") is True) / len(rows) if rows else None
        ),
        "real_calls": real_calls,
        "parse_fail": parse_fail,
        "truncated_length": truncated,
        "parse_fail_rate": (parse_fail / len(rows) if rows else None),
        "missing_context": missing,
        "skipped_heldout": skipped_heldout,
        "fake": fake,
        "arm": f"S13-{arm}",
        "set": set_name,
        "reasoning_max_tokens": REASONING_MAX_TOKENS if spec.get("reasoning") else None,
    }
    (out / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    man = {
        "arch": f"S13-{arm}",
        "set": set_name,
        "setting": "s",
        "replay_only": True,
        "real_calls": real_calls,
        "fake": fake,
        "enable_reasoning": bool(spec.get("reasoning")),
        "reasoning_max_tokens": REASONING_MAX_TOKENS if spec.get("reasoning") else None,
        "reader": NEMOTRON,
        "judge": JUDGE,
        "ts": ts,
        "tag": "s13",
    }
    (out / "manifest.json").write_text(json.dumps(man, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(metrics, indent=2), flush=True)
    return {"metrics": metrics, "out": str(out), "rows": rows}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--arm", required=True, choices=sorted(ARMS))
    ap.add_argument("--set", required=True, choices=sorted(SET_FILES))
    ap.add_argument("--fake", action="store_true", help="FakeLLM, 0 OpenRouter calls")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--allow-fresh40", action="store_true")
    ap.add_argument("--list-arms", action="store_true")
    args = ap.parse_args()
    if args.list_arms:
        print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "instr"} for k, v in ARMS.items()}, indent=2))
        return
    if args.set == "fresh40" and not args.allow_fresh40:
        raise SystemExit("fresh40 is the frozen Phase C screen set; pass --allow-fresh40 only in Phase C")
    items = _load_set(args.set)
    # Any set named fresh* is a confirmation claim: it must be disjoint from every development set (leak guard).
    if args.set.startswith("fresh"):
        from lme.leak_guard import assert_disjoint

        assert_disjoint([it["qid"] for it in items], args.set)
    # smoke3 items from mini use partb smoke3 ids when set=smoke3 — use set file
    run_arm(args.arm, args.set, items, fake=args.fake, dry_run=args.dry_run, limit=args.limit)


if __name__ == "__main__":
    main()
