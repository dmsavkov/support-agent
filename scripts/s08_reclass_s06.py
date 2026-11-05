"""Recompute s06 val40 failure classes into checks/s06-reclass.json (0 LLM)."""

from __future__ import annotations

import json
from pathlib import Path

from lme.metrics import failure_class, summarize

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "spec" / "stages" / "s08-minor-issues-and-run" / "checks" / "s06-reclass.json"

RUNS = {
    "A72": "results/lme/A72/20261101_163235",
    "A47": "results/lme/A47/20261101_163701",
    "A62": "results/lme/A62/20261101_164100",
    "A64": "results/lme/A64/20261101_164715",
    "A63": "results/lme/A63/20261101_165218",
    "A30_PROXY": "results/lme/A30/20261101_165832",
    "A30_fastembed": "results/lme/A30/20261101_203129",
}


def _load(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def main() -> None:
    payload: dict = {"note": "Recomputed with s08 failure_class; originals untouched.", "runs": {}}
    for name, rel in RUNS.items():
        folder = ROOT / rel
        pred = folder / "predictions.jsonl"
        if not pred.exists():
            # try discover
            cands = sorted((ROOT / "results" / "lme" / name.split("_")[0]).glob("*/predictions.jsonl"))
            payload["runs"][name] = {"error": f"missing {rel}", "candidates": [str(c.parent) for c in cands[-5:]]}
            continue
        rows = _load(pred)
        for row in rows:
            row["failure_class_reclass"] = failure_class(row)
        summary = summarize(rows)
        counts = summary["failure_class_counts"]
        payload["runs"][name] = {
            "folder": rel,
            "n": summary["n"],
            "accuracy": summary["accuracy"],
            "n_correct": summary["n_correct"],
            "n_abstained_but_correct": summary.get("n_abstained_but_correct"),
            "failure_class_counts": counts,
            "classes_sum_to_n": sum(counts.values()) == summary["n"],
            "retrieval_fail": summary["retrieval_fail"],
            "reading_fail": summary["reading_fail"],
        }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
