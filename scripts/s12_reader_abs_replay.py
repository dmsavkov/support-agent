#!/usr/bin/env python3
"""s12 Part B: reader-only replay on saved A72 contexts (no retrieval).

Arms:
  R0 — saved A72 answers (0 reader calls); score with abstention rule
  R1 — Nemotron free + INSTR_ABS_SOFT_V1
  R2 — Ernie free + INSTR_DIRECT_V1
  R3 — Ernie free + INSTR_ABS_SOFT_V1

Budget: stage ≤200 OpenRouter requests incl. judge. Real smoke3 first; stop on infra error.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from analysis.s10.prompts_extract import load_memories  # noqa: E402
from lme.budget_day import add_calls, day_file, ensure_room, load_day_count  # noqa: E402
from lme.judge_prompts import JUDGE_PROMPT_V, get_anscheck_prompt  # noqa: E402
from lme.llm import Budget, LLMCallError, OpenRouterLLM  # noqa: E402
from lme.parse import abstained, abstention_rule_label, judge_label, parse_reader  # noqa: E402
from lme.prompts import (  # noqa: E402
    INSTR_ABS_SOFT_V1,
    INSTR_DIRECT_V1,
    READER_USER_TEMPLATE_V1,
    SYSTEM_READER_V1,
)

STAGE = ROOT / "spec/stages/s12-reader-abs"
SET_PATH = STAGE / "artifacts" / "partb-set.json"
LEDGER = STAGE / "checks" / "budget-s12.jsonl"
STAGE_BUDGET_CAP = 200

NEMOTRON = "nvidia/nemotron-3.5-super-vl:free"
ERNIE = "baidu/ernie-5.5-flash-preview:free"
JUDGE = "nvidia/nemotron-3-ultra-550b-a55b:free"

ARMS = {
    "R0": {"reader": None, "prompt": "saved", "reuse": True},
    "R1": {"reader": NEMOTRON, "prompt": "abs_soft", "reuse": False},
    "R2": {"reader": ERNIE, "prompt": "direct", "reuse": False},
    "R3": {"reader": ERNIE, "prompt": "abs_soft", "reuse": False},
}


def _stage_spent() -> int:
    if not LEDGER.exists():
        return 0
    n = 0
    for line in LEDGER.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        rec = json.loads(line)
        n += int(rec.get("real_calls") or 0)
    return n


def _instr(kind: str) -> str:
    if kind == "abs_soft":
        return INSTR_ABS_SOFT_V1
    return INSTR_DIRECT_V1


def _messages(question: str, question_date: str, memory: str, prompt_kind: str) -> list[dict]:
    user = READER_USER_TEMPLATE_V1.format(
        instructions=_instr(prompt_kind),
        memory=memory,
        current_date=question_date,
        question=question,
    )
    return [
        {"role": "system", "content": SYSTEM_READER_V1},
        {"role": "user", "content": user},
    ]


def _score_bucket(qid: str, answer: str, correct: bool | None, bucket: str) -> str:
    did_abs = abstained(answer)
    if bucket == "abs_guard":
        if did_abs and correct:
            return "correct_abstain"
        if did_abs and not correct:
            return "wrong_abstain"
        if correct:
            return "over_answer_but_correct"  # unexpected
        return "over_answer"
    # over_abs
    if did_abs:
        return "abstained"
    if correct:
        return "correct"
    return "wrong_answer"


def _load_item_meta(item: dict) -> dict:
    run = ROOT / item["context_run"]
    preds = {}
    for line in (run / "predictions.jsonl").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        preds[row["question_id"]] = row
    pred = preds[item["qid"]]
    mems = load_memories(run)
    memory = mems.get(item["qid"])
    if not memory:
        raise RuntimeError(f"missing memory for {item['qid']} in {item['context_run']}")
    return {
        "qid": item["qid"],
        "bucket": item["bucket"],
        "set": item["set"],
        "question": pred["question"],
        "question_date": pred.get("question_date") or "",
        "question_type": pred.get("question_type") or "",
        "gold": pred.get("gold"),
        "memory": memory,
        "r0_answer": pred.get("answer") or "",
        "r0_raw": pred.get("reader_raw") or "",
        "r0_judge_label": pred.get("judge_label"),
        "expect_abstain": str(item["qid"]).endswith("_abs")
        or bool(pred.get("deletion_abstention")),
    }


def _judge(
    llm: OpenRouterLLM,
    *,
    qid: str,
    question_type: str,
    question: str,
    gold: str,
    answer: str,
    expect_abstain: bool,
) -> tuple[bool, str, str, bool]:
    rule = abstention_rule_label(qid, answer)
    if rule is not None:
        return rule, f"rule:abstention:{'yes' if rule else 'no'}", "rule:abstention", False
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
    return judge_label(judged.text), judged.text, judged.model, bool(judged.real)


def run_arm(
    arm: str,
    items: list[dict],
    *,
    dry_run: bool,
    llm: OpenRouterLLM | None,
) -> dict[str, Any]:
    spec = ARMS[arm]
    out_path = STAGE / "artifacts" / f"partb-{arm.lower()}.jsonl"
    done: dict[str, dict] = {}
    if out_path.exists():
        for line in out_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rec = json.loads(line)
                done[rec["qid"]] = rec

    remaining = [it for it in items if it["qid"] not in done]
    print(f"{arm}: done={len(done)} remaining={len(remaining)} dry_run={dry_run}", flush=True)
    if dry_run:
        return {"arm": arm, "done": len(done), "remaining": len(remaining), "dry_run": True}

    real_calls = 0
    with out_path.open("a", encoding="utf-8") as fh:
        for item in remaining:
            meta = _load_item_meta(item)
            before = llm.budget.real_calls if llm else 0
            if spec["reuse"]:
                answer = meta["r0_answer"]
                reader_raw = meta["r0_raw"]
                reader_model = "saved:A72"
                # Prefer rule; else reuse saved judge when not abstaining
                rule = abstention_rule_label(meta["qid"], answer)
                if rule is not None:
                    correct, judge_raw, judge_model = (
                        rule,
                        f"rule:abstention:{'yes' if rule else 'no'}",
                        "rule:abstention",
                    )
                else:
                    correct = meta["r0_judge_label"]
                    judge_raw = "reuse:saved"
                    judge_model = "saved"
            else:
                assert llm is not None
                msgs = _messages(
                    meta["question"], meta["question_date"], meta["memory"], spec["prompt"]
                )
                try:
                    read = llm.chat(
                        msgs,
                        model=spec["reader"],
                        max_tokens=1200,
                        role="read",
                        temperature=0,
                        fallbacks=[],
                        prompt_version=f"s12-{spec['prompt']}",
                        setting="s",
                    )
                except LLMCallError as exc:
                    print(f"INFRA ERROR reader {meta['qid']}: {exc}", flush=True)
                    raise
                answer, _cited, _fb = parse_reader(read.text)
                reader_raw = read.text
                reader_model = read.model
                try:
                    correct, judge_raw, judge_model, _jreal = _judge(
                        llm,
                        qid=meta["qid"],
                        question_type=meta["question_type"],
                        question=meta["question"],
                        gold=str(meta["gold"]),
                        answer=answer,
                        expect_abstain=meta["expect_abstain"],
                    )
                except LLMCallError as exc:
                    print(f"INFRA ERROR judge {meta['qid']}: {exc}", flush=True)
                    raise
            after = llm.budget.real_calls if llm else 0
            q_real = after - before
            real_calls += q_real
            outcome = _score_bucket(meta["qid"], answer, correct if isinstance(correct, bool) else None, meta["bucket"])
            rec = {
                "arm": arm,
                "qid": meta["qid"],
                "bucket": meta["bucket"],
                "set": meta["set"],
                "question": meta["question"],
                "question_type": meta["question_type"],
                "gold": meta["gold"],
                "answer": answer,
                "abstained": abstained(answer),
                "correct": correct,
                "outcome": outcome,
                "reader_model": reader_model,
                "judge_model": judge_model,
                "judge_raw": (judge_raw or "")[:500],
                "reader_raw": (reader_raw or "")[:2000],
                "prompt": spec["prompt"],
                "real_calls": q_real,
                "ts": datetime.now(timezone.utc).isoformat(),
            }
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            fh.flush()
            print(
                f"{arm} {meta['qid']} outcome={outcome} correct={correct} abs={rec['abstained']} real={q_real}",
                flush=True,
            )
            if llm and q_real:
                add_calls(day_file(ROOT, {"day_file": "results/lme/_budget/budget_day.json"}), q_real)
                with LEDGER.open("a", encoding="utf-8") as led:
                    led.write(
                        json.dumps(
                            {
                                "arm": arm,
                                "qid": meta["qid"],
                                "real_calls": q_real,
                                "ts": datetime.now(timezone.utc).isoformat(),
                            }
                        )
                        + "\n"
                    )

    # reload all
    rows = []
    if out_path.exists():
        for line in out_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rows.append(json.loads(line))
    return {"arm": arm, "rows": rows, "real_calls_this_pass": real_calls, "path": str(out_path)}


def summarize(arm_rows: dict[str, list[dict]]) -> dict:
    report: dict[str, Any] = {"arms": {}, "flips_vs_r0": []}
    r0 = {r["qid"]: r for r in arm_rows.get("R0", [])}
    for arm, rows in arm_rows.items():
        over = [r for r in rows if r["bucket"] == "over_abs"]
        guard = [r for r in rows if r["bucket"] == "abs_guard"]
        def _count(xs, key):
            return sum(1 for r in xs if r["outcome"] == key)
        report["arms"][arm] = {
            "over_abs": {
                "n": len(over),
                "correct": _count(over, "correct"),
                "wrong_answer": _count(over, "wrong_answer"),
                "abstained": _count(over, "abstained"),
            },
            "abs_guard": {
                "n": len(guard),
                "correct_abstain": _count(guard, "correct_abstain"),
                "over_answer": _count(guard, "over_answer"),
                "wrong_abstain": _count(guard, "wrong_abstain"),
            },
        }
        if arm == "R0":
            continue
        for r in rows:
            base = r0.get(r["qid"])
            if not base:
                continue
            if (base.get("outcome"), base.get("answer")) != (r.get("outcome"), r.get("answer")):
                report["flips_vs_r0"].append(
                    {
                        "arm": arm,
                        "qid": r["qid"],
                        "bucket": r["bucket"],
                        "question": r.get("question"),
                        "gold": r.get("gold"),
                        "r0_outcome": base.get("outcome"),
                        "r0_answer": base.get("answer"),
                        "r0_correct": base.get("correct"),
                        "new_outcome": r.get("outcome"),
                        "new_answer": r.get("answer"),
                        "new_correct": r.get("correct"),
                    }
                )
    # Falsifier on R1
    r1 = arm_rows.get("R1") or []
    r1_over = [r for r in r1 if r["bucket"] == "over_abs"]
    r0_over_abs = [r0[q] for q in {r["qid"] for r in r1_over} if q in r0 and r0[q].get("outcome") == "abstained"]
    converted = []
    for base in r0_over_abs:
        cur = next((r for r in r1_over if r["qid"] == base["qid"]), None)
        if cur and cur["outcome"] != "abstained":
            converted.append(cur)
    n_conv = len(converted)
    n_wrong = sum(1 for r in converted if r["outcome"] == "wrong_answer")
    n_ok = sum(1 for r in converted if r["outcome"] == "correct")
    falsifier = None
    if n_conv and n_wrong > n_ok:
        falsifier = (
            f"FALSIFIER: of {n_conv} R0 abstentions that R1 answered, "
            f"{n_wrong} became WRONG vs {n_ok} correct — prompt mostly hid reading failures."
        )
    elif n_conv:
        falsifier = (
            f"of {n_conv} R0 abstentions that R1 answered, "
            f"{n_ok} correct vs {n_wrong} wrong — prompt helped more than it hid."
        )
    else:
        falsifier = "no R0 OVER-ABS abstentions converted by R1 (or none in set)."
    report["falsifier"] = falsifier
    report["falsifier_counts"] = {
        "r0_abstained_in_over": len(r0_over_abs),
        "converted": n_conv,
        "converted_correct": n_ok,
        "converted_wrong": n_wrong,
    }
    return report


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--smoke", action="store_true", help="run smoke3 only (R1 path)")
    parser.add_argument("--arms", default="R0,R1,R2,R3")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    if os.environ.get("LME_ALLOW_PAID", "").strip() in {"1", "true", "yes"}:
        print("Refuse: unset LME_ALLOW_PAID (free only)", file=sys.stderr)
        return 2

    payload = json.loads(SET_PATH.read_text(encoding="utf-8"))
    items = payload["items"]
    if args.smoke:
        smoke_ids = set(payload["smoke3"])
        items = [it for it in items if it["qid"] in smoke_ids]
        # smoke uses R1 only (plus R0 offline)
        arm_names = ["R0", "R1"]
    else:
        arm_names = [a.strip() for a in args.arms.split(",") if a.strip()]

    spent = _stage_spent()
    print(f"stage_spent={spent}/{STAGE_BUDGET_CAP} n_items={len(items)} arms={arm_names}", flush=True)
    if spent >= STAGE_BUDGET_CAP:
        print("stage budget exhausted", file=sys.stderr)
        return 3

    need_llm = any(not ARMS[a]["reuse"] for a in arm_names)
    llm = None
    if need_llm and not args.dry_run:
        # rough estimate: 2 calls/q for each live arm
        live_arms = sum(1 for a in arm_names if not ARMS[a]["reuse"])
        estimate = live_arms * len(items) * 2
        remaining_stage = STAGE_BUDGET_CAP - spent
        if estimate > remaining_stage + 20:
            # allow slight under-estimate slack; hard stop if wildly over
            print(
                f"estimate {estimate} exceeds remaining stage budget {remaining_stage}",
                file=sys.stderr,
            )
            return 3
        budget_cfg = {
            "day_file": "results/lme/_budget/budget_day.json",
            "soft_cap": 750,
            "daily_cap": 950,
        }
        dpath = day_file(ROOT, budget_cfg)
        ensure_room(
            dpath,
            950,
            min(estimate, remaining_stage),
            soft_cap=750,
            approvals_path=ROOT / "results/lme/_budget/approvals.json",
        )
        llm = OpenRouterLLM(
            api_key=os.environ.get("OPENROUTER_API_KEY", ""),
            budget=Budget(max(20, remaining_stage + 5)),
            temperature=0,
            cache_dir=ROOT / "cache" / "llm" / "s" / "v2",
            setting="s",
            prompt_version="s12-reader-abs",
            default_fallbacks=[],
        )

    arm_rows: dict[str, list[dict]] = {}
    try:
        for arm in arm_names:
            result = run_arm(arm, items, dry_run=args.dry_run, llm=llm)
            if args.dry_run:
                continue
            arm_rows[arm] = result["rows"]
            spent = _stage_spent()
            print(f"after {arm}: stage_spent={spent}/{STAGE_BUDGET_CAP}", flush=True)
            if spent > STAGE_BUDGET_CAP:
                print("STOP: exceeded stage budget", file=sys.stderr)
                return 4
    except LLMCallError as exc:
        err_path = STAGE / "checks" / "infra-error.json"
        err_path.write_text(
            json.dumps(
                {"error": str(exc), "ts": datetime.now(timezone.utc).isoformat()},
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        print(f"STOP on infra error: {exc}", file=sys.stderr)
        return 5

    if args.dry_run:
        return 0

    # For full run, load all arm files even if not requested this pass
    if not args.smoke:
        for arm in ARMS:
            path = STAGE / "artifacts" / f"partb-{arm.lower()}.jsonl"
            if path.exists():
                arm_rows[arm] = [
                    json.loads(line)
                    for line in path.read_text(encoding="utf-8").splitlines()
                    if line.strip()
                ]

    report = summarize(arm_rows)
    report["stage_spent"] = _stage_spent()
    report["smoke"] = bool(args.smoke)
    report["n_items"] = len(items)
    out = STAGE / ("checks/partb-smoke3-report.json" if args.smoke else "checks/partb-report.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report["arms"], indent=2))
    print(report.get("falsifier"))
    print(f"wrote {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
