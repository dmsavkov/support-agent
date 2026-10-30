"""Bootstrap CIs, McNemar, MDE, Holm, and rule-based verdicts."""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def bootstrap_ci(x, B: int = 10000, seed: int = 0) -> tuple[float, float, float]:
    """Percentile 95% CI of the mean. Returns (mean, lo, hi)."""
    arr = np.asarray(list(x), dtype=float)
    if arr.size == 0:
        return float("nan"), float("nan"), float("nan")
    mean = float(arr.mean())
    if arr.size == 1 or float(arr.std()) == 0.0:
        return mean, mean, mean
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, arr.size, size=(B, arr.size))
    means = arr[idx].mean(axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return mean, float(lo), float(hi)


def paired_bootstrap(a, b, B: int = 10000, seed: int = 0) -> dict:
    """Δ CI and two-sided p on aligned binary arrays (same length, same order)."""
    aa = np.asarray(list(a), dtype=float)
    bb = np.asarray(list(b), dtype=float)
    if aa.size != bb.size:
        raise ValueError("paired_bootstrap requires equal-length arrays")
    if aa.size == 0:
        return {"delta": float("nan"), "lo": float("nan"), "hi": float("nan"), "p": float("nan")}
    delta = float(aa.mean() - bb.mean())
    diffs = aa - bb
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, diffs.size, size=(B, diffs.size))
    boot = diffs[idx].mean(axis=1)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    # two-sided: fraction of |boot - mean_boot| as extreme as |0 - delta| under null shift
    centered = boot - boot.mean()
    p = float(np.mean(np.abs(centered) >= abs(delta) - 1e-15))
    p = min(1.0, max(p, 1.0 / (B + 1)))
    return {"delta": delta, "lo": float(lo), "hi": float(hi), "p": p}


def mcnemar_exact(a, b) -> dict:
    """Exact binomial McNemar on discordant pairs. a/b are binary success arrays."""
    aa = np.asarray(list(a), dtype=int)
    bb = np.asarray(list(b), dtype=int)
    if aa.size != bb.size:
        raise ValueError("mcnemar_exact requires equal-length arrays")
    b01 = int(np.sum((aa == 0) & (bb == 1)))  # b correct, a wrong
    b10 = int(np.sum((aa == 1) & (bb == 0)))  # a correct, b wrong
    n = b01 + b10
    if n == 0:
        return {"b01": b01, "b10": b10, "n_discordant": 0, "p": 1.0}
    # two-sided exact: sum of binomial probabilities as small as observed
    k = min(b01, b10)
    # P = 2 * sum_{i=0}^{k} Binom(n,i) * 0.5^n, capped at 1
    probs = 0.0
    for i in range(k + 1):
        probs += math.comb(n, i)
    p = min(1.0, 2.0 * probs / (2**n))
    return {"b01": b01, "b10": b10, "n_discordant": n, "p": float(p)}


def mde(n: int, discordance: float = 0.2, alpha: float = 0.05, power: float = 0.8) -> float:
    """Approximate paired MDE in accuracy points (0–100 scale uses *100 outside).

    Returns absolute risk difference on the proportion scale (0–1).
    Uses normal approximation for McNemar: z_alpha + z_power over sqrt(n * disc).
    """
    if n <= 0:
        return float("nan")
    disc = max(float(discordance), 1e-6)
    # one-sided z for alpha/2 two-sided
    from statistics import NormalDist

    dist = NormalDist()
    z_a = dist.inv_cdf(1 - alpha / 2)
    z_b = dist.inv_cdf(power)
    return float((z_a + z_b) * math.sqrt(disc / n))


def holm(p_values: list[float]) -> list[float]:
    """Holm–Bonferroni adjusted p-values, same order as input."""
    m = len(p_values)
    if m == 0:
        return []
    order = sorted(range(m), key=lambda i: p_values[i])
    adjusted = [0.0] * m
    running = 0.0
    for rank, idx in enumerate(order):
        factor = m - rank
        cand = min(1.0, p_values[idx] * factor)
        running = max(running, cand)
        adjusted[idx] = running
    return adjusted


def verdict(
    delta: float,
    p: float,
    mde_value: float,
    *,
    cost_ratio: float | None = None,
    proxy: bool = False,
) -> list[str]:
    """Rule table from the brief. delta and mde on the same scale (proportion or points)."""
    tags: list[str] = []
    if proxy:
        tags.append("PROXY")
        if cost_ratio is not None and cost_ratio <= 0.8:
            tags.append("CHEAPER")
        return tags
    if p < 0.05 and delta >= mde_value:
        tags.append("SIGNIFICANT")
    elif p < 0.05 and delta <= -mde_value:
        tags.append("WORSE")
    else:
        tags.append("INCONCLUSIVE")
    if cost_ratio is not None and cost_ratio <= 0.8 and "WORSE" not in tags:
        tags.append("CHEAPER")
    return tags


def align_binary(
    rows_a: list[dict],
    rows_b: list[dict],
    *,
    label_key: str = "judge_label",
    id_key: str = "question_id",
    exclude_ids: set[str] | None = None,
) -> dict:
    """Inner-join on question_id. Errors count as wrong. Returns aligned arrays + dropped."""
    exclude_ids = exclude_ids or set()
    map_a = {r[id_key]: r for r in rows_a if r.get(id_key) not in exclude_ids}
    map_b = {r[id_key]: r for r in rows_b if r.get(id_key) not in exclude_ids}
    common = sorted(set(map_a) & set(map_b))
    dropped_a = sorted(set(map_a) - set(map_b))
    dropped_b = sorted(set(map_b) - set(map_a))

    def bit(row: dict) -> int:
        if row.get("error"):
            return 0
        return 1 if row.get(label_key) is True else 0

    a = [bit(map_a[qid]) for qid in common]
    b = [bit(map_b[qid]) for qid in common]
    return {
        "question_ids": common,
        "a": a,
        "b": b,
        "dropped_a": dropped_a,
        "dropped_b": dropped_b,
    }


def load_label_note_ids(root: Path | None = None) -> set[str]:
    path = (root or ROOT) / "sets" / "label_notes.json"
    if not path.exists():
        return set()
    import json

    data = json.loads(path.read_text(encoding="utf-8"))
    return set(data.keys())


def accuracy_with_exclusions(rows: list[dict], exclude_ids: set[str]) -> dict:
    kept = [r for r in rows if r.get("question_id") not in exclude_ids]
    n = len(kept)
    correct = sum(
        1 for r in kept if r.get("error") is None and r.get("judge_label") is True
    )
    return {
        "n": n,
        "n_correct": correct,
        "accuracy": (correct / n) if n else None,
        "excluded": sorted(exclude_ids),
    }
