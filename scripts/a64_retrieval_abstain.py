#!/usr/bin/env python3
"""A64-retrieval: abstain when verbal conf < 0.4 OR normalised RRF conf < 0.55.

0-read post-process on an A64 predictions.jsonl. Re-judges only rows whose
answer changed (≤ 4 judge calls on hard30).
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lme.judge_prompts import get_anscheck_prompt
from lme.llm import Budget, OpenRouterLLM
from lme.metrics import summarize
from lme.parse import abstained, judge_label
from lme.prompts import ABSTAIN_TEXT

VERBAL_TAU = 0.4
RRF_TAU = 0.55


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", required=True, type=Path, help="A64 run directory")
    parser.add_argument("--fake", action="store_true")
    parser.add_argument("--batch-judge", type=int, default=8)
    args = parser.parse_args()
    run = args.run if args.run.is_absolute() else ROOT / args.run
    rows = [
        json.loads(line)
        for line in (run / "predictions.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    changed = []
    out_rows = []
    for row in rows:
        verbal = row.get("confidence")
        rrf = row.get("rrf_confidence")
        new = dict(row)
        should = False
        if verbal is not None and float(verbal) < VERBAL_TAU:
            should = True
        if rrf is not None and float(rrf) < RRF_TAU:
            should = True
        if should and not abstained(row.get("answer") or ""):
            new["answer"] = ABSTAIN_TEXT
            new["abstained"] = True
            new["a64_retrieval"] = True
            new["judge_label"] = None
            new["judge_raw"] = "pending"
            changed.append(new)
        out_rows.append(new)

    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    out = ROOT / "results" / "lme" / "A64-retrieval" / stamp
    out.mkdir(parents=True, exist_ok=True)

    if changed and not args.fake:
        from lme.config import load_run_config
        from lme.batching import JudgeItem
        from lme.judge_batch import run_judge_pass

        cfg = load_run_config(ROOT, "A64")
        budget = Budget(max_calls=max(8, len(changed) + 2))
        llm = OpenRouterLLM(budget=budget, cache_root=ROOT / "cache")
        items = [
            JudgeItem(
                item_id=row["question_id"],
                question_type=row.get("question_type") or "",
                question=row["question"],
                gold=row["gold"],
                answer=row["answer"],
                abstention=bool(
                    str(row["question_id"]).endswith("_abs")
                    or row.get("deletion_abstention")
                ),
            )
            for row in changed
        ]
        judged = run_judge_pass(
            llm,
            items,
            model=cfg["judge"]["model"],
            max_tokens=int(cfg["judge"].get("max_tokens") or 200),
            fallbacks=list(cfg["judge"].get("fallbacks") or []),
            batch_size=int(args.batch_judge),
            prompt_version=cfg.get("prompts", {}).get("version") or "v1",
            setting=cfg["data"]["setting"],
            seed=int(cfg.get("seed") or 42),
        )
        by_id = {item.item_id: item for item in judged}
        for row in out_rows:
            item = by_id.get(row["question_id"])
            if item is None:
                continue
            row["judge_raw"] = item.raw_text
            row["judge_label"] = judge_label(item.raw_text)
            row["judge_model"] = item.model
    elif changed and args.fake:
        for row in changed:
            row["judge_raw"] = "yes"
            row["judge_label"] = True
            row["judge_model"] = "fake-judge"

    with (out / "predictions.jsonl").open("w", encoding="utf-8") as handle:
        for row in out_rows:
            handle.write(json.dumps(row) + "\n")
    metrics = summarize(out_rows)
    metrics["n_changed"] = len(changed)
    metrics["source_run"] = str(run)
    (out / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    (out / "manifest.json").write_text(
        json.dumps(
            {
                "arch": "A64-retrieval",
                "parent_run": str(run),
                "verbal_tau": VERBAL_TAU,
                "rrf_tau": RRF_TAU,
                "n_changed": len(changed),
                "llm_calls": 0 if args.fake else len(changed),  # upper bound; batch may be less
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"wrote {out} changed={len(changed)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
