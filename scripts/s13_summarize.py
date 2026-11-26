#!/usr/bin/env python3
"""s13 summariser: boards, paired deltas vs CUR-RERUN, frozen winner rule (plan.md, A1).

Zero model calls. Reads ``results/lme/S13-{ARM}__{set}/*/predictions.jsonl`` (latest complete run)
and the gold-pack status file; writes JSON + markdown under ``spec/stages/s13-reader-robustness/checks``.
The rule below is FROZEN before any scored Phase A call; changes require a SPEC-CHANGE in fix_plan.md.
"""

from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
from pathlib import Path
from typing import Any

from loguru import logger

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

STAGE = ROOT / "spec/stages/s13-reader-robustness"
PACK_FILE = ROOT / "spec/stages/s12-reader-abs/artifacts/gold-pack-status.jsonl"
# (set name in gold-pack file, arch) per replay set.
PACK_KEY = {"val40": ("val40", "A72"), "smoke3": ("val40", "A72"), "debug8": ("val40", "A72"),
            "fresh40": ("pool120", "A72")}
BASELINE = "CUR-RERUN"
OVER_ANS_SLACK = 1  # frozen guard: arm's _abs OVER-ANS may exceed CUR-RERUN's by at most this
TIE_BAND = 1  # |net| <= 1 → length tie-break


def sign_test_p(wins: int, losses: int) -> float:
    """Exact two-sided sign test on discordant pairs (ties dropped)."""
    n = wins + losses
    if n == 0:
        return 1.0
    k = min(wins, losses)
    return min(1.0, 2.0 * sum(math.comb(n, i) for i in range(k + 1)) / 2**n)


def is_abs(row: dict) -> bool:
    return str(row["question_id"]).endswith("_abs")


def board(rows: list[dict], pack: dict[str, str]) -> dict[str, Any]:
    """Counts used in the A2 tables. ASM = wrong answer whose gold is not fully in the pack."""
    n = len(rows)
    correct = sum(1 for r in rows if r.get("correct") is True)
    abs_rows = [r for r in rows if is_abs(r)]
    ratios = [
        len(str(r.get("answer") or "")) / max(1, len(str(r.get("gold") or "")))
        for r in rows
        if not is_abs(r)
    ]
    return {
        "n": n,
        "correct": correct,
        "wrong": n - correct,
        "over_abs": sum(1 for r in rows if not is_abs(r) and r.get("abstained")),
        "asm": sum(
            1 for r in rows if r.get("correct") is not True and pack.get(r["question_id"]) != "ALL"
        ),
        "abs_n": len(abs_rows),
        "abs_correct": sum(1 for r in abs_rows if r.get("correct") is True),
        "over_ans": sum(1 for r in abs_rows if not r.get("abstained")),
        "median_len_ratio": (statistics.median(ratios) if ratios else None),
        "parse_fail": sum(1 for r in rows if r.get("parse_fallback")),
        "truncated": sum(1 for r in rows if r.get("finish_reason") == "length"),
        "long_answers_gt3x_gold": sum(
            1 for r in rows if not is_abs(r) and len(str(r.get("answer") or "")) > 3 * max(1, len(str(r.get("gold") or "")))
        ),
    }


def paired(arm_rows: dict[str, dict], base_rows: dict[str, dict], qids: list[str]) -> dict[str, Any]:
    wins = losses = 0
    win_ids: list[str] = []
    loss_ids: list[str] = []
    for q in qids:
        a = arm_rows.get(q, {}).get("correct") is True
        b = base_rows.get(q, {}).get("correct") is True
        if a and not b:
            wins += 1
            win_ids.append(q)
        elif b and not a:
            losses += 1
            loss_ids.append(q)
    return {"wins": wins, "losses": losses, "net": wins - losses,
            "sign_p": sign_test_p(wins, losses), "win_ids": win_ids, "loss_ids": loss_ids}


def per_type_delta(arm_rows: dict[str, dict], base_rows: dict[str, dict], qids: list[str]) -> dict[str, int]:
    out: dict[str, int] = {}
    for q in qids:
        t = str(base_rows[q].get("question_type") or "?")
        d = int(arm_rows.get(q, {}).get("correct") is True) - int(base_rows[q].get("correct") is True)
        out[t] = out.get(t, 0) + d
    return out


def pick_winner(summary: dict[str, dict]) -> dict[str, Any]:
    """Frozen rule: max paired net on ALL-gold; guard on OVER-ANS; length tie-break within ±1; else TIE."""
    base_over = summary[BASELINE]["all40"]["over_ans"]
    eligible = {}
    for arm, s in summary.items():
        if arm == BASELINE:
            continue
        ok = s["all40"]["over_ans"] <= base_over + OVER_ANS_SLACK
        s["guard_ok"] = ok
        if ok:
            eligible[arm] = s
    if not eligible:
        return {"winner": None, "status": "NO-ELIGIBLE-ARM", "ranked": []}
    ranked = sorted(eligible, key=lambda a: -eligible[a]["allgold_paired"]["net"])
    top_net = eligible[ranked[0]]["allgold_paired"]["net"]
    near = [a for a in ranked if top_net - eligible[a]["allgold_paired"]["net"] <= TIE_BAND]

    def length(a: str) -> float:
        v = eligible[a]["allgold"]["median_len_ratio"]
        return v if v is not None else float("inf")

    near.sort(key=length)
    if len(near) == 1:
        return {"winner": near[0], "status": "WIN", "ranked": ranked}
    first, second = near[0], near[1]
    if length(first) == length(second) and eligible[first]["allgold_paired"]["net"] == eligible[second]["allgold_paired"]["net"]:
        return {"winner": None, "status": "TIE", "tied": [first, second], "ranked": ranked}
    return {"winner": first, "status": "WIN-BY-LENGTH-TIEBREAK", "ranked": ranked}


def load_pack(set_name: str) -> dict[str, str]:
    key = PACK_KEY[set_name]
    pack: dict[str, str] = {}
    for line in PACK_FILE.read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            if (r.get("set"), r.get("arch")) == key:
                pack[r["qid"]] = r["gold_pack_status"]
    return pack


def latest_rows(arm: str, set_name: str, min_rows: int) -> dict[str, dict]:
    runs = sorted((ROOT / "results/lme").glob(f"S13-{arm}__{set_name}/*/predictions.jsonl"))
    for path in reversed(runs):
        rows = [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]
        if len(rows) >= min_rows:
            logger.info("{} {}: using {} ({} rows)", arm, set_name, path.parent.name, len(rows))
            return {r["question_id"]: r for r in rows}
    raise SystemExit(f"no complete run for {arm}__{set_name} (>= {min_rows} rows)")


def summarize(arms: list[str], set_name: str, min_rows: int) -> dict[str, Any]:
    pack = load_pack(set_name)
    data = {a: latest_rows(a, set_name, min_rows) for a in arms}
    base = data[BASELINE]
    qids = sorted(base)
    allgold = [q for q in qids if pack.get(q) == "ALL"]
    summary: dict[str, dict] = {}
    for arm, rows in data.items():
        s: dict[str, Any] = {
            "all40": board([rows[q] for q in qids if q in rows], pack),
            "allgold": board([rows[q] for q in allgold if q in rows], pack),
        }
        if arm != BASELINE:
            s["allgold_paired"] = paired(rows, base, allgold)
            s["all40_paired"] = paired(rows, base, qids)
            s["per_type_delta_allgold"] = per_type_delta(rows, base, allgold)
        summary[arm] = s
    return {"set": set_name, "n": len(qids), "n_allgold": len(allgold), "arms": summary,
            "winner": pick_winner(summary)}


def to_markdown(res: dict) -> str:
    lines = [f"# s13 {res['set']} summary (n={res['n']}, ALL-gold n={res['n_allgold']})", "",
             "| arm | board | correct | wrong | OVER-ABS | ASM | _abs ok | OVER-ANS | med len/gold | parse_fail | trunc | >3x gold |",
             "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for arm, s in res["arms"].items():
        for name in ("allgold", "all40"):
            b = s[name]
            ml = "-" if b["median_len_ratio"] is None else f"{b['median_len_ratio']:.2f}"
            lines.append(
                f"| {arm} | {name} | {b['correct']}/{b['n']} | {b['wrong']} | {b['over_abs']} | {b['asm']} "
                f"| {b['abs_correct']}/{b['abs_n']} | {b['over_ans']} | {ml} | {b['parse_fail']} | {b['truncated']} | {b['long_answers_gt3x_gold']} |"
            )
    lines += ["", "| arm | ALL-gold W/L (net) | sign p | all-n W/L (net) | guard |", "|---|---|---:|---|---|"]
    for arm, s in res["arms"].items():
        if arm == BASELINE:
            continue
        a, b = s["allgold_paired"], s["all40_paired"]
        lines.append(f"| {arm} | {a['wins']}/{a['losses']} ({a['net']:+d}) | {a['sign_p']:.3f} | "
                     f"{b['wins']}/{b['losses']} ({b['net']:+d}) | {'ok' if s.get('guard_ok') else 'FAIL'} |")
    lines += ["", f"Winner: `{res['winner']}`", "", "Per-type net delta (ALL-gold):"]
    for arm, s in res["arms"].items():
        if arm != BASELINE:
            lines.append(f"- {arm}: {s['per_type_delta_allgold']}")
    return "\n".join(lines) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--set", default="val40")
    ap.add_argument("--arms", nargs="+", required=True)
    ap.add_argument("--min-rows", type=int, default=40)
    ap.add_argument("--tag", default="s4-val40")
    args = ap.parse_args()
    res = summarize(args.arms, args.set, args.min_rows)
    out = STAGE / "checks"
    (out / f"{args.tag}-summary.json").write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    (out / f"{args.tag}-summary.md").write_text(to_markdown(res), encoding="utf-8")
    print(to_markdown(res))


if __name__ == "__main__":
    main()
