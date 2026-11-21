#!/usr/bin/env python3
"""s10 second-rater: Ultra free assigns primary category on 25 rows. Free only."""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from analysis.s10.second_rater import (
    PROMPT_VERSION,
    build_prompt,
    cohens_kappa,
    parse_primary,
)
from lme.budget_day import add_calls, day_file, ensure_room
from lme.llm import Budget, OpenRouterLLM

JUDGE = "nvidia/nemotron-3-ultra-550b-a55b:free"
SAMPLE = ROOT / "spec/stages/s10-error-analysis/artifacts/second-rater-sample.json"
OUT = ROOT / "spec/stages/s10-error-analysis/checks/second-rater.jsonl"
SUMMARY = ROOT / "spec/stages/s10-error-analysis/checks/second-rater-summary.json"
LEDGER = ROOT / "spec/stages/s10-error-analysis/checks/budget-s10.jsonl"
TAXONOMY = ROOT / "spec/stages/s10-error-analysis/artifacts/taxonomy/categories.md"
CARDS = ROOT / "spec/stages/s10-error-analysis/artifacts/cards"
WAVE1 = ROOT / "spec/stages/s10-error-analysis/artifacts/taxonomy/wave1-primary.json"


def _taxonomy_defs() -> str:
    text = TAXONOMY.read_text(encoding="utf-8")
    # Keep definition sections only (drop long mapping notes if any)
    return text[:6000]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    if os.environ.get("LME_ALLOW_PAID", "").strip() in {"1", "true", "yes"}:
        print("Refuse: unset LME_ALLOW_PAID for s10 (free only)", file=sys.stderr)
        return 2

    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    rows = sample["rows"]
    print(f"sample={len(rows)} dry_run={args.dry_run}", flush=True)
    if args.dry_run:
        return 0

    # Ensure cards present
    missing = [r["card_id"] for r in rows if not (CARDS / f"{r['card_id']}.json").exists()]
    if missing:
        print(f"missing cards ({len(missing)}); rebuild first", file=sys.stderr)
        return 3

    budget_cfg = {"day_file": "results/lme/_budget/budget_day.json", "soft_cap": 750, "daily_cap": 950}
    dpath = day_file(ROOT, budget_cfg)
    ensure_room(
        dpath,
        950,
        len(rows),
        soft_cap=750,
        approvals_path=ROOT / "results/lme/_budget/approvals.json",
    )

    done: set[str] = set()
    if OUT.exists():
        for line in OUT.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            done.add(json.loads(line)["card_id"])
    remaining = [r for r in rows if r["card_id"] not in done]
    print(f"remaining={len(remaining)} already={len(done)}", flush=True)

    tax = _taxonomy_defs()
    llm = OpenRouterLLM(
        api_key=os.environ["OPENROUTER_API_KEY"],
        budget=Budget(max(20, len(remaining) + 5)),
        temperature=0,
        cache_dir=None,
        setting="s",
        prompt_version=PROMPT_VERSION,
        default_fallbacks=[],
    )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    real_before = llm.budget.real_calls
    with OUT.open("a", encoding="utf-8") as fh, LEDGER.open("a", encoding="utf-8") as led:
        for i, r in enumerate(remaining, 1):
            card = json.loads((CARDS / f"{r['card_id']}.json").read_text(encoding="utf-8"))
            prompt = build_prompt(card, tax)
            judged = llm.chat(
                [{"role": "user", "content": prompt}],
                model=JUDGE,
                max_tokens=120,
                role="judge",
                temperature=0,
                fallbacks=[],
                prompt_version=PROMPT_VERSION,
            )
            primary = parse_primary(judged.text)
            rec = {
                "card_id": r["card_id"],
                "primary_ref": r["primary_ref"],
                "primary_rater2": primary,
                "agree": primary == r["primary_ref"] if primary else False,
                "raw": judged.text,
                "judge_model": JUDGE,
                "prompt_version": PROMPT_VERSION,
                "ts": datetime.now(timezone.utc).isoformat(),
            }
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            fh.flush()
            led.write(
                json.dumps(
                    {
                        "tag": "s10",
                        "role": "second_rater",
                        "card_id": r["card_id"],
                        "model": JUDGE,
                        "ts": rec["ts"],
                    }
                )
                + "\n"
            )
            led.flush()
            add_calls(dpath, 1)
            print(
                f"[{i}/{len(remaining)}] {r['card_id']} ref={r['primary_ref']} "
                f"r2={primary} agree={rec['agree']}",
                flush=True,
            )

    # summary + kappa over all OUT rows in sample
    by_id = {r["card_id"]: r["primary_ref"] for r in rows}
    a: list[str] = []
    b: list[str] = []
    n_agree = 0
    n_parse_fail = 0
    for line in OUT.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        rec = json.loads(line)
        if rec["card_id"] not in by_id:
            continue
        if not rec.get("primary_rater2"):
            n_parse_fail += 1
            continue
        a.append(by_id[rec["card_id"]])
        b.append(rec["primary_rater2"])
        if rec.get("agree"):
            n_agree += 1
    kappa = cohens_kappa(a, b) if a else None
    summary = {
        "n": len(a) + n_parse_fail,
        "n_scored": len(a),
        "n_agree": n_agree,
        "n_parse_fail": n_parse_fail,
        "agree_rate": (n_agree / len(a)) if a else None,
        "cohens_kappa": kappa,
        "stop_if_kappa_lt_0_4": bool(kappa is not None and kappa < 0.4),
        "prompt_version": PROMPT_VERSION,
        "judge_model": JUDGE,
        "real_calls_this_invocation": llm.budget.real_calls - real_before,
        "wave1_ref": str(WAVE1.relative_to(ROOT)),
    }
    SUMMARY.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
