sha256: aa7f0d34614be26513dd1a6112884461cf82e1935dbf6f01be59bf4e7de9bc5b

# audit-base audit - s03-report-infra - 2026-10-30

Snapshot: commit `5af7a0a63760045de761719d1fc5a7c8a71ed6aa`; pin `results/lme/gate_s02.json` sha256 `0967718ac20a8357567b98b4c1b0a6c921bdd533a3aa383facd711de44c2d80e` (21 arches A01–A33); design approval `4f10ab6aa5d5cd9fdbcfcf8d92b70d3babf5b05f` (I13 asset hashes match HEAD); reports `s03_run_a07` (data.json `e2d0ea5015f43288…`, index `09a5497d94260ef9…`), `s03_compare_a05_a07` (`3225571fc826350f…` / `f55d9233b54c7b2a…`), `s03_group_a07` (`267e4324d16d17b6…` / `5c99455040797c7d…`), `s03_group_a01` (`3086b664686d369f…` / `cdb42edad9b3c598…`); screens dirs 21 PNGs each under `analysis/reports/<id>/screens/`. Round **r7** (past soft cap 4; extras logged in fix_plan.md).

Purpose: can the decision-maker read the correct conclusion from this report in about 2 minutes, and are the numbers behind it right? | Decision it feeds: may this report infra be used to compare configs inside the self-improving loop?

## Verdict
**TRUSTWORTHY** — a fresh reader can answer the four Vision questions correctly from the screenshots in about two minutes; independent recomputes match `data.json` and the HTML; r6’s MAJOR (`data.json` omitting card payloads) is fixed on this snapshot; the instrument does not overclaim (`INCONCLUSIVE` / `PROXY` / `ESTIMATED`, no `SIGNIFICANT`/`CHEAPER`/`winner` on these runs). Safe for loop config comparison as long as the loop honors those tags and the named baseline.

Overall: stats, PROXY/oracle gating, estimated-cost discipline, failure cards, I1 byte-identity, and I13 freeze hold. Residual items are MINOR layout/hygiene and one NOTE on interactive click-testing in this environment. Confidence: **high** on numbers, comprehension, and card↔JSON sync; **medium** on live collapse/nav/theme clicks (static HTML/JS + dark screenshots only here).

Comprehension (screenshots / page first, before `data.json`/source), ~1–2 min per report:

### s03_run_a07 (`tldr_fold_1366x768.png`, `sec_1_tldr.png`, `sec_5_cost.png`, `sec_6_fails.png`, `plot_pareto.png`, `sec_9_cards.png`)
1. **Wins:** none — single run; subject **A07** @ **62.5 % (n=8)**.
2. **Significant:** N/A pair; tags **BASELINE** + **PROXY** (`dense=hash256`).
3. **Cost:** **12.9k** tokens/q **ESTIMATED**, **2.0** calls/q; frontier omitted (estimated-only caption on Pareto).
4. **Fails:** `abstention_error:2`, `evidence_present_wrong:1`; cards **multi-session (1), single-session-preference (1), temporal-reasoning (1)**. Baseline named **A07**.
- vs `data.json`: Q1–Q4 match. `cards` has those three qids; HTML contains them.

### s03_compare_a05_a07 (`tldr_fold_1366x768.png`, `sec_1_tldr.png`, `sec_5_cost.png`, `sec_6_fails.png`, `sec_7_fixed.png`, `plot_pareto.png`)
1. **Wins:** none.
2. **Significant:** `INCONCLUSIVE`, Δ **+0.0** pt \[+0.0, +0.0\], p=**1.00**, MDE **+22.1** pt.
3. **Cost:** A05 **13.8k** / A07 **12.9k** ESTIMATED, 2.0 calls/q; not a measured frontier.
4. **Fails:** A07 `abstention_error:2, evidence_present_wrong:1`; A05 `evidence_present_wrong:3`; fixed/broken A05 0/0. Baseline **A07**.
- vs `data.json`: match (b01=b10=0, p=1.0, mde≈0.221).

### s03_group_a07 (`tldr_fold_1366x768.png`, `sec_1_tldr.png`, `full_1366x768_dark.png`, `sec_5_cost.png`, `sec_6_fails.png`, `sec_8_methods.png`, `sec_9_cards.png`, `plot_pareto.png`, `plot_per_type.png`)
1. **Wins:** none — all TL;DR lines `INCONCLUSIVE`.
2. **Significant:** A04 Δ **−50.0** \[−87.5, −12.5\], p=**0.12** (Holm **0.50**), MDE **+70.0** → `INCONCLUSIVE`; A01/A03/A05 Δ 0, p=1.00 (Holm 1.00).
3. **Cost:** A01/A03 **105.4k**, A05 **13.8k**, A04 **164**, A07 **12.9k**, all ESTIMATED; frontier omitted; PROXY cost rows collapsed.
4. **Fails:** A07/A01 abs:2+epw:1; A03 abs:1+epw:2; A05 epw:3; A04 abs:7. Cards collapsed by type (7 qids). Baseline **A07** (+ PROXY stand-in note).
- vs `data.json`: match. Holm over the four non-PROXY primaries only.

### s03_group_a01 (`tldr_fold_1366x768.png`, `sec_1_tldr.png`, `sec_2_accuracy.png`, `sec_5_cost.png`, `sec_6_fails.png`, `sec_8_methods.png`, `full_1920x1080.png`)
1. **Wins:** none.
2. **Significant:** A04 `INCONCLUSIVE` −50 pt p=0.12 (Holm **0.38**); A03/A05 `INCONCLUSIVE` Δ0; fourth TL;DR line **A12 PROXY** (−25 pt). A07 is collapsed under PROXY (stand-in), not in the primary accuracy table — expected under recomputed stand-ins, not a wrong win call.
3. **Cost:** ESTIMATED; A01 baseline **105.4k** tokens/q; A05 **13.8k**; A04 **164**.
4. **Fails:** A01 abs:2+epw:1; A03 abs:1+epw:2; A05 epw:3; A04 abs:7. Baseline **A01** in title and TL;DR.
- vs `data.json`: match.

§6 rules failed by number: **none** that block the purpose. Fold shots (`tldr_fold_1366x768.png`) show TL;DR above the fold (rule 15). Pareto/per-type: axis units, n/split subtitle, accuracy 0–100, CI whiskers, ESTIMATED frontier omitted (rules 1–3, 5, 9). Formats consistent (rule 16). Cards collapsed (rule 19). Dark theme readable (`full_1366x768_dark.png`, rule 21). Colour collisions across arches sharing a palette slot are disambiguated by marker shape (`marker_for_arch`; A01=`s` vs A30=`o`, A05=`s` vs A29=`o`).

Invariants verified: **I1** (regen×2 under `/tmp/s03_i1_{a,b}` — `index.html`, `data.json`, and plot SVGs byte-identical to each other and to the workspace snapshot), **I2** (no `openai` / `lme.llm` / `lme.runner` imports under `analysis/`; HTML has no external script/link CDN), **I5** subset (McNemar b01=0,b10=6 → p=0.03125; all-1 CI degenerate; identical paired → Δ=0,p=1; A04 vs A07 b01=4,b10=0,p=0.125), **I6** (registry rebuild hash stable `c48133b497d4…`), **I7** (report accuracy = `metrics.json` on all pinned arches in these reports), **I8** (shared judge_prompt / judge_model / `sets/debug8.json` / setting=`s` among claimable compares; generator refuse path present), **I9** (A02 only in Proxy + Provenance; fake absent; stand-in PROXY never `SIGNIFICANT`), **I10** (`test_replay_miss_raises` passed), **I11** (`python3 -m analysis.plot_lint` OK on group reports), **I12** pass (comprehension = data for all four Vision questions on all four reports), **I13** (css/template/toggle/CHANGELOG/plot_style sha256 = approval commit), **I14** (excl. label notes A07/A01 83.3% n=6; A04 16.7%), **I15** (TL;DR/title name A07 vs A01). **I3/I4** N/A on historical pins (no `calls.jsonl`; costs ESTIMATED). pytest `tests/test_{stats,report,plot_lint}.py`: 17 passed.

Blocking, in order of impact:
None.

## Issues

### #1 Accuracy “overall + 6 types + abstention” is a sibling matrix, not one table — MINOR
**What's wrong.** Brief report structure §2 describes one accuracy table whose columns are overall + 6 types + abstention. The shipped UI keeps overall (+Δ/p/tag/cost) in the main table and puts types + abstention in a separate “By question type” matrix under Accuracy.

**Evidence.** Screens `sec_2_accuracy.png` / `tldr_fold_1366x768.png` on all four reports show the split. `analysis/report.py` builds the main `acc_row_for` table then appends a separate `<h3>By question type</h3>` matrix.

**Why it matters for the goal.** Comprehension still works (types are visible without scrolling far). Literal brief column layout is unmet; changing it would touch frozen template/CSS (I13).

**How it arises.** Compact primary table + type matrix chosen after freeze rather than widening the main table.

**Confidence.** High.

**How to verify or refute.** Diff the Accuracy section HTML against brief §2. If a single table carries overall + six types + abstention, this finding is wrong.

**Fix direction.** Only with a new design approval: merge type columns into the main accuracy table, or explicitly amend the brief to match the matrix layout.

### #2 Cost section lacks per-stage breakdown and a separate judge column — MINOR
**What's wrong.** Brief §5 asks for per-stage calls/tokens mean per question, cache hit rate, and judge cost in its own column. The shipped Cost table is arch × tokens/q × calls/q × source × real_calls, with caption “Judge cost included in calls.”

**Evidence.** `sec_5_cost.png` and `#cost` HTML on `s03_group_a07` (quoted caption). Historical pins have no `calls.jsonl`; tokens come from `estimate_from_prompts_md` (reader prompt text).

**Why it matters for the goal.** Vision Q3 (“at what cost”) is still answerable from tokens/q + ESTIMATED tags, and `CHEAPER` is not applied to estimated arms. Depth of §5 is incomplete for diagnosing which stage drives cost.

**How it arises.** Offline estimator is reader-prompt-centric; without measured `calls.jsonl`, per-stage usage is not available for these pins.

**Confidence.** High on the gap; medium on severity for loop use (tags already prevent overclaim).

**How to verify or refute.** Search Cost HTML for stage columns (`write`/`query`/`read`/`judge`). If present with judge separated, refute.

**Fix direction.** When `usage_captured` / `calls.jsonl` exist, add per-stage means and a judge-only column; keep the bundled caption only for estimated historical rows.

### #3 MDE rendered with delta-style leading “+” — MINOR
**What's wrong.** MDE is an absolute threshold, but TL;DR uses `fmt_delta_pt`, so copy reads `MDE +22.1 pt` / `MDE +70.0 pt`.

**Evidence.** `sec_1_tldr.png` on compare/group reports; `analysis/report.py` TL;DR builder calls `fmt_delta_pt(cmp['mde'])`.

**Why it matters for the goal.** Does not change the verdict tag; slightly muddies STE-like number hygiene (rule 16 spirit).

**How it arises.** Shared formatter for Δ and MDE.

**Confidence.** High.

**How to verify or refute.** If TL;DR shows `MDE 22.1 pt` without a sign, refute.

**Fix direction.** Format MDE with an absolute formatter (no forced sign).

### #4 “Primary (non-PROXY)” caption while baseline A07 is PROXY — MINOR
**What's wrong.** The by-type table caption says “Primary (non-PROXY) arches” even when the baseline row is tagged BASELINE+PROXY and kept in the primary block by the baseline exception.

**Evidence.** `s03_run_a07` / `s03_group_a07` Accuracy fold screens; `split_primary_proxy` keeps `baseline_arch` in primary regardless of PROXY tags.

**Why it matters for the goal.** Cosmetic inconsistency; PROXY tagging on the baseline row itself remains correct and visible.

**How it arises.** Caption assumes primary ≡ non-PROXY; code defines primary ≡ baseline ∪ non-PROXY.

**Confidence.** High.

**How to verify or refute.** If the caption says “baseline + non-PROXY” (or similar), refute.

**Fix direction.** Align caption wording with the actual primary rule.

### #5 Interactive collapse / nav / theme not click-tested here — NOTE
**What's wrong.** Catalogue item 18 asks for working collapse, nav anchors, and theme toggle. This environment has Chrome but no Puppeteer/Playwright/Selenium stack; checks were static (`toggle.js` inlined, `localStorage` key `lme-report-theme`, `<details>` present, nav `href="#…"`) plus dark screenshots.

**Evidence.** `analysis/report_assets/toggle.js`; HTML `details count` ≥1; `full_1366x768_dark.png` readable; no live click trace this round.

**Why it matters for the goal.** Low risk given simple vanilla JS and prior screenshot packs; residual uncertainty only.

**How it arises.** Automation gap in the audit VM, not an observed product failure.

**Confidence.** Medium (absence of click proof, not positive failure).

**How to verify or refute.** Open `file://…/index.html`, click Theme, a nav link, and a `<details>` summary; if all three work, this NOTE stays observational only.

**Fix direction.** Optional Playwright `shoot_report.py` smoke for toggle/nav/details if the audit loop needs it (already allowed by orchestration).

## What I could not check
- **Live browser clicks** for theme, nav scroll, and `<details>` open/close — no headed/automation browser integration in this subagent environment. Risk: latent JS breakage. Mitigated by static review + dark screenshots. Check: manual or Playwright click smoke.
- **I3/I4 token/call accounting identities** — pinned s02 runs have no `calls.jsonl` / `usage_captured`. Risk: measured-path bugs latent until a new real run. Check: fixture runs already covered by pytest; next real run with usage.
- **Full val40 / confirm150 group page length (rule 19 ~6 screens)** — artifacts are debug8 only. Risk: card/page bloat on larger splits. Check: regenerate `--group` on a val40 pin when available.
- **Human design taste beyond frozen hashes** — I13 hashes match approval commit; no new visual redesign audited as taste.

## Ambiguities and questions
- **PROXY source of truth: `manifest.proxies` vs `proxies_for(config.yaml)`.** Brief text says PROXY when `manifest.proxies` is non-empty. Code recomputes stand-ins from the run’s saved `config.yaml` via `proxies_for` (clears false PROXY on F-FULL/F-NONE A01/A03/A04; tags A25 C-TIERS even when manifest `proxies=[]`). Reading A: trust recomputed semantics (avoids stale manifests). Reading B: trust manifest only (brief letter). Verdict impact: under A (current code), A01 headline baseline is non-PROXY and A07 is PROXY — consistent with method semantics and prior REFUTED r1 #9. Executor/human already chose A in fix_plan; no change requested unless the brief is amended.
- **Whether debug8 ESTIMATED PROXY-heavy gate reports can “choose a winner” for the loop.** The instrument correctly says no winner. The loop still needs larger splits and measured tokens before a `SIGNIFICANT`/`CHEAPER` decision is possible. That is data readiness, not an infra defect.

## Outside the inventory
- `analysis/reports/<id>/plots/*.svg` (pareto_tokens, pareto_calls, per_type) — used; I1-checked; inventory implied via report dirs.
- `analysis/tokens_estimate.py` — offline estimator backing ESTIMATED costs; not named in the inventory list but on the report path.
- Prior round audits under `spec/stages/s03-report-infra/audits/` — read only after forming this view; r6 MAJOR on missing `cards` in `data.json` is addressed on commit `5af7a0a` (cards present and HTML-synced).
- `analysis/reports/README.md` — pointer only; not a generated report.

## What I checked and found clean
- Screenshot-first Vision Q1–Q4 for all four report ids match `data.json` (I12).
- Independent McNemar / paired bootstrap / MDE / Holm / verdict for A04/A05/A01 vs A07 and A04/A12 vs A01 equal `data.json`.
- Accuracy equals `metrics.json` for every arch in these reports (I7); n=8 in = 8 predictions out; no silent denominator drop (catalogue #5).
- All-ids vs excl-`sets/label_notes.json` accuracies (I14).
- Baselines named A07 / A01 in title and TL;DR (I15); no wrong-baseline overclaim (catalogue #20).
- No `SIGNIFICANT`, no `CHEAPER`, no prose “winner” except ESTIMATED-frontier caption (catalogue #1, #19).
- A02 oracle only in section 10 + provenance; absent from sections 1–8 (catalogue #16 / I9).
- Stand-in PROXY tagged; never `SIGNIFICANT`; estimated tokens tagged and excluded from measured frontier / CHEAPER.
- Failure_class recomputes match section 6 counts for A01/A04/A05/A07/A25; cards = failures ∪ fixed/broken; correct `_abs` abstention not listed as a failure card.
- `data.json` `cards` payloads present; every card qid appears in HTML (r6 #1 fixed).
- Judge temperature hardcoded `0` in `lme/runner.py` judge call.
- I1 double-regen to `/tmp` byte-identical to workspace artifacts; I13 design hashes unchanged since approval; plot_lint OK; 17 pytest tests green; ReplayMiss test green (I10).
- Judge model/prompt/split identical across all 21 pinned runs used in compares (catalogue #6, #17).
- Offline HTML: no CDN script/link; matplotlib SVG xmlns only.

---

TRUSTWORTHY — may this report infra be used to compare configs inside the self-improving loop? **Yes.**

Blocking: None.

Report path: return-only (executor saves verbatim to `spec/stages/s03-report-infra/audits/2026-10-30-audit-base-r7.md` with a `sha256:` line).
