#!/usr/bin/env python3
"""A72 hard30 rerun + G2 under UTC day soft 750. Commits after each arm."""

from __future__ import annotations

import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lme.config import load_run_config
from lme.pipeline import estimate_calls
from lme.runner import execute, load_id_list

SOFT = 750
SET = "sets/lme-hard30.json"
# A72 first (rerun), then G2 order from plan
ARMS = ["A72", "A75", "A76", "A47", "A77", "A78", "A73", "A59"]


def day_count() -> tuple[str, int]:
    from lme.budget_day import load_day_count

    return load_day_count(ROOT / "results/lme/_budget/budget_day.json")


def git_clean() -> bool:
    out = subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True)
    return not bool(out.strip())


def commit_results(msg: str) -> None:
    subprocess.check_call(["git", "add", "-A", "results/lme", "results/legal"], cwd=ROOT)
    staged = subprocess.check_output(["git", "diff", "--cached", "--name-only"], cwd=ROOT, text=True)
    if not staged.strip():
        print("nothing to commit")
        return
    subprocess.check_call(["git", "commit", "-m", msg], cwd=ROOT)


def estimate_for(arch: str, n_q: int) -> int:
    cfg = load_run_config(ROOT, arch)
    return estimate_calls(cfg["methods"], n_sessions=50, n_questions=n_q)


def room_ok(est: int) -> bool:
    _day, count = day_count()
    return count + est <= SOFT


def main() -> int:
    for arch in ARMS:
        if not git_clean():
            commit_results(f"s09: checkpoint before {arch}")
        est = estimate_for(arch, 30)
        day, count = day_count()
        if not room_ok(est):
            print(f"SOFT_CAP stop before {arch}: day={day} count={count} est={est}")
            return 2
        print(f"\n=== {arch} hard30 est≈{est} day={day} count={count} ===", flush=True)
        out = execute(ROOT, arch, "real", set_path=SET, batch_judge=8)
        print("wrote", out, flush=True)
        label = "s09 hard30 A72 rerun" if arch == "A72" else f"s09 hard30 {arch}"
        commit_results(label)
    day, count = day_count()
    print(f"G2 block done. day={day} count={count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
