"""Build rendered paper outputs (0 LLM calls): HTML (embedded) + LaTeX source.

Pipeline: gen_numbers.py -> make_figures.py -> pandoc HTML/TeX -> TeX post-process
(figure PDFs, strip alt=, allowbreaks in long model IDs). No TeX engine is required
for the .tex output; compile later with pdflatex from paper/ or paper/build/
(graphicspath in build/header.tex covers both; engine = pdflatex with the
newunicodechar mappings in header.tex).
Run: python paper/scripts/build_paper.py
"""
from __future__ import annotations
import re, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PY = sys.executable
PANDOC = "pandoc"

def run(cmd):
    print("+", " ".join(cmd))
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    if r.stdout.strip():
        print(r.stdout.strip()[:2000])
    if r.returncode != 0:
        print(r.stderr.strip()[:4000])
        raise SystemExit(f"FAILED ({r.returncode}): {cmd[0]}")
    if r.stderr.strip():
        print("stderr:", r.stderr.strip()[:1000])

run([PY, "paper/scripts/gen_numbers.py"])
run([PY, "paper/scripts/make_figures.py"])
run([PANDOC, "paper/draft-v1.md", "-o", "paper/build/paper-v1.html",
     "--standalone", "--embed-resources", "--resource-path=paper",
     "--css=build/paper.css", "--toc", "--toc-depth=2",
     "--citeproc", "--bibliography=paper/refs.bib"])
run([PANDOC, "paper/draft-v1.md", "-o", "paper/build/paper-v1.tex",
     "--standalone", "--resource-path=paper", "-H", "paper/build/header.tex",
     "-V", "geometry:margin=2.5cm", "-V", "documentclass=article",
     "-V", "fontsize=11pt", "--toc",
     "--biblatex", "--bibliography=paper/refs.bib"])

tex_path = ROOT / "paper/build/paper-v1.tex"
tex = tex_path.read_text(encoding="utf-8")
tex = tex.replace(".png}", ".pdf}")  # vector figures for LaTeX
tex = re.sub(r"\s*alt=\{(?:[^{}]|\{[^{}]*\})*\}", "", tex)  # older graphicx safety
for mid in ("nvidia/nemotron-3.5-super-vl:free", "baidu/ernie-5.5-flash-preview:free",
            "nvidia/nemotron-3-ultra-550b-a55b:free"):
    broken = mid.replace("/", r"/\allowbreak{}").replace(":", r":\allowbreak{}").replace("-", r"-\allowbreak{}")
    tex = tex.replace(mid, broken)
tex = tex.replace("paper/refs.bib", "../refs.bib")  # tex lives in paper/build/
if "\\printbibliography" not in tex and "\\bibliography{" not in tex:
    tex = tex.replace("\\end{document}", "\\printbibliography\n\\end{document}")
    print("inserted \\printbibliography (biblatex)")
tex_path.write_text(tex, encoding="utf-8")
if shutil.which("typst"):
    run([PANDOC, "paper/draft-v1.md", "-o", "paper/build/paper-v1-body.pdf",
         "--pdf-engine=typst", "--citeproc", "--bibliography=paper/refs.bib",
         "--resource-path=paper", "-H", "paper/build/typst-header.typ", "--toc", "--toc-depth=2", "--variable=papersize:a4"])
    run(["typst", "compile", "paper/titlepage.typ", "paper/build/titlepage.pdf"])
    try:
        from pypdf import PdfReader, PdfWriter
        writer = PdfWriter()
        for src in ("paper/build/titlepage.pdf", "paper/build/paper-v1-body.pdf"):
            for page in PdfReader(str(ROOT / src)).pages:
                writer.add_page(page)
        with open(ROOT / "paper/build/paper-v1.pdf", "wb") as fh:
            writer.write(fh)
        print("merged title page + body -> paper/build/paper-v1.pdf")
    except Exception as e:
        print(f"WARNING title-page merge skipped ({e}); final PDF is body only")
        shutil.copyfile(ROOT / "paper/build/paper-v1-body.pdf", ROOT / "paper/build/paper-v1.pdf")
    run([PY, "paper/scripts/make_slide_figures.py"])
    run(["typst", "compile", "--root", "paper", "paper/slides/presentation.typ", "paper/slides/presentation.pdf"])
    run(["typst", "compile", "--root", ".", "paper/ru/report-ru.typ", "paper/ru/report-ru.pdf"])
else:
    print("typst not found: skipping PDF + slides (winget install Typst.Typst)")
for f in ("paper/build/paper-v1.html", "paper/build/paper-v1.tex", "paper/build/paper-v1.pdf",
          "paper/slides/presentation.pdf", "paper/ru/report-ru.pdf"):
    p = ROOT / f
    if p.exists():
        print(f"wrote {f} ({p.stat().st_size} bytes)")
print("done. LaTeX source compiles with pdflatex/biber from paper/build/; primary PDF engine is Typst (spec 2026-12-18).")
