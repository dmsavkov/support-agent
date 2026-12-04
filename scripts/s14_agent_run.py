#!/usr/bin/env python3
"""s14 G0 agent runner (methods.md section 7): JSON-tool loop over the packed sessions.

  python3 scripts/s14_agent_run.py --variant G0 --model NEM --pack-run results/lme/S14-PACK-A75-M__union61/<ts> \\
      --set-name debug8_g0 --set-status diagnostic --limit 3

G0 tools: open_session(id), answer(text, evidence_session_ids). The controller enforces the step cap;
later_mentions is not on the arm, so update/temporal rows are not gated (plan.md Agents).
The model must emit one JSON object per turn: {"tool":"...","args":{...}}. No native tool API.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
from datetime import date, datetime, timezone
from pathlib import Path

from loguru import logger

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from analysis.s10.prompts_extract import load_memories  # noqa: E402
from lme import s14_budget  # noqa: E402
from lme.budget_day import add_calls, day_file  # noqa: E402
from lme.s14_agent import STEP_CAP, Controller, Session, Store, classify  # noqa: E402
from scripts import s14_extract_run as xr  # noqa: E402
from scripts import s14_replay as rp  # noqa: E402

G0_TOOLS = frozenset({"open_session", "answer"})
G3_TOOLS = frozenset({"open_session", "later_mentions", "neighbors", "search", "answer"})
# ≤6 agent steps + 1 judge. Pad for refusals / parse retries.
CALLS_PER_QID = 8.0
VARIANTS = {
    "G0": {
        "tools": G0_TOOLS,
        # Soft nudge only: do not code-force opens (G0 must stay a weak floor if the model skips browse).
        "blurb": (
            "You may ONLY call open_session(id) and answer(text, evidence_session_ids). "
            "Browse with open_session before answer — open at least one relevant session, then answer from what you read."
        ),
    },
    "G3": {
        "tools": G3_TOOLS,
        "blurb": (
            "Tools: open_session(id), later_mentions(entity), neighbors(id), search(keywords, start?, end?), "
            "answer(text, evidence_session_ids). "
            "For update/temporal questions call later_mentions once before answer. "
            "Browse before answering."
        ),
    },
}


def _utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _parse_date(label: str) -> date:
    m = re.match(r"(\d{4}-\d{2}-\d{2})", label.strip())
    if not m:
        return date(1970, 1, 1)
    y, mo, d = map(int, m.group(1).split("-"))
    return date(y, mo, d)


def store_from_memory(memory: str) -> Store:
    sessions = [
        Session(sid, _parse_date(dlabel), text)
        for sid, dlabel, text in xr.split_sessions(memory)
        if text.strip()
    ]
    return Store(sessions)


def _parse_tool(raw: str) -> tuple[str, dict] | None:
    """Extract the first JSON object with a `tool` field. Must allow nested `args` braces."""
    text = raw or ""
    start = text.find("{")
    dec = json.JSONDecoder()
    while start >= 0:
        try:
            obj, _end = dec.raw_decode(text[start:])
        except json.JSONDecodeError:
            start = text.find("{", start + 1)
            continue
        if isinstance(obj, dict) and obj.get("tool"):
            args = obj.get("args") if isinstance(obj.get("args"), dict) else {}
            tool = str(obj["tool"]).strip()
            if tool:
                return tool, {str(k): v for k, v in args.items()}
        start = text.find("{", start + 1)
    return None


def _system(variant: str, session_ids: list[str]) -> str:
    blurb = VARIANTS[variant]["blurb"]
    return (
        "You answer a question by browsing memory sessions with tools.\n"
        f"{blurb}\n"
        "Each reply MUST be a single JSON object: {\"tool\":\"<name>\",\"args\":{...}}.\n"
        "open_session args: {\"id\":\"<session id>\"}.\n"
        "answer args: {\"text\":\"<short answer>\",\"evidence_session_ids\":[\"id\",...]}.\n"
        f"Available session ids: {', '.join(session_ids)}.\n"
        f"Hard limit: {STEP_CAP} tool calls; at the limit you must answer."
    )


def _run_qid(llm, *, variant: str, model_id: str, setting: str, pred: dict, memory: str, fake: bool) -> dict:
    store = store_from_memory(memory)
    qtype = str(pred.get("question_type") or "other")
    # Map LongMemEval types onto the controller's gate labels when later_mentions exists; G0 ignores the gate.
    predicted = "update" if "update" in qtype else ("temporal" if "temporal" in qtype else "other")
    ctrl = Controller(pred["question_id"], predicted, store, allowed_tools=VARIANTS[variant]["tools"])
    ids = [s.id for s in store.sessions]
    messages = [
        {"role": "system", "content": _system(variant, ids)},
        {
            "role": "user",
            "content": (
                f"Question date: {pred.get('question_date') or ''}\n"
                f"Question: {pred['question']}\n"
                "First tool call should be open_session on a promising id (not answer)."
            ),
        },
    ]
    parse_fail = 0
    while ctrl.answer_text is None and ctrl.steps < STEP_CAP + 2:
        if fake:
            # Deterministic: open first session then answer gold-ish stub.
            if ctrl.steps == 0 and ids:
                out = ctrl.call("open_session", id=ids[0])
                messages.append({"role": "assistant", "content": json.dumps({"tool": "open_session", "args": {"id": ids[0]}})})
                messages.append({"role": "user", "content": json.dumps(out)[:2000]})
                continue
            ctrl.call("answer", text=str(pred.get("gold") or "unknown"), evidence_session_ids=ids[:1])
            break
        raw = llm.chat(
            messages,
            model=model_id,
            max_tokens=400,
            role="agent",
            temperature=0,
            fallbacks=[],
            prompt_version="s14-g0-v1",
            setting=setting,
        )
        messages.append({"role": "assistant", "content": raw.text or ""})
        parsed = _parse_tool(raw.text or "")
        if parsed is None:
            parse_fail += 1
            messages.append({"role": "user", "content": "Reply with ONLY one JSON tool object."})
            if parse_fail >= 3:
                ctrl.call("answer", text="I don't know", evidence_session_ids=[])
                break
            continue
        tool, args = parsed
        # Normalize open_session id key.
        if tool == "open_session" and "id" not in args and "session_id" in args:
            args = {**args, "id": args["session_id"]}
        if tool == "neighbors" and "id" not in args and "session_id" in args:
            args = {**args, "id": args["session_id"]}
        # search date_range → start/end if the model emits a single range field
        if tool == "search" and "date_range" in args and "start" not in args:
            args = {k: v for k, v in args.items() if k != "date_range"}
        out = ctrl.call(tool, **args)
        messages.append({"role": "user", "content": json.dumps(out, default=str)[:4000]})
        if ctrl.answer_text is not None:
            break
    if ctrl.answer_text is None:
        ctrl.call("answer", text="I don't know", evidence_session_ids=list(dict.fromkeys(ctrl.opened))[:3])
    return {
        "answer": ctrl.answer_text or "",
        "evidence_session_ids": list(ctrl.answer_evidence),
        "opened": list(ctrl.opened),
        "steps": ctrl.steps,
        "gate_waived": ctrl.gate_waived,
        "agent_log": [s.__dict__ for s in ctrl.log],
        "ctrl": ctrl,
    }


def run(args: argparse.Namespace) -> dict:
    pack = Path(args.pack_run)
    preds = rp._load_preds(pack)
    todo = list(args.qids) if args.qids else list(preds)
    if args.limit:
        todo = todo[: args.limit]
    mems = load_memories(pack, set(todo))
    model_label = args.model
    arm = f"S14-{args.variant}-{model_label}"
    run_id = f"{arm}__{args.set_name}__rep{args.replicate}"
    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    out = ROOT / "results/lme" / run_id / ts
    out.mkdir(parents=True, exist_ok=True)
    est = max(1, math.ceil(len(todo) * CALLS_PER_QID))
    s14_budget.check(ROOT, run_id, est, remote=s14_budget.remote_used())
    llm = rp._make_llm(args.fake, est, run_id)
    model_id = rp.MODELS[model_label]

    pred_path = out / "predictions.jsonl"
    agent_path = out / "agent.jsonl"
    n_correct = 0
    for qid in todo:
        pred = preds[qid]
        memory = mems.get(qid)
        if memory is None:
            raise SystemExit(f"missing memory for {qid}")
        b0 = llm.budget.real_calls
        b_att = llm.budget.attempts
        b_429 = llm.budget.attempts_429
        got = _run_qid(
            llm,
            variant=args.variant,
            model_id=model_id,
            setting=run_id,
            pred=pred,
            memory=memory,
            fake=args.fake,
        )
        correct, judge_raw, judge_model = rp._judge(
            llm,
            qid=qid,
            qtype=pred.get("question_type") or "",
            question=pred["question"],
            gold=pred.get("gold") or "",
            answer=got["answer"],
            expect_abstain=qid.endswith("_abs"),
            setting=run_id,
        )
        gold_ids = set(pred.get("gold_session_ids") or pred.get("answer_session_ids") or [])
        bucket = classify(got["ctrl"], gold_ids, correct)
        n_correct += int(bool(correct))
        q_real = llm.budget.real_calls - b0
        row = {
            "arm": arm,
            "question_id": qid,
            "replicate": args.replicate,
            "model_label": model_label,
            "set": args.set_name,
            "set_status": args.set_status,
            "question": pred["question"],
            "question_type": pred.get("question_type"),
            "gold": pred.get("gold"),
            "answer": got["answer"],
            "correct": correct,
            "judge_label": correct,
            "judge_model": judge_model,
            "judge_raw": (judge_raw or "")[:500],
            "bucket": bucket,
            "steps": got["steps"],
            "opened": got["opened"],
            "evidence_session_ids": got["evidence_session_ids"],
            "gate_waived": got["gate_waived"],
            "real_calls": q_real,
        }
        with pred_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")
        with agent_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"qid": qid, "steps": got["agent_log"], "bucket": bucket}) + "\n")
        rp._flush_events(llm, out, run_id)
        if not args.fake:
            add_calls(day_file(ROOT, {"day_file": s14_budget.DAY_FILE}), q_real)
            s14_budget.record_attempts(
                ROOT,
                arm=arm,
                qid=qid,
                attempts=llm.budget.attempts - b_att,
                attempts_429=llm.budget.attempts_429 - b_429,
                usable=q_real,
            )
        logger.info("{} {} correct={} bucket={} steps={} real={}", arm, qid, correct, bucket, got["steps"], q_real)

    metrics = {
        "arm": arm,
        "run_id": run_id,
        "status": "success",
        "n": len(todo),
        "n_correct": n_correct,
        "real_calls": llm.budget.real_calls,
        "fake": args.fake,
    }
    (out / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    (out / "manifest.json").write_text(
        json.dumps(
            {
                **metrics,
                "variant": args.variant,
                "pack_run": str(pack),
                "set_status": args.set_status,
                "ts": ts,
                "started": _utc(),
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    logger.info("done {}", metrics)
    return metrics


def main() -> None:
    try:
        from dotenv import load_dotenv

        load_dotenv(ROOT / ".env")
    except ImportError:
        pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--variant", required=True, choices=sorted(VARIANTS))
    ap.add_argument("--model", required=True, choices=sorted(rp.MODELS))
    ap.add_argument("--pack-run", required=True, type=Path)
    ap.add_argument("--set-name", required=True)
    ap.add_argument("--set-status", required=True, choices=["clean", "selected", "diagnostic", "retired"])
    ap.add_argument("--replicate", type=int, default=1)
    ap.add_argument("--qids", nargs="*")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--fake", action="store_true")
    args = ap.parse_args()
    run(args)


if __name__ == "__main__":
    main()
