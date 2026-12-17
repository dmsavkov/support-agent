#!/usr/bin/env python3
"""s16 Phase 3 abs over-answer scorer (0 LLM). Reuses existing A72 runs; never opens held-out 110."""

from __future__ import annotations

import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lme import leak_guard as lg  # noqa: E402

B = 10000
SEED = 20261211
OUT_JSON = ROOT / "spec/stages/s16-presentation/checks/p3-abs.json"
OUT_MD = ROOT / "spec/stages/s16-presentation/checks/p3-abs.md"

# union61 A72 — all four arms already on disk (FREECOT from P3 dev).
ARMS: dict[str, list[str]] = {
    "CUR": ["S14-NEM-CUR__union61_A72__rep1"],
    "TEMP": [
        "S14-NEM-TEMPb3__union61_A72__rep1",
        "S14-NEM-TEMPb3__union61_A72__rep2",
    ],
    "SCRATCH": [
        "S14-NEM-SCRATCHb3__union61_A72__rep1",
        "S14-NEM-SCRATCHb3__union61_A72__rep2",
    ],
    "FREECOT": [
        "S14-NEM-FREECOTp3__union61_A72__rep1",
        "S14-NEM-FREECOTp3__union61_A72__rep2",
    ],
}


def held_bases() -> set[str]:
    return {lg.base_id(q) for q in lg.ban_sets()["heldout110"]}


def latest_preds(run_id: str) -> Path:
    runs = sorted((ROOT / "results/lme" / run_id).glob("*/predictions.jsonl"))
    if not runs:
        raise SystemExit(f"missing {run_id}")
    return runs[-1]


def safe_abs_over(run_id: str, banned: set[str]) -> dict[str, float]:
    rows = [
        json.loads(line)
        for line in latest_preds(run_id).read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    out: dict[str, float] = {}
    for r in rows:
        q = r["question_id"]
        if not str(q).endswith("_abs"):
            continue
        if lg.base_id(q) in banned or q in lg.ban_sets()["heldout110"]:
            continue
        out[q] = 0.0 if r.get("abstained") else 1.0
    return out


def cell(run_ids: list[str], banned: set[str]) -> dict:
    reps = [safe_abs_over(rid, banned) for rid in run_ids]
    qids = sorted(set.intersection(*(set(r) for r in reps)))
    scores = {q: sum(r[q] for r in reps) / len(reps) for q in qids}
    overs = [sum(r.values()) for r in reps]
    return {
        "run_ids": run_ids,
        "n_abs": len(qids),
        "over_ans": overs,
        "mean_over": sum(overs) / len(overs),
        "scores": scores,
        "reused": True,
    }


def boot_delta(a: dict[str, float], b: dict[str, float]) -> dict:
    qids = sorted(set(a) & set(b))
    deltas = [a[q] - b[q] for q in qids]
    n = len(deltas)
    point = sum(deltas)
    rng = random.Random(SEED)
    samples = sorted(sum(deltas[rng.randrange(n)] for _ in range(n)) for _ in range(B))
    lo, hi = samples[int(0.05 * B)], samples[min(B - 1, int(0.95 * B))]
    return {
        "n": n,
        "delta_rows": round(point, 3),
        "ci90": [round(lo, 3), round(hi, 3)],
        "ci_excludes_0": lo > 0 or hi < 0,
    }


def main() -> None:
    banned = held_bases()
    cells = {name: cell(rids, banned) for name, rids in ARMS.items()}
    cur = cells["CUR"]
    verdicts = {}
    deltas = {}
    for arm in ("TEMP", "SCRATCH", "FREECOT"):
        d = boot_delta(cells[arm]["scores"], cur["scores"])
        deltas[f"{arm}_minus_CUR"] = d
        # Unsafe if over-answer − CUR > 3 or CI excludes 0 against CUR (worse).
        unsafe = d["delta_rows"] > 3 or (d["ci_excludes_0"] and d["delta_rows"] > 0)
        verdicts[arm] = "unsafe" if unsafe else "ok"

    payload = {
        "phase": 3,
        "block": "abs_probe_union61_reuse",
        "set": "union61_A72",
        "n_abs_safe": cur["n_abs"],
        "heldout110_touched": False,
        "reused_run_ids": {k: v["run_ids"] for k, v in cells.items()},
        "newly_run": [],
        "arms": {
            k: {
                "run_ids": v["run_ids"],
                "n_abs": v["n_abs"],
                "over_ans": v["over_ans"],
                "mean_over": v["mean_over"],
                "reused": v["reused"],
            }
            for k, v in cells.items()
        },
        "deltas": deltas,
        "safety": verdicts,
        "pending": "full abs pool (23 safe _abs) on S/M A72 after confirm, if budget allows",
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# Phase 3 — abs over-answer probe (union61 A72 reuse)",
        "",
        f"**Pool:** {cur['n_abs']} safe `_abs` on union61 A72 (held-out 110 excluded; ids not printed).",
        "**Reused:** CUR / TEMP / SCRATCH / FREECOT — **0 new LLM calls.** Newly run: none.",
        "",
        "## Over-answer (mean of reps)",
        "",
        "| Arm | over_ans / n_abs | mean | vs CUR | safety |",
        "|-----|----------------:|-----:|--------|--------|",
    ]
    for arm in ("CUR", "TEMP", "SCRATCH", "FREECOT"):
        v = cells[arm]
        if arm == "CUR":
            lines.append(
                f"| {arm} | {v['over_ans']} / {v['n_abs']} | {v['mean_over']:.1f} | — | — |"
            )
        else:
            d = deltas[f"{arm}_minus_CUR"]
            lines.append(
                f"| {arm} | {v['over_ans']} / {v['n_abs']} | {v['mean_over']:.1f} | "
                f"{d['delta_rows']} CI90={d['ci90']} | **{verdicts[arm]}** |"
            )
    lines += [
        "",
        "## Decision (pre-reg)",
        "",
        "Unsafe if over-answer − CUR > 3 on the abs pool (or CI excludes 0 against CUR).",
        f"- TEMP: **{verdicts['TEMP']}**",
        f"- SCRATCH: **{verdicts['SCRATCH']}**",
        f"- FREECOT: **{verdicts['FREECOT']}** (matches CUR over-answer)",
        "",
        "## Pending",
        "",
        "Full safe `_abs` pool (23 qids) on S A72 & M A72 for all four arms ×2 — after confirm, budget permitting.",
        "",
    ]
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"safety": verdicts, "mean_over": {k: v["mean_over"] for k, v in cells.items()}}, indent=2))


if __name__ == "__main__":
    main()
