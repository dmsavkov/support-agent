"""H-CLS-RULES confusion matrix vs gold tags on the S set (0 API calls)."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

from lme.route import GOLD_TO_ROUTE, ROUTE_LABELS, classify_rules, gold_to_route_label

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--data", default="data/longmemeval_s_cleaned.json")
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args()
    rows = json.loads((args.root / args.data).read_text(encoding="utf-8"))
    labels = list(ROUTE_LABELS)
    matrix = {g: Counter() for g in labels}
    n = 0
    correct = 0
    for row in rows:
        gold = gold_to_route_label(row.get("question_type") or "")
        pred = classify_rules(row.get("question") or "")
        matrix[gold][pred] += 1
        n += 1
        if gold == pred:
            correct += 1
    acc = correct / n if n else 0.0
    out = {
        "n": n,
        "accuracy": acc,
        "labels": labels,
        "confusion": {g: dict(matrix[g]) for g in labels},
        "per_type_recall": {
            g: (matrix[g][g] / sum(matrix[g].values()) if sum(matrix[g].values()) else None)
            for g in labels
        },
        "gold_type_map": GOLD_TO_ROUTE,
    }
    path = args.out or (args.root / "results" / "lme" / "_evrec" / "rules_classifier_s500.json")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"n={n} accuracy={acc:.3f} wrote {path}")
    for g in labels:
        rec = out["per_type_recall"][g]
        print(f"  recall[{g}]={rec if rec is None else f'{rec:.3f}'} support={sum(matrix[g].values())}")


if __name__ == "__main__":
    main()
