#!/usr/bin/env python3
"""Pooled TEMP vs CUR-RERUN view across every board scored in s13 (0 calls, no new claims).

Boards: val40 (Phase A), A72-M / A75-M / A82-M (Phase B), fresh40 (C1). Primary board on each = ALL-gold
answerable (non-_abs) rows on the common qids, the same definition as the frozen summariser.

Dedupe rule (stated before looking at the pooled number): the independent unit is the question id. A qid
that appears on several boards contributes ONE outcome: the sign of the sum over its boards of
(TEMP correct - CUR correct); a zero sum is a tie and is dropped from the sign test. The rule does not depend on
board order, so no board is preferred.

Contamination: every board here fed TEMP's development in some way; the labels say how.
"""

from __future__ import annotations

import importlib.util
import json
from collections import defaultdict
from pathlib import Path

from loguru import logger

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("s13_summarize", ROOT / "scripts/s13_summarize.py")
summ = importlib.util.module_from_spec(spec)
spec.loader.exec_module(summ)

OUT = ROOT / "spec/stages/s13-reader-robustness/checks/pooled-temp-vs-cur"

BOARDS = [
    ("val40", "val40", "SELECTION: TEMP was picked on val40 in s13 Phase A"),
    ("A72-M", "m_union61", "CONTAMINATED: 61 qids are hard30 + val40 (s12 development + s13 selection)"),
    ("A75-M", "m_union61_a75", "CONTAMINATED: same 61 qids, deeper pack"),
    ("A82-M", "m_union61_a82", "CONTAMINATED: same 61 qids, temporal-ordered pack"),
    ("fresh40", "fresh40", "CONTAMINATED: subset of s12 pool120, where TEMP was selected"),
]


def board_outcomes(set_name: str) -> dict[str, int]:
    """qid -> TEMP-minus-CUR (+1, 0, -1) on the primary board (ALL-gold, non-_abs, common qids)."""
    qids = summ.set_qids(set_name)
    cur, cur_dir = summ.latest_rows("CUR-RERUN", set_name, qids)
    temp, temp_dir = summ.latest_rows("TEMP", set_name, qids)
    pack = summ.load_pack(set_name)
    out: dict[str, int] = {}
    for q in qids:
        if q in cur and q in temp and pack.get(q) == "ALL" and not q.endswith("_abs"):
            out[q] = int(bool(temp[q]["correct"])) - int(bool(cur[q]["correct"]))
    logger.info("{}: {} primary rows (CUR {}, TEMP {})", set_name, len(out), cur_dir, temp_dir)
    return out


def wl(outcomes: dict[str, int]) -> dict:
    w = sum(1 for v in outcomes.values() if v > 0)
    l = sum(1 for v in outcomes.values() if v < 0)
    return {"n": len(outcomes), "wins": w, "losses": l, "net": w - l, "sign_p": summ.sign_test_p(w, l)}


def main() -> None:
    per_board: dict[str, dict[str, int]] = {}
    for label, set_name, _ in BOARDS:
        per_board[label] = board_outcomes(set_name)

    qid_boards: dict[str, list[str]] = defaultdict(list)
    qid_sum: dict[str, int] = defaultdict(int)
    for label, outs in per_board.items():
        for q, v in outs.items():
            qid_boards[q].append(label)
            qid_sum[q] += v
    dedup = {q: (1 if s > 0 else -1 if s < 0 else 0) for q, s in qid_sum.items()}

    val_qids = set(summ.set_qids("val40"))
    result = {
        "per_board": {
            label: {**wl(per_board[label]), "contamination": note}
            for label, _s, note in BOARDS
        },
        "dedup_rule": __doc__.split("Dedupe rule")[1].split("Contamination")[0].strip(),
        "n_board_rows": sum(len(o) for o in per_board.values()),
        "n_independent_qids": len(dedup),
        "pooled_all_independent": wl(dedup),
        "pooled_excluding_val40_qids": wl({q: v for q, v in dedup.items() if q not in val_qids}),
        "pooled_fresh40_only": wl(per_board["fresh40"]),
        "qids_on_multiple_boards": sum(1 for b in qid_boards.values() if len(b) > 1),
        "distinct_winning_qids": sorted(q for q, v in dedup.items() if v > 0),
        "distinct_losing_qids": sorted(q for q, v in dedup.items() if v < 0),
    }
    OUT.with_suffix(".json").write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")

    lines = [
        "# TEMP vs CUR-RERUN pooled view (ALL-gold answerable, non-_abs)",
        "",
        "| board | n | TEMP wins | TEMP losses | net | sign p | contamination |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]
    for label, _s, note in BOARDS:
        r = result["per_board"][label]
        lines.append(f"| {label} | {r['n']} | {r['wins']} | {r['losses']} | {r['net']:+d} | {r['sign_p']:.3f} | {note} |")
    lines += ["", "| pooled (dedupe by qid) | independent n | wins | losses | net | sign p |", "|---|---:|---:|---:|---:|---:|"]
    for key, name in [
        ("pooled_all_independent", "all independent qids"),
        ("pooled_excluding_val40_qids", "excluding val40 qids (the s13 selection board)"),
        ("pooled_fresh40_only", "fresh40 only"),
    ]:
        r = result[key]
        lines.append(f"| {name} | {r['n']} | {r['wins']} | {r['losses']} | {r['net']:+d} | {r['sign_p']:.3f} |")
    lines += [
        "",
        f"Board rows {result['n_board_rows']} collapse to {result['n_independent_qids']} independent qids "
        f"({result['qids_on_multiple_boards']} appear on more than one board).",
        f"Dedupe rule: {result['dedup_rule']}",
        "",
        "No board is clean: all five fed TEMP's development (labels above). The pooled p values describe these "
        "questions only and carry no generalisation claim.",
    ]
    OUT.with_suffix(".md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
