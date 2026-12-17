#!/usr/bin/env python3
"""s16 Phase 1 scorer (0 LLM). Paired deltas + qid-bootstrap 90% CI vs pre-registered C3 rule."""

from __future__ import annotations

import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lme import s14_stats as st  # noqa: E402

B = 10000
SEED = 20261211
NOISE = 5  # ≤5/61
OUT_JSON = ROOT / "spec/stages/s16-presentation/checks/p1-presentation.json"


def latest_preds(run_id: str) -> Path:
    runs = sorted((ROOT / "results/lme" / run_id).glob("*/predictions.jsonl"))
    if not runs:
        raise SystemExit(f"missing predictions: {run_id}")
    return runs[-1]


def load_verdict(run_id: str) -> dict[str, bool]:
    out = {}
    for line in latest_preds(run_id).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        out[row["question_id"]] = row.get("correct") is True
    return out


def load_meta(run_id: str) -> dict:
    rows = []
    for line in latest_preds(run_id).read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    n = len(rows)
    return {
        "n": n,
        "n_correct": sum(1 for r in rows if r.get("correct") is True),
        "mean_tokens_in": round(sum(int(r.get("tokens_in") or 0) for r in rows) / n, 1),
        "mean_tokens_out": round(sum(int(r.get("tokens_out") or 0) for r in rows) / n, 1),
        "real_calls": sum(int(r.get("real_calls") or 0) for r in rows),
        "types": {r["question_id"]: r.get("question_type") for r in rows},
        "all_gold": {r["question_id"] for r in rows if r.get("gold_pack_status") == "ALL"},
    }


def mean_score(runs: list[dict[str, bool]]) -> dict[str, float]:
    qids = sorted(set.intersection(*(set(r) for r in runs)))
    return {q: sum(1.0 if r[q] else 0.0 for r in runs) / len(runs) for q in qids}


def boot_ci(treat: dict[str, float], base: dict[str, float]) -> dict:
    qids = sorted(set(treat) & set(base))
    deltas = [treat[q] - base[q] for q in qids]
    n = len(deltas)
    point = sum(deltas)  # rows
    rng = random.Random(SEED)
    samples = []
    for _ in range(B):
        samples.append(sum(deltas[rng.randrange(n)] for _ in range(n)))
    samples.sort()
    lo = samples[int(0.05 * B)]
    hi = samples[min(B - 1, int(0.95 * B))]
    ci_excludes_0 = lo > 0 or hi < 0
    return {
        "n": n,
        "delta_rows": round(point, 3),
        "ci90": [round(lo, 3), round(hi, 3)],
        "ci_excludes_0": ci_excludes_0,
        "abs_gt_noise": abs(point) > NOISE,
        "c3_hit": ci_excludes_0 and abs(point) > NOISE,
    }


def paired_bool(treat: dict[str, bool], base: dict[str, bool]) -> dict:
    return st.paired(base, treat)


def cell(arm: str, set_name: str, reps: tuple[int, ...] = (1, 2)) -> dict:
    run_ids = [f"S14-NEM-{arm}p1__{set_name}__rep{r}" for r in reps]
    verdicts = [load_verdict(rid) for rid in run_ids]
    metas = [load_meta(rid) for rid in run_ids]
    return {
        "runs": run_ids,
        "correct": [m["n_correct"] for m in metas],
        "mean_correct": sum(m["n_correct"] for m in metas) / len(metas),
        "mean_tokens_in": round(sum(m["mean_tokens_in"] for m in metas) / len(metas), 1),
        "mean_tokens_out": round(sum(m["mean_tokens_out"] for m in metas) / len(metas), 1),
        "real_calls": sum(m["real_calls"] for m in metas),
        "scores": mean_score(verdicts),
        "verdicts": verdicts,
        "all_gold": metas[0]["all_gold"],
        "types": metas[0]["types"],
    }


def baseline(run_ids: list[str]) -> dict:
    verdicts = [load_verdict(rid) for rid in run_ids]
    metas = [load_meta(rid) for rid in run_ids]
    return {
        "runs": run_ids,
        "correct": [m["n_correct"] for m in metas],
        "mean_correct": sum(m["n_correct"] for m in metas) / len(metas),
        "mean_tokens_in": round(sum(m["mean_tokens_in"] for m in metas) / len(metas), 1),
        "scores": mean_score(verdicts),
        "verdicts": verdicts,
    }


def contrast(name: str, treat: dict, base: dict, *, primary: bool) -> dict:
    boot = boot_ci(treat["scores"], base["scores"])
    per_rep = []
    for i, tv in enumerate(treat["verdicts"]):
        # compare each treatment rep to mean baseline correctness threshold? keep paired vs first baseline rep if single
        if len(base["verdicts"]) == 1:
            per_rep.append({"rep": i + 1, **paired_bool(tv, base["verdicts"][0])})
        else:
            # pair rep i to baseline rep min(i, last)
            bv = base["verdicts"][min(i, len(base["verdicts"]) - 1)]
            per_rep.append({"rep": i + 1, **paired_bool(tv, bv)})
    return {
        "name": name,
        "primary": primary,
        "treat_mean": treat["mean_correct"],
        "base_mean": base["mean_correct"],
        **boot,
        "per_rep_paired": per_rep,
    }


def by_type(treat: dict, base: dict) -> dict:
    types = treat["types"]
    out = {}
    for q, t in types.items():
        out.setdefault(t, {"n": 0, "treat": 0.0, "base": 0.0})
        if q in treat["scores"] and q in base["scores"]:
            out[t]["n"] += 1
            out[t]["treat"] += treat["scores"][q]
            out[t]["base"] += base["scores"][q]
    for t, row in out.items():
        row["delta"] = round(row["treat"] - row["base"], 3)
        row["treat"] = round(row["treat"], 3)
        row["base"] = round(row["base"], 3)
    return out


def main() -> None:
    cur = {
        f"{pos}_{fill}": cell("CUR", f"union61_pres_{pos}_{fill}")
        for pos in ("first", "chrono", "last", "shuffled")
        for fill in ("random", "hard")
    }
    temp = {
        "first_random": cell("TEMP", "union61_pres_first_random"),
        "chrono_random": cell("TEMP", "union61_pres_chrono_random"),
    }
    cur_chrono = cell("CUR", "union61_a72_chrono")
    temp_chrono = cell("TEMP", "union61_a72_chrono")
    cur_a72 = baseline(["S14-NEM-CUR__union61_A72__rep1"])
    temp_a72 = baseline(
        [
            "S14-NEM-TEMPb3__union61_A72__rep1",
            "S14-NEM-TEMPb3__union61_A72__rep2",
        ]
    )

    contrasts = []
    # Pre-registered position contrasts (CUR): gold-first/chrono vs shuffled/last, each filler.
    for fill in ("random", "hard"):
        for treat_pos, base_pos in (
            ("first", "shuffled"),
            ("chrono", "shuffled"),
            ("first", "last"),
            ("chrono", "last"),
        ):
            contrasts.append(
                contrast(
                    f"CUR {treat_pos}_{fill} − {base_pos}_{fill}",
                    cur[f"{treat_pos}_{fill}"],
                    cur[f"{base_pos}_{fill}"],
                    primary=True,
                )
            )
    # Practical: method chrono vs normal.
    contrasts.append(contrast("CUR a72_chrono − A72 normal", cur_chrono, cur_a72, primary=True))
    contrasts.append(contrast("TEMP a72_chrono − A72 TEMP normal", temp_chrono, temp_a72, primary=True))

    # Prediction extras / descriptive (not C3 gate by themselves).
    filler_contrasts = []
    for pos in ("first", "chrono", "last", "shuffled"):
        filler_contrasts.append(
            contrast(
                f"CUR {pos}_hard − {pos}_random",
                cur[f"{pos}_hard"],
                cur[f"{pos}_random"],
                primary=False,
            )
        )
    temp_vs_cur = [
        contrast("TEMP first_random − CUR first_random", temp["first_random"], cur["first_random"], primary=False),
        contrast("TEMP chrono_random − CUR chrono_random", temp["chrono_random"], cur["chrono_random"], primary=False),
        contrast("TEMP first_random − TEMP chrono_random", temp["first_random"], temp["chrono_random"], primary=False),
    ]

    primary = [c for c in contrasts if c["primary"]]
    hits = [c["name"] for c in primary if c["c3_hit"]]
    c3 = "supported" if hits else "not_supported"
    # fresh_v2 gate uses method chrono − normal only
    gate_hits = [
        c["name"]
        for c in primary
        if c["name"].startswith(("CUR a72_chrono", "TEMP a72_chrono")) and c["c3_hit"]
    ]
    fresh_gate = "confirm" if gate_hits else "skip"

    cells_out = {}
    for name, obj in {**{f"CUR {k}": v for k, v in cur.items()}, **{f"TEMP {k}": v for k, v in temp.items()}, "CUR a72_chrono": cur_chrono, "TEMP a72_chrono": temp_chrono}.items():
        cells_out[name] = {
            "runs": obj["runs"],
            "correct": obj["correct"],
            "mean_correct": obj["mean_correct"],
            "mean_tokens_in": obj["mean_tokens_in"],
            "mean_tokens_out": obj["mean_tokens_out"],
            "real_calls": obj["real_calls"],
        }

    payload = {
        "bootstrap": {"B": B, "seed": SEED, "level": 0.90, "cluster": "question_id"},
        "noise_floor_rows": NOISE,
        "rule": "C3 supported if any primary position contrast has 90% CI excluding 0 and |Δ| > 5/61",
        "baselines": {
            "CUR A72": {k: cur_a72[k] for k in ("runs", "correct", "mean_correct", "mean_tokens_in")},
            "TEMP A72": {k: temp_a72[k] for k in ("runs", "correct", "mean_correct", "mean_tokens_in")},
        },
        "cells": cells_out,
        "primary_contrasts": primary,
        "filler_contrasts": filler_contrasts,
        "temp_contrasts": temp_vs_cur,
        "type_deltas_cur_first_vs_shuffled_random": by_type(cur["first_random"], cur["shuffled_random"]),
        "c3": c3,
        "c3_hits": hits,
        "fresh_v2_gate": fresh_gate,
        "fresh_v2_gate_hits": gate_hits,
        "token_note": {
            "A72_CUR_mean_tokens_in": cur_a72["mean_tokens_in"],
            "factorial_mean_tokens_in": {
                k: cur[k]["mean_tokens_in"] for k in cur
            },
            "manifest": "packs matched A72 session count, not tokens; ±5% token target not met",
        },
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"c3": c3, "hits": hits, "fresh_v2_gate": fresh_gate, "out": str(OUT_JSON)}, indent=2))
    for c in primary:
        print(f"{c['name']}: Δ={c['delta_rows']} CI={c['ci90']} hit={c['c3_hit']}")


if __name__ == "__main__":
    main()
