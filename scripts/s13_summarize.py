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
M_PACK_FILE = STAGE / "artifacts/m-gold-pack-status.jsonl"
# set -> (pack-status file, set key in that file, arch). M sets read the s13 zero-call M status file.
M_SETS = {"m_union61": "A72", "m_union61_a75": "A75", "m_union61_a82": "A82", "deep_gold_a75": "A75"}
# Subset sets: arms without their own run on the subset reuse rows from the parent M run, filtered to the subset.
PARENT = {"deep_gold_a75": "m_union61_a75"}
SET_FILES = {"m_union61": ROOT / "sets/m_union61.json", "m_union61_a75": ROOT / "sets/m_union61.json",
             "m_union61_a82": ROOT / "sets/m_union61.json", "deep_gold_a75": STAGE / "artifacts/deep_gold_a75.json", "val40": ROOT / "sets/val40.json", "smoke3": ROOT / "sets/smoke3.json",
             "debug8": ROOT / "sets/debug8.json", "fresh40": STAGE / "artifacts/fresh40.json", "fresh_v1": STAGE / "artifacts/fresh_v1.json"}
HARD30 = ROOT / "sets/lme-hard30.json"
MINI = ROOT / "spec/stages/s12-reader-fix/artifacts/mini-set.json"
BASELINE = "CUR-RERUN"
# 5d3d2817 is cut out of the A75 prompts file by analysis.s10.prompts_extract (a `## Origins` line inside
# its pack looks like a qid header; audit r3 #6); its memory is intact in the pack. Any other skip is a bug.
KNOWN_MISSING_CONTEXT = {"5d3d2817"}
SEEN_IN_SMOKE = {"deep_gold_a75": ["720133ac", "07741c45", "06878be2"]}  # SC5: E2/D2 prompt was inspected on these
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
        "abs_wrong": sum(1 for r in abs_rows if r.get("correct") is not True),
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
    if top_net <= 0:
        return {"winner": None, "status": "NO-GAIN", "ranked": ranked}
    if len(near) == 1:
        return {"winner": near[0], "status": "WIN", "ranked": ranked}
    first, second = near[0], near[1]
    if length(first) == length(second) and eligible[first]["allgold_paired"]["net"] == eligible[second]["allgold_paired"]["net"]:
        return {"winner": None, "status": "TIE", "tied": [first, second], "ranked": ranked}
    return {"winner": first, "status": "WIN-BY-LENGTH-TIEBREAK", "ranked": ranked}


def set_qids(set_name: str) -> list[str]:
    data = json.loads(SET_FILES[set_name].read_text(encoding="utf-8"))
    if isinstance(data, dict) and "items" in data:
        return sorted(it["qid"] if isinstance(it, dict) else it for it in data["items"])
    return sorted(data if isinstance(data, list) else data.get("ids") or data.get("question_ids"))


def selection_overlap(qids: list[str], set_name: str = "val40") -> list[str]:
    """qids that fed s12 candidate selection (hard30 ∪ mini): not clean for a confirmation claim."""
    hard = set(json.loads(HARD30.read_text(encoding="utf-8")))
    mini = json.loads(MINI.read_text(encoding="utf-8"))
    mini_ids = {x["qid"] if isinstance(x, dict) else x for x in (mini.get("items") or mini)}
    banned = hard | mini_ids
    if set_name in M_SETS:
        # SC2: the Phase A winner was picked on val40, so on M (same questions) val40 qids are selection data too.
        banned |= set(json.loads((ROOT / "sets/val40.json").read_text(encoding="utf-8")))
    return sorted(set(qids) & banned)


FRESH_V1_PACK_FILE = STAGE / "artifacts/fresh_v1-gold-pack-status.jsonl"


def load_pack(set_name: str) -> dict[str, str]:
    if set_name == "fresh_v1":
        return {r["qid"]: r["gold_pack_status"]
                for r in map(json.loads, FRESH_V1_PACK_FILE.read_text(encoding="utf-8").splitlines())}
    if set_name in M_SETS:
        arch = M_SETS[set_name]
        return {r["qid"]: r["gold_pack_status"]
                for r in map(json.loads, M_PACK_FILE.read_text(encoding="utf-8").splitlines())
                if r["arch"] == arch}
    key = PACK_KEY[set_name]
    pack: dict[str, str] = {}
    for line in PACK_FILE.read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            if (r.get("set"), r.get("arch")) == key:
                pack[r["qid"]] = r["gold_pack_status"]
    return pack


SAVED_RUNS = {
    "m_union61": ROOT / "results/lme/A72__m_union61/20261121_204850",
    "m_union61_a75": ROOT / "results/lme/A75__m_union61/20261121_224720",
    "m_union61_a82": ROOT / "results/lme/A82__m_union61/20261122_000607",
    "deep_gold_a75": ROOT / "results/lme/A75__m_union61/20261121_224720",
}


def saved_baseline(set_name: str) -> tuple[dict[str, dict], str]:
    """Saved reader answers rescored with the `_abs`-only rule (0 calls) as the baseline on A75/A82.

    SC3: a fresh CUR-RERUN on every M pack would cost ~120 calls each; on val40 CUR-RERUN matched the
    saved A72 text on 38/40 (audit AE1-2), so reader noise is ~0. The saved label comes from the older
    batched judge; the abstention rule overrides it, as in s12.
    """
    from lme.parse import abstained, abstention_rule_label

    run = SAVED_RUNS[set_name]
    rows: dict[str, dict] = {}
    for line in (run / "predictions.jsonl").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        rule = abstention_rule_label(r["question_id"], r.get("answer") or "")
        r["correct"] = rule if rule is not None else r.get("judge_label") is True
        r["abstained"] = abstained(r.get("answer") or "")
        r["parse_fallback"] = False
        rows[r["question_id"]] = r
    return rows, str(run.relative_to(ROOT)) + " (saved, rule-rescored)"


def latest_rows(arm: str, set_name: str, expected: list[str]) -> tuple[dict[str, dict], str]:
    """Newest non-fake run whose qids equal the set file exactly (audit r2 #2)."""
    runs = [(p, False) for p in sorted((ROOT / "results/lme").glob(f"S13-{arm}__{set_name}/*/predictions.jsonl"))]
    if set_name in PARENT:
        runs = [(p, True) for p in sorted((ROOT / "results/lme").glob(f"S13-{arm}__{PARENT[set_name]}/*/predictions.jsonl"))] + runs
    for path, from_parent in reversed(runs):
        man = json.loads((path.parent / "manifest.json").read_text(encoding="utf-8"))
        if man.get("fake"):
            continue
        rows = [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]
        # qids whose saved pack has no memory are skipped by the replay and listed in metrics.json.
        mpath = path.parent / "metrics.json"
        metrics = json.loads(mpath.read_text(encoding="utf-8")) if mpath.exists() else {}
        unexpected = set(metrics.get("missing_context") or []) - KNOWN_MISSING_CONTEXT
        if unexpected:
            raise SystemExit(f"{arm} {set_name}: unexpected missing-context qids {sorted(unexpected)}")
        want = sorted(set(expected) - set(metrics.get("missing_context") or []))
        if from_parent:
            rows = [r for r in rows if r["question_id"] in set(want)]
        if sorted(r["question_id"] for r in rows) == want:
            logger.info("{} {}: using {} ({} rows)", arm, set_name, path.parent.name, len(rows))
            return {r["question_id"]: r for r in rows}, str(path.parent.relative_to(ROOT))
    raise SystemExit(f"no complete real run for {arm}__{set_name} matching the set file qids")


def summarize(arms: list[str], set_name: str, baseline_saved: bool = False) -> dict[str, Any]:
    qids = set_qids(set_name)
    pack = load_pack(set_name)
    missing_pack = [q for q in qids if q not in pack]
    if missing_pack:
        raise SystemExit(f"gold-pack status missing for {missing_pack}")
    loaded = {a: latest_rows(a, set_name, qids) for a in arms if not (a == BASELINE and baseline_saved)}
    if baseline_saved:
        loaded[BASELINE] = saved_baseline(set_name)
    data = {a: v[0] for a, v in loaded.items()}
    # Compare on qids every arm actually answered (skipped-missing-context qids drop out everywhere).
    common = set.intersection(*(set(v) for v in data.values()))
    qids = [q for q in qids if q in common]
    base = data[BASELINE]
    # SPEC-CHANGE SC1 (before scored runs): primary board = ALL-gold ANSWERABLE rows; `_abs` rows are
    # covered by the OVER-ANS guard and reported separately, so abstaining more cannot win the net.
    allgold = [q for q in qids if pack[q] == "ALL" and not q.endswith("_abs")]
    overlap = set(selection_overlap(qids, set_name))
    clean = [q for q in allgold if q not in overlap]
    summary: dict[str, dict] = {}
    for arm, rows in data.items():
        s: dict[str, Any] = {
            "run_dir": loaded[arm][1],
            "all40": board([rows[q] for q in qids], pack),
            "allgold": board([rows[q] for q in allgold], pack),
            "allgold_clean": board([rows[q] for q in clean], pack),
        }
        s["inputs_compromised"] = bool(s["all40"]["parse_fail"] or s["all40"]["truncated"])
        if arm != BASELINE:
            s["allgold_paired"] = paired(rows, base, allgold)
            s["clean_paired"] = paired(rows, base, clean)
            s["all40_paired"] = paired(rows, base, qids)
            s["per_type_delta_allgold"] = per_type_delta(rows, base, allgold)
        summary[arm] = s
    res = {"set": set_name, "n": len(qids), "n_allgold": len(allgold), "n_clean": len(clean),
           "selection_overlap": sorted(overlap), "arms": summary, "winner": pick_winner(summary),
           "seen_in_smoke": sorted(set(SEEN_IN_SMOKE.get(set_name, [])) & set(qids)),
           "descriptive_only": len(allgold) < 20}
    w = res["winner"].get("winner")
    # A winner is a confirmation claim only if the selection-clean rows also gain (SC1).
    res["winner"]["clean_claim_ok"] = bool(w and summary[w]["clean_paired"]["net"] > 0)
    return res


def to_markdown(res: dict) -> str:
    lines = [f"# s13 {res['set']} summary (n={res['n']}, ALL-gold answerable n={res['n_allgold']}, selection-clean n={res['n_clean']})", "",
             "| arm | board | correct | wrong | OVER-ABS | ASM | _abs ok | OVER-ANS | med len/gold | parse_fail | trunc | >3x gold |",
             "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for arm, s in res["arms"].items():
        for name in ("allgold", "allgold_clean", "all40"):
            b = s[name]
            ml = "-" if b["median_len_ratio"] is None else f"{b['median_len_ratio']:.2f}"
            lines.append(
                f"| {arm} | {name} | {b['correct']}/{b['n']} | {b['wrong']} | {b['over_abs']} | {b['asm']} "
                f"| {b['abs_correct']}/{b['abs_n']} | {b['over_ans']} | {ml} | {b['parse_fail']} | {b['truncated']} | {b['long_answers_gt3x_gold']} |"
            )
    lines += ["", "| arm | ALL-gold W/L (net) | sign p | clean W/L (net) | all-n W/L (net) | guard | inputs |", "|---|---|---:|---|---|---|---|"]
    for arm, s in res["arms"].items():
        if arm == BASELINE:
            continue
        a, b, c = s["allgold_paired"], s["all40_paired"], s["clean_paired"]
        lines.append(f"| {arm} | {a['wins']}/{a['losses']} ({a['net']:+d}) | {a['sign_p']:.3f} | "
                     f"{c['wins']}/{c['losses']} ({c['net']:+d}) | {b['wins']}/{b['losses']} ({b['net']:+d}) | "
                     f"{'ok' if s.get('guard_ok') else 'FAIL'} | {'COMPROMISED' if s['inputs_compromised'] else 'ok'} |")
    if res.get("descriptive_only"):
        lines += ["", f"**Descriptive only: ALL-gold n={res['n_allgold']} < 20, no sign-test or winner claim.**"]
    if res.get("seen_in_smoke"):
        lines += ["", f"Seen in smoke (prompt inspected on these): {res['seen_in_smoke']}"]
    lines += ["", f"Winner: `{res['winner']}`", "", "Per-type net delta (ALL-gold):"]
    for arm, s in res["arms"].items():
        if arm != BASELINE:
            lines.append(f"- {arm}: {s['per_type_delta_allgold']}")
    return "\n".join(lines) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--set", default="val40")
    ap.add_argument("--arms", nargs="+", required=True)
    ap.add_argument("--baseline-saved", action="store_true", help="CUR baseline = saved answers rescored (M packs)")
    ap.add_argument("--tag", default="s4-val40")
    args = ap.parse_args()
    res = summarize(args.arms, args.set, args.baseline_saved)
    out = STAGE / "checks"
    (out / f"{args.tag}-summary.json").write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    (out / f"{args.tag}-summary.md").write_text(to_markdown(res), encoding="utf-8")
    print(to_markdown(res))


if __name__ == "__main__":
    main()
