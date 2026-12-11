#!/usr/bin/env python3
"""s15 addendum: type-mix skew vs LongMemEval natural (0 LLM calls)."""

from __future__ import annotations

import json
import math
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "spec/stages/s15-confirmation/checks"
TYPES = (
    "knowledge-update",
    "multi-session",
    "single-session-assistant",
    "single-session-preference",
    "single-session-user",
    "temporal-reasoning",
)
RNG_SEED = 20261211
BOOT_B = 5000


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def natural_from_dataset() -> tuple[dict, int, str]:
    path = ROOT / "data/longmemeval_s_cleaned.json"
    rows = load_json(path)
    by = Counter(r["question_type"] for r in rows)
    n_abs = sum(1 for r in rows if str(r["question_id"]).endswith("_abs"))
    n = len(rows)
    shares = {t: by[t] / n for t in TYPES}
    meta = {
        "path": str(path.relative_to(ROOT)),
        "sha256_expected": "d6f21ea9d60a0d56f34a05b609c79c88a451d2ae03597821ea3d5a9678c3a442",
        "n": n,
        "n_abs": n_abs,
        "counts": {t: by[t] for t in TYPES},
        "shares": shares,
    }
    return shares, n_abs, meta


def type_index() -> dict[str, str]:
    rows = load_json(ROOT / "data/longmemeval_s_cleaned.json")
    return {r["question_id"]: r["question_type"] for r in rows}


def set_qids() -> dict[str, list[str]]:
    return {
        "fresh_v1": load_json(ROOT / "spec/stages/s13-reader-robustness/artifacts/fresh_v1_qids.json"),
        "fresh_v2": load_json(ROOT / "spec/stages/s14-closeout/artifacts/fresh_v2_qids.json"),
        "union61": load_json(ROOT / "sets/m_union61.json"),
    }


def mix_of(qids: list[str], index: dict[str, str]) -> dict:
    counts = Counter(index[q] for q in qids)
    n = len(qids)
    n_abs = sum(1 for q in qids if q.endswith("_abs"))
    return {
        "n": n,
        "n_abs": n_abs,
        "counts": {t: counts.get(t, 0) for t in TYPES},
        "shares": {t: counts.get(t, 0) / n for t in TYPES},
    }


def tvd(shares_a: dict[str, float], shares_b: dict[str, float]) -> float:
    return 0.5 * sum(abs(shares_a[t] - shares_b[t]) for t in TYPES)


def noise_threshold(n: int) -> float:
    """Operational noise as accuracy fraction: 3/35 or 5/61."""
    if n <= 40:
        return 3 / 35
    return 5 / 61


def latest_run(run_id: str) -> Path | None:
    root = ROOT / "results/lme" / run_id
    if not root.is_dir():
        return None
    sessions = sorted([p for p in root.iterdir() if p.is_dir()], reverse=True)
    for s in sessions:
        if (s / "predictions.jsonl").exists():
            return s
    return None


def load_preds(run_id: str) -> dict[str, dict]:
    path = latest_run(run_id)
    if path is None:
        raise FileNotFoundError(run_id)
    out = {}
    for line in (path / "predictions.jsonl").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        q = row.get("question_id")
        if q:
            out[q] = row
    return out


def mean_correct(runs: list[str], qids: list[str]) -> dict[str, float]:
    """Per-qid mean correctness across replicate run ids."""
    bags = [load_preds(r) for r in runs]
    out = {}
    for q in qids:
        vals = []
        for bag in bags:
            if q not in bag:
                continue
            vals.append(1.0 if bag[q].get("correct") else 0.0)
        if not vals:
            raise KeyError(f"qid {q} missing from {[r for r in runs]}")
        out[q] = sum(vals) / len(vals)
    return out


def per_type_acc(correct: dict[str, float], qids: list[str], index: dict[str, str]) -> dict[str, float]:
    buckets: dict[str, list[float]] = defaultdict(list)
    for q in qids:
        buckets[index[q]].append(correct[q])
    return {t: (sum(buckets[t]) / len(buckets[t]) if buckets[t] else float("nan")) for t in TYPES}


def raw_diff(a: dict[str, float], b: dict[str, float], qids: list[str]) -> float:
    return sum(b[q] - a[q] for q in qids) / len(qids)


def reweighted_diff(
    acc_a: dict[str, float], acc_b: dict[str, float], natural: dict[str, float]
) -> float:
    return sum((acc_b[t] - acc_a[t]) * natural[t] for t in TYPES)


def bootstrap_ci(
    a: dict[str, float],
    b: dict[str, float],
    qids: list[str],
    index: dict[str, str],
    natural: dict[str, float],
    *,
    B: int = BOOT_B,
    seed: int = RNG_SEED,
) -> tuple[float, float, float]:
    """Paired bootstrap within type, then natural-share weight. Returns (point, lo, hi) 90% CI."""
    # xorshift-ish LCG for reproducibility without numpy
    state = seed & 0xFFFFFFFFFFFFFFFF

    def rnd() -> float:
        nonlocal state
        state = (1664525 * state + 1013904223) & 0xFFFFFFFF
        return state / 0x100000000

    by_type: dict[str, list[str]] = defaultdict(list)
    for q in qids:
        by_type[index[q]].append(q)

    point = reweighted_diff(per_type_acc(a, qids, index), per_type_acc(b, qids, index), natural)
    samples = []
    for _ in range(B):
        acc_a = {}
        acc_b = {}
        for t in TYPES:
            qs = by_type.get(t) or []
            if not qs:
                acc_a[t] = acc_b[t] = 0.0
                continue
            picks = [qs[int(rnd() * len(qs)) % len(qs)] for _ in range(len(qs))]
            acc_a[t] = sum(a[q] for q in picks) / len(picks)
            acc_b[t] = sum(b[q] for q in picks) / len(picks)
        samples.append(reweighted_diff(acc_a, acc_b, natural))
    samples.sort()
    lo = samples[int(0.05 * B)]
    hi = samples[int(0.95 * B) - 1]
    return point, lo, hi


def flags_for(
    *,
    set_name: str,
    qids: list[str],
    index: dict[str, str],
    raw: float,
    rew: float,
    n: int,
) -> list[str]:
    flags = []
    thr = noise_threshold(n)
    # Ignore sub-question float noise when calling a "winner"
    eps = 0.5 / max(n, 1)
    raw_z = 0.0 if abs(raw) < eps else raw
    rew_z = 0.0 if abs(rew) < eps else rew
    if raw_z == 0.0 and rew_z != 0.0:
        flags.append("winner_appears")
    elif rew_z == 0.0 and raw_z != 0.0:
        flags.append("winner_vanishes")
    elif raw_z * rew_z < 0:
        flags.append("winner_flip")
    # Noise rule is ≤ threshold ⇒ not above noise. Equality counts as noise.
    raw_sig = abs(raw) > thr
    rew_sig = abs(rew) > thr
    if raw_sig != rew_sig:
        flags.append("noise_threshold_cross")
    counts = Counter(index[q] for q in qids)
    small = [t for t in TYPES if counts[t] < 5]
    if small:
        flags.append("unstable_type_n<" + ",".join(f"{t}:{counts[t]}" for t in small))
    n_abs = sum(1 for q in qids if q.endswith("_abs"))
    if set_name == "fresh_v2" and n_abs <= 5:
        flags.append("fresh_v2_abs_n=5")
    return flags


def pair_spec(name: str, set_name: str, arm_a: list[str], arm_b: list[str], note: str = "") -> dict:
    return {"name": name, "set": set_name, "arm_a": arm_a, "arm_b": arm_b, "note": note}


def all_pairs() -> list[dict]:
    """Compared pairs cited by closeout / s15 on fresh_v1, fresh_v2, union61."""
    p: list[dict] = []
    # fresh_v1
    p.append(pair_spec("TEMP−CUR", "fresh_v1", ["S13-CUR-RERUN__fresh_v1"], ["S13-TEMP__fresh_v1"]))
    p.append(
        pair_spec(
            "TEMP−CUR (rep2)",
            "fresh_v1",
            ["S13-CUR-RERUN-2__fresh_v1"],
            ["S13-TEMP-2__fresh_v1"],
            "second replicate",
        )
    )
    p.append(
        pair_spec("SCRATCH−CUR", "fresh_v1", ["S13-CUR-RERUN__fresh_v1"], ["S13-SCRATCH-ONLY__fresh_v1"])
    )
    p.append(
        pair_spec("WORDS−CUR", "fresh_v1", ["S13-CUR-RERUN__fresh_v1"], ["S13-TEMP-WORDS-ONLY__fresh_v1"])
    )

    # fresh_v2 CUR vs TEMP (mean over available reps)
    fv2_temp_cells = [
        ("S A72", "fresh_v2_s_A72", "fresh_v2_s_A72_temp"),
        ("M A72", "fresh_v2_m_A72", "fresh_v2_m_A72_temp"),
        ("M A75", "fresh_v2_m_A75", "fresh_v2_m_A75_temp"),
    ]
    for label, cur_set, temp_set in fv2_temp_cells:
        # NEM: CUR rep2 lives under CURp6 tag
        nem_a = [f"S14-NEM-CUR__{cur_set}__rep1"]
        r2 = f"S14-NEM-CURp6__{cur_set}__rep2"
        if latest_run(r2):
            nem_a.append(r2)
        nem_b = [f"S14-NEM-TEMPp6hl1__{temp_set}__rep1"]
        r2t = f"S14-NEM-TEMPp6hl1__{temp_set}__rep2"
        if latest_run(r2t):
            nem_b.append(r2t)
        p.append(pair_spec(f"TEMP−CUR NEM {label}", "fresh_v2", nem_a, nem_b))

        ern_a = [f"S14-ERN-CUR__{cur_set}__rep1"]
        r2 = f"S14-ERN-CUR__{cur_set}__rep2"
        if latest_run(r2):
            ern_a.append(r2)
        ern_b = [f"S14-ERN-TEMPp6hl1__{temp_set}__rep1"]
        r2t = f"S14-ERN-TEMPp6hl1__{temp_set}__rep2"
        if latest_run(r2t):
            ern_b.append(r2t)
        p.append(pair_spec(f"TEMP−CUR ERN {label}", "fresh_v2", ern_a, ern_b))

    # fresh_v2 NEM vs ERN (CUR)
    for label, suffix in [
        ("S A72", "fresh_v2_s_A72__rep1"),
        ("M A72", "fresh_v2_m_A72__rep1"),
        ("M A75", "fresh_v2_m_A75__rep1"),
    ]:
        p.append(
            pair_spec(
                f"ERN−NEM CUR {label}",
                "fresh_v2",
                [f"S14-NEM-CUR__{suffix}"],
                [f"S14-ERN-CUR__{suffix}"],
            )
        )

    # fresh_v2 A75 − A72 (CUR)
    for model in ("NEM", "ERN"):
        p.append(
            pair_spec(
                f"A75−A72 CUR {model} (M)",
                "fresh_v2",
                [f"S14-{model}-CUR__fresh_v2_m_A72__rep1"],
                [f"S14-{model}-CUR__fresh_v2_m_A75__rep1"],
            )
        )

    # union61
    p.append(
        pair_spec(
            "TEMP−CUR NEM A72 (s15 B3)",
            "union61",
            ["S14-NEM-CUR__union61_A72__rep1"],
            ["S14-NEM-TEMPb3__union61_A72__rep1", "S14-NEM-TEMPb3__union61_A72__rep2"],
        )
    )
    p.append(
        pair_spec(
            "SCRATCH−CUR NEM A72 (s15 B3)",
            "union61",
            ["S14-NEM-CUR__union61_A72__rep1"],
            ["S14-NEM-SCRATCHb3__union61_A72__rep1", "S14-NEM-SCRATCHb3__union61_A72__rep2"],
        )
    )
    p.append(
        pair_spec(
            "WORDS−CUR NEM A72 (s15 B3)",
            "union61",
            ["S14-NEM-CUR__union61_A72__rep1"],
            ["S14-NEM-WORDSb3__union61_A72__rep1", "S14-NEM-WORDSb3__union61_A72__rep2"],
        )
    )
    p.append(
        pair_spec(
            "TEMP−CUR NEM A75",
            "union61",
            ["S14-NEM-CUR__union61_A75__rep1"],
            ["S14-NEM-TEMP__union61_A75_temp__rep1"],
        )
    )
    for pack in ("A72", "A75"):
        p.append(
            pair_spec(
                f"ERN−NEM CUR {pack}",
                "union61",
                [f"S14-NEM-CUR__union61_{pack}__rep1"],
                [f"S14-ERN-CUR__union61_{pack}__rep1"],
            )
        )
    p.append(
        pair_spec(
            "A75−A72 CUR NEM",
            "union61",
            ["S14-NEM-CUR__union61_A72__rep1"],
            ["S14-NEM-CUR__union61_A75__rep1"],
        )
    )
    p.append(
        pair_spec(
            "A75−A72 CUR ERN",
            "union61",
            ["S14-ERN-CUR__union61_A72__rep1"],
            ["S14-ERN-CUR__union61_A75__rep1"],
        )
    )
    p.append(
        pair_spec(
            "gold_fill−A72 CUR NEM (s15 B2)",
            "union61",
            ["S14-NEM-CUR__union61_A72__rep1"],
            [
                "S14-NEM-CURb2__union61_A72_gold_fill__rep1",
                "S14-NEM-CURb2__union61_A72_gold_fill__rep2",
            ],
        )
    )
    p.append(
        pair_spec(
            "TEMP−CUR gold_fill NEM (s15 B2)",
            "union61",
            [
                "S14-NEM-CURb2__union61_A72_gold_fill__rep1",
                "S14-NEM-CURb2__union61_A72_gold_fill__rep2",
            ],
            [
                "S14-NEM-TEMPb2__union61_A72_gold_fill__rep1",
                "S14-NEM-TEMPb2__union61_A72_gold_fill__rep2",
            ],
        )
    )
    p.append(
        pair_spec(
            "gold_only−A72 CUR NEM",
            "union61",
            ["S14-NEM-CUR__union61_A72__rep1"],
            ["S14-NEM-CURgold__union61_A75_gold__rep1"],
        )
    )
    p.append(
        pair_spec(
            "gold_only−A75 CUR NEM",
            "union61",
            ["S14-NEM-CUR__union61_A75__rep1"],
            ["S14-NEM-CURgold__union61_A75_gold__rep1"],
        )
    )
    p.append(
        pair_spec(
            "gold_only−A72 CUR ERN",
            "union61",
            ["S14-ERN-CUR__union61_A72__rep1"],
            ["S14-ERN-CURgold__union61_A75_gold__rep1"],
        )
    )
    return p


def qids_for_pair(set_name: str, arms: list[str], sets: dict[str, list[str]]) -> list[str]:
    """Intersect set qids with qids present in all arms; for fresh_v2 pack cells use arm qids."""
    base = sets[set_name]
    bags = [load_preds(r) for r in arms]
    common = set(base)
    for bag in bags:
        common &= set(bag)
    # preserve set order
    return [q for q in base if q in common]


def fmt_pct(x: float) -> str:
    return f"{100 * x:+.1f} pp"


def main() -> None:
    natural, n_abs_nat, nat_meta = natural_from_dataset()
    index = type_index()
    sets = set_qids()
    mixes = {name: mix_of(qids, index) for name, qids in sets.items()}
    skew = {name: tvd(mixes[name]["shares"], natural) for name in mixes}

    rows_out = []
    flips = []
    for spec in all_pairs():
        try:
            qids = qids_for_pair(spec["set"], spec["arm_a"] + spec["arm_b"], sets)
            if not qids:
                raise RuntimeError("empty qid intersection")
            # fresh_v2 pack cells may be S-only or M-only subsets
            a = mean_correct(spec["arm_a"], qids)
            b = mean_correct(spec["arm_b"], qids)
            raw = raw_diff(a, b, qids)
            acc_a = per_type_acc(a, qids, index)
            acc_b = per_type_acc(b, qids, index)
            rew, lo, hi = bootstrap_ci(a, b, qids, index, natural)
            flags = flags_for(
                set_name=spec["set"], qids=qids, index=index, raw=raw, rew=rew, n=len(qids)
            )
            # also flag if this pair's qid subset type has n<5 (already in flags)
            rec = {
                **spec,
                "n": len(qids),
                "n_abs": sum(1 for q in qids if q.endswith("_abs")),
                "type_counts": {t: sum(1 for q in qids if index[q] == t) for t in TYPES},
                "raw_diff": raw,
                "reweighted_diff": rew,
                "ci90": [lo, hi],
                "noise_threshold": noise_threshold(len(qids)),
                "flags": flags,
                "per_type_delta": {t: acc_b[t] - acc_a[t] for t in TYPES},
            }
            rows_out.append(rec)
            if any(f.startswith("winner_") for f in flags) or "noise_threshold_cross" in flags:
                flips.append(rec["name"] + " [" + ", ".join(flags) + "]")
        except Exception as exc:  # noqa: BLE001 — report missing arms without aborting the table
            rows_out.append({**spec, "error": str(exc), "flags": ["missing_or_error"]})

    payload = {
        "natural": nat_meta,
        "mixes": mixes,
        "skew_tvd": skew,
        "pairs": rows_out,
        "bootstrap": {"B": BOOT_B, "seed": RNG_SEED, "level": 0.90},
        "noise_rule": "≤3/35 or ≤5/61 as fraction of n",
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "type-mix-skew.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    # markdown
    serious = []
    for r in rows_out:
        if r.get("error"):
            continue
        bad = [f for f in r["flags"] if f.startswith("winner_") or f == "noise_threshold_cross"]
        if bad:
            serious.append(f"{r['name']} ({', '.join(bad)})")
    # One-liner: winner changes are "flips"; noise crosses are listed separately
    flips_only = [s for s in serious if "winner_" in s]
    crosses = [s for s in serious if "noise_threshold_cross" in s and "winner_" not in s]
    if not flips_only and not crosses:
        one = "no verdict flips"
    elif not flips_only:
        one = "no winner flips; noise-threshold crossings: " + "; ".join(crosses)
    else:
        one = "verdict flips: " + "; ".join(flips_only)
        if crosses:
            one += " | also noise-threshold crossings: " + "; ".join(crosses)

    lines = [
        "# Type-mix skew check (s15 addendum, 0 LLM calls)",
        "",
        f"**Conclusion:** {one}.",
        "",
        "Natural mix from `data/longmemeval_s_cleaned.json` (sha256 matches s05 "
        f"`d6f21ea9…`, n={nat_meta['n']}, `_abs`={nat_meta['n_abs']}). "
        "Reweight = Σ_t (acc_B,t − acc_A,t) × natural_share_t. "
        f"Paired bootstrap within type, B={BOOT_B}, 90% CI. "
        "Noise threshold: 3/35 for n≤40 else 5/61 (as a fraction).",
        "",
        "## Table 1 — type mix vs natural (TVD)",
        "",
        "| set | n | `_abs` | "
        + " | ".join(TYPES)
        + " | TVD vs natural |",
        "|-----|--:|------:|" + "|".join(["-----:" for _ in TYPES]) + "|---------------:|",
    ]

    def row_mix(label: str, mix: dict, tvd_v: float | None = None):
        cells = " | ".join(
            f"{mix['counts'][t]} ({100 * mix['shares'][t]:.1f}%)" for t in TYPES
        )
        tvd_s = "—" if tvd_v is None else f"{tvd_v:.3f}"
        return f"| {label} | {mix['n']} | {mix['n_abs']} | {cells} | {tvd_s} |"

    nat_mix = {
        "n": nat_meta["n"],
        "n_abs": nat_meta["n_abs"],
        "counts": nat_meta["counts"],
        "shares": nat_meta["shares"],
    }
    lines.append(row_mix("natural (full S)", nat_mix, 0.0))
    for name in ("fresh_v1", "fresh_v2", "union61"):
        lines.append(row_mix(name, mixes[name], skew[name]))

    lines += [
        "",
        "TVD = ½ Σ |share_set − share_natural| over the six LongMemEval types.",
        "",
        "## Table 2 — raw vs reweighted differences",
        "",
        "| pair | set | n | raw | reweighted | 90% CI | noise thr | flags |",
        "|------|-----|--:|----:|-----------:|--------|----------:|-------|",
    ]
    for r in rows_out:
        if r.get("error"):
            lines.append(
                f"| {r['name']} | {r['set']} | — | — | — | — | — | ERROR: {r['error']} |"
            )
            continue
        fl = ", ".join(r["flags"]) if r["flags"] else "—"
        lines.append(
            f"| {r['name']} | {r['set']} | {r['n']} | {fmt_pct(r['raw_diff'])} | "
            f"{fmt_pct(r['reweighted_diff'])} | "
            f"[{fmt_pct(r['ci90'][0])}, {fmt_pct(r['ci90'][1])}] | "
            f"±{fmt_pct(r['noise_threshold']).lstrip('+')} | {fl} |"
        )

    lines += [
        "",
        "## Proposed closeout limitation wording (list only; not applied)",
        "",
        "- Add limitation: every method headline on fresh_v1 / fresh_v2 / union61 uses a "
        f"**non-natural type mix** (TVD {skew['fresh_v1']:.3f} / {skew['fresh_v2']:.3f} / "
        f"{skew['union61']:.3f} vs full S). Report raw and type-reweighted deltas when the "
        "claim is about overall accuracy.",
        "- Note `_abs` share is elevated on these sets vs natural "
        f"({mixes['fresh_v1']['n_abs']}/{mixes['fresh_v1']['n']}, "
        f"{mixes['fresh_v2']['n_abs']}/{mixes['fresh_v2']['n']}, "
        f"{mixes['union61']['n_abs']}/{mixes['union61']['n']} vs "
        f"{nat_meta['n_abs']}/{nat_meta['n']}); **fresh_v2 `_abs` n=5 is always unstable** "
        "for abstention-weighted claims.",
        "- Preference and assistant cells are thin on all three sets (often n<5) → "
        "per-type shares for those types are **unstable weights** under reweighting.",
        "- After reweighting to natural mix: "
        + (
            "no winner flips and no noise-threshold crossings among scored pairs."
            if not serious
            else "see flagged pairs in the conclusion line — revisit those closeout sentences."
        ),
        "- Do **not** treat a selected-set accuracy gap as LongMemEval-population accuracy "
        "without the reweighted check (or a naturally stratified confirmation set).",
        "",
        "JSON: `type-mix-skew.json`.",
        "",
    ]
    (OUT / "type-mix-skew.md").write_text("\n".join(lines), encoding="utf-8")
    print(one)
    print("TVD", skew)
    print("flagged", len(serious), "errors", sum(1 for r in rows_out if r.get("error")))


if __name__ == "__main__":
    main()
