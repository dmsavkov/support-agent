# orchestration — s03-report-infra

## Conclusion
One main executor builds everything. One auditor, the existing `.cursor/agents/audit/audit-base.md`, checks **three dimensions in one pass**: (A) numbers and stats, (B) report quality and readability, including the comprehension check, (C) code and architecture conformance. The stage-specific context is this file. No new agent file unless the planted-bug test misses a bug.

Loop: executor thinks it is done → starts a fresh `audit-base` with the handoff → waits → processes issues → fixes → starts another fresh auditor → repeat until **TRUSTWORTHY**. Cap: **4 rounds**, then the human decides. No API calls anywhere in this stage.

Goal, Vision, visual rules, invariants, expected values: [`brief.md`](brief.md). Do not copy them here.

## Agent graph
```
0. open        executor  stage folder, plan.md. Do not create an agent file.
1. accounting  executor  usage capture, calls.jsonl, manifest fields, replay,
                          judge temperature=0, offline estimate path          → I3 I4 I10
2. stats       executor  analysis/stats.py + verdict rules + label-notes excl → I5 I14
3. design      executor  plot_style.py, report.css, template on FIXTURE runs only
                          loop: render → open in Cursor browser → screenshots → self-check §6 → fix
                          produce 2–3 variants → Dmitry picks → freeze (approval commit + asset hashes in fix_plan.md)
4. wire        executor  registry, report CLI, baseline override, plot_lint   → I1 I2 I6 I7 I8 I9 I11 I13 I15
5. self-check  executor  pytest; report (single, compare, group, --baseline A01);
                          open HTML in Cursor browser; save screens/; look at every shot
5b. plant      executor  planted-bug test (below), on a throwaway branch, before round 1
6. audit loop  (below)
7. close       done test (brief.md#done-test)
```
The planted-bug test cannot run at step 0: the three bugs live in the generator. It runs once, after step 5, before the first audit round.

### Audit loop
```
round = 1
while round <= 4:
    executor: freeze snapshot (commit sha, report ids, screens/ dir); regenerate screens in Cursor browser
    executor: start a FRESH audit-base with the handoff below; wait
    executor: save the report verbatim → audits/<YYYY-MM-DD>-audit-base-r<round>.md (+ sha256 line on top)
    executor: per issue CONFIRMED / REFUTED in fix_plan.md with evidence
    if verdict == TRUSTWORTHY and no open BLOCKING/MAJOR: break → close
    if a BLOCKING issue is REFUTED: stop → human
    executor: fix CONFIRMED issues; rerun pytest + screens; round += 1
round > 4 → stop → human (attach all round reports)
```
Rules:
- Never reuse an auditor across rounds. A fresh one has no memory of earlier rounds and does not read earlier audits until its own view is formed (base principle 3).
- The executor fixes design-system issues only with Dmitry's approval after freeze (I13). Data, stat, and code issues: fix directly, log in `fix_plan.md`.
- A template change after freeze → new approval commit → rerun the round.
- Human is called on: REFUTED blocking issue, stop trigger from the brief, round cap, any design change after freeze, SPEC-CHANGE.
- If Cursor-browser screenshots prove too inconsistent across rounds, the executor may add optional Playwright `scripts/shoot_report.py` and log that in `fix_plan.md`. Do not add it by default.

### Before trusting the auditor (once, step 5b)
On fixture runs, plant three bugs on a throwaway branch: (1) bootstrap CI computed on the wrong axis (CI too narrow), (2) one arch gets a different colour in the Pareto plot than in the per-type plot, (3) TL;DR says `SIGNIFICANT` for p=0.2. Hand the branch to `audit-base` with the same handoff shape. It must report all three, with evidence, as BLOCKING or MAJOR. Save as `audits/<YYYY-MM-DD>-planted-bug-test.md`. If it misses one, stop and create `.cursor/agents/audit/audit-report-quality.md` (that repo is the `.cursor` submodule) containing the catalogue below, then rerun the test. Do not create that file before the test fails.

## Subagents

### audit-base
- **Agent file:** `.cursor/agents/audit/audit-base.md`. Follow it fully, including the report contract. The rules in this section override base load order step 4 and principle 2 for this audit only: screenshots and the rendered page come before `data.json`, HTML source, code, and run folders. That order is the comprehension check. It is binding.
- **Also apply,** after the comprehension check, items 5, 6, 9, 13, 16, 17, 18 of `.cursor/agents/audit/audit-experiment-results.md`.
- **Trigger:** executor believes step 5 is done; then once per audit round. Also after any post-freeze design change. Once before that, for the planted-bug test.
- **Decision it feeds:** "may this report infra be used to compare configs inside the self-improving loop?"
- **Standing purpose:** can the decision-maker read the correct conclusion from this report in about 2 minutes, and are the numbers behind it right? A beautiful report with a wrong number fails. A correct report that leads a reader to the wrong conclusion also fails.
- **Inventory:**
  - Stage: `spec/stages/s03-report-infra/brief.md` (read first: ★ VISION, §6, invariants), `plan.md`, `fix_plan.md` (read last), this file.
  - Project: `spec/ARCHITECTURE.md`, `spec/EXPERIMENTS.md` (last).
  - Rendered reports: `analysis/reports/<report_id>/index.html` for one `--run`, one `--compare`, one `--group` (default baseline), and one `--group … --baseline A01` report (ids in the handoff). These directories are gitignored. Regenerate them; do not expect them in git.
  - Screenshots: `analysis/reports/<report_id>/screens/` — `full_1366x768.png`, `full_1920x1080.png`, `tldr_fold_1366x768.png`, `sec_<n>.png`, `plot_<name>.png`, `*_dark.png`. Produced by the executor/auditor in Cursor's browser. Optional later: Playwright.
  - Report data: `analysis/reports/<report_id>/data.json`.
  - Code: `analysis/{registry,stats,plot_style,plots,plot_lint,report}.py`, `analysis/report_assets/{report.css,template.html,toggle.js,CHANGELOG.md}`, optional `analysis/groups/*.yaml`, changes in `lme/llm.py`, `lme/runner.py`, `lme/metrics.py`, `lme/config.py`, `configs/base.yaml`.
  - Tests: `tests/test_stats.py`, `tests/test_report.py`, `tests/test_plot_lint.py`, fixtures `tests/fixtures/runs/`.
  - Label notes: `sets/label_notes.json`.
  - Raw runs: `results/lme/gate_s02.json` (arch → timestamp). Run folder is `results/lme/<arch>/<timestamp>/{manifest.json,metrics.json,predictions.jsonl,calls.jsonl,config.yaml,prompts.md}`. At prep time the pin covers A01–A33 only. `calls.jsonl` is absent on those historical runs; cost must be `ESTIMATED` or "not measured", never silent 0.
  - Registry: `results/lme/registry.jsonl` (derived; check it rebuilds).
  - Cache: `cache/llm/<setting>/v2/<role>/*.json` (does `usage` exist on new entries?). `cache/budget_day.json` must be unchanged by this stage. Do not read `cache/llm/<setting>/<role>/` without `v2`.
  - Design approval: approval commit + asset hashes in `fix_plan.md`.
  - Writers: `lme/runner.py` writes run folders and `calls.jsonl`. `analysis/report.py` writes `index.html` and `data.json`. Executor/auditor write `screens/`. Nothing else writes these paths.
- **Check against:**
  - (A) Numbers: recompute accuracy, CIs, McNemar p, MDE, Holm, verdict tags for at least 3 arch pairs from `predictions.jsonl` with an independent minimal script. Equality with `data.json` and the HTML. Token sums vs `calls.jsonl` where `usage_captured` is true. Estimated tokens tagged and not used for `CHEAPER`. `real_calls` vs non-cached lines in `calls.jsonl` when present. Existing `metrics.json` accuracy (stop trigger). All-ids vs excl-label-notes accuracy. Baseline named in the TL;DR matches the CLI/group. I8, I9, I14, I15.
  - (B) Quality: the 4 Vision questions; §6 rules 1–22 on screenshots and in the browser; contrast pairs in the brief; section order; cards only for failures and fixed/broken.
  - (C) Conformance: brief layout and schemas; `analysis/*` imports no `lme.llm`, `lme.runner`, or `openai`; registry rebuilds; replay miss raises; judge call uses temperature 0; I1 by regenerating to a temp dir and `cmp`; I13 hashes vs the approval commit; no Makefile required to regenerate.
  - Failure catalogue (run each one that applies, or say why not):
    1. Overclaiming headline — "winner" or `SIGNIFICANT` without the verdict rule. BLOCKING.
    2. Wrong uncertainty — CI on the wrong axis, unpaired test on paired rows. BLOCKING.
    3. Number mismatch — HTML ≠ `data.json` ≠ raw recompute. BLOCKING.
    4. Silent denominator change — n differs across table, plot, and predictions; label-notes exclusion not shown. BLOCKING when arms differ.
    5. Truncated axis — accuracy not 0–100 and no marked break. MAJOR.
    6. Missing unit, label, or n. MAJOR.
    7. Colour drift — same arch, different colour across plots. MAJOR.
    8. Unreadable plot — overlap, more than 8 labelled series, legend on the data, font under 10 pt. MAJOR.
    9. Buried verdict — TL;DR not fully visible at 1366×768. MAJOR.
    10. Bloat — cards open by default, or a closed val40 page much longer than ~6 screens. MINOR–MAJOR.
    11. Mixed number formats for one quantity. MINOR.
    12. Unsorted table or unmarked baseline. MINOR.
    13. Red/green only, or dark theme unreadable. MINOR–MAJOR.
    14. Two generations differ. MAJOR.
    15. CDN, external font, or an API import on the report path. BLOCKING if a call can leave the machine.
    16. `fake`, or a `PROXY` run (`setting=oracle` or non-empty `proxies`), inside sections 1–8. BLOCKING.
    17. Design assets changed without a logged approval. MAJOR.
    18. Collapse, nav anchor, or theme toggle does not work. MINOR.
    19. Estimated tokens treated as measured (`CHEAPER`, untagged frontier). BLOCKING.
    20. Wrong baseline for the report (A07 when the handoff says A01, or unnamed). BLOCKING.
- **Rules / overrides (order matters):**
  1. Load the brief and this section. Then, **before opening `data.json`, the HTML source, code, or runs**, do the comprehension check from screenshots and from the page in the browser (no devtools, no view-source). For each report answer: which config wins, or none; is it significant (tag, Δ, CI); cost (tokens/q, calls/q, measured or estimated?, on the frontier?); where it fails (top type and top failure class); which baseline the TL;DR names. Note time and uncertainty. Write these answers into the report **before** step 2.
  2. Then open `data.json` and compare. A wrong answer is I12 fail = BLOCKING. Uncertain, or much more than about 2 minutes, is MAJOR.
  3. Then dimensions A and C, raw files before summaries.
  4. Open the HTML in the browser yourself. Screenshots are not enough for collapse, nav, and the dark toggle.
  5. No API calls. Read-only. `pytest` and report generation into `/tmp` are allowed.
  6. In the verdict paragraph, state comprehension pass/fail per question, which §6 rules failed by number, and which invariants you verified. Cite screenshots by file name.
- **What healthy looks like:** verdict first and produced by the rules; every estimate has uncertainty and n; cost sits next to accuracy and is tagged; one arch keeps one colour; one quantity keeps one format; a diff of two reports is data only; baseline is named.
- **Connections:** final message → executor saves it verbatim to `audits/<YYYY-MM-DD>-audit-base-r<round>.md` with a `sha256:` line → CONFIRMED/REFUTED in `fix_plan.md` → fixes → a fresh auditor. A REFUTED blocking issue goes to the human.
- **Why:** the executor reads its own source and believes it. A narrow CI, a drifting colour, and an overclaiming TL;DR are invisible from the inside. A fresh reader with screenshots only is the stand-in for Dmitry's two minutes.

## Handoff template
```
Agent: audit-base
Stage: spec/stages/s03-report-infra/
Inventory: orchestration.md#audit-base
Decision it feeds: may this report infra be used to compare configs inside the self-improving loop?
Scope: reports <run_report_id>, <compare_report_id>, <group_report_id>, <headline_baseline_A01_report_id>
Snapshot: commit <sha>; pin file results/lme/gate_s02.json; screens dirs <paths>; design approval commit <sha>
Round: r<n> of 4
```
Pointers only. No hypotheses, no summaries, no list of what was fixed. The order override and the catalogue are in the inventory section. Do not paste them into the handoff.

## Mechanics
- A subagent starts clean and sees only the handoff. `audit-base.md` is `readonly: true`. The auditor returns the report as its final message. The executor saves it verbatim and adds `sha256: <hash of the message>` at the top. The executor does not edit the report.
- Agent files live in the `.cursor` submodule at `.cursor/agents/audit/`. Extensions there say `Follow ./audit-base.md`. Do not look for `.cursor/agents/audit-base.md`; that path is not in the tree. `spec/ARCHITECTURE.md` matches the real path.
- `model: inherit`. If a model choice is available, pin a different model from the executor for the auditor and record it in each saved report.
- Browser: the executor and the auditor open `file://…/index.html` and the plot SVGs in Cursor's browser, save the named PNGs under `screens/`, and cite those file names. Looking is required. Playwright is optional, not default.
- Commands: `python -m analysis.registry`, `python -m analysis.report …`, `python -m analysis.plot_lint …`, `pytest`. No Makefile.

## Audits folder
`spec/stages/s03-report-infra/audits/`. Names: `<YYYY-MM-DD>-audit-base-r<n>.md`, `<YYYY-MM-DD>-planted-bug-test.md`.
