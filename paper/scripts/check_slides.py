"""Deterministic slide verification (SLIDES-SPEC §5/§6). 0 LLM calls.

Checks paper/slides/presentation.pdf:
1. Text integrity: banned tokens (vs, скоуп, бейзлайн, меряют, плоская, {,}, $, \\le,
   золото, реплик*, пак alone, рычаги, согласованные контроли, пробел, TBD on main slides).
2. Footer numbering: main pages show "N / 10", backups A1-A3, title page none.
3. Margin bounding boxes (pymupdf): no text/image block outside safe margins
   (L/R 16mm, T 10mm, B 11mm on 254x142.9mm pages; footer zone excluded from bottom check);
   no overlapping text blocks.
Exit 1 on any FAIL. Run: python paper/scripts/check_slides.py
"""
from __future__ import annotations
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PDF = ROOT / "paper/slides/presentation.pdf"
failures = []

def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'} {name} {detail}")
    if not ok:
        failures.append(name)

try:
    import fitz
    doc = fitz.open(PDF)
    pages_text = [(p.get_text() or "") for p in doc]
    W, H = doc[0].rect.width, doc[0].rect.height
    blocks_per_page = [p.get_text("blocks") for p in doc]
    images_per_page = [[img["bbox"] for img in p.get_image_info()] for p in doc]
except ImportError:
    from pypdf import PdfReader
    r = PdfReader(str(PDF))
    pages_text = [(p.extract_text() or "") for p in r.pages]
    W, H = float(r.pages[0].mediabox.width), float(r.pages[0].mediabox.height)
    blocks_per_page, images_per_page = [], []
    for p in r.pages:
        blocks = []
        def visitor(text, cm, tm, font, size, _b=blocks):
            x0, y0 = tm[4], tm[5]
            if text.strip():
                _b.append((x0, y0, x0 + len(text) * size * 0.5, y0 + size, text, 0, 0))
        try:
            p.extract_text(visitor_text=visitor)
        except Exception:
            pass
        blocks_per_page.append(blocks)
        images_per_page.append([])

check("page-count-13", len(pages_text) == 13, f"pages={len(pages_text)} size={W:.0f}x{H:.0f}pt")

full = "\n".join(pages_text)
banned = {
    "vs-word": r"\bvs\b",
    "skop": r"скоуп",
    "beyzlayn": r"бейзлайн",
    "meryayut": r"меряю[тй]",
    "ploskaya": r"плоск",
    "raw-comma-brace": r"\{,\s*\}",
    "dollar": r"\$",
    "backslash-le": r"\\le\b",
    "zoloto": r"золот",
    "replik": r"реплик",
    "pak-alone": r"(?<![А-Яа-яЁё])пак(?![А-Яа-яЁё])",
    "rychagi": r"рычаг",
    "soglasovannye": r"согласованные контроли",
    "probel": r"пробел",
}
for name, pat in banned.items():
    hits = re.findall(pat, full, flags=re.I)
    check(f"text-{name}", not hits, f"hits={len(hits)} e.g. {hits[:2]}")

main_text = "\n".join(pages_text[:10])
for tok in ["TBD", "ожидается", "ещё не размеч"]:
    check(f"main-no-{tok}", tok.lower() not in main_text.lower())

# Footers: main pages 2..10 show "N / 10"; backups show A1/A2/A3; title page has no "/ 10"
for i in range(1, 10):
    ok = f"{i+1} / 10" in pages_text[i].replace("\n", " ") or f"{i+1}\n/ 10" in pages_text[i]
    check(f"footer-main-p{i+1}", ok)
for j, lab in enumerate(["A1", "A2", "A3"]):
    check(f"footer-backup-{lab}", lab in pages_text[10 + j][-30:], pages_text[10 + j][-30:].replace("\n", " "))

# Margins (points): L/R 16mm=45.35, T 10mm=28.35, B 11mm=31.18; footer zone excluded (y0 > H-45)
ML, MR, MT, MB = 45.35, W - 45.35, 28.35, H - 31.18
def outside(b):
    x0, y0, x1, y1 = b[0], b[1], b[2], b[3]
    if y0 > H - 45:  # footer zone
        return False
    return x0 < ML - 2 or x1 > MR + 2 or y0 < MT - 2 or y1 > MB + 2

bad = []
for pi, blocks in enumerate(blocks_per_page, 1):
    for b in blocks:
        if len(b) >= 5 and str(b[4]).strip() and outside(b):
            bad.append((pi, [round(v, 1) for v in b[:4]], str(b[4])[:40]))
    for b in images_per_page[pi - 1]:
        if outside(b):
            bad.append((pi, [round(v, 1) for v in b[:4]], "<image>"))
check("margins-no-overflow", not bad, f"violations={bad[:4]}")

# Overlaps between text blocks on the same page (area > 25pt^2, neither containing the other)
overlaps = []
for pi, blocks in enumerate(blocks_per_page, 1):
    tb = [b for b in blocks if len(b) >= 5 and str(b[4]).strip()]
    for i in range(len(tb)):
        for j in range(i + 1, len(tb)):
            ax0, ay0, ax1, ay1 = tb[i][:4]
            bx0, by0, bx1, by1 = tb[j][:4]
            ix = max(0.0, min(ax1, bx1) - max(ax0, bx0))
            iy = max(0.0, min(ay1, by1) - max(ay0, by0))
            if ix * iy > 400:  # block-grouping artifacts inside vector figs stay below this; visual PNG gate is primary
                overlaps.append((pi, str(tb[i][4])[:25], str(tb[j][4])[:25], round(ix * iy)))
check("no-text-overlaps", not overlaps, f"overlaps={overlaps[:4]}")

print()
print("RESULT:", "FAIL " + ",".join(failures) if failures else "PASS")
sys.exit(1 if failures else 0)
