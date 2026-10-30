from pathlib import Path

from analysis.plot_lint import lint_style, lint_svg
from analysis.plots import measured_frontier_arches, pareto
from analysis.plot_style import apply_style, arch_color, stable_arch_colors


def test_pareto_svg_lints(tmp_path):
    apply_style()
    arches = ["A07", "A01", "A09", "A33", "A30", "A04"]
    colors = stable_arch_colors(arches)
    path = pareto(
        [
            {"arch": "A07", "acc": 0.5, "lo": 0.25, "hi": 0.75, "tokens_q": 10000, "tokens_source": "estimated", "labelled": True},
            {"arch": "A01", "acc": 0.6, "lo": 0.3, "hi": 0.9, "tokens_q": 80000, "tokens_source": "estimated", "labelled": True},
            {"arch": "A09", "acc": 0.55, "lo": 0.2, "hi": 0.8, "tokens_q": 20000, "tokens_source": "estimated", "labelled": True},
            {"arch": "A33", "acc": 0.52, "lo": 0.2, "hi": 0.8, "tokens_q": 25000, "tokens_source": "estimated", "labelled": True},
            {"arch": "A30", "acc": 0.58, "lo": 0.25, "hi": 0.85, "tokens_q": 30000, "tokens_source": "estimated", "labelled": True},
            {"arch": "A04", "acc": 0.12, "lo": 0.0, "hi": 0.4, "tokens_q": 164, "tokens_source": "estimated", "labelled": True},
        ],
        out=tmp_path / "pareto_tokens.svg",
        baseline="A07",
        title="Accuracy vs tokens / question",
        subtitle="n=8; split=sets/debug8.json",
        colors=colors,
    )
    assert path.exists()
    issues = lint_svg(path)
    assert issues == [], issues
    assert lint_style() == []
    assert "stroke:" in path.read_text()
    assert "frontier omitted" in path.read_text() or "ESTIMATED" in path.read_text()


def test_stable_colors_cross_report():
    a = stable_arch_colors(["A07", "A04", "A01", "A09", "A29", "A30"])
    b = stable_arch_colors(["A01", "A30", "A07"])  # different labelled set
    assert a["A30"] == b["A30"] == arch_color("A30")
    assert a["A07"] == b["A07"]


def test_measured_frontier_ignores_estimated():
    pts = [
        {"arch": "A07", "acc": 0.5, "tokens_q": 100, "tokens_source": "estimated"},
        {"arch": "A01", "acc": 0.9, "tokens_q": 50, "tokens_source": "estimated"},
        {"arch": "A05", "acc": 0.6, "tokens_q": 200, "tokens_source": "measured"},
        {"arch": "A03", "acc": 0.7, "tokens_q": 300, "tokens_source": "measured"},
    ]
    front = measured_frontier_arches(pts)
    assert "A01" not in front
    assert set(front) <= {"A05", "A03"}
