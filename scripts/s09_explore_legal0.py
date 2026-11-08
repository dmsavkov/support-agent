#!/usr/bin/env python3
"""s09 exploration: 0-call legal compositions on D6-short-twinB-fb (honest stack)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from legal.arms import ARMS
from legal.load import load
from legal.paths import RESULTS
from legal.run import _stamp, _tag, _write_run, score_all
from legal.splits import read_ids

# BM25-path compositions first (fast). D3/D4 (e5-large within routed docs) are
# CPU-heavy; run only when EXPLORE_LEGAL_DENSE=1.
ARMS_BM25 = [
    "D6-short-twinB-fb",
    "B3-2000-twinB-fb",
    "B4-sent-twinB-fb",
    "B5-parent-twinB-fb",
    "G3-mmr-twinB-fb",
    "F1-xref-twinB-fb",
    "E2-template-twinB-fb",
    "D5-minilm-twinB-fb",
]
ARMS_DENSE = [
    "D3-e5-twinB-fb",
    "D4-rrf-twinB-fb",
]

SPLITS = ["val80", "legal-hard40", "legal-route-miss9"]


def main() -> int:
    import os

    arms = list(ARMS_BM25)
    if os.environ.get("EXPLORE_LEGAL_DENSE", "").strip() in {"1", "true", "yes"}:
        arms.extend(ARMS_DENSE)
    loaded = load()
    table: list[dict] = []
    for split in SPLITS:
        qids = read_ids(split)
        corpus_ids = None if split == "val80" else read_ids("val80")
        for arm_name in arms:
            arm = ARMS[arm_name]
            print(f"=== {arm_name} {split} ===", flush=True)
            payload_core, rows = score_all(
                arm_name,
                loaded.queries["en"],
                loaded.documents["en"],
                "en",
                qids,
                corpus_ids=corpus_ids,
            )
            rows = _tag(rows, index="shared", arm=arm_name)
            summary = payload_core["summary"]
            folder = RESULTS / arm_name / "en" / split / _stamp()
            payload = {
                "arm": arm_name,
                "language": "en",
                "split": split,
                "corpus": "val80" if corpus_ids is not None else split,
                "n_chunks": payload_core["n_chunks"],
                "summary": summary,
                "llm_calls": 0,
                "explore": "running-more-2",
                "factor": arm.get("factor"),
                "parent": arm.get("parent"),
            }
            _write_run(folder, payload, rows)
            byk = (summary.get("all") or {}).get("by_k") or {}
            row = {
                "arm": arm_name,
                "split": split,
                "r4": (byk.get("4") or {}).get("recall"),
                "r16": (byk.get("16") or {}).get("recall"),
                "r64": (summary.get("all") or {}).get("recall_at_64"),
                "folder": str(folder),
            }
            table.append(row)
            print(json.dumps(row), flush=True)

    checks = ROOT / "spec/stages/s09-new-runs/checks"
    checks.mkdir(parents=True, exist_ok=True)
    (checks / "explore-legal0.json").write_text(
        json.dumps({"rows": table}, indent=2) + "\n", encoding="utf-8"
    )
    lines = [
        "# Legal explore 0-call (twinB-fb compositions)",
        "",
        "Honest stack parent: `D6-short-twinB-fb` (E10 τ). Corpus: val80 docs for hard splits.",
        "",
        "| Arm | Split | R@4 | R@16 | R@64 |",
        "|---|---|---:|---:|---:|",
    ]
    for row in table:
        def fmt(v):
            return "—" if v is None else f"{v:.1f}"

        lines.append(
            f"| `{row['arm']}` | {row['split']} | "
            f"{fmt(row['r4'])} | {fmt(row['r16'])} | {fmt(row['r64'])} |"
        )
    lines.append("")
    (checks / "explore-legal0.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("wrote checks/explore-legal0.md", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
