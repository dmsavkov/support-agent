#!/usr/bin/env python3
"""Keep-alive s06 driver: wait for Gemma free, then canary → A72 batched d8 → validation → missing d8 arms.

Soft-caps session spend (default 400). Skips A15/A16/A13 and arches that already have a
successful real debug8 unless listed in FORCE (A72).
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

from openai import OpenAI  # noqa: E402

SOFT_CAP = int(os.environ.get("LME_S06_SOFT_CAP", "400"))
STATE = ROOT / "spec" / "stages" / "s06-performance" / "checks" / "session-progress.json"
SKIP = {"A15", "A16", "A13"}
# Already have Laguna debug8 — do not re-run except forced batched A72.
FORCE_BATCHED_D8 = ["A72"]
# Canary-only / no successful real debug8 yet (method-card sweep order).
NEED_D8 = ["A48", "A49", "A50", "A51", "A52", "A54", "A56", "A71", "A53", "A60"]
PRIMARY = "google/gemma-4-31b-it:free"
FALLBACK = "google/gemma-4-26b-a4b-it:free"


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
    # Also respect harness soft 750 for the UTC day.
    if _budget_count() + need > 750:
        return False
    return True


def _probe() -> str | None:
    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=os.environ.get("OPENROUTER_API_KEY", ""),
        timeout=45,
        max_retries=0,
    )
    for model in (PRIMARY, FALLBACK):
        try:
            r = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": "Reply with the single word yes."}],
                max_tokens=3,
                temperature=0,
            )
            text = (r.choices[0].message.content or "").strip()
            if text:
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
        if (
            d.get("mode") == "real"
            and d.get("status") == "success"
            and int(d.get("n_questions") or 0) == 8
        ):
            # Prefer recognizing already-batched Gemma runs as done.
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
            and "gemma" in str(d.get("judge_model") or "")
        ):
            return True
    return False


def main() -> int:
    state = _load_state()
    state["soft_cap"] = SOFT_CAP
    _save(state)
    backoff = 120
    while True:
        if int(state.get("session_calls") or 0) >= SOFT_CAP:
            _log(state, f"STOP soft_cap reached session={state['session_calls']}")
            return 0

        model = _probe()
        if model is None:
            _log(state, f"Gemma busy; sleep {backoff}s session={state.get('session_calls')}")
            time.sleep(backoff)
            backoff = min(900, int(backoff * 1.5))
            continue
        backoff = 120
        _log(state, f"Gemma ready via {model}")

        # 1) Batched canary on A72 (prove mapping on real HTTP).
        if not state.get("steps", {}).get("canary", {}).get("rc") == 0:
            if not _room(state, 4):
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
            if rc != 0:
                _log(state, "canary failed; backoff")
                time.sleep(backoff)
                continue

        # 2) A72 batched debug8 (explicit force).
        if not _has_batched_debug8("A72"):
            if not _room(state, 20):
                _log(state, "STOP no room for A72 d8")
                return 0
            rc = _run(
                ["uv", "run", "python", "-m", "lme.runner", "--arch", "A72", "--mode", "real"],
                state,
                "A72_batched_d8",
            )
            if rc != 0:
                _log(state, "A72 d8 failed; backoff")
                time.sleep(backoff)
                continue

        # 3) Validation (spot + sizes + shuffle) if room.
        if not state.get("steps", {}).get("validation", {}).get("rc") == 0:
            if _room(state, 80):
                rc = _run(
                    ["uv", "run", "python", "scripts/rejudge_batch.py", "--max-calls", "80"],
                    state,
                    "validation",
                )
                if rc != 0:
                    _log(state, f"validation rc={rc}; will not burn more on it this loop")
            else:
                _log(state, "skip validation: soft room < 80")

        # 4) Canary-only arms missing any real debug8.
        for arch in NEED_D8:
            if arch in SKIP:
                continue
            if _has_real_debug8(arch):
                continue
            if not _room(state, 25):
                _log(state, f"STOP soft room before {arch}")
                return 0
            rc = _run(
                ["uv", "run", "python", "-m", "lme.runner", "--arch", arch, "--mode", "real"],
                state,
                f"{arch}_batched_d8",
            )
            if rc != 0:
                _log(state, f"{arch} failed; continue next after short sleep")
                time.sleep(60)

        _log(state, f"DONE queue session={state['session_calls']}")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
