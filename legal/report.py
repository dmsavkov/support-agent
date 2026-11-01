"""Aggregate a scored arm. No passage text."""

from __future__ import annotations

from collections import Counter, defaultdict


def _mean(values: list[float]) -> float:
    if not values:
        return 0.0
    return sum(values) / len(values)


def summarize(rows: list[dict], *, drop_short: bool = False) -> dict:
    chosen = [row for row in rows if not (drop_short and row.get("short_doc"))]
    grouped: dict[str, list[dict]] = defaultdict(list)
    before: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        before[row["source"]].append(row)
    before["all"] = list(rows)
    for row in chosen:
        grouped[row["source"]].append(row)
    grouped["all"] = chosen
    out = {}
    for name, group in grouped.items():
        if not group:
            continue
        recalls = [row["k"]["64"]["recall"] for row in group]
        precisions = [row["k"]["64"]["precision"] for row in group]
        covered = [row["k"]["64"]["fully_covered"] for row in group]
        tokens = [row["k"]["64"]["tokens"] for row in group]
        classes = Counter(row["failure"]["class"] for row in group)
        raw = before.get(name, [])
        flags = {
            "fc8_short_doc": sum(1 for row in raw if row["failure"].get("fc8_short_doc")),
            "fc9_buried": sum(1 for row in group if row["failure"].get("fc9_buried")),
            "excluded_short": sum(1 for row in raw if row.get("short_doc")),
        }
        examples: dict[str, list[str]] = defaultdict(list)
        for row in group:
            label = row["failure"]["class"]
            if len(examples[label]) < 3:
                examples[label].append(row["qid"])
        out[name] = {
            "n": len(group),
            "recall_at_64": round(100 * _mean(recalls), 4),
            "precision_at_64": round(100 * _mean(precisions), 4),
            "fully_covered": round(100 * _mean(covered), 4),
            "tokens_mean": round(_mean(tokens), 1),
            "classes": dict(classes),
            "flags": flags,
            "examples": dict(examples),
            "by_k": {
                k: {
                    "recall": round(100 * _mean([row["k"][k]["recall"] for row in group]), 4),
                    "precision": round(100 * _mean([row["k"][k]["precision"] for row in group]), 4),
                }
                for k in ("1", "4", "16", "64")
            },
        }
    return out


def markdown_table(title: str, summary: dict, expected: dict[str, float] | None = None) -> str:
    lines = [f"## {title}", "", "| Set | n | R@64 | expected | P@64 | fully covered | top class |", "|---|---|---|---|---|---|---|"]
    for name, row in summary.items():
        exp = "" if not expected or name not in expected else f"{expected[name]:.1f}"
        top = max(row["classes"], key=row["classes"].get) if row["classes"] else ""
        lines.append(
            f"| {name} | {row['n']} | {row['recall_at_64']:.1f} | {exp} | {row['precision_at_64']:.2f} | {row['fully_covered']:.1f} | {top} {row['classes'].get(top, 0)} |"
        )
    return "\n".join(lines) + "\n"
