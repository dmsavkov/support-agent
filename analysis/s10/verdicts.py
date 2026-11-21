"""Apply brief verdict rule to hard30 arms vs A72 baseline (S7)."""

from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from analysis.s10.inventory import load_predictions
from analysis.s10.pins import HARD30

EXCLUDE_CATS = frozenset({"JUDGE", "GOLD"})
RULE_VERDICTS = frozenset(
    {"NOT FIRED", "CONFIRMED", "REFUTED", "MIXED", "NO SIGNAL", "NOT RUN"}
)


def unstable_qids(instability: dict[str, Any]) -> set[str]:
    out: set[str] = set()
    for key in ("construction_flips", "pool_flips", "twin_answer_diffs"):
        for row in instability.get(key) or []:
            out.add(row.get("qid") or row.get("question_id"))
    return {q for q in out if q}


def load_primaries(stage: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for name in ("wave1-primary.json", "wave2-primary.json"):
        path = stage / "artifacts" / "taxonomy" / name
        for row in json.loads(path.read_text(encoding="utf-8")):
            out[row["card_id"]] = row["primary"]
    return out


def load_code_snippets(stage: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for wave in ("wave1", "wave2"):
        d = stage / "artifacts" / "coded" / wave
        if not d.exists():
            continue
        for p in d.glob("batch*.md"):
            for block in re.findall(r"```\n(.*?)```", p.read_text(encoding="utf-8"), re.S):
                m = re.search(
                    r"qid:\s*(\S+)\s*·\s*arm:\s*(\S+)\s*·\s*set:\s*(\S+)", block
                )
                if not m:
                    continue
                cid = f"{m.group(3)}__{m.group(2)}__{m.group(1)}"
                fs = re.search(r"Failing step:\s*(.+)", block)
                out[cid] = (fs.group(1).strip() if fs else block.strip().splitlines()[0])[
                    :200
                ]
    return out


def decide_verdict(
    *,
    targets: set[str],
    W: int,
    win_in_target: int,
    loss_in_target: int,
    nontarget_losses: int,
    a72_fail_target_seen: int,
    fixed_target: int,
) -> tuple[str, str]:
    """Brief order: CONFIRMED → REFUTED → MIXED → NO SIGNAL.

    A80 policy (documented): require W≥2 or target wins≥2 before MIXED can fire
    from nontarget losses alone; otherwise NO SIGNAL when rows are too few.
    """
    if targets:
        frac = win_in_target / W if W else 0.0
        if (
            W >= 3
            and frac >= 2 / 3
            and loss_in_target < win_in_target
        ):
            return (
                "CONFIRMED",
                f"W={W}, win_in_target={win_in_target} (≥2/3), "
                f"target_losses={loss_in_target} < target_wins",
            )
        if a72_fail_target_seen >= 3 and fixed_target <= 1:
            return (
                "REFUTED",
                f"target A72 fails seen={a72_fail_target_seen}, "
                f"fixed≤1 ({fixed_target})",
            )
        # Second REFUTED clause: target losses ≥ target wins (ignore 0==0).
        if (loss_in_target + win_in_target) > 0 and loss_in_target >= win_in_target:
            return (
                "REFUTED",
                f"target losses {loss_in_target} ≥ target wins {win_in_target}",
            )
        # MIXED: target wins as predicted (≥1), nontarget losses ≥ target wins
        # Soft floor: need at least 2 target wins OR W≥3 so one-off wins aren't MIXED
        if win_in_target >= 2 and nontarget_losses >= win_in_target:
            return (
                "MIXED",
                f"target wins {win_in_target} but non-target losses "
                f"{nontarget_losses} ≥ that",
            )
        if W < 3 and a72_fail_target_seen < 3:
            return (
                "NO SIGNAL",
                f"too few rows (W={W}, target_opportunities={a72_fail_target_seen})",
            )
        return (
            "NO SIGNAL",
            f"W={W} win_tgt={win_in_target}/{W or 0} loss_tgt={loss_in_target} "
            f"nontgt_loss={nontarget_losses} opp={a72_fail_target_seen} "
            f"fixed={fixed_target}",
        )
    # no targets
    return "NO SIGNAL", "no Should-fix targets mapped to final primaries"


def compute_arm(
    *,
    root: Path,
    pin: Any,
    a72_preds: dict[str, dict],
    hard30_ids: set[str],
    unstable: set[str],
    primaries: dict[str, str],
    targets: set[str],
    seeds: list[str],
    code_text: dict[str, str],
) -> dict[str, Any]:
    arm = pin.arch
    preds = {
        r["question_id"]: r
        for r in load_predictions(root / "results/lme" / pin.arch / pin.ts)
    }

    def a72_cat(qid: str) -> str | None:
        return (
            primaries.get(f"hard30__A72__{qid}")
            or primaries.get(f"pool120__A72__{qid}")
            or primaries.get(f"val40__A72__{qid}")
        )

    def x_cat(qid: str) -> str | None:
        return primaries.get(f"hard30__{arm}__{qid}")

    wins: list[dict[str, Any]] = []
    losses: list[dict[str, Any]] = []
    both_fail: list[str] = []
    excluded: list[dict[str, str]] = []

    for qid in sorted(hard30_ids):
        if qid not in preds or qid not in a72_preds:
            continue
        x_ok = preds[qid].get("judge_label") is True
        a_ok = a72_preds[qid].get("judge_label") is True
        if qid in unstable:
            excluded.append({"qid": qid, "reason": "a72_unstable"})
            continue
        if x_ok and not a_ok:
            c = a72_cat(qid)
            if c in EXCLUDE_CATS:
                excluded.append({"qid": qid, "reason": f"win_excl_{c}"})
                continue
            wins.append({"qid": qid, "a72_primary": c})
        elif (not x_ok) and a_ok:
            c = x_cat(qid)
            if c in EXCLUDE_CATS:
                excluded.append({"qid": qid, "reason": f"loss_excl_{c}"})
                continue
            losses.append({"qid": qid, "x_primary": c})
        elif (not x_ok) and (not a_ok):
            both_fail.append(qid)

    win_in_target = [w for w in wins if w["a72_primary"] in targets]
    loss_in_target = [l for l in losses if l["x_primary"] in targets]
    nontarget_losses = [l for l in losses if l["x_primary"] not in targets]

    a72_fail_target_seen: list[dict[str, Any]] = []
    for qid in hard30_ids:
        if qid not in preds or qid not in a72_preds:
            continue
        if qid in unstable:
            continue
        if a72_preds[qid].get("judge_label") is True:
            continue
        c = a72_cat(qid)
        if c in EXCLUDE_CATS or c not in targets:
            continue
        a72_fail_target_seen.append(
            {
                "qid": qid,
                "a72_primary": c,
                "x_ok": preds[qid].get("judge_label") is True,
            }
        )
    fixed_target = [r for r in a72_fail_target_seen if r["x_ok"]]

    if arm == "A04":
        # Brief has no FLOOR; use NO SIGNAL with explicit floor note (A04 has no Should-fix).
        verdict, reason = "NO SIGNAL", "closed-book floor; only correct-row check in scope (A04)"
    else:
        verdict, reason = decide_verdict(
            targets=targets,
            W=len(wins),
            win_in_target=len(win_in_target),
            loss_in_target=len(loss_in_target),
            nontarget_losses=len(nontarget_losses),
            a72_fail_target_seen=len(a72_fail_target_seen),
            fixed_target=len(fixed_target),
        )

    quotes: list[dict[str, str]] = []
    for w in win_in_target[:2]:
        cid = f"hard30__A72__{w['qid']}"
        if cid in code_text:
            quotes.append({"kind": "win_a72_fail", "card_id": cid, "text": code_text[cid]})
    for l in (loss_in_target or losses)[:2]:
        cid = f"hard30__{arm}__{l['qid']}"
        if cid in code_text:
            quotes.append({"kind": "loss", "card_id": cid, "text": code_text[cid]})
    # A7: ensure ≥1 quote — fall back to any A72 target-category failure
    if not quotes:
        for qid in sorted(hard30_ids):
            c = a72_cat(qid)
            if c and (not targets or c in targets):
                cid = f"hard30__A72__{qid}"
                if cid in code_text:
                    quotes.append(
                        {"kind": "fallback_a72", "card_id": cid, "text": code_text[cid]}
                    )
                    break
        if not quotes:
            for cid, text in code_text.items():
                if f"__{arm}__" in cid:
                    quotes.append({"kind": "fallback_arm", "card_id": cid, "text": text})
                    break

    return {
        "arm": arm,
        "verdict": verdict,
        "reason": reason,
        "target_primaries": sorted(targets),
        "should_fix_seeds": seeds,
        "W": len(wins),
        "L": len(losses),
        "win_in_target": len(win_in_target),
        "loss_in_target": len(loss_in_target),
        "nontarget_losses": len(nontarget_losses),
        "a72_fail_target_seen": len(a72_fail_target_seen),
        "fixed_target": len(fixed_target),
        "both_fail": len(both_fail),
        "excluded": excluded,
        "wins": wins,
        "losses": losses,
        "hard30_correct": sum(
            1 for q in hard30_ids if preds.get(q, {}).get("judge_label") is True
        ),
        "quotes": quotes,
        "run": f"{pin.arch}/{pin.ts}",
    }


def question_level_counts(primaries: dict[str, str]) -> dict[str, Any]:
    """Unique question_id per primary, overall and by set."""
    by_set: dict[str, dict[str, set[str]]] = defaultdict(lambda: defaultdict(set))
    overall: dict[str, set[str]] = defaultdict(set)
    for cid, primary in primaries.items():
        parts = cid.split("__", 2)
        if len(parts) != 3:
            continue
        set_name, _arm, qid = parts
        by_set[set_name][primary].add(qid)
        overall[primary].add(qid)
    return {
        "overall_unique_qid": {k: len(v) for k, v in sorted(overall.items())},
        "by_set_unique_qid": {
            s: {k: len(v) for k, v in sorted(m.items())} for s, m in sorted(by_set.items())
        },
        "arm_level_rows": dict(Counter(primaries.values())),
    }


def build_verdicts(root: Path) -> dict[str, Any]:
    stage = root / "spec/stages/s10-error-analysis"
    mapping = json.loads((stage / "artifacts/card-to-category.json").read_text(encoding="utf-8"))
    primaries = load_primaries(stage)
    code_text = load_code_snippets(stage)
    hard30_ids = set(json.loads((root / "sets/lme-hard30.json").read_text(encoding="utf-8")))
    instability = json.loads((stage / "checks/a72-instability.json").read_text(encoding="utf-8"))
    unstable = unstable_qids(instability)

    a72_pin = next(p for p in HARD30 if p.arch == "A72" and p.role not in {"twin", "noise"})
    a72_preds = {
        r["question_id"]: r
        for r in load_predictions(root / "results/lme" / a72_pin.arch / a72_pin.ts)
        if r["question_id"] in hard30_ids
    }

    verdicts: list[dict[str, Any]] = []
    # Baseline marker (not a rule vocabulary word — recorded separately)
    verdicts.append(
        {
            "arm": "A72",
            "verdict": "NO SIGNAL",
            "reason": "baseline comparator; no Should-fix targets (labelled baseline in report)",
            "baseline": True,
            "target_primaries": [],
            "W": None,
            "L": None,
            "run": f"{a72_pin.arch}/{a72_pin.ts}",
        }
    )

    for pin in HARD30:
        if pin.role in {"twin", "noise"} or pin.arch == "A72":
            continue
        info = mapping["arms"].get(pin.arch) or {}
        targets = set(info.get("target_primaries") or [])
        seeds = list(info.get("should_fix_seeds") or [])
        verdicts.append(
            compute_arm(
                root=root,
                pin=pin,
                a72_preds=a72_preds,
                hard30_ids=hard30_ids,
                unstable=unstable,
                primaries=primaries,
                targets=targets,
                seeds=seeds,
                code_text=code_text,
            )
        )

    run_arms = {v["arm"] for v in verdicts}
    for arm, info in mapping["arms"].items():
        if arm in run_arms:
            continue
        targets = set(info.get("target_primaries") or [])
        a72_n = sum(
            1
            for cid, p in primaries.items()
            if cid.startswith("hard30__A72__") and p in targets
        )
        a02_n = sum(
            1
            for cid, p in primaries.items()
            if cid.startswith("hard30__A02__") and p in targets
        )
        # quote fallback from A72
        quotes = []
        for cid, text in code_text.items():
            if cid.startswith("hard30__A72__"):
                quotes.append({"kind": "not_run_bound", "card_id": cid, "text": text})
                break
        verdicts.append(
            {
                "arm": arm,
                "verdict": "NOT RUN",
                "reason": (
                    f"no hard30 saved run; A72 failures in targets≈{a72_n}; "
                    f"A02≈{a02_n} (wave1 coded only)"
                ),
                "target_primaries": sorted(targets),
                "upper_bound_a72_wave1": a72_n,
                "upper_bound_a02_wave1": a02_n,
                "quotes": quotes,
            }
        )

    def sort_key(v: dict[str, Any]) -> tuple:
        m = re.search(r"\d+", v["arm"])
        return (int(m.group()) if m else 0, v["arm"])

    verdicts_sorted = sorted(verdicts, key=sort_key)
    counts = question_level_counts(primaries)
    return {
        "rule": "brief.md Verdict rule for cards",
        "rule_implementation": "analysis/s10/verdicts.py::decide_verdict",
        "mapping_ref": "artifacts/card-to-category.json",
        "baseline": f"{a72_pin.arch}/{a72_pin.ts}",
        "exclude_from_WL": sorted(EXCLUDE_CATS | {"unstable"}),
        "a80_policy": "MIXED requires win_in_target≥2; else NO SIGNAL when W<3",
        "n_arms": len(verdicts_sorted),
        "verdicts": verdicts_sorted,
        "counts_by_verdict": dict(Counter(v["verdict"] for v in verdicts_sorted)),
        "category_counts": counts,
    }
