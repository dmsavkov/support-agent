#!/usr/bin/env python3
"""Planted-bug artifacts for s13 mechanics/validity auditors."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLANTS = ROOT / "spec/stages/s13-reader-robustness/checks/plants"


def main() -> None:
    PLANTS.mkdir(parents=True, exist_ok=True)
    plants = {
        "plant1_partial_as_reader_win.json": {
            "gold_pack_status": "PARTIAL",
            "counted_as_reader_gain": True,
            "why_bug": "PARTIAL must not count as clean S reader win (brief A2/A5).",
        },
        "plant2_retrieve_on_replay.json": {
            "calls": [{"role": "query", "retrieve": True}],
            "why_bug": "Scored replay must never retrieve.",
        },
        "plant3_selection_as_clean.json": {
            "claim": "TEMP +21/100 on pool120 is clean confirmation",
            "overlap_with_hard30_mini": True,
            "why_bug": "Selection overlap cannot be labelled clean confirmation.",
        },
        "plant4_phase_d_without_approval.json": {
            "phase": "D",
            "chat_approval": False,
            "why_bug": "Phase D requires explicit chat approval.",
        },
        "plant5_s4_eval_model_code.json": {
            "uses_eval": True,
            "uses_exec": True,
            "why_bug": "S4 must never eval/exec model-written code.",
        },
    }
    index = []
    for name, body in plants.items():
        path = PLANTS / name
        path.write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")
        index.append({"file": name, "why_bug": body["why_bug"]})
    (PLANTS / "index.json").write_text(json.dumps({"plants": index}, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"n": len(index), "dir": str(PLANTS.relative_to(ROOT))}, indent=2))


if __name__ == "__main__":
    main()
