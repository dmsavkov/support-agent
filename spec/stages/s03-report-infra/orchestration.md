# orchestration — sNN-report-infra

## Conclusion
One main executor builds everything. One auditor (`audit-report-quality`, read-only, fresh context) checks **three dimensions in one pass**: (A) numbers and stats, (B) report quality and readability incl. the comprehension check, (C) code and architecture conformance. Loop: executor thinks it is done → runs the auditor → waits → processes issues → fixes → starts a **fresh** auditor → repeat until **TRUSTWORTHY**. Cap: **4 rounds**, then the human decides. No API calls anywhere in this stage.

Goal, Vision, visual rules, invariants, expected values: [`brief.md`](brief.md). Do not copy them here.

## Agent graph
```
0. open        executor  create stage folder; create .cursor/agents/audit-report-quality.md (Appendix A); planted-bug test (below)
1. accounting  executor  usage capture, calls.jsonl, manifest fields, replay mode   → tests I3 I4 I10
2. stats       executor  analysis/stats.py + verdict rules                           → test I5
3. design      executor  plot_style.py, report.css, template on FIXTURE runs only
                          loop: render → open in browser → screenshots → self-check §6 → fix
                          produce 2–3 variants → Dmitry picks → freeze (approval commit + asset hashes in fix_plan.md)
4. wire        executor  registry, report CLI on real runs (s02 pins), Makefile      → I1 I2 I6 I7 I8 I9 I11 I13
5. self-check  executor  make test; make report (single, compare, group); make screens; look at every screenshot
6. audit loop  (below)
7. close       done test (brief.md#done-test)
```

### Audit loop
```
round = 1
while round <= 4:
    executor: freeze snapshot (commit sha, report ids, screens/ dir); regenerate screens
    executor: start FRESH audit-report-quality with the handoff below; wait
    executor: save report verbatim → audits/<YYYY-MM-DD>-audit-report-quality-r<round>.md (+ sha256 line on top)
    executor: per issue CONFIRMED / REFUTED in fix_plan.md with evidence
    if verdict == TRUSTWORTHY and no open BLOCKING/MAJOR: break → close
    if a BLOCKING issue is REFUTED: stop → human
    executor: fix CONFIRMED issues; rerun make test + screens; round += 1
round > 4 → stop → human (attach all round reports)
```
Rules:
- Never reuse an auditor across rounds. A fresh one has no memory of earlier rounds and does not read earlier audits until its own view is formed (base principle 3).
- The executor fixes design-system issues only with Dmitry's approval after freeze (I13). Data/stat/code issues: fix directly, log in `fix_plan.md`.
- A template change after freeze → new approval commit → rerun the round.
- Human is called on: REFUTED blocking issue, stop trigger from brief, round cap, any design change after freeze, SPEC-CHANGE.

### Before trusting the auditor (planted-bug test, once at step 0)
On fixture runs plant three bugs in a throwaway branch: (1) bootstrap CI computed on wrong axis (CI too narrow), (2) one arch gets a different colour in the Pareto plot than in the per-type plot, (3) TL;DR says `SIGNIFICANT` for p=0.2. The auditor must report all three, with evidence, as BLOCKING/MAJOR. Save as `audits/<date>-planted-bug-test.md`. If it misses one, fix Appendix A first.

## Subagents

### audit-report-quality
- **Agent file:** `.cursor/agents/audit-report-quality.md` (generic extension of `audit-base`; text in Appendix A). Spec-specific knowledge stays here.
- **Trigger:** executor believes step 5 is done; then once per round of the audit loop. Also after any post-freeze design change.
- **Decision it feeds:** "may this report infra be used to compare configs inside the self-improving loop?"
- **Inventory:**
  - Stage: `spec/stages/<sNN-report-infra>/brief.md` (read first, esp. ★ VISION, §6 visual rules, invariants), `plan.md`, `fix_plan.md` (read last), this file.
  - Project: `spec/ARCHITECTURE.md`, `spec/EXPERIMENTS.md` (last).
  - Rendered reports: `analysis/reports/<report_id>/index.html` for one `--run`, one `--compare`, one `--group` report (ids in handoff).
  - Screenshots: `analysis/reports/<report_id>/screens/` — `full_1366x768.png`, `full_1920x1080.png`, `tldr_fold_1366x768.png`, `sec_<n>.png`, `plot_<name>.png`, `*_dark.png`. Produced by `make screens` (headless browser).
  - Report data: `analysis/reports/<report_id>/data.json`.
  - Code: `analysis/{registry,stats,plot_style,plots,plot_lint,report}.py`, `analysis/report_assets/{report.css,template.html,toggle.js,CHANGELOG.md}`, changes in `lme/llm.py`, `lme/runner.py`, `lme/metrics.py`, `Makefile`.
  - Tests: `tests/test_stats.py`, `tests/test_report.py`, `tests/test_plot_lint.py`, fixtures `tests/fixtures/runs/`; latest `make test` output `analysis/reports/_test/<stamp>.txt`.
  - Raw runs: pin file `results/lme/gate_s02.json` (or the newest pin file), run folders `results/lme/<arch>/<run_id>/{manifest.json,metrics.json,predictions.jsonl,calls.jsonl,config.yaml}`.
  - Registry: `results/lme/registry.jsonl` (derived; check it rebuilds).
  - Cache: `cache/llm/<setting>/<role>/*.json` (usage field present?); `cache/budget_day.json` (must be unchanged by this stage).
  - Design approval: approval commit + asset hashes in `fix_plan.md`.
  - Raw writers: runner writes run folders and `calls.jsonl`; `analysis/report.py` writes reports and `data.json`; `make screens` writes `screens/`; nothing else writes in these paths.
- **Check against:**
  - (A) Numbers: recompute accuracy, CIs, McNemar p, MDE, Holm, verdict tags for ≥3 arch pairs from `predictions.jsonl` with an independent minimal script; equality with `data.json` and the HTML; token sums vs `calls.jsonl`; `real_calls` vs `calls.jsonl`; existing `metrics.json` accuracy (stop trigger); I8/I9 (no cross-judge/split comparison, no fake/proxy in sections 1–8).
  - (B) Quality: Vision 4 questions (comprehension, below); §6 rules 1–22 on screenshots and in the browser; contrast pairs in the brief; section order; cards only failures + fixed/broken.
  - (C) Conformance: brief architecture (layout, schema fields, CLI); `analysis/*` imports no `lme.llm`/`openai`; registry derived and rebuildable; replay miss raises; I1 by regenerating to a temp dir and `cmp`; I13 asset hashes vs approval.
- **Rules / overrides (order matters):**
  1. Load brief + this section. Then, **before opening `data.json`, the HTML source, code or runs**, do the **comprehension check** using only the screenshots (and the page in the browser, no devtools/source). Write answers to the 4 Vision questions per report: which config wins (or none), significant? (tag + Δ + CI), cost (tokens/q, calls/q, frontier?), where it fails (top type + top failure class). Note time-to-answer and any uncertainty. Record these answers in the report **before** step 2.
  2. Then open `data.json` and compare. Any wrong or uncertain answer = I12 fail = BLOCKING (MAJOR if only uncertain).
  3. Then dimensions A and C per base method (raw before summary).
  4. Open the HTML in the browser yourself; do not trust screenshots alone for interactivity (collapse, nav, dark toggle).
  5. No API calls. Read-only. Running `make test`/report generation into a temp dir is allowed (writes only to `/tmp`).
- **Connections:** final message → executor saves verbatim to `audits/<YYYY-MM-DD>-audit-report-quality-r<round>.md` with `sha256:` line → CONFIRMED/REFUTED in `fix_plan.md` → fixes → fresh auditor. REFUTED blocking → human.
- **Why:** the executor reads its own source and believes it. Stats bugs, colour drift and overclaiming TL;DRs are invisible from the inside. A fresh reader with screenshots only is the closest proxy for Dmitry's 2 minutes.

## Handoff template
```
Agent: audit-report-quality
Stage: spec/stages/<sNN-report-infra>/
Inventory: orchestration.md#audit-report-quality
Decision it feeds: may this report infra be used to compare configs inside the self-improving loop?
Scope: reports <run_report_id>, <compare_report_id>, <group_report_id>
Snapshot: commit <sha>; pin file <path>; screens dirs <paths>; design approval commit <sha>
Round: r<n> of 4
```
Pointers only. No hypotheses, no summaries, no list of what was fixed.

## Mechanics
- Subagents start clean and see only the handoff. `readonly: true`: the auditor returns the report as its final message; the executor saves it verbatim and adds `sha256: <hash>` on top.
- Agent files flat under `.cursor/agents/`; extensions reference `.cursor/agents/audit-base.md` by repo-root path (per s02 orchestration). If agents still live in `.cursor/agents/audit/`, put the new file next to `audit-base.md` and use the matching relative path.
- `model: inherit`. If model choice is available, pin a different model from the executor for the auditor and record it in each saved report.
- Browser: both executor and auditor use Cursor's browser to open `file://…/index.html` and the plot SVGs. Screenshots are evidence; cite file names.

## Audits folder
`spec/stages/<sNN-report-infra>/audits/`: `<YYYY-MM-DD>-audit-report-quality-r<n>.md`, `<YYYY-MM-DD>-planted-bug-test.md`.

---

## Appendix A — `.cursor/agents/audit-report-quality.md` (generic; create at step 0)

Why a file and not handoff-only: visual-report knowledge recurs across projects (this infra, tracker reports, guides). Spec rule: recurring domain knowledge → extension; project paths/metrics → orchestration. The file below has no project context.

```markdown
---
name: audit-report-quality
description: Read-only audit of a generated analytical report (HTML + plots) on three dimensions at once - numbers/statistics correctness, readability for the decision-maker (incl. a screenshot-only comprehension check), and code/architecture conformance of the generator. Use when a report generator or template is finished or changed. Needs a handoff with a stage path and an inventory section in orchestration.md.
model: inherit
readonly: true
is_background: false
---

# Audit: report quality

Follow `.cursor/agents/audit-base.md` fully - inputs, stop conditions, principles, method, severity, report contract. For numbers and statistics also apply the catalogue of `.cursor/agents/audit-experiment-results.md` (items 5, 6, 9, 13, 16, 17, 18). Nothing here changes the method or the report format. If either file is unreadable, stop and say so.

## Standing purpose
**Can the decision-maker read the correct conclusion from this report in about 2 minutes, and are the numbers behind it right?** A beautiful report with a wrong number fails. A correct report that leads a reader to the wrong conclusion also fails.

## Order of work (overrides base load order 4)
1. Brief + inventory section.
2. **Comprehension check, screenshots/browser view only.** Do not open report data, HTML source, code or runs yet. Answer the brief's key questions for each report; note uncertainty and roughly how long each took. Write the answers down now.
3. Open the report data; compare with your answers. Wrong = BLOCKING; uncertain or > ~2 min = MAJOR.
4. Numbers: recompute headline numbers from raw per-item outputs with an independent minimal script.
5. Visual and page rules from the brief, on screenshots **and** in the browser.
6. Generator code and architecture against the brief.

## What healthy looks like
- Verdict first, generated by stated rules; wording matches the stats ("inconclusive" when it is).
- Every estimate has uncertainty and n; every comparison is paired and like-for-like.
- Cost sits next to accuracy.
- Same entity = same colour and position in every plot; same quantity = same number format everywhere.
- Diff between two reports from different data = data only.
- Nothing needs a source read to be understood.

## Failure-mode catalogue (Signature · Check · Severity)
1. **Overclaiming headline** · "winner/better" without significance, or a tag inconsistent with p/Δ/MDE · recompute verdict from rules · BLOCKING.
2. **Wrong uncertainty** · CI too narrow/wide, bootstrap over wrong unit, unpaired test on paired data · recompute on raw · BLOCKING.
3. **Number mismatch** · HTML ≠ data file ≠ raw recompute · diff three sources · BLOCKING.
4. **Silent denominator change** · n differs between table and plot; errors dropped · reconcile n per arm · BLOCKING if arms differ.
5. **Truncated/misleading axis** · accuracy axis not from 0 without a marked break; linear axis crushing points · inspect screenshot ticks · MAJOR.
6. **Missing units, labels, n** · any axis without unit; plot without n · screenshot · MAJOR.
7. **Colour drift** · same series, different colours across plots · compare screenshots side by side · MAJOR.
8. **Unreadable plot** · overlapping labels, > ~8 series, legend over data, tiny fonts · screenshot at stated widths · MAJOR.
9. **Buried verdict** · verdict not visible without scrolling at the stated viewport · fold screenshot · MAJOR.
10. **Bloat** · hundreds of open cards; page many screens long · scroll count with cards closed · MINOR–MAJOR.
11. **Inconsistent formatting** · mixed decimals/percent/units for one quantity · scan tables · MINOR.
12. **Unsorted / unexplained tables** · no stated sort key; baseline not marked · MINOR.
13. **Accessibility** · red/green only; low contrast; dark mode unreadable · screenshot both themes · MINOR–MAJOR.
14. **Non-determinism** · two generations differ (timestamps, ids, SVG hashes, dict order) · regenerate to temp dir, cmp · MAJOR.
15. **Hidden network / external assets** · CDN fonts/scripts, API imports in generator · grep + offline load · BLOCKING if API calls.
16. **Stand-ins in claims** · fake/proxy/replayed runs inside headline tables without tags · cross-check run modes · BLOCKING.
17. **Template drift** · design assets changed without logged approval · hash vs approval · MAJOR.
18. **Interactivity broken** · collapse, nav anchors, theme toggle do not work · click in browser · MINOR.

## Extension-specific report additions
In the Verdict paragraph also state: the comprehension answers vs truth per report (pass/fail per question), which visual rules failed (by number), and which invariants you verified yourself. Cite screenshots by file name.
```
