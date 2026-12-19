#!/usr/bin/env python3
"""Re-judge saved s14 answers with VL. Writes a sidecar; does not overwrite Ultra labels."""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lme import s14_budget  # noqa: E402
from lme.budget_day import add_calls, day_file  # noqa: E402
from lme.judge_prompts import JUDGE_PROMPT_V, get_anscheck_prompt  # noqa: E402
from lme.llm import Budget, LLMCallError, OpenRouterLLM  # noqa: E402
from lme.parse import abstention_rule_label, judge_label  # noqa: E402
from lme.s14_log import enter_s14_mode, write_calls_jsonl  # noqa: E402

VL = "nvidia/nemotron-3.5-super-vl:free"


def latest_preds(run_id: str) -> Path:
    runs = sorted((ROOT / "results/lme" / run_id).glob("*/predictions.jsonl"))
    if not runs:
        raise SystemExit(f"missing {run_id}")
    return runs[-1]


def llm_rows(run_id: str, *, abs_only: bool) -> list[dict]:
    rows = [json.loads(line) for line in latest_preds(run_id).read_text(encoding="utf-8").splitlines() if line.strip()]
    out = []
    for row in rows:
        if abs_only and not str(row["question_id"]).endswith("_abs"):
            continue
        if abstention_rule_label(row["question_id"], row.get("answer") or "") is not None:
            continue
        if str(row.get("judge_model") or "").startswith("rule:"):
            continue
        out.append(row)
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--run-id", action="append", required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--setting", default="s16-vl-rejudge")
    ap.add_argument("--abs-only", action="store_true", help="rejudge only *_abs rows that missed the abstention rule")
    args = ap.parse_args()
    enter_s14_mode()
    todo: list[tuple[str, dict]] = []
    for rid in args.run_id:
        for row in llm_rows(rid, abs_only=args.abs_only):
            todo.append((rid, row))
    s14_budget.check(ROOT, "S16-VL-rejudge", max(1, len(todo)), remote=s14_budget.remote_used())
    args.out.mkdir(parents=True, exist_ok=True)
    llm = OpenRouterLLM(
        api_key=os.environ["OPENROUTER_API_KEY"],
        budget=Budget(len(todo) + 10),
        temperature=0.0,
        cache_dir=ROOT / "cache" / "llm" / "s14" / "v2",
        setting=args.setting,
    )
    rows_out = []
    try:
        for i, (rid, row) in enumerate(todo, 1):
            expect_abs = str(row["question_id"]).endswith("_abs") or bool(row.get("deletion_abstention"))
            prompt = get_anscheck_prompt(
                row.get("question_type") or "",
                row["question"],
                str(row.get("gold") or ""),
                row.get("answer") or "",
                abstention=expect_abs,
            )
            judged = llm.chat(
                [{"role": "user", "content": prompt}],
                model=VL,
                max_tokens=200,
                role="judge",
                temperature=0,
                fallbacks=[],
                prompt_version=JUDGE_PROMPT_V,
                setting=args.setting,
            )
            vl = judge_label(judged.text)
            rec = {
                "run_id": rid,
                "question_id": row["question_id"],
                "ultra_label": bool(row.get("judge_label")),
                "vl_label": vl,
                "agree": vl == bool(row.get("judge_label")),
                "ultra_raw": row.get("judge_raw"),
                "vl_raw": (judged.text or "")[:300],
                "vl_model": judged.model,
                "answer": row.get("answer"),
            }
            rows_out.append(rec)
            print(
                f"{i}/{len(todo)} {rid} {row['question_id']} ultra={rec['ultra_label']} vl={vl} agree={rec['agree']}",
                flush=True,
            )
            if llm.attempt_events:
                write_calls_jsonl(llm.attempt_events, args.out / "calls.jsonl", "S16-VL-rejudge")
                llm.attempt_events.clear()
    except LLMCallError as exc:
        print("STOPPED", exc)
        raise SystemExit(4) from exc
    finally:
        n = llm.budget.real_calls
        add_calls(day_file(ROOT, {"day_file": s14_budget.DAY_FILE}), n)
        s14_budget.record_attempts(
            ROOT,
            arm="S16-VL-rejudge",
            qid="batch",
            attempts=llm.budget.attempts,
            attempts_429=llm.budget.attempts_429,
            usable=n,
        )
    agree = sum(1 for r in rows_out if r["agree"])
    payload = {
        "judge": VL,
        "setting": args.setting,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "n": len(rows_out),
        "agree": agree,
        "disagree": len(rows_out) - agree,
        "agree_rate": round(agree / len(rows_out), 3) if rows_out else None,
        "real_calls": llm.budget.real_calls,
        "run_ids": args.run_id,
        "rows": rows_out,
    }
    (args.out / "agreement.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: payload[k] for k in payload if k != "rows"}, indent=2))


if __name__ == "__main__":
    main()
