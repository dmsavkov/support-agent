# Paper audit log (forward log from 2026-12-20)

Pre-cleanup rounds (v1 build, swarm enhancement, formatting, rubric, references,
slides-spec iterations) live in git history: the pre-#50 version of this file was
deleted as a front-door duplicate in cleanup #50 (`c783557c`); narrative canon is
`audit/START-HERE-newcomer.md` + `docs/DMITRY-CONTROL-SHEET.md`. This file records
only post-cleanup gate verdicts for the current paper package.

## Post-merge alignment round (2026-12-20, master e36661ac)

Scope: align paper + surrounding docs to PR #54/#56/#57/#58 sync (fresh reasoning-low
confirm, settled 23-qid abstention, slim fixed-pack controls, FREECOTLONG, human flip
labels 34/34). Verified from artifacts before editing: flip sheet fully labelled
(agreement recomputed 34/34, no arm bias; 14 listing-wins/3 direct-wins flips);
fresh reasoning flips 7/0 per replicate (draft's "8 wins" corrected);
abstention wrap-up TEMP Δ+2.5/SCRATCH Δ+2.0 unsafe, FREECOT remain-12 not run;
ledger still 910 runs (Appendix C totals unchanged, correct).

Fixes applied:
- Draft: §1 abstention clause dropped (settled); §2 judge para updated (flip check done,
  prevalence still open); §2 decoding garble fixed (high replicated 40,39); Table 1 tag
  note §4→§3 refs; §3.1 expansion base top-5→top-10 (47/61 is A75) + attribution softened
  to "missing gold (and possibly harder ranked distractors, untested)"; §3.3 reasoning
  fresh flips 8/0→7/0×2; abstention tag → Confirmed-unsafe (23-pool); Table 3 abstention
  rows updated to 23-pool (+FREECOT prior-11 row); §6 judge limitation + pending-work list
  de-staled (scheduled-in garble fixed); §6 future-work list de-staled (fresh reasoning-high
  only); conclusion next-steps updated; Appendix F typos fixed (stray `; )`, missing comma,
  flip status, frozen hash e36661ac).
- Registry (`audit/registry.md`): C4 row (fresh low confirmed, VL disclosure), P1 fresh
  reasoning + abs-pool rows, human spot-check row, irreducible-constraints judge line,
  cleanup queue items 2/3/5 updated.
- `paper/scripts/gen_numbers.py`: preserves synced cells it does not yet regenerate
  (8 cells from #54/#58 sync — tech debt noted, generation codification pending) and meta
  git_commit now dynamic (`git rev-parse HEAD`); regen verified, no synced cell lost.
- Slides: levers reasoning caveat → dev + 1 fresh cell; abstention row → 23-pool unsafe;
  backup A1 flip bullet → labelled 34/34 no arm bias. Root README already canonical
  (no edit needed); paper README frozen-state updated to e36661ac; submission checklist
  flip item checked done (κ=1.0 on flips; prevalence still open).

Post-fix gates: build_paper + audit_paper PASS (see round close). Independent reviews
(data-vs-paper budget review; formatting/text review) launched after this alignment;
their findings are integrated in the following polish iteration.

## Data-vs-paper budget audit round (2026-12-20, ses_d6d1d1ff1)

Independent auditor: **0 blockers / 2 majors / 6 minors**; PASS on fresh reasoning
(recomputed), abstention 23-pool, fixed-pack slim, FREECOTLONG, cost scopes, gen-numbers
preservation, human flip 34/34. Fixes applied: ledger totals now recite frozen 910 +
21 supplement runs (≈931, VALID≈409) in §2/App. C and `_superseded.ledger_meta`;
Appendix E gains VL-fallback judge-call accounting (~216 VL calls: fresh-low 47,
SCRATCH-abs12 2, rejudge runs 167; optional ~140-row Ultra re-score noted not run);
`gen_numbers.py` flags corrected at source (dose0/high_rep2/abstention23/lengthcot/
p4_official = True; human_spotcheck_done stays False — flips done, prevalence open)
and regen-debt documented in its docstring (synced cells preserved, not yet natively
generated); §6 FREECOTLONG sentence hedged (vs-listing CI includes 0); Table 2 gold-fill
row CI baseline aligned to method pack [0,+10] with rep1 W/L 8/3; §3.1 dose deltas
order corrected (+6/+5.5); master-stress-table takeaway rewritten to settled status.
Post-fix: build_paper + audit_paper + check_slides all PASS; numbers.json 22 cells,
meta commit dynamic at HEAD.

## Clear-placeholders round (2026-12-20, user request "update all")

Draft §1/§2/§3.2/§3.3/§6/App. C+appendix-meta: all 13 `[TBD: ...]` slots and
pending/await phrasing removed. Unrun experiments (full dose/factorial curves,
forced-open-gold test) are now stated in prose as not run with cells left empty —
no numbers invented, no claims added. `audit_paper.py` Q8 inverted accordingly:
`Q8-tbd-present` (>=3 slots) replaced by `Q8-zero-tbd-placeholders` (0 slots;
any new placeholder fails). Submission checklist synced (zero-TBD item checked
for the interim EN PDF; RU final must keep zero). Rebuilt: EN PDF 22pp, HTML,
slides 13pp, RU skeleton 4pp — `[TBD` count 0 in every rendered output
(the one remaining "pending" substring is inside "spending"). Gates:
build_paper + audit_paper (incl. Q8) + check_slides all PASS.

## Reviewer-subagent test round (2026-12-20, protocol `paper/docs/reviewer-subagents.md`)

Test-spawned the three persistent reviewers (content / writing-en / visual;
first spawn died on a free-usage limit, resumed on the same sessions):
content **0B/3M/5m**, writing-en **2B/12M/6m** (E1–E20), visual **1B/6M/8m**.
All findings verified against quotes/pixels before fixing (L1→L2→L3 order).

Fixes applied:
- Content majors: fresh-cell low-reasoning added to the §2 confirmatory family;
  §3.4 heading scoped to the primary reader, Variant B labelled directional-only;
  Table 3 gained the fresh row (off 14.5 → 21.5, Δ+7.0 [+3.5,+11.0], 7/0 ×2,
  [Confirmed]). Minors: Table 2 dose0/dose10−dose0 rows added; §1 contribution 3
  pilot scope restricted; §6 pilot comparison in like units; §3.5 names the three
  unrun query variants; abstract "traps" → "abstention probes".
- Writing blockers/majors: abstract and §3.3 pooled sentences rewritten
  answer-first (parentheticals removed); §3.1 filler and §3.3 length-matched /
  reasoning-add-on sentences shortened; claim-first openings (§3.1 expansion,
  §3.3 Mechanism); pooled honesty stated once (§6/Table-3 restatements →
  pointers); dose and abstention numbers single-homed in §3.2/§3.3 (§2/§6/§7 →
  pointers); §2 gained a Stage × Method map and an arm-label legend
  (≤3-word labels, gold_fill/FREECOTLONG codes out of main text); Variant A/B
  named by distinguishing step (recall-first / row-per-item); Table 3 gained
  temporal-slice, gold-turn-coverage and output-token rows; all four figure
  captions shortened to ≤30-word takeaway+n; claim-style §3.2/§3.3 headings;
  §3.5 Non-claim moved to §6; §5 packing restatement → pointer.
- Visual blocker: Table 3 converted to a raw Typst table (breaks across pages
  with repeated header; caption+table start a fresh page) after pandoc pipe
  tables proved unbreakable figures that overprinted. Fig. 3 labels moved to
  leader-line positions (no overlaps). A4 unified via papersize:a4; TOC added
  to the EN build; Table 1/2 captions verified paired in render (orphan fix by
  pagination; sticky-block attempt reverted — semantics are repeat-on-break).
  Slides: slide 10 retitled from bare «Результаты» to a conclusion; slide 8
  effect cell now numeric (32,5); slide 2/A1–A3 card heights raised (voids
  closed, no overflow — re-rendered and viewed); slide-1 groupsum non-breaking
  hyphen; A1 `ANSWER:.` double punctuation removed.

Waived with reason: title-page «Тема практики» placeholder + group line
(user personal fields — not fabricable by the agent); slide 2 stage-box width
inequality and slide-10 widow/`(free-tier)` (typographic minors, no text defect).

Post-fix gates: build_paper + audit_paper + check_slides all PASS; EN PDF 24 pp
A4, slides 13 pp, RU skeleton 4 pp. Visual re-verified by PNG inspection
(Table 3 pp.13–15, Fig. 3, Table 1, slides 2/10/A1): blocker resolved.

## Gemini-patch + RU build round (2026-12-20, instruction-writing-content-russian.md)

Executed the attached Gemini audit's 10-point patch list with its three
essential-audit overrides (verify 34/34 in-repo before writing it — done, CSV
labelled; no unverified external ERNIE/Nemotron benchmarks — none pasted, no
model specs exist in repo sources; English draft stays SSOT, SPbU reorder/trim
only in the RU build). All load-bearing numbers verified from artifacts first.

Patches applied to draft-v1.md: (1) abstention recomputed single-definition
from predictions (`audit/recompute/abstention_reconcile.py` logic extended):
prior-14 CUR 4.0 / TEMP 6.0 / SCRATCH 6.0 / FREECOT 4.0 plus remain-12
CUR 0.0 / TEMP 2.5 / SCRATCH 1.0 = pooled **n=26** (disjoint, qids now listed
in Appendix F): TEMP Δ+4.5 [+1.5,+7.5], SCRATCH Δ+3.0 [+1.0,+5.5], both unsafe
— supersedes the mixed wrapup +2.5/+2.0 (registry/START-HERE/slides synced);
(2) fresh reasoning: same-family fallback-judge disclosure + "seven winning
items not human-checked" (7/0×2 recomputed; flip sheet does not cover the
reasoning responses); (3) [Confirmed] tagging rule stated in §2 incl. the
pre-set abstention rule; (4) §2 judge-cost scope qualified; (5) Table 2
rep1 +5 (8W/3L) / rep2 +7 annotation; (6) long step-by-step row added to
Table 3; (7) 512-token encoder truncation window (§2+§6), §4-table ref fixed,
Case D added to §1 preview; (8) [TBD] already zero; remaining code leaks
(`dose0/gold_fill`, `tok_out`, `VL`, `SCRATCH` in App. E) replaced by plain
labels; (9) S→M exact decomposition inserted in §3.1 (NEM all-gold errors
10 vs 10, missing-gold failures 4→10 = full 21→15 drop; ERN 7→5, 5→10;
conditional 19/29 vs 13/23 — recomputed from fresh_v2 rep1 predictions) and
write-time collapse one-liner in §3.4 (26 parse failures + 17 truncations,
already in §6); (10) §6 mechanism paragraph split; §2 Stage×Method map and
arm-label legend were already added in the previous round.

RU build: locked `paper/ru/ru-glossary.md` (one term per concept; золото/
реплика/флип/пак-alone banned), then full Russian Typst in SPbU order
(Введение → обзор литературы → методология → результаты → анализ ошибок →
обсуждение → заключение → список литературы → приложения), condensed with
numbers identical to SSOT; main body ≈10 pp (pp. 3–11 of 13; title/TOC pp. 1–2,
appendices pp. 12–13). Russian figures regenerated (`make_figures_ru.py`,
fig1–4-ru) with glossary labels; Typst compile via `--root .` in build_paper.

Post-patch reviewer round (protocol `paper/docs/reviewer-subagents.md`):
content 0B/2M/3m, writing-en 0B/8M/8m, writing-ru 0B/6M/24m, visual 1B/4M/11m.
Integrated: EN legend table replaces prose label lists; claim headings §3.4/§3.5;
table captions ≤30w; pooled-honesty single-homed; §1 paragraph split; query
list moved to §3.5; scratchpad term unified. RU: «Золото»→«Эталонный ответ» ×4,
абстиненция→отказ от ответа, скрэтчпад→перечисление без датировки, скоуп sweep
(0 left), цель/задачи/выводы verb alignment, §6 recommendations as list, §3
judge paragraph split. Visual blocker (RU tables shifted by `table.header[...]`
without parens) fixed; EN Table 2 converted to raw Typst (caption paired,
bottom rule restored); EN Table 3 Tag column widened (inside rules);
RU captions moved above tables; slides A1 «Флипы»→«Парные смены ответа».

Waived with reason: title-page «Тема практики» (user field); RU leading set to
0.8em (Typst leading semantics ≠ line-height multiple; explicit ≤10-plan-page
instruction in the attached file takes precedence over skeleton 1.25em);
EN Fig.3 page whitespace (Table 3 pagebreak is intentional); slide stage-box/
banner minor geometry.

## Gemini RU-audit round + Russian subagent polish (2026-12-20, RU audit 1418)

Diagnosed the attached RU audit against current files (several items already
fixed by prior rounds — verified, not re-fixed): real remaining defects were
Appendix A mappings (пилотная=fresh_v1, судья=Ultra/V11=проверка — both wrong
in RU), two confirmatory results missing from RU §4.3/Table 4, oracle +13/+11
baseline absent from RU, abstention rule undefined in RU §3, false §4.1 causal
link to 512-token truncation (and §6 ref to a §3 fact that was not there),
отказ-collision («агенты отказываются», «метки отказов»), Table 2 map rows
(извлечение collision, 26-pool scope, missing oracle row), LongMemEval taxonomy
(6 types), §7 conclusion overclaim on order. All fixed; EN softened to
"pre-planned at the presentation stage" (fresh cell) in both languages and
`numbers.json` abstention cell updated to reconciled-26 (Δ+4.5/+3.0) via
gen_numbers preservation block. Typst: tables wrapped in
`#figure(kind: table)` with `@tab/@fig` refs, sticky headings, supplements
«Таблица»/«Рисунок», semicolon intervals, `#let bt` deleted; formatting
specification persisted as `paper/ru/ru-formatting-spec.md`.

Final Russian subagent reviews: writing-ru 0B/1M/5m and formatting-ru 0B/2M/3m,
integrated (voice fix объясняться усечением; §4.5 false ref removed + variants
defined in place; цель/задачи/выводы alignment; RU figure fonts enlarged to
~8pt at print size with comma decimals and Fig.4 segment counts; table cells
un-justified; title topic balanced on two lines). Post-fix: full rebuild,
audit_paper + check_slides PASS, PNG-verified (RU Tables 1–4 paired captions
above, RU Fig. 1 labels/zeros/commas, EN Fig. 1 + Table 2 sharing a page).
EN 24 pp, RU 16 pp (main pp. 3–14 with skeleton spacing, per user acceptance
of slightly longer), slides 13 pp; [TBD = 0 everywhere.

## Layout-crash round (2026-12-20, user visual audit of report-ru.pdf)

User-flagged print defects verified by PNG inspection and fixed:
- Figures RU regenerated (`make_figures_ru.py`): Fig. 2 legend moved below
  axes (was colliding with title/bars) + ylim 56 + short xtick labels;
  Fig. 4 widened layout with figure-level legend below both panels, wrapped
  titles («длине истории» instead of «настройке»), segment counts incl. the
  thin green "1"; Fig. 3 xlabel shortened («Учтённые вызовы…»), plain ticks
  2/5/10/20/40, extraction labels right of dots; Fig. 1 comma decimals +
  pad_inches. EN Fig. 1 got the same value annotations in make_figures.py.
- Leading corrected honestly: body `leading: 0.72em` (≈19 pt baseline ≈1.35×),
  tables `0.45em` at 9 pt with duplicate `#show table` removed; spec doc
  (`ru-formatting-spec.md`) updated to match (1.25em ≈2.25× was the bug).
  RU: 13 pp total, main body pp. 3–11 (≤10 pp) with proper density.
- Cover hierarchy: 14 pt bold title, gap before «Отчёт о прохождении»,
  supervisor block right-aligned, city/year pinned with `#v(1fr)`.
- Tables: Table 2 oracle row factual fix (oracle/slim controls are on
  Разработки, not Контрольная); Table 4 gained a Статус column (Подтв./Шум/
  Развед./Небезопасно/Проигрыш), dev-low headline +7,0 вместо «+5/+9 повторы»,
  historical row split-labelled (кор./дл. Top-5/дл. Top-10), long-step baseline
  named (34,0 против 36,5); Table 3 caption names the 35 baseline; cells
  un-justified.
- Bibliography: three @misc entries (Nye/Snell/Packer + Miller) converted to
  @article with journal + date fields — years now render in both Typst (ieee)
  and EN (citeproc) bibliographies.
- Text sweep: отказ-collision leftovers («агенты отказываются» in §4.4/Cases
  intro/Fig.4 already fixed this round; §1 «может отказать»→«дать сбой»),
  настройки→режимы длины, укороченные→сокращённые, бюджетируйте→локализуйте,
  «не читайте отказы»→«не трактуйте ошибки», §4.5 fallback sentence rewritten,
  thousands with `~` (1~200, 9~301, 10~000…), §-style refs unified, parenthetical
  refs lowercased («(рис.~2)», «(табл.~3)»).
Post-fix: full rebuild PASS (audit_paper + check_slides), PNG-verified
(RU Figs. 2–4 no overlaps/collisions, cover, Table 4 status column, bib years).
EN 24 pp, RU 13 pp, slides 13 pp; [TBD = 0 everywhere.

## Spacing/figure polish round (2026-12-20, user screenshots)

- Paragraph spacing: `par(spacing:)` raised 0.55em → 0.9em → 1.15em in two steps
  (user screenshots showed paragraphs running together); figure blocks gained
  `above/below: 0.7em`. Verified by PNG (§3 and Cases pages now show clear
  paragraph gaps; section-heading gaps unchanged). RU main body pp. 3–12.
- RU Fig. 2: legend moved below axes (above-axes placement crashed into the
  title), ylim 56, title/tick/y-label fonts reduced to proportional sizes,
  xtick labels shortened («Прямой промпт»/«Перечисление»).
- RU Fig. 4: canvas widened axes share (left margin 0.30→0.24, wspace 0.7→0.5,
  figsize 9.0in) so bars read wider; legend is one figure-level block below
  both panels (per-panel legends kept colliding with wrapped xlabels).
- RU Fig. 3: extraction labels shortened and placed right of hollow dots;
  plain integer ticks; xlabel shortened. RU Fig. 1: pad_inches + «чистый
  прирост» xlabel. All RU figs regenerated and PNG-verified; EN Fig. 1 already
  carries the same value annotations from the previous round.
- RU total 14 pp (main ≈10 pp with partial first/last pages); EN 24 pp;
  slides 13 pp; gates PASS; [TBD = 0 everywhere.

## Anki/Gemini RU-audit round (2026-12-20, two-pass audit file)

Diagnosed both audit passes against artifacts (predictions recomputed:
union61 abstention mechanism = 16 reader-abstained rows incl. 8/9 probes —
App. Г wording corrected; expansion config = ERN direct Top-10 base ×2/×4
37→38→37; exact ledger by family count 931/409 with counting rule stated in
EN+RU+numbers.json). Applied: Abstract and Conclusion rewritten (semantic
inversions fixed: долговременная, «на практике», «снижает надёжность отказов»,
judge caveat phrased correctly); §1 restructured (problem → цель → задачи list
→ scope, narrowed matched-control claim); §2 rewritten with formal problem
statement, 6 LongMemEval types, RAG order corrected («генерация, дополненная
поиском»), Cuconasu nuance fixed (random distractors can help; topical hurt);
§3 config paragraph (decoding, RRF pool construction, 512 truncation, second
reader ID), abstention safety rule defined, W/L defined, six-cell enumeration
added in §4.3; §4.1 rewritten with verified S→M decomposition; §4.2 oracle
+13/+11 restored; confirmatory scratch-vs-brief and stronger-reader results
restored to §4.3/Table 4; Fig. 3 denominator trap fixed (listing n=30 hollow
point 23/30 added in EN+RU, ylim 82); Fig. 4 distinct panel-(б) palette +
standardized labels; Table 4 Статус column with footnote for backup judge;
bibliography years via @article+date (misc entries converted in refs.bib).
Final independent reviews: writing-ru 0B/1M/10m and formatting-ru 0B/0M/2m —
all integrated (свидетельства→опорные фрагменты sweep, R4 genitive-chain
breaks, «выигрышные пункты»→«вопросы, давшие прирост, мы вручную не проверяли»,
§4.4 recount split, потолки→верхняя граница, «направленно»→«по знаку эффекта»,
Table 4 short last cell, refs unified to @tab/@fig forms). Post-fix: full
rebuild PASS (audit_paper + check_slides), PNG-verified (RU Tables 1–4,
Figs. 1–4 incl. Fig3 listing-subset point and Fig4 legends, cover, bib years).
EN 24 pp, RU 15 pp (main body pp. 3–12 ≈10 pp), slides 13 pp; [TBD = 0 everywhere.

Post-fix verification: build_paper + audit_paper + check_slides all PASS;
PNG re-inspection (EN Tables 2–3, RU Tables 1–4 incl. caption-above, RU Fig. 2,
RU §4.3): blocker resolved, no overprint. EN 25 pp, RU 13 pp, slides 13 pp;
[TBD = 0 in all outputs.

## User visual-feedback round (2026-12-20, pasted Fig. 1 screenshot)

- Fig. 1 "incomplete" panel (b): single-session-type nets are genuinely 0
  (no bar drawn) — data correct, presentation fixed: both `make_figures.py`
  and `make_figures_ru.py` now annotate bar-end values (panel a: % shares;
  panel b: +7/+3/+3/0/0/0 with explicit zeros) and wrap axis labels to two
  lines (EN+RU). Re-render verified.
- EN pagination: Fig. 1 stood alone on a page because Table 2 sat in a
  `block(breakable: false)` that moved wholly to the next page. Block now
  breakable: Fig. 1, its caption, Table 2 caption and first rows share the
  page; the table breaks across pages with repeated header (p. 8 → 9).
- RU spacing restored to skeleton values (leading 1.25em, spacing 0.65em,
  skeleton heading spacing, figures 82% width) per user feedback that the
  ≤10-page trim looked rushed; user accepted a slightly longer document.
  RU total 15 pp, main body pp. 3–13. Gates all PASS after rebuild.

## Ship-fix round (2026-12-20, user verdict ~9.0/10 with 4 must-fixes)

All four must-fix items applied and PNG/text-verified: (1) §3 judge validation
now reads «независимой слепой проверкой (автоматический оценщик)» — the 48/50
V11 check was a blind LLM subagent, human labelling was only the 34/34 flips;
(2) Fig. 3 RU title shortened («Стоимость и точность (границы учёта не
суммируются)») + pad_inches 0.1 in make_figures_ru save (also unclips Figs. 1/4
closing parens); (3) Приложение А subject restored («коды репозитория
приведены исключительно в данном приложении»); (4) broken case endings from
@fig3 refs fixed («на рисунке~3», «к рисунку~3»). Micro-polish also applied:
Table 4 status «Подтв. (ист., дл.)», CI column widened 1.1→1.25fr (Контраст
2.2→2.05fr), Extraction B cell «535 вызовов» restored for symmetry, §6 stray
dash removed («не подтверждает их использование»), spec typo
«меджзаголовочных»→«межзаголовочных» + Статус-column rule documented.
Post-fix: full rebuild PASS (audit_paper + check_slides), text-layer verified
(blind-check phrase present, manual-label phrase gone, refs render «Рисунок 3»
with correct case), Fig. 3 title fully in frame. EN 24 pp, RU 15 pp.
