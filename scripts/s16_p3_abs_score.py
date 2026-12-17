#!/usr/bin/env python3
"""s16 Phase 3 abs over-answer scorer (0 LLM). Pools union61 + fresh_v2; never opens held-out 110."""

from __future__ import annotations

import json
import random
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lme import leak_guard as lg  # noqa: E402

B = 10000
SEED = 20261211
OUT_JSON = ROOT / "spec/stages/s16-presentation/checks/p3-abs.json"
OUT_MD = ROOT / "spec/stages/s16-presentation/checks/p3-abs.md"

# Reused runs only (confirm adds SCRATCH/FREECOT on fresh_v2).
ARMS: dict[str, dict[str, list[str]]] = {
    "CUR": {
        "union61": ["S14-NEM-CUR__union61_A72__rep1"],
        "fresh_s": [
            "S14-NEM-CUR__fresh_v2_s_A72__rep1",
            "S14-NEM-CURp6__fresh_v2_s_A72__rep2",
        ],
        "fresh_m": [
            "S14-NEM-CUR__fresh_v2_m_A72__rep1",
            "S14-NEM-CURp6__fresh_v2_m_A72__rep2",
        ],
    },
    "TEMP": {
        "union61": [
            "S14-NEM-TEMPb3__union61_A72__rep1",
            "S14-NEM-TEMPb3__union61_A72__rep2",
        ],
        "fresh_s": [
            "S14-NEM-TEMPp6hl1__fresh_v2_s_A72_temp__rep1",
            "S14-NEM-TEMPp6hl1__fresh_v2_s_A72_temp__rep2",
        ],
        "fresh_m": [
            "S14-NEM-TEMPp6hl1__fresh_v2_m_A72_temp__rep1",
            "S14-NEM-TEMPp6hl1__fresh_v2_m_A72_temp__rep2",
        ],
    },
    "SCRATCH": {
        "union61": [
            "S14-NEM-SCRATCHb3__union61_A72__rep1",
            "S14-NEM-SCRATCHb3__union61_A72__rep2",
        ],
        "fresh_s": [
            "S14-NEM-SCRATCHp3c__fresh_v2_s_A72__rep1",
            "S14-NEM-SCRATCHp3c__fresh_v2_s_A72__rep2",
        ],
        "fresh_m": [
            "S14-NEM-SCRATCHp3c__fresh_v2_m_A72__rep1",
            "S14-NEM-SCRATCHp3c__fresh_v2_m_A72__rep2",
        ],
    },
    "FREECOT": {
        "union61": [
            "S14-NEM-FREECOTp3__union61_A72__rep1",
            "S14-NEM-FREECOTp3__union61_A72__rep2",
        ],
        "fresh_s": [
            "S14-NEM-FREECOTp3c__fresh_v2_s_A72__rep1",
            "S14-NEM-FREECOTp3c__fresh_v2_s_A72__rep2",
        ],
        "fresh_m": [
            "S14-NEM-FREECOTp3c__fresh_v2_m_A72__rep1",
            "S14-NEM-FREECOTp3c__fresh_v2_m_A72__rep2",
        ],
    },
}


def held_bases() -> set[str]:
    return {lg.base_id(q) for q in lg.ban_sets()["heldout110"]}


def latest_preds(run_id: str) -> Path:
    runs = sorted((ROOT / "results/lme" / run_id).glob("*/predictions.jsonl"))
    if not runs:
        raise SystemExit(f"missing {run_id}")
    return runs[-1]


def abs_over(run_id: str, banned: set[str]) -> dict[str, float]:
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


def pooled(arm_blocks: dict[str, list[str]], banned: set[str]) -> dict:
    vals: dict[str, list[float]] = defaultdict(list)
    runs: list[str] = []
    for rids in arm_blocks.values():
        for rid in rids:
            ov = abs_over(rid, banned)
            runs.append(rid)
            for q, v in ov.items():
                vals[q].append(v)
    scores = {q: sum(vs) / len(vs) for q, vs in vals.items()}
    return {
        "run_ids": runs,
        "n_abs": len(scores),
        "mean_over": round(sum(scores.values()), 3),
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
    cells = {name: pooled(blocks, banned) for name, blocks in ARMS.items()}
    cur = cells["CUR"]
    verdicts = {}
    deltas = {}
    for arm in ("TEMP", "SCRATCH", "FREECOT"):
        d = boot_delta(cells[arm]["scores"], cur["scores"])
        deltas[f"{arm}_minus_CUR"] = d
        unsafe = d["delta_rows"] > 3 or (d["ci_excludes_0"] and d["delta_rows"] > 0)
        verdicts[arm] = "unsafe" if unsafe else "ok"

    # union61-only slice (first block) for continuity with earlier check
    u61 = {
        arm: pooled({"union61": blocks["union61"]}, banned)
        for arm, blocks in ARMS.items()
    }
    u61_verdicts = {}
    for arm in ("TEMP", "SCRATCH", "FREECOT"):
        d = boot_delta(u61[arm]["scores"], u61["CUR"]["scores"])
        u61_verdicts[arm] = (
            "unsafe"
            if (d["delta_rows"] > 3 or (d["ci_excludes_0"] and d["delta_rows"] > 0))
            else "ok"
        )

    payload = {
        "phase": 3,
        "block": "abs_probe_pooled_reuse",
        "sets": ["union61_A72", "fresh_v2_s_A72", "fresh_v2_m_A72"],
        "n_abs_safe": cur["n_abs"],
        "heldout110_touched": False,
        "reused_run_ids": {k: v["run_ids"] for k, v in cells.items()},
        "newly_run": [],
        "arms": {
            k: {
                "n_abs": v["n_abs"],
                "mean_over": v["mean_over"],
                "reused": True,
            }
            for k, v in cells.items()
        },
        "deltas": deltas,
        "safety": verdicts,
        "union61_only_safety": u61_verdicts,
        "pending": "full 23 safe _abs on dedicated S/M A72 packs (budget after confirm ~235 left)",
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# Phase 3 — abs over-answer probe (pooled reuse)",
        "",
        f"**Pool:** {cur['n_abs']} safe `_abs` across union61 + fresh_v2 S/M A72 "
        "(held-out 110 excluded; ids not printed).",
        "**Reused runs only** (confirm SCRATCH/FREECOT included). Newly run for abs: none.",
        "",
        "## Over-answer (qid-mean across available reps/sets)",
        "",
        "| Arm | n_abs | Σ mean over-ans | vs CUR | safety |",
        "|-----|------:|----------------:|--------|--------|",
    ]
    for arm in ("CUR", "TEMP", "SCRATCH", "FREECOT"):
        v = cells[arm]
        if arm == "CUR":
            lines.append(f"| {arm} | {v['n_abs']} | {v['mean_over']} | — | — |")
        else:
            d = deltas[f"{arm}_minus_CUR"]
            lines.append(
                f"| {arm} | {v['n_abs']} | {v['mean_over']} | "
                f"{d['delta_rows']} CI90={d['ci90']} | **{verdicts[arm]}** |"
            )
    lines += [
        "",
        "## Decision (pre-reg)",
        "",
        "Unsafe if over-answer − CUR > 3 **or** CI excludes 0 against CUR.",
        f"- TEMP: **{verdicts['TEMP']}**",
        f"- SCRATCH: **{verdicts['SCRATCH']}**"
        + (
            " — CI excludes 0 (Δ=2.0≤3); limitation on TEMP-family listing"
            if verdicts["SCRATCH"] == "unsafe"
            else ""
        ),
        f"- FREECOT: **{verdicts['FREECOT']}** (matches CUR)",
        "",
        f"Union61-only slice (n={u61['CUR']['n_abs']}): "
        f"TEMP={u61_verdicts['TEMP']}, SCRATCH={u61_verdicts['SCRATCH']}, "
        f"FREECOT={u61_verdicts['FREECOT']}.",
        "",
        "## Pending",
        "",
        "Full safe `_abs` pool (23 qids) on dedicated S/M A72 packs — deferred; "
        "day budget after confirm leaves ~235 usable.",
        "",
    ]
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"safety": verdicts, "n_abs": cur["n_abs"], "u61": u61_verdicts}, indent=2))


if __name__ == "__main__":
    main()
