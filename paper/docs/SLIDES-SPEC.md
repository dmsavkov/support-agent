# SLIDES-SPEC.md — Explicit Requirements for SPbU Defense Deck (FROZEN 2026-12-18)

Source: user-provided spec v2 (presentation audit critique, 2026-12-18). This file is the
build gate for `paper/slides/presentation.typ`. Deviations must be logged in
`paper/docs/presentation-plan.md` + `paper/docs/draft-v1-audit.md`, never silent.
Canvas decision: Typst 254×142.9mm (16:9); Beamer-unit values from the original spec are
scaled ×1.58 where noted. Fonts at this canvas: title 20–22pt, body 15–16pt, tables
12–13pt, footnotes/captions ≥9pt (never <9pt).

## 1. Visual Style & Layout
- Canvas: 16:9 widescreen (Typst 254×142.9mm).
- Color palette (strictly 3 colors + neutrals):
  - Primary brand accent: SPbU crimson `#9F2D20` (top rule, slide title accent, Goal/Takeaway box border).
  - Data primary: Steel blue `#2B5C8F` (baseline / main metric).
  - Data highlight / warning: Amber `#D97706` (highlight/gain) and Muted red `#B91C1C` (failure/caveat).
  - Background: Pure white `#FFFFFF`; callout cards: Light gray `#F4F5F7` with 3pt left accent bar.
  - Body text: Dark charcoal `#1F2937`; secondary metadata: `#6B7280`.
- Margins & whitespace: Minimum `12 mm` left/right margins, `10 mm` top/bottom; NEVER allow text or figures to clip margins.
- Density cap: Maximum 35–45 words per content slide; maximum 3–4 short bullets per column (≤12 words per bullet). Use 2-column layouts instead of full-width bullet lists.
- Title slide: SPbU logo if asset available, official hierarchy, formal academic title + concise subtitle, author/group, verified advisor, place/year. No page number on Slide 1.
- Slide titles: 1-line conclusion statement (≤65 chars, ideally ≤58).
- Footline & numbering: Main slides show `current / total_main`; appendix slides labelled `A1`–`A3`, not incrementing total.
- Closing slide: «Результаты» (no "Спасибо за внимание"). Mirror of goal slide tasks 1-to-1 + real GitHub URL/QR.

## 2. Typography & Compiler Hygiene
- Engine: Typst (adopted). NEVER pdflatex for slides.
- Font: clean sans with full Cyrillic + Unicode coverage (PT Sans/Inter/Fira Sans/Segoe UI/Arial), verify `— → ≤ × −` render in output PDF.
- Sizes: title 20–22pt bold; body 15–16pt; tables 12–13pt; footnotes/captions 9–11pt. Nothing <9pt.
- Hard gate: render EVERY slide to PNG (150 DPI, pymupdf) and visually inspect all pages for: zero raw tokens (`{,}`, `$`), zero missing glyphs, zero overflow/cropping, zero overlapping labels.

## 3. Chart & Table Standards
- Dedicated exports `paper/slides/figures/fig*_slide.pdf` from `scripts/make_slide_figures.py` on `numbers.json`. Never reuse paper figure PDFs directly in slides.
- Matplotlib: `figsize=(11.0,3.4)` 2-panel / `(8.6,3.4)` 1-panel (widened to 9.5 here for label room), `constrained_layout`, fonts 13/14/12, `bbox_inches='tight', pad_inches=0.08`.
- Language: 100% Russian plot labels (LongMemEval/BM25/RRF/LLM may stay Latin). No in-figure suptitle duplicating slide title. No `fig.text` footnotes — footnotes are native slide text.
- Fig.2 (reorder): separate local ±5 bands per baseline (Direct [30,40], Listing [31,5–41,5]).
- Fig.3 (cost): matched n=30 subset only, with 23/30 baseline plotted; cost dimension in category labels; x-range trimmed.
- Tables: horizontal rules only (top/header/bottom), alternating `#F9FAFB` rows, bold headers, right-aligned numbers, ≤5 rows/slide.

## 4. Russian Writing & Terminology
- Concise academic Russian; no colloquialisms/calques/verbless fragments.
- Glossary (locked, also in `paper/ru-glossary.md`): gold session → опорная сессия; gold answer → эталон (BAN золото); replicate → повторный прогон (BAN реплика); pack → набор сессий (BAN пак alone); reader levers → методы на стороне модели-читателя (BAN рычаги); matched controls → парные контрольные условия (BAN согласованные контроли); gap → открытая проблема (BAN пробел); reasoning → режим рассуждений; structured listing → структурированное перечисление; abstention → отказ от ответа.
- Banned on MAIN slides: TBD, ожидается, ещё не размечён, placeholder links — frame pending items as следующий шаг / вне рамок текущего этапа. (Appendix status lines may state not-yet-labelled honestly without those exact phrases.)
- Symmetry: Результаты items 1–4 mirror Goal/Tasks in past-tense perfective participles with headline numbers.

## 5. Structure (10 main + 3 backup, fixed titles)
1 Титул (T) · 2 Проблема+гипотеза (B banner+cards) · 3 Существующие работы (C table) ·
4 Цель и задачи (B banner+2×2) · 5 Протокол (B 2 cards) · 6 Fig.1 (A) · 7 Fig.2 (A) ·
8 Рычаги (C table) · 9 Стоимость (A Fig.3 n=30) · 10 Результаты (B list+QR) ·
A1 Судья/контаминация (B cards) · A2 Примеры (C table) · A3 Статистика (B cards).
Exact titles/content per archetype table in the source critique (adopted verbatim in
`presentation-plan.md` slide map).

## 6. Deterministic verification loop (hard gate, `paper/scripts/check_slides.py`)
1. Text integrity on compiled PDF: FAIL on `vs`, `скоуп`, `бейзлайн`, `меряют`, `плоская`,
   `{,}`, `$`, `\le` residue; footer counts present on main slides.
2. Bounding-box margins: no text/image block outside safe margins; no overlapping text blocks.
3. Rasterize all pages (150 DPI) and visually inspect every PNG (clipping, voids >25% of body
   zone on archetype-fixed slides, collisions, glyph rendering).
4. Stop when 1–3 pass with zero defects; no open-ended style rewrites after that.

## 7. Review gate (explicit plan)
After each archetype rebuild: (a) run `check_slides.py` (must PASS), (b) render + visually
inspect all PNGs (main agent), (c) independent subagent visual re-review against this spec,
(d) fix majors/minors, rebuild, re-render. No deck is "done" without (a)+(b)+(c) logged in
`paper/docs/draft-v1-audit.md`.
