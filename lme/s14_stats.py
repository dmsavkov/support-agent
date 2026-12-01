"""s14 frozen decision rules (plan.md section 6): noise floor, exact sign test, labels, saturation.

All functions are pure so tests can pin them. Changing a rule after the first scored call of an arm is a SPEC-CHANGE.
"""

from __future__ import annotations

import math
import random
from typing import Iterable, Mapping

from loguru import logger

FLOOR_RATE = 0.082  # equals the brief's anchors at n = 61 (> 5) and is stricter at n = 40
P_CONFIRMED = 0.10
GOLD_USABLE = "ALL"


def floor_n(n: int) -> float:
    """Noise floor in rows for n paired rows. 'Above floor' means strictly greater than this real number."""
    return FLOOR_RATE * n


def above_floor(net: int, n: int) -> bool:
    return net > floor_n(n)


def sign_test_p(wins: int, losses: int) -> float:
    """Exact two-sided sign test on discordant pairs (ties dropped). Matches scripts/s13_summarize.sign_test_p."""
    n = wins + losses
    if n == 0:
        return 1.0
    k = min(wins, losses)
    return min(1.0, 2.0 * sum(math.comb(n, i) for i in range(k + 1)) / 2**n)


def paired(base: Mapping[str, bool], arm: Mapping[str, bool], dedupe_base_id: bool = False) -> dict:
    """Paired W/L of `arm` vs `base` on the qids both have. A win = arm correct and base wrong.

    dedupe_base_id keeps one row per base id (X / X_abs share a haystack, so they are not independent).
    """
    ids = sorted(set(base) & set(arm))
    if dedupe_base_id:
        seen: set[str] = set()
        kept = []
        for qid in ids:
            key = qid[: -len("_abs")] if qid.endswith("_abs") else qid
            if key not in seen:
                seen.add(key)
                kept.append(qid)
        ids = kept
    wins = sum(1 for q in ids if arm[q] and not base[q])
    losses = sum(1 for q in ids if base[q] and not arm[q])
    return {"n": len(ids), "wins": wins, "losses": losses, "net": wins - losses, "p": sign_test_p(wins, losses)}


def label(
    *,
    net: int,
    n: int,
    p: float,
    replicate_nets: Iterable[int] = (),
    abs_over_ans_regression: int = 0,
    validity_closed: bool = True,
    set_status: str = "clean",
) -> str:
    """confirmed / directional / refuted (A6). A selected-set result can never be better than directional."""
    if net <= floor_n(n) or net <= 0:
        return "refuted"
    reps = list(replicate_nets)
    same_sign = bool(reps) and all(r > 0 for r in reps)
    confirmed = (
        p < P_CONFIRMED
        and same_sign
        and abs_over_ans_regression <= 1
        and validity_closed
        and set_status == "clean"
    )
    out = "confirmed" if confirmed else "directional"
    logger.info("label net={} n={} p={:.3f} reps={} status={} -> {}", net, n, p, reps, set_status, out)
    return out


def exclude_non_all_gold(rows: Iterable[dict], status_key: str = "gold_pack_status") -> list[dict]:
    """Reader-gain tables use rows whose pack holds ALL gold; PARTIAL / ABSENT rows are retrieval failures."""
    return [r for r in rows if r.get(status_key) == GOLD_USABLE]


def _binom_cdf(k: int, d: int, p: float) -> float:
    return sum(math.comb(d, i) * p**i * (1 - p) ** (d - i) for i in range(k + 1))


def upper_bound_p(wins: int, d: int, conf: float = 0.90) -> float:
    """One-sided exact (Clopper-Pearson) upper bound on P(win | discordant)."""
    if d == 0:
        return 1.0
    if wins >= d:
        return 1.0
    lo, hi = wins / d, 1.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if _binom_cdf(wins, d, mid) > 1 - conf:
            lo = mid
        else:
            hi = mid
    return hi


def joint_net_upper(wins: int, losses: int, n: int, conf: float = 0.90, draws: int = 20000) -> float:
    """90th percentile of the posterior of n*(P(win)-P(loss)) under a Jeffreys Dirichlet(1/2,1/2,1/2) prior on (win, loss, tie).

    Unlike `upper_bound_p` this does not treat the number of discordant pairs d as fixed: with 0 observed disagreements the
    bound is still positive (audit p1b #2). Seeded, so the report is reproducible.
    """
    rng = random.Random(20261201)
    ties = n - wins - losses
    xs = []
    for _ in range(draws):
        g = [rng.gammavariate(c + 0.5, 1.0) for c in (wins, losses, ties)]
        xs.append(n * (g[0] - g[1]) / sum(g))
    xs.sort()
    return xs[int(conf * draws)]


def saturation_cell(oracle: Mapping[str, bool], method: Mapping[str, bool], method_has_all_gold: Mapping[str, bool]) -> dict:
    """Is the reader saturated on this cell? (plan.md section 6, SC-4)

    saturated: exact 90% upper bound of (oracle - method) net <= floor(n) AND the joint bound `joint_net_upper` <= floor(n)
    (audit p1b #2: the exact bound alone conditions on the observed number of discordant pairs).
    ceiling_limited: even a perfect gain on the rows whose method pack lacks ALL gold cannot exceed floor(n),
    so 'not different' says nothing about reader saturation.
    """
    pr = paired(method, oracle)
    n = pr["n"]
    d = pr["wins"] + pr["losses"]
    p_up = upper_bound_p(pr["wins"], d)
    net_upper = d * (2 * p_up - 1) if d else 0.0
    joint = joint_net_upper(pr["wins"], pr["losses"], n) if n else 0.0
    ids = set(oracle) & set(method)
    ceiling_rows = sum(1 for q in ids if not method_has_all_gold.get(q, False))
    fl = floor_n(n)
    return {
        "n": n,
        "wins": pr["wins"],
        "losses": pr["losses"],
        "net": pr["net"],
        "net_upper90": round(net_upper, 3),
        "net_upper90_joint": round(joint, 3),
        "floor": round(fl, 3),
        "ceiling_rows": ceiling_rows,
        "saturated": net_upper <= fl and joint <= fl,
        "ceiling_limited": ceiling_rows <= fl,
    }
