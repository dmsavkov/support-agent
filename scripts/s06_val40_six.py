#!/usr/bin/env python3
"""SC7 step 3: run the six val40 arms under a hard call cap (default 500)."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARMS = ["A72", "A47", "A62", "A64", "A63", "A30"]  # cheap first
PROGRESS = ROOT / "spec/stages/s06-performance/checks/val40-six-progress.json"
DAY = ROOT / "results/lme/_budget/budget_day.json"


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _load_progress() -> dict:
    if PROGRESS.exists():
        return json.loads(PROGRESS.read_text(encoding="utf-8"))
    return {
        "started_at": _now(),
        "cap": 500,
        "spent": 0,
        "arms": {},
        "log": [],
    }


def _save(state: dict) -> None:
    PROGRESS.parent.mkdir(parents=True, exist_ok=True)
    PROGRESS.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")


def _day_count() -> int:
    if not DAY.exists():
        return 0
    data = json.loads(DAY.read_text(encoding="utf-8"))
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    if data.get("day") != today:
        return 0
    return int(data.get("count") or 0)


def _latest_success(arch: str) -> Path | None:
    base = ROOT / "results/lme" / arch
    if not base.exists():
        return None
    best = None
    for child in sorted(base.iterdir()):
        man = child / "manifest.json"
        if not man.exists():
            continue
        m = json.loads(man.read_text(encoding="utf-8"))
        if m.get("status") != "success":
            continue
        if m.get("set") != "sets/val40.json" and not str(m.get("set") or "").endswith("val40.json"):
            # also accept when runner records relative set path
            cfg = child / "config.yaml"
            if cfg.exists() and "val40" not in cfg.read_text(encoding="utf-8"):
                continue
        best = child
    return best


def _has_val40_success(arch: str) -> bool:
    base = ROOT / "results/lme" / arch
    if not base.exists():
        return False
    for child in base.iterdir():
        man = child / "manifest.json"
        if not man.exists():
            continue
        m = json.loads(man.read_text(encoding="utf-8"))
        if m.get("status") != "success":
            continue
        # Prefer explicit set field; fall back to config.
        if str(m.get("set") or "").endswith("val40.json"):
            return True
        cfg = child / "config.yaml"
        if cfg.exists() and "sets/val40.json" in cfg.read_text(encoding="utf-8"):
            return True
    return False


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--cap", type=int, default=500)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    state = _load_progress()
    state["cap"] = args.cap
    # Estimates at batch.judge=8 from SC7 plan.
    estimates = {"A72": 45, "A47": 45, "A62": 45, "A64": 45, "A63": 45, "A30": 85}

    for arch in ARMS:
        if _has_val40_success(arch):
            state["log"].append(f"{_now()} skip {arch}: val40 success exists")
            _save(state)
            print(f"skip {arch}: already have val40 success", flush=True)
            continue
        est = estimates[arch]
        if int(state.get("spent") or 0) + est > args.cap:
            state["log"].append(
                f"{_now()} STOP before {arch}: spent={state.get('spent')} est={est} cap={args.cap}"
            )
            _save(state)
            print(f"STOP before {arch}: would exceed cap", flush=True)
            return 0
        cmd = [
            "uv",
            "run",
            "python",
            "-m",
            "lme.runner",
            "--arch",
            arch,
            "--mode",
            "real",
            "--set",
            "sets/val40.json",
            "--batch-judge",
            "8",  # SC7 pin (base.yaml stays single-mode default 0)
        ]
        # Override set via env if runner supports it; else patch via config.
        # Prefer CLI --set when available.
        state["log"].append(f"{_now()} START {arch}: {' '.join(cmd)} day={_day_count()}")
        _save(state)
        print(f"START {arch}", flush=True)
        if args.dry_run:
            continue
        before = _day_count()
        env = os.environ.copy()
        # Force set without editing yaml permanently: runner may take --set.
        proc = subprocess.run(cmd, cwd=ROOT, env=env)
        after = _day_count()
        spent = max(0, after - before)
        # If day counter didn't move, read latest manifest.
        if spent == 0:
            latest = None
            base = ROOT / "results/lme" / arch
            if base.exists():
                cands = sorted(
                    [p for p in base.iterdir() if (p / "manifest.json").exists()],
                    key=lambda p: p.name,
                )
                if cands:
                    latest = cands[-1]
            if latest is not None:
                m = json.loads((latest / "manifest.json").read_text(encoding="utf-8"))
                spent = int(m.get("real_calls") or 0)
        state["spent"] = int(state.get("spent") or 0) + spent
        state["arms"][arch] = {
            "rc": proc.returncode,
            "spent": spent,
            "at": _now(),
            "day_after": after,
        }
        state["log"].append(
            f"{_now()} END {arch}: rc={proc.returncode} spent={spent} session={state['spent']}"
        )
        _save(state)
        if proc.returncode != 0:
            print(f"FAIL {arch} rc={proc.returncode}", flush=True)
            return proc.returncode
        print(f"OK {arch} spent={spent} total={state['spent']}", flush=True)

    state["log"].append(f"{_now()} DONE six spent={state.get('spent')}")
    _save(state)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
