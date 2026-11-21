#!/usr/bin/env python3
"""s10 judge spot-check with rationale. Free Ultra only. No reader calls."""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from analysis.s10.judge_spotcheck import (
    SPOTCHECK_PROMPT_V,
    collect_targets,
    parse_spotcheck,
    spotcheck_prompt,
)
from lme.budget_day import add_calls, day_file, ensure_room, load_day_count
from lme.llm import Budget, OpenRouterLLM

JUDGE = "nvidia/nemotron-3-ultra-550b-a55b:free"
OUT = ROOT / "spec/stages/s10-error-analysis/checks/judge-spotcheck.jsonl"
SUMMARY = ROOT / "spec/stages/s10-error-analysis/checks/judge-spotcheck-summary.json"
LEDGER = ROOT / "spec/stages/s10-error-analysis/checks/budget-s10.jsonl"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=0, help="cap targets (0=all)")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    if os.environ.get("LME_ALLOW_PAID", "").strip() in {"1", "true", "yes"}:
        print("Refuse: unset LME_ALLOW_PAID for s10 (free only)", file=sys.stderr)
        return 2

    inst = json.loads(
        (ROOT / "spec/stages/s10-error-analysis/checks/a72-instability.json").read_text(
            encoding="utf-8"
        )
    )
    targets = collect_targets(ROOT, inst)
    if args.limit:
        targets = targets[: args.limit]
    print(f"targets={len(targets)} dry_run={args.dry_run}", flush=True)
    if args.dry_run:
        (ROOT / "spec/stages/s10-error-analysis/checks/judge-spotcheck-targets.json").write_text(
            json.dumps(targets, indent=2) + "\n", encoding="utf-8"
        )
        return 0

    budget_cfg = {"day_file": "results/lme/_budget/budget_day.json", "soft_cap": 750, "daily_cap": 950}
    dpath = day_file(ROOT, budget_cfg)
    ensure_room(
        dpath,
        950,
        len(targets),
        soft_cap=750,
        approvals_path=ROOT / "results/lme/_budget/approvals.json",
    )

    # Resume: skip already written qid+arm
    done: set[tuple[str, str]] = set()
    if OUT.exists():
        for line in OUT.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            done.add((row["arm"], row["qid"]))

    remaining = [t for t in targets if (t["arm"], t["qid"]) not in done]
    print(f"remaining={len(remaining)} already={len(done)}", flush=True)

    llm = OpenRouterLLM(
        api_key=os.environ["OPENROUTER_API_KEY"],
        budget=Budget(max(20, len(remaining) + 5)),
        temperature=0,
        cache_dir=None,  # do not disk-cache judge for spot-check (fresh rationale)
        setting="s",
        prompt_version=SPOTCHECK_PROMPT_V,
        default_fallbacks=[],
    )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    n_agree = 0
    n_disagree = 0
    n_parse_fail = 0
    real_before = llm.budget.real_calls

    with OUT.open("a", encoding="utf-8") as fh, LEDGER.open("a", encoding="utf-8") as led:
        for i, t in enumerate(remaining, 1):
            prompt = spotcheck_prompt(
                t["question_type"],
                t["question"],
                t["gold"],
                t["answer"],
                abstention=t["abstention"],
            )
            judged = llm.chat(
                [{"role": "user", "content": prompt}],
                model=JUDGE,
                max_tokens=120,
                role="judge",
                temperature=0,
                fallbacks=[],
                prompt_version=SPOTCHECK_PROMPT_V,
            )
            label, rationale = parse_spotcheck(judged.text)
            batched = t["batched_judge_label"] is True
            agrees = label is not None and label == batched
            if label is None:
                n_parse_fail += 1
            elif agrees:
                n_agree += 1
            else:
                n_disagree += 1
            rec = {
                "arm": t["arm"],
                "qid": t["qid"],
                "run_dir": t["run_dir"],
                "reason": t["reason"],
                "prompt_version": SPOTCHECK_PROMPT_V,
                "judge_model": judged.model,
                "batched_judge_label": batched,
                "spotcheck_label": label,
                "agrees_batched": agrees,
                "rationale": rationale,
                "raw": judged.text,
                "ts": datetime.now(timezone.utc).isoformat(),
            }
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            fh.flush()
            led.write(
                json.dumps(
                    {
                        "tag": "s10",
                        "step": "S2",
                        "role": "judge",
                        "model": judged.model,
                        "qid": t["qid"],
                        "arm": t["arm"],
                        "ts": rec["ts"],
                    }
                )
                + "\n"
            )
            led.flush()
            add_calls(dpath, 1)
            print(
                f"[{i}/{len(remaining)}] {t['arm']} {t['qid']} batched={batched} "
                f"spot={label} agree={agrees}",
                flush=True,
            )
            # free-tier pacing: client already spaces free calls; small extra pause
            time.sleep(0.2)

    real_used = llm.budget.real_calls - real_before
    # recompute summary over full file
    rows = [json.loads(l) for l in OUT.read_text(encoding="utf-8").splitlines() if l.strip()]
    n = len(rows)
    n_agree = sum(1 for r in rows if r.get("agrees_batched"))
    n_disagree = sum(
        1
        for r in rows
        if r.get("spotcheck_label") is not None and not r.get("agrees_batched")
    )
    n_parse_fail = sum(1 for r in rows if r.get("spotcheck_label") is None)
    disagree_rate = (n_disagree / n) if n else 0.0
    summary = {
        "n": n,
        "n_agree": n_agree,
        "n_disagree": n_disagree,
        "n_parse_fail": n_parse_fail,
        "disagree_rate": disagree_rate,
        "prompt_version": SPOTCHECK_PROMPT_V,
        "judge_model": JUDGE,
        "real_calls_this_invocation": real_used,
        "stop_if_gt_0_30": disagree_rate > 0.30,
        "day": load_day_count(dpath)[0],
        "day_count": load_day_count(dpath)[1],
    }
    SUMMARY.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 2 if summary["stop_if_gt_0_30"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
