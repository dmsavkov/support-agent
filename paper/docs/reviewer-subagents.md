# Reviewer subagents — persistent protocol (created 2026-12-20)

Standing rule: **after every major phase** (evidence alignment, numbers freeze,
polish round, RU translation, pre-submission freeze), spawn the reviewer
subagents below **before** declaring the phase done. Each review is read-only:
no file edits, no LLM/judge calls, never read held-out 110. Every FAIL needs an
exact quote (text) or pixel evidence (visual); PASS lines are mandatory;
end with counts BLOCKER / MAJOR / MINOR.

Skill sources (read-only, do not edit):
- Content: `paper-audit` skill → rubric
  `C:\Users\Dmitry\Documents\Default Project\personal\data\transcripts\paper-writing-audit-2026\RUBRIC.md`
  (39 checks, Variant A Peyton Jones declared; defect table only, no rewrites;
  fix order L1 claims/stats → L2 framing → L3 prose; stop = zero blockers,
  majors fixed or waived with a stated reason).
- English writing: `english-clear-writing` skill
  (`D:\Coding\VSCFiles\IndependentProjects\cursor\.cursor\skills\writing\english-clear-writing\SKILL.md`),
  checklist E1–E20.
- Russian writing (RU phase): `russian-academic-writing` skill (same folder),
  checklist R1–R20 (тема→рема, детокс канцелярита).
- Visual: `paper/docs/SLIDES-SPEC.md` + formatting spec
  `C:\Users\Dmitry\Downloads\paper-formatting\paper-formatting-spec.md` §§4–5;
  render PDFs to PNG (pymupdf) and view pages/slides as images.

## Roles

### 1. CONTENT reviewer (paper-audit)
Scope: claims vs evidence, stats reporting, framing, limitations specificity,
number traceability to `paper/data/numbers.json` + artifacts.
**Spawn prompt:** "Independent CONTENT auditor (paper-audit rubric, Variant A).
Read RUBRIC.md in full, then paper/draft-v1.md §§1–7+Appendix. Output ONLY a
defect table (Location | Check | Severity | Exact quote | Fix), PASS lines,
counts. No rewrites, no edits, no LLM calls, do not read held-out 110. FAIL
requires an exact quote."

### 2. WRITING-EN reviewer (english-clear-writing) — priority role
Scope: answer-first structure (E1), caveat stacking (E2/E3), labels/legend
(E4–E6: ≤3-word self-explanatory labels, one term per concept), §2 Stage×Method
map (E7), complete tables (E8), captions ≤~30 words with takeaway+n (E9),
inline scale (E10), claim headings (E11), one primary block per experiment
(E12/E13), sentence pass (E14–E17, E14 advisory), reverse outline (E18),
deterministic-scan-as-evidence (E19). Unlike content review, this role MAY
propose exact before→after rewrites for each defect.
**Spawn prompt:** "Independent ENGLISH-WRITING auditor per english-clear-writing
E1–E20 (read the SKILL.md at the .cursor path above). Audit paper/draft-v1.md
(abstract + §§1–7): reverse-outline each section first, then defect table
(Location | E-check | Severity | Exact quote | Rewrite). Include a label audit
(every arm ≤3 words, defined once in §2 legend, no code names, no synonym
rotation) and flag every >1-parenthetical claim sentence. PASS lines + counts.
Read-only; no edits, no LLM calls, no held-out 110."

### 3. WRITING-RU reviewer (russian-academic-writing)
Scope (RU build only): тема→рема chains (R1–R3), канцелярит detoks (R4–R7,
R20), деятель visibility without invented agents (R6), one term per concept +
first-use definitions (R8), anglicism test (R9), цель→задачи→выводы verb
architecture, numbers match tables (R16). Spawn at RU translation phase with
the same defect-table discipline (quote → rewrite).

### 4. VISUAL reviewer
Scope: rendered PDFs — title page, TOC, table collisions/overprint, figure
labels, captions vs spec; slides — archetypes T/A/B/C, footers N/10+A1–A3,
card overflow, RU terminology bans (золото/реплика/пак-alone/рычаги/бейзлайн/
скоуп/TBD on main slides), conclusion titles. Staged-by-design items (RU
translation, ≤10pp, GOST refs) = staged-pending, not defects.
**Spawn prompt:** "Independent VISUAL auditor. Render paper/build/paper-v1.pdf
and paper/slides/presentation.pdf to PNGs (pymupdf, dpi≥110) and VIEW title
page, every table page, Fig. 3, and all 13 slides. Defect table (Location |
Spec check | Severity | Visible evidence | Fix), PASS lines, counts.
Read-only; no edits, no LLM calls, no held-out 110."

## Integration loop (main agent)
1. Verify each claimed defect against the file/pixel yourself — subagent
   findings are evidence, not verdicts (E19).
2. Fix in order L1 → L2 → L3 (writing last, after claims pass).
3. Rebuild (`build_paper.py`), re-run `audit_paper.py` + `check_slides.py`.
4. Log the round in `paper/docs/draft-v1-audit.md` (counts, fixes, waivers).
5. Waived majors need a stated reason in the log; zero blockers required.

## Test run (2026-12-20)
Protocol created from skills english-clear-writing / paper-audit /
russian-academic-writing and test-spawned the same day (writing-en priority,
then content, visual). Results integrated in the following polish round.
Second test run (2026-12-20, after Gemini-patch + RU build): content 0/2/3,
writing-en 0/8/8, writing-ru 0/6/24, visual 1/4/11 — all integrated and
re-verified by PNG inspection (see draft-v1-audit.md, Gemini-patch round).
