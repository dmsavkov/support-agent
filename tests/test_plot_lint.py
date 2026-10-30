from pathlib import Path

from analysis.plot_lint import lint_style, lint_svg
from analysis.plots import pareto
from analysis.plot_style import apply_style, unique_arch_colors


def test_pareto_svg_lints(tmp_path):
    apply_style()
    arches = ["A07", "A01", "A09", "A33", "A30", "A04"]
    colors = unique_arch_colors(arches)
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
    # whiskers present
    assert "stroke:" in path.read_text()


def test_unique_arch_colors_no_collision():
    colors = unique_arch_colors(["A09", "A33", "A01", "A30", "A07", "A04"])
    assert len(colors) == len(set(colors.values()))


def test_shared_colors_stable_across_orders():
    arches = ["A07", "A04", "A01", "A09", "A29", "A30"]
    a = unique_arch_colors(arches)
    b = unique_arch_colors(list(reversed(arches)))
    assert a == b
