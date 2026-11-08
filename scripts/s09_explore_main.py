#!/usr/bin/env python3
"""s09 exploration: main hard30 arms from running-more-2 (P1→P4). Soft 750."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lme.config import load_run_config
from lme.pipeline import estimate_calls
from lme.runner import execute

SOFT = 750
SET = "sets/lme-hard30.json"
# Priority order from running-more-2 / plan exploration batch.
ARMS = [
    "A01",
    "A02",
    "A03",
    "A04",
    "A48",
    "A50",
    "A81",
    "A82",
    "A74",
    "A61",
]


def day_count() -> tuple[str, int]:
    from lme.budget_day import load_day_count

    return load_day_count(ROOT / "results/lme/_budget/budget_day.json")


def git_clean() -> bool:
    out = subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True)
    return not bool(out.strip())


def commit_results(msg: str) -> None:
    subprocess.check_call(["git", "add", "-A", "results/lme", "results/legal"], cwd=ROOT)
    staged = subprocess.check_output(
        ["git", "diff", "--cached", "--name-only"], cwd=ROOT, text=True
    )
    if not staged.strip():
        print("nothing to commit", flush=True)
        return
    subprocess.check_call(["git", "commit", "-m", msg], cwd=ROOT)


def estimate_for(arch: str, n_q: int) -> int:
    cfg = load_run_config(ROOT, arch)
    # Prefer batch-judge reality for store-all arms; keep tree write pad for A61.
    est = estimate_calls(cfg["methods"], n_sessions=40, n_questions=n_q)
    batched = n_q + (n_q + 7) // 8  # reads + judge batches
    methods = cfg["methods"]
    if methods.get("store") == "C-TREE" or methods.get("tree"):
        return est
    if methods.get("context") in {"F-FULL", "F-ORACLE", "F-NONE"}:
        return batched
    return max(batched, min(est, n_q * 3))


def main() -> int:
    remaining: list[str] = []
    for arch in ARMS:
        if not git_clean():
            commit_results(f"s09 explore: checkpoint before {arch}")
        est = estimate_for(arch, 30)
        day, count = day_count()
        if count + est > SOFT:
            remaining = ARMS[ARMS.index(arch) :]
            print(
                json.dumps(
                    {
                        "SOFT_CAP": True,
                        "before": arch,
                        "day": day,
                        "count": count,
                        "est": est,
                        "remaining": remaining,
                    }
                ),
                flush=True,
            )
            (ROOT / "spec/stages/s09-new-runs/checks/explore-main-queue.json").write_text(
                json.dumps({"remaining": remaining, "day": day, "count": count}, indent=2)
                + "\n",
                encoding="utf-8",
            )
            return 2
        print(f"\n=== {arch} hard30 est≈{est} day={day} count={count} ===", flush=True)
        out = execute(ROOT, arch, "real", set_path=SET, batch_judge=8)
        print("wrote", out, flush=True)
        commit_results(f"s09 explore hard30 {arch}")
    day, count = day_count()
    print(json.dumps({"explore_main_done": True, "day": day, "count": count}), flush=True)
    queue = ROOT / "spec/stages/s09-new-runs/checks/explore-main-queue.json"
    if queue.exists():
        queue.unlink()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
