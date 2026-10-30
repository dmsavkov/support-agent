from pathlib import Path

from analysis.plot_lint import lint_svg
from analysis.plots import pareto
from analysis.plot_style import apply_style


def test_pareto_svg_lints(tmp_path):
    apply_style()
    path = pareto(
        [
            {"arch": "A07", "acc": 0.5, "tokens_q": 10000, "tokens_source": "estimated", "labelled": True},
            {"arch": "A01", "acc": 0.6, "tokens_q": 80000, "tokens_source": "estimated", "labelled": True},
        ],
        out=tmp_path / "p.svg",
        baseline="A07",
        title="t",
        subtitle="n=8; split=sets/debug8.json",
    )
    assert path.exists()
    issues = lint_svg(path)
    assert issues == []
