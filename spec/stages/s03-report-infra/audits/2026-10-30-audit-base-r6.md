sha256: c86ac842b4feeff36ea9e4104b8d67c51a36f1614b274027030ce0849a6bd9fb

# audit-base audit - s03-report-infra - 2026-10-30

Snapshot: commit `97c2694891557ed8cc3f1d1d6c69a3def77d787a`; pin `results/lme/gate_s02.json` sha256 `0967718ac20a8357567b98b4c1b0a6c921bdd533a3aa383facd711de44c2d80e` (21 arches A01–A33); design approval `4f10ab6aa5d5cd9fdbcfcf8d92b70d3babf5b05f` (I13 asset hashes match HEAD); reports `s03_run_a07` (data.json `ddac4683051752aa…`, index `09a5497d94260ef9…`), `s03_compare_a05_a07` (`e9d3f1757b2425e2…` / `f55d9233b54c7b2a…`), `s03_group_a07` (`2cc4fc0bd29857c8…` / `5c99455040797c7d…`), `s03_group_a01` (`c9aa544e7131a7da…` / `cdb42edad9b3c598…`); screens dirs 21 PNGs each under `analysis/reports/<id>/screens/` (mtime ~2026-10-30T14:47Z). Round **r6** (past soft cap 4; fix_plan logs extras after r4/r5 BLOCKING findings).

Purpose: can the decision-maker read the correct conclusion from this report in about 2 minutes, and are the numbers behind it right? | Decision it feeds: may this report infra be used to compare configs inside the self-improving loop?

## Verdict
**TRUSTWORTHY WITH CAVEATS** — Vision Q1–Q4 from screenshots match `data.json` and independent recomputes; r5’s BLOCKING correct-`_abs` card bug is fixed (`f4f1d8a4_abs` absent from all four card sections); section 6 failure classes stay consistent with `recall_at_k` / remapped evidence (no false `retrieval_miss`); stats, PROXY/oracle gating, ESTIMATED cost discipline, I1/I13 hold. Residual caveats: `data.json` still omits card-level payloads, and this auditor could not click-test collapse/nav/theme in a live browser (screenshots + static HTML/JS only).

Overall: the measuring instrument is safe for loop config comparison **if** the loop honors the tags the report already emits (`INCONCLUSIVE`, `PROXY`, `ESTIMATED`, named baseline). No overclaiming `SIGNIFICANT`/`winner` on these debug8 reports. Confidence: **high** on numbers, card membership, and id-space failure classes; **medium** on interactive page behavior (not live-clicked this round).

Comprehension (screenshots / rendered page **before** `data.json`/source), ~1–2 min per report:

### s03_run_a07 (`tldr_fold_1366x768.png`, `sec_1_tldr.png`, `sec_5_cost.png`, `sec_6_fails.png`, `sec_9_cards.png`)
1. **Wins:** none — single run; subject/baseline **A07** @ 62.5% (n=8).
2. **Significant:** N/A pair; tags **BASELINE** + **PROXY** (`dense=hash256`).
3. **Cost:** **12.9k** tokens/q **ESTIMATED**, **2.0** calls/q; frontier omitted (estimated-only).
4. **Fails:** classes `abstention_error:2`, `evidence_present_wrong:1`; cards **multi-session (1), single-session-preference (1), temporal-reasoning (1)** — no `single-session-user` phantom. Baseline named **A07**.
- vs `data.json`: Q1–Q4 match. Card count 3 = failure-class sum 3. `f4f1d8a4_abs` not in HTML.

### s03_compare_a05_a07 (`tldr_fold_1366x768.png`, `sec_6_fails.png`, `sec_7_fixed.png`, `sec_9_cards.png`)
1. **Wins:** none.
2. **Significant:** `INCONCLUSIVE`, Δ **+0.0** pt \[+0.0, +0.0\], p=**1.00**, MDE **+22.1** pt.
3. **Cost:** A05 **13.8k** / A07 **12.9k** ESTIMATED, 2.0 calls/q; not measured frontier.
4. **Fails:** A07 `abstention_error:2, evidence_present_wrong:1`; A05 `evidence_present_wrong:3`; fixed/broken A05 0/0. Cards same three types. Baseline **A07**.
- vs `data.json`: match.

### s03_group_a07 (`tldr_fold_1366x768.png`, `full_1366x768_dark.png`, `sec_6_fails.png`, `sec_9_cards.png`)
1. **Wins:** none — all TL;DR lines `INCONCLUSIVE`.
2. **Significant:** A04 Δ **−50.0** \[−87.5, −12.5\], p=**0.12** (Holm **0.50**), MDE **+70.0** → `INCONCLUSIVE`; A01/A03/A05 Δ 0, p=1.00.
3. **Cost:** A01/A03 **105.4k**, A05 **13.8k**, A04 **164**, A07 **12.9k**, all ESTIMATED; frontier omitted; PROXY cost rows collapsed.
4. **Fails:** A07/A01 abs:2+epw:1; A03 abs:1+epw:2; A05 epw:3; A04 abs:7. Cards 7 qids across 6 types; `f4f1d8a4_abs` absent (`3d86fd0a` is the legitimate ssu failure under A04). Baseline **A07** (+ PROXY note).
- vs `data.json`: match.

### s03_group_a01 (`tldr_fold_1366x768.png`, `sec_6_fails.png`, `sec_9_cards.png`)
1. **Wins:** none.
2. **Significant:** A04 `INCONCLUSIVE` −50 pt p=0.12 (Holm **0.38**); A03/A05 `INCONCLUSIVE` Δ0; A12 **PROXY**.
3. **Cost:** ESTIMATED; A01 baseline **105.4k** tokens/q.
4. **Fails:** A01 abs:2+epw:1; A03 abs:1+epw:2; A05 epw:3; A04 abs:7. Baseline **A01** named in title/TL;DR.
- vs `data.json`: match.

§6 rules failed by number: **none blocking** from fold/plot screens for 15 (TL;DR above fold at 1366×768), 9 (acc axis 0–100), 16 (formats), 19 (cards collapsed). Dark theme readable in `full_1366x768_dark.png`. Invariants verified: **I1** (regen×2 under `/tmp/r6_i1_{a,b}` `cmp` OK; workspace artifacts byte-match regen), **I2** (no `openai`/`lme.llm`/`lme.runner` imports under `analysis/`), **I5** subset (McNemar A04 b01=4,b10=0 → p=0.125; identical pairs → p=1; bootstrap A07 [0.25,1.0]), **I6** (registry rebuild hash stable `c48133b497d4…`), **I7** (report acc = `metrics.json` on A01/A04/A05/A07), **I8** (same judge/prompt/split/setting among compared S runs; A02 oracle only in Proxy/Provenance), **I9** (A02 absent from sections 1–8 HTML; fake absent; stand-in PROXY tagged, never SIGNIFICANT), **I11** (`plot_lint` OK on `s03_run_a07` and `s03_group_a07`), **I12** pass (comprehension = data for all four Vision questions, including Q4 cards), **I13** (css/template/toggle/CHANGELOG/plot_style hashes = approval commit), **I14** (excl. label notes A07 83.3% n=6), **I15** (TL;DR/title name A07 vs A01). **I3/I4** N/A on historical pins (no `calls.jsonl`; costs ESTIMATED). pytest `tests/test_{stats,report,plot_lint}.py`: 17 passed.

Blocking, in order of impact:
None.

## Issues

### #1 `data.json` still omits question-card payloads — MAJOR
**What's wrong.** Brief contract: "`data.json` holds every number shown; HTML is rendered only from it." Card section shows per-qid gold/answer/judge/`failure_class`/recall for failures, but `data.json` has no `cards` (or equivalent) key—only aggregate `failure_class_counts` and `per_type`. HTML is built in parallel from run rows, not projected from `data.json`.

**Evidence.**
- `python3 -c "import json; print('cards' in json.load(open('analysis/reports/s03_run_a07/data.json')))"` → `False` on all four reports.
- HTML `s03_run_a07` `#cards` contains qids `0a995998`, `a89d7624`, `370a8ff4` with `class=` / `recall=` text not present anywhere in that `data.json`.
- Comment at `analysis/report.py` ~817 still claims “every number shown in HTML” while the export block (~859–886) never serializes card rows.

**Why it matters for the goal.** A loop agent that consumes only `data.json` cannot answer Vision Q4 at question grain (which questions / why). HTML path is complete, so Dmitry’s 2-minute read is fine; the dual-consumer promise is not. Severity **MAJOR** (not BLOCKING): decision-it-feeds still “yes” via HTML + tags; elevated from MINOR because the brief states this as an invariant-shaped contract and the loop’s second reader may prefer JSON.

**How it arises.** Card HTML is assembled into `cards_html` and injected into the template; the subsequent `data = {…}` export never includes that structure.

**Confidence.** High on the gap; medium on whether design freeze intentionally left cards HTML-only.

**How to verify or refute.**
```bash
python3 - <<'PY'
import json
from pathlib import Path
for rid in ['s03_run_a07','s03_compare_a05_a07','s03_group_a07','s03_group_a01']:
    d=json.load(open(f'analysis/reports/{rid}/data.json'))
    print(rid, 'cards' in d, 'keys', sorted(d))
PY
```
If `cards` (with qids + per-arch class/recall/answer) appears and matches HTML, this finding is wrong.

**Fix direction.** Serialize the same `card_ids` / per-arch row fields used for `cards_html` into `data.json`; optionally render HTML from that structure so the “HTML only from data.json” claim becomes true.

### #2 Accuracy “overall + 6 types + abstention” is a sibling matrix, not one table — MINOR
**What's wrong.** Brief report structure §2 describes one accuracy table whose columns are overall + 6 types + abstention. The shipped UI keeps overall (+Δ/p/tag/cost) in the main table and puts types + abstention in a separate “By question type” matrix under Accuracy (r5 #2 fix). Comprehension works; the literal column layout still differs from the brief.

**Evidence.** `sec_2_accuracy.png` / `tldr_fold_1366x768.png` on `s03_group_a07`: main headers `arch | acc [lo, hi] | Δ | p | tag | tokens/q | calls/q`; separate table with type columns and `abstention = 1/1`.

**Why it matters for the goal.** Does not change any verdict or Vision answer on these reports. MINOR vs brief wording; r5 treated the absence as MAJOR—now largely mitigated.

**How it arises.** Post-r5 matrix added beside the overall table instead of widening a single grid.

**Confidence.** High on the layout fact; low that Dmitry would reject it after freeze.

**How to verify or refute.** Diff brief §2 against Accuracy `<th>` lists; if approval/CHANGELOG accepts the split matrix, treat as NOTE.

**Fix direction.** Only if human wants strict brief columns; otherwise document the matrix as the approved layout in CHANGELOG.

### #3 plot_lint still skips bbox overlap (rule 7) — MINOR
**What's wrong.** Automated plot-lint does not fully enforce §6 rule 7 (bbox intersection). Visual screenshots for these four reports do not show catastrophic label overlap, but the invariant remains incomplete.

**Evidence.** Prior audits (r4/r5 #4) and `fix_plan.md` residual “plot_lint bbox rule 7 | CONFIRMED keep MINOR”. This round: `python3 -m analysis.plot_lint --report s03_group_a07` → `OK` without proving bbox coverage; Pareto screens (`plot_pareto_tokens.png`) look separable for n≤5 labelled points.

**Why it matters for the goal.** Future dense group plots could regress silently. MINOR while current audited plots look clean.

**How it arises.** Lint implementation gap.

**Confidence.** Medium (did not re-read plot_lint source line-by-line this round; relied on prior residual + OK exit).

**How to verify or refute.** Inspect `analysis/plot_lint.py` for renderer bbox tests; add a fixture with forced overlap and expect fail.

**Fix direction.** Implement bbox intersection via matplotlib renderer; keep as residual until then.

### #4 Live collapse / nav / theme not click-tested this round — NOTE
**What's wrong.** Orchestration asks the auditor to open HTML in the browser for collapse, nav, and dark toggle. This environment had screenshots (including dark full-page) and static HTML/JS, but no interactive browser session.

**Evidence.** `toggle.js` inlined; `localStorage` theme key `lme-report-theme`; nav `href="#…"` targets all resolve (`missing targets []`); `sec_9_cards.png` shows collapsed `<details>`; `full_1366x768_dark.png` readable. No click trace from this auditor.

**Why it matters for the goal.** Low residual risk of a JS regression. Catalogue #18. NOTE.

**How it arises.** Tooling limit for this subagent turn.

**Confidence.** High that static evidence is consistent with working UI; low certainty until clicked.

**How to verify or refute.** Open `file://…/index.html`, toggle theme, click nav + expand one card.

**Fix direction.** None for executor unless a click fails; then fix JS.

## What I could not check
- **Interactive browser actions** (collapse, nav scroll, theme toggle persistence): no live browser tool this turn. Risk: latent JS break. Mitigate: executor or next auditor click-tests once.
- **I3/I4 measured token sums:** historical gate pins have no `calls.jsonl` / `usage_captured`. Risk: measured path unexercised on real s02 folders (fixtures/tests cover it). Mitigate: first post-stage real run with usage.
- **val40 MDE expected band (6–10 pt):** audited reports are debug8 (n=8); MDE ~22–70 pt is expected here, not a stop trigger for the instrument.
- **plot_lint rule 7 implementation depth:** treated as known residual; did not re-audit every lint branch.

## Ambiguities and questions
1. **`data.json` completeness vs HTML-only cards.** Reading A: cards may stay HTML-only after freeze → #1 is NOTE. Reading B: brief contract is binding for loop JSON consumers → #1 stays MAJOR. **Who decides:** executor/human; recommend serializing cards if any loop path reads JSON only.
2. **Default baseline A07 is PROXY** (`dense=hash256`). Brief chooses A07 for ablation groups intentionally. Loop must not interpret PROXY baseline as a fully real dense retriever. Report tags this clearly—not a defect, but a usage rule for the decision-it-feeds line.

## Outside the inventory
- `/tmp/r6_i1_a`, `/tmp/r6_i1_b`: auditor regen trees for I1 (ephemeral).
- `results/lme/registry.jsonl` rebuilt during I6 check (derived; hash unchanged `c48133b497d4…`).
- Prior audits `audits/2026-10-30-audit-base-r{1–5}.md` (read after independent view); r5 BLOCKING #1 is the main delta this round verifies fixed.
- Matplotlib SVG xmlns/`creativecommons.org` URLs inside inline SVG metadata (not live CDN fetches; offline open still works).

## What I checked and found clean
- Comprehension Q1–Q4 vs `data.json` for all four report ids (I12 pass), including Q4 card types/counts.
- `f4f1d8a4_abs` absent from all report HTML; correct abs has `judge_label=True`, `failure_class=None`; cards use `failure_class is not None` ∪ fixed/broken.
- Independent `failure_class` counts match `data.json` for all 21 pinned arches; zero `retrieval_miss` with positive `recall_at_k`; remapped `answer_*`∩`sNNN` empty still yields `evidence_present_wrong` when recall=1.0 (e.g. A07 `0a995998`).
- McNemar / paired bootstrap / Holm / MDE / verdict tags for A05–A07, A04–A07, A01–A07, A04–A01, A05–A01 match reports.
- Accuracy = `metrics.json`; denom 8/8; label-notes excl. 5/6 = 83.3%.
- No `SIGNIFICANT`/`CHEAPER`/`winner` misuse; ESTIMATED tagged; measured frontier empty.
- A02 oracle only in section 10; stand-ins recomputed from config (`proxies_for`) so stale manifest PROXY on F-FULL (A01) correctly cleared.
- I1 byte-identity; I13 approval hashes; plot_lint OK; analysis import ban; judge `temperature=0` in `lme/runner.py:323`.
- Catalogue items 5, 6, 9, 13, 16, 17, 18: denominators intact; judge/prompt/split aligned; small-n CIs shown; baselines tagged; parse_fallback false on sampled fails; single split sha `74b522e2…`; provenance has arch/setting/models/hashes.
- Fixed/broken A04 vs A07: broken 4 ids match independent recompute.
- Dark + light fold screenshots; nav anchors resolve; cards collapsed in screenshots.
