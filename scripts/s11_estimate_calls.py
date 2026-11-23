#!/usr/bin/env python3
"""Dry-run estimate_calls for s11 scheduled arms (0 OpenRouter)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lme.pipeline import estimate_calls  # noqa: E402

# Measured M debug8 mean sessions ≈ 470; inventory used ~500.
DEFAULT_N_SESSIONS_M = 470

SCHEDULE = {
    "smoke3": ["A72", "A82"],
    "debug8": ["A72", "A82", "A75", "A81", "A05", "A47", "A48", "A74", "A62", "A63", "A64", "A30"],
    "union61": ["A72", "A82", "A75", "A81", "A05", "A47", "A48", "A74", "A62", "A63", "A64", "A30"],
    "smoke1": ["A61", "A59", "A22", "A18-pre"],
    "pre_debug8": ["A61-pre", "A59-pre", "A18-pre"],
    "tier_b": ["A50", "A78", "A76"],
}

N_Q = {
    "smoke3": 3,
    "debug8": 8,
    "union61": 61,
    "smoke1": 1,
    "pre_debug8": 8,
    "tier_b": 61,
}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--n-sessions", type=int, default=DEFAULT_N_SESSIONS_M)
    args = parser.parse_args()
    root = args.root
    rows = []
    for group, arms in SCHEDULE.items():
        n_q = N_Q[group]
        for arch in arms:
            cfg = yaml.safe_load((root / "configs" / "archs" / f"{arch}.yaml").read_text())
            methods = dict(cfg["methods"])
            n_sess = args.n_sessions
            if methods.get("pre_top_p") not in (None, ""):
                n_sess = min(n_sess, int(methods["pre_top_p"]))
            est = estimate_calls(methods, n_sess, n_questions=n_q)
            # batch judge 8: roughly ceil(n_q/8) judge calls instead of n_q if batched,
            # but estimate_calls already counts 1 judge/q inside the × n_questions factor
            # via the base `calls = 2`. Keep harness estimate as-is; note batching.
            rows.append(
                {
                    "group": group,
                    "arch": arch,
                    "n_q": n_q,
                    "n_sessions_used": n_sess,
                    "pre_top_p": methods.get("pre_top_p"),
                    "estimate_calls": est,
                }
            )
    out = {
        "n_sessions_default": args.n_sessions,
        "note": "Harness estimate_calls; real judge batching may reduce judge calls vs 1/q.",
        "rows": rows,
    }
    path = root / "spec" / "stages" / "s11-m-eval" / "checks" / "estimate-calls.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
