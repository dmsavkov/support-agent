#!/usr/bin/env python3
"""s16 Phase 2 dose-curve scorer (0 LLM). Prefers tag p2b (uncapped) when present."""

from __future__ import annotations

import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

B = 10000
SEED = 20261211
NOISE = 5
OUT_JSON = ROOT / "spec/stages/s16-presentation/checks/p2-dose.json"
A72 = "S14-NEM-CUR__union61_A72__rep1"
GOLD = "S14-NEM-CURgold__union61_A75_gold__rep1"


def latest_run(run_id: str) -> Path:
    runs = sorted((ROOT / "results/lme" / run_id).glob("*/predictions.jsonl"))
    if not runs:
        raise SystemExit(f"missing {run_id}")
    return runs[-1]


def load_scores(run_id: str) -> tuple[dict[str, bool], dict]:
    path = latest_run(run_id)
    rows = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
    verdict = {r["question_id"]: r.get("correct") is True for r in rows}
    meta = {
        "path": str(path.parent.relative_to(ROOT)),
        "n": len(rows),
        "n_correct": sum(1 for r in rows if r.get("correct") is True),
        "mean_tokens_in": round(sum(int(r.get("tokens_in") or 0) for r in rows) / len(rows), 1),
        "tag": path.parent.parent.name,  # not ideal; read manifest
        "pack_run": rows[0].get("pack_run") if rows else None,
    }
    man = path.parent / "manifest.json"
    if man.exists():
        m = json.loads(man.read_text(encoding="utf-8"))
        meta["tag"] = m.get("tag")
        meta["pack_run"] = m.get("pack_run") or meta["pack_run"]
    return verdict, meta


def cell(set_name: str, tag_prefer: str | None = "p2b") -> dict:
    """Mean of 2 reps. Prefer CURp2b (uncapped re-run) when both reps exist."""
    reps = []
    metas = []
    for r in (1, 2):
        rid_b = f"S14-NEM-CURp2b__{set_name}__rep{r}"
        rid = f"S14-NEM-CURp2__{set_name}__rep{r}"
        if tag_prefer == "p2b" and (ROOT / "results/lme" / rid_b).exists():
            # require both? use p2b per-rep when present
            try:
                v, m = load_scores(rid_b)
            except SystemExit:
                v, m = load_scores(rid)
        else:
            v, m = load_scores(rid)
        reps.append(v)
        metas.append(m)
    qids = sorted(set.intersection(*(set(x) for x in reps)))
    scores = {q: sum(1.0 if rep[q] else 0.0 for rep in reps) / len(reps) for q in qids}
    return {
        "set": set_name,
        "correct": [m["n_correct"] for m in metas],
        "mean_correct": sum(m["n_correct"] for m in metas) / len(metas),
        "mean_tokens_in": round(sum(m["mean_tokens_in"] for m in metas) / len(metas), 1),
        "metas": metas,
        "scores": scores,
        "tags": [m.get("tag") for m in metas],
        "pack_runs": [m.get("pack_run") for m in metas],
    }


def boot_delta(a: dict[str, float], b: dict[str, float]) -> dict:
    qids = sorted(set(a) & set(b))
    deltas = [a[q] - b[q] for q in qids]
    n = len(deltas)
    point = sum(deltas)
    rng = random.Random(SEED)
    samples = sorted(sum(deltas[rng.randrange(n)] for _ in range(n)) for _ in range(B))
    lo, hi = samples[int(0.05 * B)], samples[min(B - 1, int(0.95 * B))]
    return {"n": n, "delta_rows": round(point, 3), "ci90": [round(lo, 3), round(hi, 3)], "ci_excludes_0": lo > 0 or hi < 0}


def main() -> None:
    random_doses = {n: cell(f"union61_dose{n}_random") for n in (0, 2, 5, 10, 20)}
    hard = {n: cell(f"union61_dose{n}_hard") for n in (0, 10)}
    a72_v, a72_m = load_scores(A72)
    a72 = {"mean_correct": a72_m["n_correct"], "scores": {q: 1.0 if a72_v[q] else 0.0 for q in a72_v}, "meta": a72_m}
    try:
        gold_v, gold_m = load_scores(GOLD)
        gold = {"mean_correct": gold_m["n_correct"], "scores": {q: 1.0 if gold_v[q] else 0.0 for q in gold_v}, "meta": gold_m}
    except SystemExit:
        gold = None

    curve = [{"n_fillers": n, "mean": random_doses[n]["mean_correct"], "reps": random_doses[n]["correct"], "tokens_in": random_doses[n]["mean_tokens_in"], "tags": random_doses[n]["tags"]} for n in (0, 2, 5, 10, 20)]

    d0, d2, d20 = random_doses[0], random_doses[2], random_doses[20]
    drop_0_2 = d0["mean_correct"] - d2["mean_correct"]
    drop_0_20 = d0["mean_correct"] - d20["mean_correct"]
    steps = []
    seq = [0, 2, 5, 10, 20]
    for i in range(len(seq) - 1):
        a, b = seq[i], seq[i + 1]
        steps.append({"from": a, "to": b, "drop": round(random_doses[a]["mean_correct"] - random_doses[b]["mean_correct"], 3)})
    big_steps = [s for s in steps if s["drop"] >= 3]

    # pack identity check: distinct mean tokens / distinct means
    collapsed = len({round(random_doses[n]["mean_tokens_in"], 0) for n in (5, 10, 20)}) == 1 and abs(random_doses[5]["mean_correct"] - random_doses[20]["mean_correct"]) < 0.01

    # Pre-reg: not supported if dose2 already within 5 of dose20 or of A72 (cliff / already-at-floor).
    cliff = (
        abs(d2["mean_correct"] - d20["mean_correct"]) <= NOISE
        or abs(d2["mean_correct"] - a72["mean_correct"]) <= NOISE
    )
    gradual = (drop_0_2 <= 0.5 * drop_0_20 and drop_0_20 > 0) or len(big_steps) >= 2
    if collapsed:
        c4 = "invalid_curve_collapsed_packs"
    elif cliff:
        # Falsifier wins over the "half-drop" clause when the whole curve is flat near the floor.
        c4 = "not_supported"
    elif gradual:
        c4 = "supported"
    else:
        c4 = "not_supported"

    dose10_mean = random_doses[10]["mean_correct"]
    dose20_mean = random_doses[20]["mean_correct"]
    vs_a72_10 = abs(dose10_mean - a72["mean_correct"])
    vs_a72_20 = abs(dose20_mean - a72["mean_correct"])
    c2 = "reinforced" if min(vs_a72_10, vs_a72_20) <= NOISE else "weakened_or_open"
    if gold and min(dose10_mean, dose20_mean) >= gold["mean_correct"] - NOISE and min(dose10_mean, dose20_mean) - a72["mean_correct"] > NOISE:
        c2 = "weakened"

    hard_vs_rand = boot_delta(hard[10]["scores"], random_doses[10]["scores"])

    payload = {
        "bootstrap": {"B": B, "seed": SEED, "level": 0.90},
        "noise_floor_rows": NOISE,
        "curve_random": curve,
        "hard": {str(n): {"mean": hard[n]["mean_correct"], "reps": hard[n]["correct"], "tokens_in": hard[n]["mean_tokens_in"], "tags": hard[n]["tags"]} for n in hard},
        "baselines": {"A72_CUR": a72["mean_correct"], "gold_only_A75": None if not gold else gold["mean_correct"]},
        "drops": {"0_to_2": round(drop_0_2, 3), "0_to_20": round(drop_0_20, 3), "steps": steps, "steps_ge_3": big_steps},
        "contrasts": {
            "dose2_vs_dose20": boot_delta(d2["scores"], d20["scores"]),
            "dose0_vs_dose20": boot_delta(d0["scores"], d20["scores"]),
            "dose10_vs_A72": boot_delta(random_doses[10]["scores"], a72["scores"]),
            "dose20_vs_A72": boot_delta(random_doses[20]["scores"], a72["scores"]),
            "hard10_vs_random10": hard_vs_rand,
        },
        "collapsed_high_doses": collapsed,
        "c4": c4,
        "c2": c2,
        "hard_le_random_at_10": hard[10]["mean_correct"] <= random_doses[10]["mean_correct"],
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"c4": c4, "c2": c2, "curve": curve, "collapsed": collapsed}, indent=2))


if __name__ == "__main__":
    main()
