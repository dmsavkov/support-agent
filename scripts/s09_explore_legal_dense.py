#!/usr/bin/env python3
"""s09 explore: D3/D4 dense within twinB-fb routing (0 LLM, CPU-heavy)."""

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

ARMS_DENSE = ["D3-e5-twinB-fb", "D4-rrf-twinB-fb"]
# Skip val80: e5-large on long MAUD docs is CPU-bound; hard sets are the screen.
SPLITS = ["legal-hard40", "legal-route-miss9"]


def main() -> int:
    loaded = load()
    table: list[dict] = []
    for split in SPLITS:
        qids = read_ids(split)
        corpus_ids = None if split == "val80" else read_ids("val80")
        for arm_name in ARMS_DENSE:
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
    # merge into explore-legal0.json if present
    prior_path = checks / "explore-legal0.json"
    prior = {"rows": []}
    if prior_path.exists():
        prior = json.loads(prior_path.read_text(encoding="utf-8"))
    # drop any previous dense rows then append
    kept = [r for r in prior.get("rows", []) if r.get("arm") not in ARMS_DENSE]
    kept.extend(table)
    prior["rows"] = kept
    prior_path.write_text(json.dumps(prior, indent=2) + "\n", encoding="utf-8")

    # rewrite md from all rows
    lines = [
        "# Legal explore 0-call (twinB-fb compositions)",
        "",
        "Honest stack parent: `D6-short-twinB-fb` (E10 τ). Corpus: val80 docs for hard splits.",
        "D3/D4 use routed dense/hybrid (BM25 route → e5 within picked docs).",
        "",
        "| Arm | Split | R@4 | R@16 | R@64 |",
        "|---|---|---:|---:|---:|",
    ]
    for row in kept:
        def fmt(v):
            return "—" if v is None else f"{v:.1f}"

        lines.append(
            f"| `{row['arm']}` | {row['split']} | "
            f"{fmt(row.get('r4'))} | {fmt(row.get('r16'))} | {fmt(row.get('r64'))} |"
        )
    lines.append("")
    (checks / "explore-legal0.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("wrote checks/explore-legal0.md", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
