#!/usr/bin/env python3
"""s14 preflight (plan.md section 5). Run before every scored step:

  python3 scripts/s14_preflight.py --step R3 --estimate 4 [--check-ernie]

Refuses (exit 1) when spent + estimate would pass min(approved_cap, 1000) - 100, or when planned spend passes the
soft cap of 750 without an approvals.json entry for today. Writes checks/preflight-<ts>.json.
`--check-ernie` also asks OpenRouter's /models (no completion) whether the ERN id is still listed and free.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from loguru import logger

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lme.s14_budget import STAGE_CHECKS, check, remote_used  # noqa: E402

ERN_ID = "baidu/ernie-5.5-flash-preview:free"


def ernie_listed() -> dict:
    from scripts.s14_context_limits import fetch_models  # noqa: PLC0415

    models = fetch_models()
    hit = [m for m in models if getattr(m, "id", None) == ERN_ID]
    return {"listed": bool(hit), "id": ERN_ID}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--step", required=True)
    ap.add_argument("--estimate", type=int, required=True)
    ap.add_argument("--check-ernie", action="store_true")
    args = ap.parse_args()
    try:
        rec = check(ROOT, args.step, args.estimate, remote=remote_used())
    except RuntimeError as exc:
        logger.error("preflight REFUSED: {}", exc)
        raise SystemExit(1)
    if args.check_ernie:
        rec["ernie"] = ernie_listed()
        if not rec["ernie"]["listed"]:
            logger.error("ERN id not listed: halt rule orchestration.md#ernie-halt applies")
            raise SystemExit(1)
    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    out = ROOT / STAGE_CHECKS / f"preflight-{ts}.json"
    out.write_text(json.dumps(rec, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(rec))


if __name__ == "__main__":
    main()
