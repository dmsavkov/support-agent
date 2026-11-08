#!/usr/bin/env python3
"""Run s09 canaries + Base/G1 under the UTC day soft cap. Commits results after each run."""

from __future__ import annotations

import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lme.budget_day import day_file, ensure_room
from lme.config import load_run_config
from lme.pipeline import estimate_calls
from lme.runner import execute, load_id_list

SOFT = 750
SET = "sets/lme-hard30.json"
# Canaries: one hard30 id per new arm type
CANARY_ARMS = ["A75", "A76", "A77", "A78", "A79", "A80"]
# Base + G1 full hard30 (A64-retrieval is post-process)
G1_ARMS = ["A72", "A62", "A63", "A38", "A41", "A64", "A80", "A79"]


def day_count() -> tuple[str, int]:
    path = ROOT / "results/lme/_budget/budget_day.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    return data["day"], int(data["count"])


def git_clean() -> bool:
    out = subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True)
    return not bool(out.strip())


def commit_results(msg: str) -> None:
    subprocess.check_call(["git", "add", "-A", "results/lme", "results/legal"], cwd=ROOT)
    # Also budget file
    subprocess.check_call(["git", "add", "results/lme/_budget/budget_day.json"], cwd=ROOT)
    staged = subprocess.check_output(["git", "diff", "--cached", "--name-only"], cwd=ROOT, text=True)
    if not staged.strip():
        print("nothing to commit")
        return
    subprocess.check_call(["git", "commit", "-m", msg], cwd=ROOT)


def estimate_for(arch: str, n_q: int) -> int:
    cfg = load_run_config(ROOT, arch)
    # rough sessions from smoke ≈ 50; hard30 similar order — use 50
    methods = cfg["methods"]
    return estimate_calls(methods, n_sessions=50, n_questions=n_q)


def room_ok(est: int) -> bool:
    day, count = day_count()
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    if day != today:
        # new UTC day resets in ensure_room; treat as 0 used
        count = 0
    return count + est <= SOFT


def run_arm(arch: str, qids: list[str] | None) -> Path:
    if not git_clean():
        raise SystemExit(f"dirty tree before {arch}: commit or clean first")
    n = len(qids) if qids else 30
    est = estimate_for(arch, n)
    if not room_ok(est):
        day, count = day_count()
        raise SystemExit(f"SOFT_CAP stop before {arch}: day={day} count={count} est={est}")
    print(f"\n=== REAL {arch} n={n} est≈{est} ===", flush=True)
    out = execute(
        ROOT,
        arch,
        "real",
        question_ids=qids,
        set_path=SET if qids is None else None,
        batch_judge=8,
    )
    # If qids set, still want hard30 for full — for canary pass qids and set_path None uses default set
    # Fix: when qids provided, set_path unused for ids but frozen hash checks cfg set.
    print("wrote", out, flush=True)
    return out


def main() -> int:
    hard30 = load_id_list(ROOT / SET)
    canary_qid = hard30[0]

    # --- canaries ---
    for arch in CANARY_ARMS:
        # Canary uses one id; temporarily the config set may be debug8 — pass set_path hard30
        # so frozen hash check runs on hard30 file when we use set_path.
        if not git_clean():
            commit_results(f"s09: checkpoint before {arch} canary")
        day, count = day_count()
        est = estimate_for(arch, 1)
        if not room_ok(est):
            print(f"SOFT_CAP before canary {arch}: {count}+{est}")
            return 2
        print(f"\n=== CANARY {arch} qid={canary_qid} est≈{est} day={count} ===", flush=True)
        out = execute(
            ROOT,
            arch,
            "real",
            question_ids=[canary_qid],
            set_path=SET,
            batch_judge=8,
        )
        print("wrote", out, flush=True)
        commit_results(f"s09 canary {arch} on {canary_qid}")

    # --- Base + G1 ---
    a64_run = None
    for arch in G1_ARMS:
        if not git_clean():
            commit_results(f"s09: checkpoint before {arch}")
        est = estimate_for(arch, 30)
        if not room_ok(est):
            day, count = day_count()
            print(f"SOFT_CAP stop before {arch}: day={day} count={count} est={est}")
            return 2
        print(f"\n=== G1 {arch} hard30 est≈{est} ===", flush=True)
        out = execute(
            ROOT,
            arch,
            "real",
            set_path=SET,
            batch_judge=8,
        )
        print("wrote", out, flush=True)
        if arch == "A64":
            a64_run = out
        commit_results(f"s09 hard30 {arch}")

    # A64-retrieval post-process
    if a64_run is not None:
        if not git_clean():
            commit_results("s09: checkpoint before A64-retrieval")
        print("\n=== A64-retrieval ===", flush=True)
        subprocess.check_call(
            [sys.executable, str(ROOT / "scripts/a64_retrieval_abstain.py"), "--run", str(a64_run), "--batch-judge", "8"],
            cwd=ROOT,
        )
        commit_results("s09 hard30 A64-retrieval")

    day, count = day_count()
    print(f"G1 block done. day={day} count={count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
