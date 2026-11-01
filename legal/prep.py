"""Check the mirrors, freeze splits, write prep counts. No LLM calls."""

from __future__ import annotations

import json
import sys

from legal.corpus import verify_sha256sums
from legal.load import load
from legal.paths import CHECKS, EN_ROOT, SPLITS, data_present
from legal.splits import derive, read_mini, template_of, write_splits


def grid_rate(queries, size: int) -> float:
    total = 0
    fit = 0
    for query in queries:
        for span in query.spans:
            total += 1
            origin = (span.start // size) * size
            if span.end <= origin + size:
                fit += 1
    return fit / total if total else 0.0


def _splits_match(mini_ids: dict[str, list[str]]) -> bool:
    if not (SPLITS / "mini.json").is_file():
        return False
    stored = read_mini()
    if stored != mini_ids:
        return False
    fresh = derive(mini_ids)
    for name, ids in fresh.items():
        path = SPLITS / f"{name}.json"
        if not path.is_file():
            return False
        got = json.loads(path.read_text(encoding="utf-8"))["ids"]
        if got != ids:
            return False
    return True


def main() -> int:
    if not data_present():
        print("data/legal is missing. Run scripts/download_legal.py", file=sys.stderr)
        return 1
    bad = verify_sha256sums(EN_ROOT)
    if bad:
        print(f"SHA256SUMS failures: {len(bad)}", file=sys.stderr)
        for line in bad[:8]:
            print(line, file=sys.stderr)
        return 1
    loaded = load()
    log = loaded.log
    problems = []
    if log["span_mismatches"] != 0:
        problems.append(f"span mismatches {log['span_mismatches']}")
    if log["ru_missing"] != 0:
        problems.append(f"russian passages missing {log['ru_missing']}")
    if log["short_doc_count"] != 45:
        problems.append(f"short russian docs {log['short_doc_count']} (expected 45)")
    if log["mini_counts"] != {"privacy_qa": 194, "contractnli": 194, "maud": 194, "cuad": 194}:
        problems.append(f"mini counts {log['mini_counts']}")
    en = loaded.queries["en"]
    rates = {str(size): round(grid_rate(en, size), 4) for size in (500, 1000, 2000)}
    if not (0.36 <= rates["500"] <= 0.39):
        problems.append(f"500-char grid rate {rates['500']}")
    mini_ids = loaded.mini_ids
    if _splits_match(mini_ids):
        split_action = "kept"
    elif any(SPLITS.glob("*.json")):
        problems.append("splits exist and do not match derive(); refusing to redraw")
        split_action = "refused"
    else:
        templates = [template_of(query.text) for query in en if query.source == "cuad"]
        write_splits(mini_ids, templates)
        split_action = "written"
    CHECKS.mkdir(parents=True, exist_ok=True)
    payload = {
        "llm_calls": 0,
        "sha256": "ok",
        "split_action": split_action,
        "grid_fit": rates,
        **log,
        "problems": problems,
    }
    (CHECKS / "prep.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: payload[k] for k in ("split_action", "grid_fit", "ru_found", "ru_missing", "short_doc_count", "duplicate_passages", "span_mismatches", "problems")}, indent=2))
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
