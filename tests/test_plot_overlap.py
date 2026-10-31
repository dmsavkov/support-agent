from pathlib import Path

from analysis.plot_lint import text_overlaps
from analysis.plots import has_spread, pareto


def _point(arch: str) -> dict:
    return {"arch": arch, "acc": 50.0, "lo": 40.0, "hi": 60.0, "tokens_q": 1000.0,
            "tokens_source": "measured", "labelled": True}


def test_identical_points_no_text_overlap(tmp_path: Path) -> None:
    out = pareto([_point(a) for a in ("A07", "A05", "A06")], out=tmp_path / "p.svg",
                 baseline="A07", x_key="tokens_q", title="Accuracy vs tokens / question",
                 subtitle="n=8 · debug8")
    assert text_overlaps(out.read_text(encoding="utf-8")) == []


def test_lint_flags_overlap() -> None:
    g = '<!-- {t} -->\n <g transform="translate({x} 100) scale(0.1 -0.1)">'
    svg = g.format(t="A07", x=10) + g.format(t="A05", x=14)
    assert text_overlaps(svg) == [("A07", "A05")]


def test_has_spread() -> None:
    assert not has_spread([2.0, 2.0, None])
    assert has_spread([2.0, 3.0])
