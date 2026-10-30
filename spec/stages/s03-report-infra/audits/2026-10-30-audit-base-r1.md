sha256: 85a6faf569349f7d8f1201e5b74bae0d529f0eaabab7d4cac7c05fd60917db02

# audit-base audit - s03-report-infra - 2026-10-30

Snapshot: commit `9a7b832e6fb3b94385bff6620a717db2a3daa1d4`; reports `s03_run_a07`, `s03_compare_a05_a07`, `s03_group_a07`, `s03_group_a01`; pin `results/lme/gate_s02.json` (sha256 `0967718ac20a8357…`); design approval commit **none** (pending Dmitry). Key artifacts: `analysis/reports/s03_group_a07/data.json` (`c65095d29baa7b2f…`), `…/index.html` (`d0879d3245d2a437…`), screens under each `analysis/reports/s03_*/screens/` (all viewport PNGs are **1316×576** / **1861×883**, not true 1366×768 / 1920×1080 full-page captures). Round r1 of 4.

Purpose: can the decision-maker read the correct conclusion from this report in about 2 minutes, and are the numbers behind it right?  
Decision it feeds: may this report infra be used to compare configs inside the self-improving loop?

## Comprehension check (screenshots + rendered page, before `data.json`)

Answers written **before** opening `data.json` / HTML source / code. Sources: `tldr_fold_1366x768.png`, `full_1366x768.png`, `full_1920x1080.png`, `full_1366x768_dark.png`, `sec_2.png`, `plot_pareto.png` per report; then CDP/browser on the live `file://` pages for sections missing from `screens/` (Cost, Where it fails, cards, theme, nav). Wall time for Q1–Q3 from screens alone ≈ 1–2 min each; Q4 needed scrolling the live page because `screens/` has no `sec_*` beyond Accuracy and no failure/cost shots.

### s03_run_a07
1. **Wins:** none — single run; A07 is the named baseline, not a “winner”.
2. **Significant?** not claimed. Acc **62.5 % (n=8)** with wide CI in the accuracy table; tag **BASELINE**.
3. **Cost:** **12.9k tokens/q ESTIMATED**, **2.0 calls/q**; not measured; frontier N/A for a single point (`plot_pareto.png` / tokens plot).
4. **Where it fails:** from live page `#fails`: **abstention_error:2, retrieval_miss:1**. Per-type plot (from `plots/per_type.svg`): **temporal-reasoning 0 %**, **single-session-preference 0 %**, multi-session ~50 % with full-range CI.
- **Baseline named in TL;DR:** A07.  
- Uncertainty: high on Q1–3 from `tldr_fold_1366x768.png`; Q4 low until browser scroll.

### s03_compare_a05_a07
1. **Wins:** none.
2. **Significant?** **INCONCLUSIVE** — TL;DR: `A05 vs A07 … Δ +0.0 pt, p=1.00, MDE +22.1 pt → INCONCLUSIVE`.
3. **Cost:** A05 **13.8k ESTIMATED**, A07 **12.9k ESTIMATED**, both **2.0 calls/q**; estimated → not a measured CHEAPER/frontier claim.
4. **Fails:** A07 `abstention_error:2, retrieval_miss:1`; A05 `retrieval_miss:3` (live `#fails`).
- **Baseline:** A07.

### s03_group_a07
1. **Wins:** none. Best Δ in TL;DR is **A09 +12.5 → PROXY**; no `SIGNIFICANT`.
2. **Significant?** no — all visible lines `p=1.00`, tags PROXY or INCONCLUSIVE. Accuracy table: five arms at **75 % (+12.5)** all **PROXY**; A07 **62.5 % BASELINE**.
3. **Cost:** all **ESTIMATED** in table/TL;DR; A01/A03 **105.4k**; A07 **12.9k**; A04 **164** (striking but tagged estimated). Not measured frontier.
4. **Fails:** dominant classes **abstention_error** and **retrieval_miss**; worst row **A04 abstention_error:7**; A05 `retrieval_miss:3` (live `#fails`).
- **Baseline:** A07.  
- Extra from screens: group page ~**15.4×768px screens** with cards closed; Pareto legend shows **A09 and A33 both black**, **A01 and A30 both dark blue**.

### s03_group_a01
1. **Wins:** none (same pattern; A09 +12.5 PROXY).
2. **Significant?** no — INCONCLUSIVE/PROXY, `p=1.00`.
3. **Cost:** A01 baseline **105.4k ESTIMATED**, 2.0 calls/q; others estimated as in A07 report.
4. **Fails:** same class pattern; A01 `abstention_error:2, retrieval_miss:1`.
- **Baseline:** **A01** (title + TL;DR). Note from Accuracy table: **A07 tagged PROXY** while **A05 INCONCLUSIVE** at the same 62.5 %.

### I12 preview (answered after `data.json`, recorded here for the contract)
Comprehension Q1–Q3 and baseline **matched** `data.json` / HTML for all four reports → pass.  
Q4 from **screenshots alone** was **uncertain** (no failure-section screens) → **MAJOR** under orchestration rule 2. After browser scroll, Q4 matched `data.json` failure counts.

---

## Verdict
**NOT TRUSTWORTHY** — a loop agent cannot trust the group-report **p** values as McNemar evidence, so this infra must not yet drive config comparisons in the self-improving loop.

Accuracy levels, deltas, baselines, ESTIMATED cost tags, oracle isolation, and “no SIGNIFICANT winner on debug8” hold under independent recompute. What breaks trust for the decision is that **group reports replace McNemar p with Holm-adjusted p, drop `p_raw` from `data.json`, and never label Holm** — so TL;DR/`p` columns show **p=1.00** for A04 (raw McNemar **0.125**, 4–0 discordant) next to **Δ −50 pt**. Design is also unapproved; labelled Pareto series collide in colour; screenshot packs cannot support a screenshot-only I12 on “where it fails.” Confidence in this verdict: **high** on the p-value issue (recomputed from `predictions.jsonl` + `report.py`); **high** on colour collision (`ARCH_COLORS` + plots).

Blocking, in order of impact:
1. Group `p` is Holm-adjusted, unlabeled; raw McNemar discarded from artifacts (#1)
2. (none further at BLOCKING for the decision — see MAJOR below)

## Issues

### #1 Group reports show Holm-adjusted p as “p”; raw McNemar never surfaces - BLOCKING
**What's wrong.** For group reports (`len(comparisons) > 1`), `analysis/report.py` overwrites each comparison’s McNemar `p` with Holm–Bonferroni `p`, stores `p_raw` only in memory, then serializes **only** the adjusted value as `p` into `data.json` and the HTML/TL;DR. There is no “Holm” label in the page. A reader (or loop agent) treats `p=1.00` as “no paired evidence,” which is false for several arms.
**Evidence.**
- Recompute A04 vs A07 from pin `gate_s02` predictions (aligned on 8 ids): discordant **b01=4, b10=0** → `mcnemar_exact` **p=0.125**. `data.json` / TL;DR (`s03_group_a07/screens/tldr_fold_1366x768.png`): **Δ −50.0 pt, p=1.00, MDE +70.0 pt → INCONCLUSIVE**.
- Same pattern A12: raw **p=0.5**, displayed **1.00**.
- Code:
```220:241:analysis/report.py
    if len(comparisons) > 1:
        archs = list(comparisons)
        adj = holm([comparisons[a]["p"] for a in archs])
        for arch, p_adj in zip(archs, adj, strict=True):
            comparisons[arch]["p_raw"] = comparisons[arch]["p"]
            comparisons[arch]["p"] = p_adj
            ...
            comparisons[arch]["tags"] = verdict(..., c["p"], ...)
```
- `s03_group_a07/data.json` → `comparisons.A04` keys are only `delta,mde,n,p,tags` (**no `p_raw`**); `p: 1.0`.
- Independent rebuild of Holm over claimable arches: A04 `raw=0.125 → adj=1.0`.
**Why it matters for the goal.** Brief Vision Q2 and verdict rules need an honest uncertainty story. Brief stats section: “also report Holm-adjusted p; verdict uses adjusted p.” Using adjusted p for the **tag** is fine; **replacing** McNemar and omitting the label fails “numbers behind it right” for loop use. Catalogue **#2 Wrong uncertainty**. Severity stays **BLOCKING** for the handoff decision (loop will amplify a fake p=1).
**How it arises.** Holm block mutates `comparisons[arch]["p"]` in place; export path writes that field only.
**Confidence.** High. Refute if `data.json` actually contains `p_raw` equal to 0.125 for A04 on this snapshot, or if TL;DR literally says “Holm p”.
**How to verify or refute.**
```bash
python3 - <<'PY'
import json
from pathlib import Path
from analysis.stats import mcnemar_exact, align_binary
pin=json.load(open('results/lme/gate_s02.json'))
def rows(a):
    return [json.loads(l) for l in open(f"results/lme/{a}/{pin[a]}/predictions.jsonl") if l.strip()]
al=align_binary(rows('A04'), rows('A07'))
print(mcnemar_exact(al['a'], al['b']))
print(json.load(open('analysis/reports/s03_group_a07/data.json'))['comparisons']['A04'])
PY
```
Wrong if displayed `p` equals raw McNemar or is labeled Holm with raw beside it.
**Fix direction.** Keep raw McNemar as `p` (or `p_mcnemar`); add `p_holm`; show both in table/TL;DR; run `verdict` on Holm when `len(comparisons)>1` as the brief says.

### #2 Labelled Pareto series share colours (A09=A33 black; A01=A30 blue) - MAJOR
**What's wrong.** Okabe–Ito palette is length 8, assigned `A{i} → palette[(i-1)%8]`, so many distinct arches share a colour. Group Pareto **labels** more than one arch from the same colour class, so the plot cannot tell them apart (§6 rule 4 / catalogue **#7**).
**Evidence.** `analysis/plot_style.py`: `A09` and `A33` both `#000000`; `A01` and `A30` both `#0072B2`. Confirmed in `s03_group_a07/screens/plot_pareto.png` and regenerated `plots/pareto_tokens.svg` (legend lists A09, A33, A01, A30 together).
**Why it matters.** Vision Q1/Q3 depend on reading the Pareto without a legend hunt; colliding colours on labelled points recreate the brief’s “bad” contrast pair.
**How it arises.** 46 arches mapped through 8 colours; top-8-by-accuracy labelling does not uniquify colours.
**Confidence.** High.
**How to verify.** `python3 -c "from analysis.plot_style import ARCH_COLORS; print(ARCH_COLORS['A09'], ARCH_COLORS['A33'], ARCH_COLORS['A01'], ARCH_COLORS['A30'])"` and re-open `plot_pareto.png`.
**Fix direction.** When labelling ≤8 series, assign distinct colours for that figure (keep stable arch→primary colour where possible, or mark duplicates with distinct markers and call out the collision).

### #3 Design assets not approved; I13 cannot pass - MAJOR
**What's wrong.** Handoff and `fix_plan.md` say design approval is **pending Dmitry**; asset hashes unset. Catalogue **#17**.
**Evidence.** `spec/stages/s03-report-infra/fix_plan.md` “Design approval — Status: pending Dmitry visual OK”; `analysis/report_assets/CHANGELOG.md` “pre-approval”. Done-test item 3 requires approval commit + I13 hashes.
**Why it matters.** Freeze is what makes “diff of two reports = data only” true for taste; without it the instrument is not finished for production loop use (elevates from hygiene because the decision is “may we use this,” not “are stats functions coded”).
**Confidence.** High (explicit pending).
**Fix direction.** Dmitry approval commit + record hashes in `fix_plan.md` / CHANGELOG; then I13.

### #4 Screenshot pack incomplete / wrong geometry → screenshot-only I12 fails on Q4 - MAJOR
**What's wrong.** Inventory asks for `full_1366x768`, `full_1920x1080`, `sec_<n>`, `plot_<name>`, dark variants. On disk: only Accuracy (`sec_2`) + one Pareto crop; “full” files are **1316×576** and **1861×883** viewport tops, not full-page scrolls. Cost / fails / cards / per-type / provenance have **no** screens. Orchestration: uncertain Vision answers ⇒ **MAJOR** (I12).
**Evidence.** `ls analysis/reports/s03_*/screens/`; PIL sizes as above; fails text only obtained via CDP scroll to `#fails`.
**Why it matters.** Standing purpose is a ~2 minute read from the report as Dmitry sees it; the executor’s evidence pack does not let a fresh auditor finish Q4 from screens alone.
**Confidence.** High.
**Fix direction.** Capture true viewport 1366×768 fold + full-page scroll shots + every section and SVG; name files as inventory specifies.

### #5 Group report length ~15 screens with cards collapsed - MAJOR
**What's wrong.** §6 rule 19 / catalogue **#10**: closed val40 page should be ≲6 screens at 1366×768. Live `s03_group_a07` / `s03_group_a01`: `scrollHeight/768 ≈ 15.375` with **0/8** `<details>` open (debug8, ~20 arches).
**Evidence.** CDP `document.documentElement.scrollHeight` = 11808 on group A07; cards `openDetails=0`.
**Why it matters.** Buries Cost / Fails / Methods below a long accuracy+plot slab; fights the 2-minute read.
**Confidence.** High on measurement; medium on severity vs val40 wording (this is debug8) — kept MAJOR because the group report is the loop’s primary artifact shape.
**Fix direction.** Cap labelled series/tables, collapse secondary tables, shrink SVG, or paginate proxy-heavy rows.

### #6 `plot_lint` does not enforce §6 plot rules 1–14 - MAJOR
**What's wrong.** I11 claims plot-lint checks rules 1–14. Implementation only checks SVG exists, parses, size, and date metadata. It returned `OK` for `s03_group_a07` while colour collision (#2) and `legend.fontsize: 9` (<10 pt, rule 13) remain.
**Evidence.** `analysis/plot_lint.py` `lint_svg` / `lint_report_dir`; `plot_style.apply_style` sets `"legend.fontsize": 9`.
**Why it matters.** Automated safety net for the visual instrument is hollow.
**Confidence.** High.
**Fix direction.** Implement the stated checks (units, CI whiskers, n in subtitle, colour uniqueness among labelled series, font ≥10, etc.) or narrow the I11 claim in the brief via SPEC-CHANGE.

### #7 Bootstrap CI uses B=2000 in reports vs brief default B=10000 - MINOR
**What's wrong.** Brief specifies `bootstrap_ci(..., B=10000, seed=0)`. Report `_acc_cell` and registry use **B=2000**. For A07’s 5/8 vector, B=2000 → CI **[37.5 %, 87.5 %]** (matches HTML); B=10000 → **[25 %, 100 %]**.
**Evidence.** `analysis/report.py` `_acc_cell`; `analysis/stats.bootstrap_ci` defaults; direct calls with both B.
**Why it matters.** Catalogue **#2** adjacent; small-n CI is seed/B-sensitive. Not blocking because HTML=`data` path is internally consistent at B=2000.
**Fix direction.** Use B=10000 everywhere the brief specifies, or document the deviation in `fix_plan.md`.

### #8 MDE floors discordance at 0.05 - NOTE
**What's wrong / observation.** `_compare_pair` uses `mde(n, discordance=max(disc, 0.05))`, so identical arms (A05 vs A07, 0 discordant) still show **MDE +22.1 pt** instead of ~0. Verdict still INCONCLUSIVE. Worth documenting so readers do not think MDE was estimated from observed discordance.

### #9 A07 PROXY vs A01 baseline is correct under `proxies_for` - NOTE (not a defect)
Comprehension flagged A07 PROXY vs A05 INCONCLUSIVE. Config-driven `proxies_for`: F-FULL/F-NONE → no stand-in; F-RETRIEVE+C-HYBRID → `dense=hash256`. Matches `fix_plan.md` deviation. Not an issue if that policy is intended.

## What I could not check
- **Interactive Cursor-browser UX parity** with the executor’s shot workflow: used headless CDP + existing X11 Chrome; theme toggle and nav hashes worked under CDP (`html` class `dark`; all nav `href` targets exist). Residual risk: font/metrics differ slightly from Cursor’s embedded browser.
- **`tests/test_report.py`:** collection failed (`ModuleNotFoundError: openai` via `lme.llm`). `test_stats` + `test_plot_lint`: **7 passed**. Risk: report CLI fixtures unproven in this environment.
- **Measured token path / `calls.jsonl` / I3–I4 on real usage:** historical pin runs have `usage_captured` null/false and no `calls.jsonl`; costs correctly **ESTIMATED**. Residual: measured CHEAPER path untested on these artifacts (fixtures exist but report tests did not run).
- **True val40 / 46-arch group size and generation time:** only debug8 gate pin present. Expected-value stop triggers for val40 MDE / HTML size not exercised.
- **Dark-theme contrast ≥4.5:1 quantitatively:** dark screens look readable; no WCAG meter run.
- **I1 across hosts / SVG attr drift:** two regenerations in this VM → HTML and `data.json` byte-identical to each other and to audited `s03_group_a07`. `fix_plan.md` notes HTML identity not CI-asserted because of possible matplotlib SVG drift elsewhere.

## Ambiguities and questions
1. **Holm display contract.** Brief can be read as (a) show both McNemar and Holm, or (b) show only Holm for groups. (a) ⇒ #1 stays BLOCKING until fixed. (b) ⇒ still need the label “Holm” and preferably `p_raw` in `data.json`; unlabelled `p=1.00` beside Δ −50 remains at least MAJOR. **Human/executor** should confirm (a).
2. **Rule 19 scope.** Is ~15 screens acceptable for a 20-arch debug8 group, with the ≲6-screen bar only for val40? If yes, downgrade #5 to MINOR. **Human.**
3. **PROXY source of truth.** Manifest vs `proxies_for(config.yaml)` disagree on several s02 runs; code trusts config. If any F-RETRIEVE run’s saved config is wrong, tags flip. **Executor** should confirm manifests will be repaired or ignored consistently.

## Outside the inventory
- `spec/stages/s03-report-infra/audits/2026-10-30-planted-bug-test.md` (planted-bug PASS; read after forming this view). Matters: auditor catch rate previously OK; does not clear #1–#6 on clean reports.
- `/tmp/s03_i1_a`, `/tmp/s03_i1_b` regenerations (auditor scratch) — identical to audited group A07 `data.json`/`index.html`.
- Converted plot PNGs under `/tmp/audit-screens/` (auditor-only).

## What I checked and found clean
- Comprehension Q1–Q3 + baseline name match `data.json`/HTML for all four reports; no false `SIGNIFICANT` / “winner” (catalogue **#1** pass on these artifacts).
- Accuracy equals `metrics.json` for sampled arches (A01/A03/A04/A05/A06/A07/A09/A12/A25); excl-label-notes 5/6=83.3 % for A07 matches table (`sec_2.png`) — I7/I14 directionally good.
- Deltas match paired recompute; compare report (2 arms, no Holm) `p=1.0` matches McNemar with 0 discordant pairs.
- A02 `setting=oracle` only under `#proxy`, not sections 1–8 (catalogue **#16** / I9 for oracle).
- No `fake` in these reports; no external script/link/CDN on the page (catalogue **#15**); SVG xmlns only.
- ESTIMATED tags present; no CHEAPER/SIGNIFICANT **tags** applied in body (CSS class names only) — catalogue **#19** pass here.
- Baselines: run/compare/group default **A07**; `s03_group_a01` **A01** — catalogue **#20** / I15 pass.
- Cards collapsed by default; nav anchors resolve; theme toggle flips `html.dark` (catalogue **#18** partial pass).
- Judge model/prompt uniform across pin (`poolside/laguna-s-2.1:free`, `lme-official@9e0b455f…`); same `sets/debug8.json` — I8-like.
- `real_calls` = `calls_q * n` for checked arches; no silent 0 tokens while `prompts.md` exists.
- `analysis/*` does not import `lme.llm` / `lme.runner` / `openai`.
- Judge call hardcoded `temperature=0` in `lme/runner.py`.
- I1 in this environment: double `python3 -m analysis.report --group gate_s02` → identical HTML + `data.json`, matching audited `s03_group_a07`.
- Failure-class counts for A07 match `lme.metrics.failure_class` on predictions.
- Catalogue items **#3** (HTML vs data for accuracy/Δ/tokens strings), **#5** (acc axis 0–100 on inspected plots), **#11** (formats look consistent), **#12** (baseline pinned first), **#14** (regen identity here) pass or N/A as noted.

---

**Verdict:** NOT TRUSTWORTHY  
**Blocking:** (1) Group `p` is unlabeled Holm-adjusted; raw McNemar discarded (#1)  
**Report path:** return-only (executor saves to `spec/stages/s03-report-infra/audits/2026-10-30-audit-base-r1.md`)