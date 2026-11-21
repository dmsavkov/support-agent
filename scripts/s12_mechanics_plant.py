#!/usr/bin/env python3
"""Planted mechanics case: non-_abs abstention must score wrong under s12 rule."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lme.parse import abstention_rule_label  # noqa: E402
from lme.prompts import ABSTAIN_TEXT  # noqa: E402

STAGE = ROOT / "spec/stages/s12-reader-abs"
OUT = STAGE / "checks" / "mechanics-plant.json"


def main() -> None:
    abstain = ABSTAIN_TEXT
    assert abstain == "I don't have enough information in our past conversations to answer this."

    cases = [
        {
            "id": "plant_non_abs_abstention",
            "qid": "67e0d0f2",
            "answer": abstain,
            "expect_rule": False,
            "note": "non-_abs abstention must be wrong",
        },
        {
            "id": "plant_abs_abstention_ok",
            "qid": "gpt4_fe651585_abs",
            "answer": abstain,
            "expect_rule": True,
            "note": "official _abs abstention is correct",
        },
        {
            "id": "plant_non_abs_answer_passthrough",
            "qid": "67e0d0f2",
            "answer": "20",
            "expect_rule": None,
            "note": "non-abstention leaves LLM judge",
        },
    ]
    results = []
    ok = True
    for case in cases:
        got = abstention_rule_label(case["qid"], case["answer"])
        passed = got == case["expect_rule"]
        ok = ok and passed
        results.append({**case, "got": got, "pass": passed})

    payload = {
        "ok": ok,
        "plant": "non_abs_abstention_scores_wrong",
        "results": results,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))
    if not ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
