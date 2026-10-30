from pathlib import Path

from analysis.plot_lint import lint_style, lint_svg
from analysis.plots import pareto
from analysis.plot_style import apply_style, unique_arch_colors


def test_pareto_svg_lints(tmp_path):
    apply_style()
    path = pareto(
        [
            {"arch": "A07", "acc": 0.5, "tokens_q": 10000, "tokens_source": "estimated", "labelled": True},
            {"arch": "A01", "acc": 0.6, "tokens_q": 80000, "tokens_source": "estimated", "labelled": True},
            {"arch": "A09", "acc": 0.55, "tokens_q": 20000, "tokens_source": "estimated", "labelled": True},
            {"arch": "A33", "acc": 0.52, "tokens_q": 25000, "tokens_source": "estimated", "labelled": True},
            {"arch": "A30", "acc": 0.58, "tokens_q": 30000, "tokens_source": "estimated", "labelled": True},
        ],
        out=tmp_path / "pareto_tokens.svg",
        baseline="A07",
        title="Accuracy vs tokens / question",
        subtitle="n=8; split=sets/debug8.json",
    )
    assert path.exists()
    issues = lint_svg(path)
    assert issues == [], issues
    assert lint_style() == []


def test_unique_arch_colors_no_collision():
    colors = unique_arch_colors(["A09", "A33", "A01", "A30", "A07", "A04"])
    assert len(colors) == len(set(colors.values()))
