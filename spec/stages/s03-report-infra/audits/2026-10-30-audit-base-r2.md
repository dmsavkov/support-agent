sha256: 831c36684650cb4b195522d5421a06b6f952fcdcbc21f34586810b3693ac338c

# audit-base audit - s03-report-infra - 2026-10-30

Snapshot: commit `209f029fa02a061d3ae523ba476802606b8d06ee`; reports `s03_run_a07`, `s03_compare_a05_a07`, `s03_group_a07`, `s03_group_a01`; pin `results/lme/gate_s02.json` (sha256 `0967718ac20a8357567b98b4c1b0a6c921bdd533a3aa383facd711de44c2d80e`); design approval commit **none** (pending Dmitry). Key artifacts: `analysis/reports/s03_group_a07/data.json` (sha256 `8517c8ad1257a95c4129f5d28036f892e3e7ec1de9cde985de2e2e9b75e7cfb7`, mtime 2026-10-30 13:33:16Z); `s03_group_a01/data.json` (`3c33c48708824ca5d76834b1cf3fead3d9e44a41c6bb8d690905133b627439dc`); `s03_compare_a05_a07/data.json` (`40df1d0801e738d056d7602b88d550febe8569cbb7c9cee1ef7562977aee0ba9`); `s03_run_a07/data.json` (`26008c8360add8793ed1020587925834047ed968fbf988cfe09ceb1ae86edf67`); screens under each `analysis/reports/s03_*/screens/` — verified true **1366×768** / **1920×1080** PNGs plus `sec_*`, `plot_*`, `*_dark.png`. Round **r2 of 4**.

Purpose: can the decision-maker read the correct conclusion from this report in about 2 minutes, and are the numbers behind it right?  
Decision it feeds: may this report infra be used to compare configs inside the self-improving loop?

## Comprehension check (screenshots + rendered page, before `data.json`)

Answers written **before** opening `data.json`, HTML source, code, or run folders. Sources: `tldr_fold_1366x768.png`, `full_1366x768.png`, `full_1920x1080.png`, `full_1366x768_dark.png`, `sec_1_tldr.png`, `sec_2_accuracy.png`, `sec_5_cost.png`, `sec_6_fails.png`, `plot_pareto.png`, `plot_per_type.png` per report as available; then Chrome CDP on `file://…/index.html` for fold geometry, theme toggle, nav targets, `<details>` open state, and PROXY-table contents. Wall clock for the four Vision questions from screens + short browser look: about **1.5–2 minutes** per report.

### s03_run_a07
1. **Wins:** none — single-run report; A07 is the subject / named baseline, not a “winner”.
2. **Significant?** not claimed. Acc **62.5 % (n=8)**; tag **BASELINE**. CI in accuracy table **[25.0 %, 100.0 %]** (wide; expected on debug8).
3. **Cost:** **12.9k tokens/q ESTIMATED**, **2.0 calls/q**; not measured; single point on Pareto (`plot_pareto.png`).
4. **Where it fails:** **abstention_error:2, retrieval_miss:1** (`sec_6_fails.png` / live `#fails`). Question cards (collapsed): multi-session, single-session-preference, single-session-user, temporal-reasoning (1 each).
- **Baseline named in TL;DR / title:** A07.  
- Fold: `#tldr` fully above fold at 1366×768 (`fullyAboveFold=true`, bottom≈220 px).  
- Uncertainty: low on Q1–Q4 from screens + short scroll.

### s03_compare_a05_a07
1. **Wins:** none.
2. **Significant?** **INCONCLUSIVE** — TL;DR: `A05 vs A07 on sets/debug8.json (n=8): Δ +0.0 pt, p=1.00, MDE +22.1 pt → INCONCLUSIVE` (`tldr_fold_1366x768.png`).
3. **Cost:** A05 **13.8k ESTIMATED**, A07 **12.9k ESTIMATED**, both **2.0 calls/q**; estimated → not eligible for `CHEAPER` / measured frontier claim.
4. **Fails:** A07 `abstention_error:2, retrieval_miss:1`; A05 `retrieval_miss:3`; fixed/broken empty (`sec_6_fails.png`).
- **Baseline:** A07.  
- Fold: TL;DR fully above fold.

### s03_group_a07
1. **Wins:** none. TL;DR extremes: A04 **−50.0 pt INCONCLUSIVE**; A12/A06/A09 tagged **PROXY** (including A09 **+12.5 PROXY**). No `SIGNIFICANT`.
2. **Significant?** no — visible McNemar p values with Holm shown as `0.12 (Holm 1.00)` etc.; tags INCONCLUSIVE or PROXY.
3. **Cost:** all **ESTIMATED**; A07 **12.9k**, A01/A03 **105.4k**, A05 **13.8k**, A04 **164**; **2.0 calls/q**. Not measured frontier.
4. **Fails:** A07/A01 `abstention_error:2, retrieval_miss:1`; A03 `abstention_error:1, retrieval_miss:2`; A05 `retrieval_miss:3`; A04 `abstention_error:7` (`sec_6_fails.png`).
- **Baseline:** A07 (title + TL;DR). Primary accuracy table: A07, A01, A03, A05, A04; **PROXY arches (15)** collapsed.  
- Fold: TL;DR fully above fold (bottom≈366 px < 768).  
- Visual note from `plot_pareto.png` vs `plot_per_type.png`: same arch letters appear to change fill between plots (confirmed later in code).

### s03_group_a01
1. **Wins:** none (same pattern; A09 +12.5 PROXY).
2. **Significant?** no.
3. **Cost:** A01 baseline **105.4k ESTIMATED**, 2.0 calls/q; others estimated as above.
4. **Fails:** A01 `abstention_error:2, retrieval_miss:1`; A04 `abstention_error:7`; A05 `retrieval_miss:3`.
- **Baseline:** **A01** (title + TL;DR `vs A01`). Primary table: A01, A03, A05, A04; **PROXY arches (16)** collapsed — live open of that block shows **A07** with tag **PROXY** (62.5 %, Δ +0.0).  
- Fold: TL;DR fully above fold.

### I12 (checked after `data.json`, required here by orchestration)
Comprehension Q1–Q4 and baseline name **matched** `data.json` / rendered DOM for all four reports → **I12 pass**. Time ≈ 2 minutes; not “much more”. A07-as-PROXY under baseline A01 looked surprising from screens alone; after manifests/`proxies_for`, it is the correct stand-in tag (dense=hash256), not an I12 miss.

---

## Verdict
**NOT TRUSTWORTHY** — numbers and the four Vision answers are readable and largely correct on these fixtures, but arch colour identity across plots is broken and the design system is still unapproved, so this infra must not yet drive config comparisons in the self-improving loop.

**Comprehension:** pass on all four Vision questions for all four reports (screens + browser). **§6 failures by number:** **4** (same arch, different colour across Pareto vs per-type — confirmed), **2** (Pareto accuracy points lack CI whiskers). Rules **15** (TL;DR above fold), **16** (number formats), **20** (nav targets resolve; no horizontal overflow), **21** (dark text contrast; theme toggle + `localStorage`), **22** (no script/link CDN fetches; SVG xmlns only) passed on the sampled pages. **Invariants checked:** I1 (byte-identical double regen of `--group gate_s02` and match to snap `s03_group_a07`), I2 (analysis imports no `lme.llm` / `lme.runner` / `openai`), I5/I7 (independent McNemar/accuracy vs `metrics.json` / `data.json`), I8 (shared judge_prompt/model/split among setting=`s` pins), I9 (A02 only in `#proxy`), I11 partial (`plot_lint` OK but auditor rule-4 fail), I12 pass, I13 **fail** (no approval commit), I14 (excl. label notes tables present; excl. acc 83.3 % vs 62.5 %), I15 (baselines A07 / A01 named in title+TL;DR). Extension catalogue items 5, 6, 9, 13, 16, 17, 18 applied after comprehension (see Issues / clean list).

n per arm (debug8 pins): **8 in / 8 out / 0 excluded** on every checked run; label-notes excl. path uses n=6. Headline deltas: compare A05 vs A07 **Δ +0.0 pt, p=1.00, MDE +22.1 pt → INCONCLUSIVE**; group A04 vs A07 **Δ −50.0 pt, p=0.125 (Holm 1.00), MDE +70.0 pt → INCONCLUSIVE**. PROXY: stand-in arches (non-empty `proxies_for(config.yaml)`) tagged PROXY and collapsed; oracle A02 `claim_ok=false` in section 10 only. Confidence: **high** on colour drift and I13; **high** on stat recomputes; **medium** on Pareto-CI gap (rule text vs plot_lint silence).

Blocking, in order of impact:
1. None at BLOCKING for the decision given current artifacts (r1 Holm-replaces-McNemar bug is fixed at this commit).

Open MAJOR issues that keep the decision at “no”:
1. Arch colours drift across plots (`unique_arch_colors` + different series order) (#1)
2. Design assets unapproved — I13 (#2)
3. Pareto plot shows accuracy without CI whiskers (#3)

## Issues

### #1 Same arch, different colour across Pareto vs per-type - MAJOR
**What's wrong.** Within one group report, the labelled colour for an architecture is not stable across figures. Pareto and per-type each call `unique_arch_colors` on a **different ordered labelled set**, so collisions remapped to “next free Okabe–Ito swatch” assign different fills to the same arch. Brief §6 rule 4 and failure-catalogue item 7 require one arch → one colour in every plot.
**Evidence.**
- Recomputed labelled set for `s03_group_a07` (baseline A07 + non-PROXY by |Δ| then fill): `['A07','A04','A01','A03','A05','A09','A29','A30']`.
- Pareto builds colour map from points in **accuracy-sorted `ordered` appearance**, yielding labelled order `['A07','A09','A29','A30','A01','A03','A05','A04']` and colours e.g. **A04=`#CC79A7`, A01=`#E69F00`, A05=`#D55E00`, A09=`#000000`**.
- Per-type uses series order `['A07','A04','A01',…]` and colours **A04=`#000000`, A01=`#0072B2`, A05=`#F0E442`, A09=`#E69F00`**.
- Drift map: A01, A04, A05, A09, A29, A30 all differ; only A07 and A03 stay put. Matches visual mismatch between `s03_group_a07/screens/plot_pareto.png` and `plot_per_type.png`.
- Mechanism in code: `analysis/plot_style.py` `unique_arch_colors`; `analysis/plots.py` `pareto()` / `per_type_dots()`; fill order diverge in `analysis/report.py` (~361–430). Root collision: A04 and A09 both prefer `#000000` in `ARCH_COLORS` / palette index.
**Why it matters for the goal.** A two-minute reader (or loop agent) who tracks “the black / pink point” across Pareto and per-type will attribute cost or type failures to the wrong config. Catalogue **#7 Colour drift — MAJOR**. Severity stays MAJOR (not BLOCKING) because TL;DR/tables still state the correct non-win conclusion on these fixtures; it becomes blocking for any claim that leans on plot identity.
**How it arises.** r1 “unique colours” fix removed within-figure collisions by remapping per figure, which broke cross-figure identity when labelled order differs and two arches share a preferred swatch.
**Confidence.** High — deterministic recomputation from the same report builder inputs.
**How to verify or refute.**  
```bash
python3 - <<'PY'
# rebuild label orders + unique_arch_colors as in report/plots; print drift dict
# or: open analysis/reports/s03_group_a07/screens/plot_pareto.png vs plot_per_type.png
# and compare legend colours for A04/A01/A05/A09
PY
```
If both SVGs encode the same hex per arch id, this finding is wrong.
**Fix direction.** Freeze a global `ARCH_COLORS` (resolve A04/A09 collision once in the palette map) and **stop remapping per figure**, or remapping only among arches that truly share a preferred colour while keeping the winner of that collision identical across figures (same tie-break key everywhere). plot_lint should compare colour maps across SVGs in one report.

### #2 Design system unapproved (I13) - MAJOR
**What's wrong.** Handoff and `fix_plan.md` both say design approval commit is **none** / pending Dmitry. Done-test item 3 and invariant I13 require an approval commit and recorded asset hashes before the instrument is trusted. Catalogue **#17**.
**Evidence.** Handoff: `design approval commit none (pending Dmitry)`. `fix_plan.md` “Design approval — Status: pending Dmitry visual OK”; r1 issue “Design unapproved (I13) | CONFIRMED | still pending Dmitry”. Asset hashes exist as *proposed* only (`report.css` sha256 `3a56ebfea0f0c9a1…`, `template.html` `6459bad4dac816e1…`, `toggle.js` `e6d58fd9e25af12f…`, `plot_style.py` `1e220c294f4e3976…`) — not locked to an approval commit.
**Why it matters for the goal.** Vision says taste is judged once then frozen; without that freeze, every regen can change look and loop agents have no stable instrument. Severity MAJOR for the handoff decision (cannot answer “yes, use in the loop” while done-test I13 is open); would be NOTE only if the decision were “are the debug8 numbers internally consistent?”.
**How it arises.** Executor shipped one variant and deferred human OK.
**Confidence.** High — explicit in handoff and fix_plan.
**How to verify or refute.** Find an approval commit SHA and matching hashes in `fix_plan.md`; if present and assets match, refute.
**Fix direction.** Dmitry reviews screens at 1366/1920 light+dark; record approval commit + hashes; any later template/CSS/`plot_style` change needs CHANGELOG + new approval.

### #3 Pareto accuracy points lack CI whiskers - MAJOR
**What's wrong.** §6 plot rule 2: accuracy is shown with 95 % CI whiskers (no bare accuracy marks). `pareto()` scatters point estimates only; `per_type_dots()` has error bars. On n=8 the point is especially misleading without whiskers (CI half-width tens of points).
**Evidence.** `analysis/plots.py` `pareto()`: `ax.scatter(...)` only; no `errorbar`. Screens `plot_pareto.png` / `sec_3_pareto.png`: diamonds on y=accuracy without whiskers. Subtitle does carry `n=8`. `python -m analysis.plot_lint --report s03_group_a07` prints `OK` — lint does not catch this.
**Why it matters for the goal.** Pareto is the primary cost/accuracy view for the loop. Bare points invite over-reading 75 % vs 62.5 % PROXY arches. Catalogue-adjacent to **#5/#6** (uncertainty / missing n is partial — n is present, CI is not).
**How it arises.** Pareto API takes a single `acc` float per arch, not (lo, hi).
**Confidence.** Medium–high on rule applicability (rule text is general; bars called out explicitly; scatter may have been intentional). Would lower to MINOR if brief/owners confirm Pareto is exempt.
**How to verify or refute.** Human/spec call on whether rule 2 applies to Pareto. If exempt, refute; if not, add vertical CI whiskers from the same `bootstrap_ci` used in the accuracy table.
**Fix direction.** Pass per-arch CI into `pareto()`; draw whiskers; extend plot_lint.

### #4 Light-theme muted text contrast slightly under 4.5:1 - MINOR
**What's wrong.** Rule 21 cites dark-toggle contrast ≥ 4.5:1. Measured muted-on-body in light theme ≈ **4.44:1** (`rgb(107,114,128)` on `rgb(247,245,242)` via CDP). Dark muted contrast ≈ **7.29:1** (pass). Body primary contrast is fine (~16:1 light, ~15:1 dark).
**Evidence.** CDP computed styles after theme toggle; `localStorage['lme-report-theme']` updates. Theme button toggles `html.dark`.
**Why it matters.** Hygiene for secondary provenance text; does not change verdicts.
**Confidence.** Medium (single computed pair; may vary by element).
**How to verify or refute.** Contrast-check `.muted` vs `--bg` in both themes.
**Fix direction.** Darken `--muted` one step in `report.css` for light theme.

### #5 Group TL;DR line budget spent mostly on PROXY extremes - MINOR
**What's wrong.** Group TL;DR shows four lines; three are PROXY (A12, A06, A09). A reader can overweight A09 +12.5 PROXY before noticing that no non-proxy arm is `SIGNIFICANT` and that A01/A03/A05 are Δ 0 in the table.
**Evidence.** `s03_group_a07/screens/tldr_fold_1366x768.png` / CDP `#tldr` text. Verdict tags themselves are correct (PROXY / INCONCLUSIVE).
**Why it matters.** Mild comprehension friction; I still answered “no winner” in ≤2 minutes, so not MAJOR.
**Confidence.** Medium.
**How to verify or refute.** Re-read TL;DR selection code; if it prefers non-PROXY extremes first, refute.
**Fix direction.** Prefer largest-|Δ| **non-PROXY** lines for TL;DR slots; mention PROXY only if they dominate the frontier story.

### #6 Baseline row with stand-ins not labelled PROXY - NOTE
**What's wrong.** A07’s run `config.yaml` yields `proxies_for → ['dense=hash256']`, so as a **candidate** under baseline A01 it is correctly tagged PROXY and collapsed. As **baseline** in `s03_group_a07` / compare / run reports it shows only `BASELINE`, with no PROXY pill. Code comment: “PROXY tags the candidate under test, not the baseline.” Brief verdict table still says any proxy component → PROXY.
**Evidence.** CDP PROXY table under `s03_group_a01` row `['A07', '62.5 % …', 'PROXY', …]`; `proxies_for` on A07 methods; baseline row tags in `s03_group_a07` accuracy table.
**Why it matters.** Ambiguity: ablation default baseline is itself a stand-in hybrid; a two-minute reader of the default group report never sees that. May be intentional for ablation parenting.
**Confidence.** High on facts; severity is a product call.
**How to verify or refute.** Spec owner: should baseline with stand-ins show PROXY+BASELINE?
**Fix direction.** If yes, dual-tag baseline; if no, document the exemption in the brief.

## What I could not check
- **Measured token path / I3–I4 on real `calls.jsonl`:** historical gate pins have no `calls.jsonl` and `usage_captured` is null; only ESTIMATED path exercised. Risk: measured CHEAPER/frontier bugs remain untested on these artifacts. Check with fixture runs that set `usage_captured: true`.
- **Replay miss / I10 and live FakeLLM paths:** not in these four reports. Risk: low for the decision about reading gate reports.
- **Full §6 overlap / font raster tests** beyond plot_lint and spot screenshots. Risk: residual unreadable-plot issues.
- **Byte-identity of screenshots across machines** (anti-aliasing). Used provided PNGs as the visual evidence.
- **Earlier audit contents as evidence:** skimmed r1 headers only after forming this view; did not re-litigate r1 beyond verifying the Holm/`p` fix is present at `209f029`.

## Ambiguities and questions
1. **Does §6 rule 2 require CI whiskers on Pareto?** If yes, #3 stays MAJOR; if Pareto is exempt, drop or demote. Owner: human / brief editor.
2. **Should a PROXY-capable baseline show a PROXY tag?** (#6). Owner: human. Verdict implication: none for NOT TRUSTWORTHY already driven by #1–#2.
3. **debug8 vs val40:** these reports are n=8 (MDE 22–70 pt). Infra behaviour on val40 MDE≈8 pt was not audited with a real val40 group HTML. Owner: executor when pins exist.

## Outside the inventory
- `/tmp/r2_i1_*`, `/tmp/r2_cmp_g07`, `/tmp/r2_run_a07`: auditor regenerations allowed by orchestration (pytest/report into `/tmp`). Not inventory deliverables.
- `results/lme/registry.jsonl` was briefly rebuilt during the audit then restored from git to keep the tree clean.
- Existing `spec/stages/s03-report-infra/audits/2026-10-30-audit-base-r1.md` and `2026-10-30-planted-bug-test.md` (not used as evidence until after own view; r1 Holm bug confirmed fixed at this snapshot).
- `analysis/reports/` also contains only the four scoped ids (plus README/.gitkeep).

## What I checked and found clean
- Comprehension I12: Vision answers match `data.json` for all four reports; baselines named correctly (I15).
- TL;DR fully above the fold at 1366×768 on all four (`#tldr` geometry).
- No `SIGNIFICANT` / `CHEAPER` / `winner` overclaim on these artifacts; ESTIMATED never drives CHEAPER (tags are CSS-only for unused CHEAPER).
- Independent McNemar/Δ/MDE for A05 vs A07, A04 vs A07, A07 vs A01 match `data.json`; accuracies match `metrics.json` (I7); n=8/8/0 (catalogue #5).
- Group keeps raw McNemar as `p` and adds `p_holm` (A04 `p=0.125`, `p_holm=1.0`); HTML shows `0.12 (Holm 1.00)` — r1 BLOCKING issue fixed.
- All setting=`s` pins share judge_model, judge_prompt, set, data_sha256 (catalogue #6); question_id sets/orders identical (catalogue #17).
- A02 oracle only under `#proxy` (I9 / catalogue #16); fake absent.
- Stand-in detection prefers `proxies_for(config.yaml)` over stale manifest proxies (A01/A04 not false-PROXY).
- I1: two regens of `--group gate_s02` identical; live regen matches snap `s03_group_a07` html+data.
- Theme toggle, nav hash targets, `<details>` open/close work in browser (catalogue failure #18 clear); no external script/link fetches.
- Cards collapsed by default; group page ≈ **5.6** screens at 1366×768 with details closed (rule 19 OK on debug8).
- Judge call hardcodes `temperature=0` in `lme/runner.py` (~323).
- `pytest` `tests/test_stats.py` `test_report.py` `test_plot_lint.py`: 15 passed.
- Token offline estimates tagged; A01 ~105k / A07 ~12.9k / A04 ~164 match `data.json` and expected full-context vs retrieval vs closed-book scale (catalogue #9: small n honestly yields INCONCLUSIVE, not a false win).
- Screenshot pixel sizes are true 1366×768 and 1920×1080 (r1 dimension defect cleared).
