#!/usr/bin/env python3
"""S1: 0-call parse of A63 lists / A62 timelines + synthetic routing score."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from analysis.s10.pins import HARD30  # noqa: E402
from lme.parse import abstention_rule_label  # noqa: E402

STAGE = ROOT / "spec/stages/s12-reader-fix"
OUT = STAGE / "checks" / "zero-call-analysis.json"

A62 = next(p for p in HARD30 if p.arch == "A62")
A63 = next(p for p in HARD30 if p.arch == "A63")
A72 = next(p for p in HARD30 if p.arch == "A72" and p.role == "baseline")


def _preds(arch: str, ts: str) -> dict[str, dict]:
    path = ROOT / "results" / "lme" / arch / ts / "predictions.jsonl"
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            out[row["question_id"]] = row
    return out


def _new_label(row: dict) -> bool | None:
    rule = abstention_rule_label(row["question_id"], row.get("answer") or "")
    if rule is not None:
        return rule
    lab = row.get("judge_label")
    return lab if isinstance(lab, bool) else None


def _list_lines(text: str) -> list[str]:
    lines = []
    for line in (text or "").splitlines():
        if re.match(r"^\s*[-*]\s+", line) or re.match(r"^\s*\d+[.)]\s+", line):
            lines.append(line.strip())
    return lines


def main() -> None:
    a62 = _preds(A62.arch, A62.ts)
    a63 = _preds(A63.arch, A63.ts)
    a72 = _preds(A72.arch, A72.ts)

    a63_rows = []
    for qid, row in a63.items():
        raw = row.get("reader_raw") or row.get("answer") or ""
        items = _list_lines(raw)
        lab = _new_label(row)
        a63_rows.append(
            {
                "qid": qid,
                "question_type": row.get("question_type"),
                "n_list_items": len(items),
                "abstained": bool(row.get("abstained")),
                "correct_new": lab,
                "answer": row.get("answer"),
                "gold": row.get("gold"),
            }
        )

    a62_rows = []
    for qid, row in a62.items():
        raw = row.get("reader_raw") or ""
        has_arith = bool(re.search(r"\b(\d+\s*[-+/]\s*\d+|\d+\s*(days|months|weeks))\b", raw, re.I))
        lab = _new_label(row)
        a62_rows.append(
            {
                "qid": qid,
                "question_type": row.get("question_type"),
                "has_arith_cue": has_arith,
                "abstained": bool(row.get("abstained")),
                "correct_new": lab,
                "answer": row.get("answer"),
                "gold": row.get("gold"),
            }
        )

    # Synthetic: A62 on TR + A63 on multi-session, else A72
    syn_correct = 0
    syn_n = 0
    syn_detail = []
    for qid, base in a72.items():
        qtype = (base.get("question_type") or "").lower()
        if qtype.startswith("temporal") and qid in a62:
            pick, src = a62[qid], "A62"
        elif qtype == "multi-session" and qid in a63:
            pick, src = a63[qid], "A63"
        else:
            pick, src = base, "A72"
        lab = _new_label(pick)
        if lab is None:
            continue
        syn_n += 1
        syn_correct += int(lab)
        syn_detail.append({"qid": qid, "src": src, "correct_new": lab})

    a72_correct = sum(1 for r in a72.values() if _new_label(r) is True)
    a72_n = sum(1 for r in a72.values() if _new_label(r) is not None)

    report = {
        "a63_list_parse": {
            "n": len(a63_rows),
            "with_ge2_items": sum(1 for r in a63_rows if r["n_list_items"] >= 2),
            "abstained_after_list": sum(
                1 for r in a63_rows if r["n_list_items"] >= 1 and r["abstained"]
            ),
            "rows": a63_rows,
        },
        "a62_timeline_parse": {
            "n": len(a62_rows),
            "with_arith_cue": sum(1 for r in a62_rows if r["has_arith_cue"]),
            "wrong_with_arith": sum(
                1 for r in a62_rows if r["has_arith_cue"] and r["correct_new"] is False
            ),
            "rows": a62_rows,
        },
        "synthetic_routing": {
            "n": syn_n,
            "correct": syn_correct,
            "accuracy": (syn_correct / syn_n) if syn_n else None,
            "a72_rescored": {"n": a72_n, "correct": a72_correct, "accuracy": (a72_correct / a72_n) if a72_n else None},
            "delta_vs_a72": (syn_correct - a72_correct) if syn_n and a72_n == syn_n else None,
            "detail": syn_detail,
        },
        "pins": {
            "A62": f"{A62.arch}/{A62.ts}",
            "A63": f"{A63.arch}/{A63.ts}",
            "A72": f"{A72.arch}/{A72.ts}",
        },
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "a63_ge2": report["a63_list_parse"]["with_ge2_items"],
                "a63_abs_after_list": report["a63_list_parse"]["abstained_after_list"],
                "synthetic": report["synthetic_routing"]["accuracy"],
                "a72": report["synthetic_routing"]["a72_rescored"]["accuracy"],
                "delta": report["synthetic_routing"]["delta_vs_a72"],
                "out": str(OUT),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
