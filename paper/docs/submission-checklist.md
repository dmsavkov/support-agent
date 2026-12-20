# Submission checklist — SPbU practice report (spec 2026-12-18, RPD 081502)

Source spec: `paper-formatting-spec.md` (Downloads/paper-formatting). Status at
2026-12-18 (enhancement/spec rounds). Uploads (Drive folder `SavkovDV`, verify exact
fall prefix in course chat): `SavkovDV-yop-2026fall-report.pdf`,
`SavkovDV-yop-2026fall-review.pdf` (signed supervisor review — missing review/report
by зачёт = automatic F), `SavkovDV-yop-2026fall-presentation.pdf`.

## Report (Typst, Russian final; English SSOT until freeze)

- [x] Typst engine installed (0.15.1 via winget); interim English PDF builds
      (`paper/build/paper-v1.pdf` via `paper/scripts/build_paper.py`).
- [x] RU glossary locked (`paper/ru-glossary.md`, Phase B).
- [x] RU Typst skeleton with .docx title page + spec margins/structure
      (`paper/ru/report-ru.typ`, compiles as smoke test; fonts PT Serif/Liberation
      Serif absent locally → Times New Roman fallback, warnings only).
- [ ] Phase A freeze: plug in fixed gold_fill/dose0–10, official P4 (+high rep2),
      23-question abstention pool. **Zero `[TBD]` in submitted PDF** (spec §4) —
      interim EN PDF now has 0 occurrences (2026-12-20): unrun full-curve cells are stated as not run, not placeholders.
- [ ] Phase C: one-shot Russian translation into `report-ru.typ` (numbers from
      `paper/data/numbers.json` 1-to-1; figures regenerated with RU labels;
      GOST numeric bibliography from `paper/refs.bib`); freeze English draft after.
- [ ] Length check at RU build: ≤10 pp main body target (11–12 acceptable if dense);
      trim Intro/Results/Discussion repetition before shrinking fonts.
      **User decision 2026-12-18:** longer is acceptable if signal-dense — interim EN
      main body is ~16 pp at 21 pp total, judged signal-dense (tables/figures/cases are
      load-bearing, not padding); RU Phase C still condenses toward ≤10+2 (split Table 3,
      move prompt definitions to appendix) and revisits length at freeze.
- [x] Title page: EN interim PDF now opens with the exact SPbU title page (merged
      `paper/titlepage.typ`); RU skeleton carries it inline with corrected numbering
      (title unnumbered, body numbered from 2 via two-stage `#set page`).
- [ ] Confirm supervisor exact title/degree on title page before final render
      (spec §1: ст. преподаватель кафедры информатики Ю. А. Андреев).
- [x] Human paired-flip judge checks done (#56): 34/34 agreement with the judge, no arm
      bias (17 blinded pairs in `paper/data/judge-flip-sheet.csv`; κ=1.0 on flips by
      construction — all agree). Prevalence sample still open (optional, §3 limitation).
- [x] References verified (17 entries, independent verifier PASS after corrections;
      registry in `paper/data/citations-registry.csv`).

## Presentation (16:9 Typst deck, 9 + 3 backup)

- [x] Deck built and compiles (`paper/slides/presentation.typ` → `presentation.pdf`):
      conclusion-driven titles, Fig.1/2/3 heroes, compact reader-lever table on slide 8,
      results-mirror slide 9 stays for Q&A (no thanks slide), backups A1 judge /
      A2 case / A3 statistics. Dose slide (7) states slim points ready, full curve not run — synced 2026-12-20.
      Russian pass done 2026-12-18 (glossary-locked terms, decimal commas); decisions,
      slide-by-slide talk track, and Q&A stubs persisted in `docs/presentation-plan.md`.
      Known deviation: figure labels still English until Phase-C RU figure regeneration.
- [ ] Timed run-through (3–5 min talk); cut text not spoken.
- [ ] Slide 1 metadata matches report title page (program/faculty/advisor).

## Repository hygiene (spec §6, one pass before tagging)

- [x] Root `README.md` paper section (summary, Paper→Repo map pointer, 0-call rebuild
      commands, held-out note) — added 2026-12-18 above the historical stage docs.
- [x] `.gitignore` checked: secrets/.env/caches/data ignored; `paper/build/` covered
      by the `build/` pattern (generated outputs untracked by design). **Bug fixed
      2026-12-18:** root `data/` pattern also ignored `paper/data/` (numbers SSOT) —
      negation `!paper/data/**` added and verified with `git check-ignore`.
- [x] Official `repo-checklist` (spbu-se/practice-templates, cloned/read 2026-12-18)
      applied: root `LICENSE` is MIT ✓; third-party licences compatible (benchmark MIT,
      §3) ✓; secrets scan — tracked files contain no credentials (`.env.example` only;
      `judge-*.key.json` are label artifacts, not API keys) ✓; README summary/usage/build
      ✓ (paper section prepended); CI: `paper-ci` workflow added 2026-12-18 (audit scripts + pack tests, badge in README) ✓;
      lint config/badges/About topics — waived/user GitHub-settings action, noted here.
- [x] `python paper/scripts/audit_paper.py` PASS; `python audit/recompute/minimal_gates.py` PASS.
- [x] Zero `[TBD]` audit gate on interim EN PDF — PASS 2026-12-20; keep zero in the RU final at translation freeze.
- [ ] Tag submission commit `v1.0-paper` (user commit decision; link in report + slide 9).
- [ ] Signed supervisor review (`Шаблон_отзыв…docx`) obtained; upload all 3 PDFs to Drive `SavkovDV`.
