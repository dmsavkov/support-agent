#!/usr/bin/env python3
"""s06 keep-alive: Nemotron-VL judge, batched debug8 on unfinished method-card arms.

Soft-caps session spend (default 400). Skips A15/A16/A13 and arches that already have a
successful real debug8 unless listed in FORCE (A72 batched).
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

SOFT_CAP = int(os.environ.get("LME_S06_SOFT_CAP", "400"))
STATE = ROOT / "spec" / "stages" / "s06-performance" / "checks" / "session-progress.json"
SKIP = {"A15", "A16", "A13"}
FORCE_BATCHED_D8 = ["A72"]
NEED_D8 = ["A48", "A49", "A50", "A51", "A52", "A54", "A56", "A71", "A53", "A60"]
# SC6: Ultra free is the primary judge; VL is reader/writer.
JUDGE_CHAIN = [
    "nvidia/nemotron-3-ultra-550b-a55b:free",
    "nvidia/nemotron-3-ultra-550b-a55b",
]
JUDGE = JUDGE_CHAIN[0]


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _load_state() -> dict:
    if STATE.exists():
        return json.loads(STATE.read_text(encoding="utf-8"))
    return {
        "started_at": _now(),
        "session_calls": 0,
        "soft_cap": SOFT_CAP,
        "steps": {},
        "log": [],
        "judge": JUDGE,
    }


def _save(state: dict) -> None:
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")


def _log(state: dict, msg: str) -> None:
    line = f"{_now()} {msg}"
    print(line, flush=True)
    state.setdefault("log", []).append(line)
    _save(state)


def _budget_count() -> int:
    day = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    path = ROOT / "results" / "lme" / "_budget" / "budget_day.json"
    if not path.exists():
        return 0
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("day") != day:
        return 0
    return int(data.get("count") or 0)


def _room(state: dict, need: int) -> bool:
    left = SOFT_CAP - int(state.get("session_calls") or 0)
    if left < need:
        return False
    if _budget_count() + need > 750:
        return False
    return True


def _probe() -> str | None:
    """Return first live model in the judge chain (Ultra free is last)."""
    import httpx

    key = os.environ.get("OPENROUTER_API_KEY", "")
    for model in JUDGE_CHAIN:
        try:
            r = httpx.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
                json={
                    "model": model,
                    "messages": [
                        {
                            "role": "user",
                            "content": "Reply with exactly one line and no other text:\nprobe yes",
                        }
                    ],
                    "max_tokens": 64,
                    "temperature": 0,
                },
                timeout=90,
            )
            if r.status_code == 200:
                return model
        except Exception:
            continue
    return None


def _run(args: list[str], state: dict, step: str) -> int:
    before = _budget_count()
    _log(state, f"START {step}: {' '.join(args)} budget_before={before}")
    proc = subprocess.run(args, cwd=ROOT)
    after = _budget_count()
    spent = max(0, after - before)
    state["session_calls"] = int(state.get("session_calls") or 0) + spent
    state.setdefault("steps", {})[step] = {
        "rc": proc.returncode,
        "spent": spent,
        "budget_after": after,
        "at": _now(),
    }
    _log(state, f"END {step}: rc={proc.returncode} spent={spent} session={state['session_calls']}")
    return proc.returncode


def _has_real_debug8(arch: str) -> bool:
    folder = ROOT / "results" / "lme" / arch
    if not folder.exists():
        return False
    for man in folder.glob("*/manifest.json"):
        d = json.loads(man.read_text(encoding="utf-8"))
        if d.get("mode") == "real" and d.get("status") == "success" and int(d.get("n_questions") or 0) == 8:
            return True
    return False


def _has_batched_debug8(arch: str) -> bool:
    folder = ROOT / "results" / "lme" / arch
    if not folder.exists():
        return False
    for man in folder.glob("*/manifest.json"):
        d = json.loads(man.read_text(encoding="utf-8"))
        if (
            d.get("mode") == "real"
            and d.get("status") == "success"
            and int(d.get("n_questions") or 0) == 8
            and int(d.get("batch_judge") or 0) > 0
        ):
            return True
    return False


def _latest_real_ok(arch: str, n: int) -> bool:
    folder = ROOT / "results" / "lme" / arch
    if not folder.exists():
        return False
    runs = sorted(folder.glob("*/manifest.json"), key=lambda p: p.stat().st_mtime)
    for man in reversed(runs):
        d = json.loads(man.read_text(encoding="utf-8"))
        if d.get("mode") != "real":
            continue
        if int(d.get("n_questions") or 0) != n:
            continue
        return d.get("status") == "success" and int(d.get("batch_judge") or 0) > 0
    return False


def main() -> int:
    state = _load_state()
    state["soft_cap"] = SOFT_CAP
    state["judge"] = JUDGE
    _save(state)
    backoff = 30

    while True:
        if int(state.get("session_calls") or 0) >= SOFT_CAP:
            _log(state, f"STOP soft_cap reached session={state['session_calls']}")
            return 0

        live = _probe()
        if not live:
            _log(state, f"judge chain busy; sleep {backoff}s session={state.get('session_calls')}")
            time.sleep(backoff)
            backoff = min(300, int(backoff * 1.4))
            continue
        backoff = 30
        _log(state, f"judge chain live via {live}")

        # 1) Batched canary on A72
        if not _latest_real_ok("A72", 1):
            if not _room(state, 6):
                _log(state, "STOP no room for canary")
                return 0
            rc = _run(
                [
                    "uv",
                    "run",
                    "python",
                    "-m",
                    "lme.runner",
                    "--arch",
                    "A72",
                    "--mode",
                    "real",
                    "--qid",
                    "3d86fd0a",
                ],
                state,
                "canary",
            )
            if rc != 0 or not _latest_real_ok("A72", 1):
                _log(state, "canary not success; short backoff")
                time.sleep(backoff)
                continue

        # 2) A72 batched debug8 (forced)
        if not _has_batched_debug8("A72"):
            if not _room(state, 25):
                _log(state, "STOP no room for A72 d8")
                return 0
            rc = _run(
                ["uv", "run", "python", "-m", "lme.runner", "--arch", "A72", "--mode", "real"],
                state,
                "A72_batched_d8",
            )
            if rc != 0 or not _has_batched_debug8("A72"):
                _log(state, "A72 d8 failed; backoff")
                time.sleep(backoff)
                continue

        # 3) Missing debug8 method-card arms (skip already-executed + A15/A16/A13)
        for arch in NEED_D8:
            if arch in SKIP:
                continue
            if _has_real_debug8(arch):
                _log(state, f"skip {arch}: already has real debug8")
                continue
            if not _room(state, 30):
                _log(state, f"STOP soft room before {arch}")
                return 0
            rc = _run(
                ["uv", "run", "python", "-m", "lme.runner", "--arch", arch, "--mode", "real"],
                state,
                f"{arch}_batched_d8",
            )
            if rc != 0:
                _log(state, f"{arch} failed; continue after short sleep")
                time.sleep(20)

        _log(state, f"DONE queue session={state['session_calls']}")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
