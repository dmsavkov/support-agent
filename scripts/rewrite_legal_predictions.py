"""Rewrite stored legal predictions.jsonl: set index/arm, drop duplicate rows.

Unlabeled arm files are two equal blocks (per-source index, then shared mini
index). The gate file is four blocks: EN source, EN all, RU Snowball source,
RU raw source. Failure scores already on disk are kept. Metrics.json is not
touched.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from legal.paths import RESULTS


def _dedupe(rows: list[dict]) -> list[dict]:
    seen: set[tuple] = set()
    out: list[dict] = []
    for row in rows:
        key = (row.get("qid"), row.get("index"), row.get("arm"), row.get("language"))
        if key in seen:
            continue
        seen.add(key)
        out.append(row)
    return out


def _label(row: dict, index: str, arm: str) -> dict:
    item = dict(row)
    item["index"] = index
    item["arm"] = arm
    return item


def rewrite_gate(rows: list[dict]) -> list[dict]:
    if len(rows) != 2328:
        raise ValueError(f"gate expected 2328 rows, got {len(rows)}")
    out: list[dict] = []
    out.extend(_label(row, "source", "reference") for row in rows[0:776])
    out.extend(_label(row, "all", "reference") for row in rows[776:1552])
    out.extend(_label(row, "source", "reference") for row in rows[1552:1940])
    out.extend(_label(row, "source", "D2-raw") for row in rows[1940:2328])
    return _dedupe(out)


def rewrite_arm(rows: list[dict], arm: str) -> list[dict]:
    """Keep one shared-index row per qid. Source-index copies are dropped.

    Per-benchmark aggregates stay in metrics.json. The dual unlabeled copies in
    predictions.jsonl were the stored bug; after rewrite each qid appears once
    with index=all.
    """
    if not rows:
        return []
    if all(row.get("index") in {"source", "all"} and row.get("arm") for row in rows):
        # Prefer already-labeled shared-index rows; if none, fall through.
        shared = [row for row in rows if row.get("index") == "all"]
        if shared:
            return _dedupe(shared)
    n = len(rows)
    if n % 2 == 0:
        half = n // 2
        first, second = rows[:half], rows[half:]
        if [row["qid"] for row in first] == [row["qid"] for row in second]:
            # Second block is the shared mini index.
            return _dedupe([_label(row, "all", arm) for row in second])
    # Single block or unknown layout: one row per qid on the shared index.
    by_qid: dict[str, dict] = {}
    for row in rows:
        item = _label(row, "all", row.get("arm") or arm)
        by_qid[item["qid"]] = item
    return list(by_qid.values())


def rewrite_one(path: Path, dry_run: bool) -> dict:
    rel = path.relative_to(RESULTS)
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if rel.parts[0] == "gate":
        new_rows = rewrite_gate(rows)
    else:
        new_rows = rewrite_arm(rows, rel.parts[0])
    dropped = len(rows) - len(new_rows)
    info = {
        "path": str(rel),
        "before": len(rows),
        "after": len(new_rows),
        "dropped": dropped,
        "dry_run": dry_run,
    }
    if not dry_run:
        path.write_text("".join(json.dumps(row) + "\n" for row in new_rows), encoding="utf-8")
    return info


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--only", default="")
    args = parser.parse_args(argv)
    paths = sorted(RESULTS.rglob("predictions.jsonl"))
    if args.only:
        paths = [path for path in paths if args.only in str(path)]
    report = [rewrite_one(path, args.dry_run) for path in paths]
    for item in report:
        print(item, flush=True)
    print(json.dumps({"files": len(report), "dry_run": args.dry_run}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
