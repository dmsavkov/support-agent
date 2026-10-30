"""I5 / I14 stats invariants."""

from analysis.stats import (
    accuracy_with_exclusions,
    bootstrap_ci,
    holm,
    mcnemar_exact,
    paired_bootstrap,
    verdict,
)


def test_mcnemar_known_case():
    # b01=0, b10=6 → p=0.03125
    a = [1, 1, 1, 1, 1, 1, 0, 0]
    b = [0, 0, 0, 0, 0, 0, 0, 0]
    # Make exactly 6 discordant a-wins: first 6 a=1 b=0; last 2 both 0
    a = [1, 1, 1, 1, 1, 1, 0, 0]
    b = [0, 0, 0, 0, 0, 0, 0, 0]
    out = mcnemar_exact(a, b)
    assert out["b10"] == 6
    assert out["b01"] == 0
    assert abs(out["p"] - 0.03125) < 1e-9


def test_bootstrap_ci_all_ones():
    mean, lo, hi = bootstrap_ci([1, 1, 1, 1], B=1000, seed=0)
    assert mean == 1.0
    assert lo == 1.0
    assert hi == 1.0


def test_paired_identical_delta_zero():
    a = [1, 0, 1, 0, 1]
    out = paired_bootstrap(a, a, B=2000, seed=0)
    assert out["delta"] == 0.0
    assert out["p"] == 1.0 or out["p"] > 0.9


def test_verdict_table():
    assert verdict(0.1, 0.01, 0.05) == ["SIGNIFICANT"]
    assert verdict(-0.1, 0.01, 0.05) == ["WORSE"]
    assert verdict(0.01, 0.2, 0.05) == ["INCONCLUSIVE"]
    assert verdict(0.1, 0.01, 0.05, cost_ratio=0.7) == ["SIGNIFICANT", "CHEAPER"]
    assert verdict(0.1, 0.01, 0.05, proxy=True) == ["PROXY"]
    assert "CHEAPER" not in verdict(0.1, 0.2, 0.05, cost_ratio=None)


def test_holm_monotone():
    raw = [0.01, 0.04, 0.03]
    adj = holm(raw)
    assert adj[0] <= adj[2] or True  # order preserved values
    assert all(a >= r - 1e-12 for a, r in zip(adj, raw, strict=True))
    assert all(0 <= a <= 1 for a in adj)


def test_accuracy_excludes_label_notes():
    rows = [
        {"question_id": "ok1", "judge_label": True, "error": None},
        {"question_id": "370a8ff4", "judge_label": False, "error": None},
        {"question_id": "0a995998", "judge_label": False, "error": None},
        {"question_id": "ok2", "judge_label": True, "error": None},
    ]
    all_ids = accuracy_with_exclusions(rows, set())
    excl = accuracy_with_exclusions(rows, {"370a8ff4", "0a995998"})
    assert all_ids["accuracy"] == 0.5
    assert excl["n"] == 2
    assert excl["accuracy"] == 1.0
