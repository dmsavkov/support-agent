sha256: 9ca71cbeebe54b32d53cb4ee471188d7b4011cde7fe1b775c6edf08f5c83f537

# audit-base audit - s03-report-infra - 2026-10-30

Snapshot: commit `6b31210d9fbe950254d6e7caea6ee02adaad59d1`; pin `results/lme/gate_s02.json` sha256 `0967718ac20a8357567b98b4c1b0a6c921bdd533a3aa383facd711de44c2d80e` (21 arches A01–A33); design approval `4f10ab6aa5d5cd9fdbcfcf8d92b70d3babf5b05f` (I13 asset hashes match HEAD); reports `s03_run_a07` (data.json `16bfa8e5…`, index `6d765271…`), `s03_compare_a05_a07` (`778867ae…` / `6a853ed2…`), `s03_group_a07` (`95ac8ff4…` / `554528f8…`), `s03_group_a01` (`8095cb1a…` / `b5cecca2…`); screens dirs 21 PNGs each under `analysis/reports/<id>/screens/` (mtime ~2026-10-30T14:33Z; fold/full geometry 1366×768 and 1920×1080 verified). Round **r5** (past soft cap 4).

Purpose: can the decision-maker read the correct conclusion from this report in about 2 minutes, and are the numbers behind it right? | Decision it feeds: may this report infra be used to compare configs inside the self-improving loop?

## Verdict
**NOT TRUSTWORTHY** — stats, id-space-aware `failure_class` counts, baselines, PROXY/oracle gating, and I1/I13 hold, but every report’s question cards treat a **correct** `_abs` abstention (`f4f1d8a4_abs`) as a failure, so Vision Q4 from the card path (the path the brief says Dmitry opens) is wrong.

Overall: r4’s BLOCKING remapped-id `retrieval_miss` bug is **fixed** on this snapshot (section 6 now shows `evidence_present_wrong` / `retrieval_partial` consistent with `recall_at_k`). TL;DR correctly says no winner / `INCONCLUSIVE` with named baselines and `ESTIMATED` costs. The remaining blocker is card membership: `wrong = … or abstained` includes successful ABS abstentions (`judge_label=True`, `failure_class=None`). That systematically adds a `single-session-user (1)` “failure” group on all 21 pinned arches. Confidence: **high** on the card bug and on the id-space repair; **high** that accuracy/McNemar/MDE/Holm match independent recomputes.

Comprehension (screenshots / rendered page **before** `data.json`/source), ~1–2 min per report:

### s03_run_a07 (`tldr_fold_1366x768.png`, `sec_1_tldr.png`, `sec_5_cost.png`, `sec_6_fails.png`, `sec_9_cards.png`)
1. **Wins:** none — single run; subject/baseline **A07**.
2. **Significant:** N/A pair; tags **BASELINE** + **PROXY** (stand-in `dense=hash256`).
3. **Cost:** **12.9k** tokens/q **ESTIMATED**, **2.0** calls/q; frontier omitted (estimated-only).
4. **Fails:** classes `abstention_error:2`, `evidence_present_wrong:1`; cards show multi-session / single-session-preference / **single-session-user** / temporal-reasoning (1 each). Baseline named **A07**.
- vs `data.json`: Q1–Q3 and failure **classes** match. Q4 **types** from cards disagree with true failures (ssu card is not a failure) → I12 partial fail on Q4 types.

### s03_compare_a05_a07 (`tldr_fold_1366x768.png`, `sec_1_tldr.png`, `sec_6_fails.png`)
1. **Wins:** none.
2. **Significant:** `INCONCLUSIVE`, Δ **+0.0** pt \[+0.0, +0.0\], p=**1.00**, MDE **+22.1** pt.
3. **Cost:** A05 **13.8k** / A07 **12.9k** ESTIMATED, 2.0 calls/q; not measured frontier.
4. **Fails:** A07 `abstention_error:2, evidence_present_wrong:1`; A05 `evidence_present_wrong:3`. Baseline **A07**.
- vs `data.json`: match (including classes).

### s03_group_a07 (`tldr_fold_1366x768.png`, `sec_1_tldr.png`, `sec_6_fails.png`, `sec_7_fixed.png`)
1. **Wins:** none — all shown lines `INCONCLUSIVE`.
2. **Significant:** A04 Δ **−50.0** \[−87.5, −12.5\], p=**0.12** (Holm **0.50**), MDE **+70.0** → `INCONCLUSIVE`; A01/A03/A05 Δ 0, p=1.00.
3. **Cost:** A01/A03 **105.4k**, A05 **13.8k**, A04 **164**, A07 **12.9k**, all ESTIMATED; frontier omitted.
4. **Fails:** A07/A01 abs:2+epw:1; A03 abs:1+epw:2; A05 epw:3; A04 abs:7. Baseline **A07** (+ PROXY note).
- vs `data.json`: match for TL;DR/table/classes.

### s03_group_a01 (`tldr_fold_1366x768.png`, `sec_1_tldr.png`, `sec_6_fails.png`)
1. **Wins:** none.
2. **Significant:** A04 `INCONCLUSIVE` −50 pt p=0.12 (Holm **0.38**); A03/A05 `INCONCLUSIVE` Δ0; A12 **PROXY** −25 pt.
3. **Cost:** same order of magnitude / ESTIMATED tags as group A07 view.
4. **Fails:** A01 abs:2+epw:1; A03 abs:1+epw:2; A05 epw:3; A04 abs:7. Baseline **A01**.
- vs `data.json`: match.

§6 rules failed by number: **none blocking from fold/plot screens** for 15 (TL;DR above fold), 9 (acc axis 0–100), 16 (formats), 19 (cards collapsed; group scrollHeight≈4355px ≈5.7 screens at 1366×768). **Rule intent “cards only for failures” fails** via issue #1 (not a numbered plot rule). Invariants verified: **I1** (regen×2 `cmp` OK; audited artifacts byte-match `/tmp/s03_regen/<id>`), **I2** (no `openai`/`lme.llm`/`lme.runner` imports under `analysis/`), **I5** subset (McNemar A04 b01=4,b10=0 → p=0.125; identical → p=1), **I6** (registry rebuild hash stable `c48133b4…`), **I7** (report acc = `metrics.json` on checked arches), **I8** (same judge/split/setting among compared S runs; oracle excluded from 1–8), **I9** (A02 only in Proxy/Provenance; fake absent), **I11** (`plot_lint` OK on audited reports), **I13** (hashes = approval commit), **I14** (excl. label notes 83.3% on A07), **I15** (TL;DR names A07 vs A01). **I12** fails on Q4 card types (#1). **I3/I4** N/A on historical pins (no `calls.jsonl`; costs ESTIMATED).

Blocking, in order of impact:
1. Correct `_abs` abstention promoted into failure cards (#1)

## Issues

### #1 Correct ABS abstention listed as a failure card — BLOCKING
**What's wrong.** Question cards are supposed to be failures + fixed/broken only. The generator treats any `abstained=True` row as a card-worthy “wrong,” including `_abs` items that abstained correctly (`judge_label=True`, `failure_class=None`). On debug8 that always adds `f4f1d8a4_abs` under **single-session-user**, so section 9 shows four type groups while section 6 correctly counts only three failures.

**Evidence.**
- `analysis/report.py` card selection (baseline branch):
  `wrong = r.get("error") is not None or r.get("judge_label") is False or r.get("abstained")`
- A07 predictions: `f4f1d8a4_abs` has `judge_label=True`, `abstained=True`, `failure_class(row) is None`; real failures are `a89d7624` (abstention_error), `370a8ff4` (abstention_error), `0a995998` (evidence_present_wrong).
- Rendered HTML `s03_run_a07` cards section includes `f4f1d8a4_abs` with `judge=True class=None` alongside the three true failures (`sec_9_cards.png` shows four type groups including single-session-user).
- Same false positive on **all 21** pinned arches (`wrong_flag ∧ fc is None` → only `f4f1d8a4_abs`).
- Section 6 counts remain correct (`abstention_error:2, evidence_present_wrong:1` for A07) — tables and cards disagree.

**Why it matters for the goal.** Vision Q4 and the brief reading path (“opens 2–3 failure cards”) are how the loop learns *where* to intervene. A systematic phantom failure type (`single-session-user`) and a 4-vs-3 count mismatch teach the wrong slice. Standing purpose + decision-it-feeds: infra must not mislead config choice. Brief contrast pair / structure: “Cards only for failures + fixed/broken.” Severity **BLOCKING** for loop use (elevated by decision line; would still be MAJOR for a one-off exploratory glance because section 6 is right).

**How it arises.** Card filter uses raw `abstained` instead of the same predicate as scoring / `failure_class` (abstention **mismatch**: non-`_abs` abstained, or `_abs` answered). The no-baseline branch only checks `judge_label is False` / `error`, so the bug is specifically the `or r.get("abstained")` clause in the baseline-present path (all four audited report modes use a baseline).

**Confidence.** High. Would refute if cards were intentionally “all abstentions for inspection” (brief says otherwise) or if `f4f1d8a4_abs` were judged wrong on disk (it is not).

**How to verify or refute.**
```bash
python3 - <<'PY'
import json
from pathlib import Path
from lme.metrics import failure_class
pin=json.load(open('results/lme/gate_s02.json'))
rows=[json.loads(l) for l in open(f'results/lme/A07/{pin["A07"]}/predictions.jsonl')]
for r in rows:
    flag = r.get('error') is not None or r.get('judge_label') is False or r.get('abstained')
    fc = failure_class(r)
    if flag and fc is None:
        print('false positive', r['question_id'], r['judge_label'], r['abstained'])
PY
# Expect: f4f1d8a4_abs. After a fix, this prints nothing and s03_run_a07 cards omit single-session-user.
```
If `f4f1d8a4_abs` is absent from cards and section 6 still sums to n_wrong, this finding is wrong.

**Fix direction.** Define card membership as `failure_class(row) is not None` and/or fixed/broken vs baseline (`a_ok != b_ok` with the same correctness predicate as accuracy). Do not use bare `abstained`. Add a fixture with a correct `_abs` abstention; assert it is not in cards. Regen reports and re-shoot `sec_9_cards.png`.

### #2 Accuracy table omits per-type / abstention columns — MAJOR
**What's wrong.** Brief report structure §2 requires accuracy columns = overall + 6 `question_type`s + abstention. The shipped table only has overall `acc [lo, hi]`, Δ, p, tag, tokens/q, calls/q. Per-type lives only in the plot / `data.json` `per_type` blobs.

**Evidence.** HTML headers for Accuracy on `s03_group_a07`: `arch | acc [lo, hi] | Δ | p (McNemar, Holm) | tag | tokens/q | calls/q` (`sec_2_accuracy.png`). `data.json` runs carry `per_type` but the accuracy table renderer does not emit those cells.

**Why it matters for the goal.** Vision Q4 “which question types” is slower and easier to miss if it depends on scrolling to Per-type / cards. Not BLOCKING here because per-type plot + fails section exist and no SIGNIFICANT claim hinges on a hidden type. MAJOR vs brief must-have layout.

**How it arises.** Table builder in `analysis/report.py` never added type columns (plot-only path).

**Confidence.** High on the gap vs brief; medium on product severity if Dmitry accepted plot-only during design freeze.

**How to verify or refute.** Diff brief “Report structure” §2 against Accuracy `<th>` list. If design approval explicitly waived type columns, downgrade to NOTE.

**Fix direction.** Add compact type columns (or a second matrix table) from existing `per_type` / abstention breakdown; keep one number format.

### #3 Provenance rows omit some manifest fields in `data.json` — MINOR
**What's wrong.** Provenance entries expose `config_hash`, `split_sha256`, `git_sha`, judge ids (r4 null-hash issue fixed) but `arch` / `reader_model` / `setting` keys are absent or null in the exported provenance objects even though HTML/proxy lines show setting for oracle.

**Evidence.** `s03_run_a07` `data.json` → `provenance.runs[0]`: `config_hash=fe15ca7c…`, `split_sha256=74b522e2…`, `arch=None`, `setting=None` in the keys checked.

**Why it matters for the goal.** Weakens machine consumers of `data.json` for I8-like checks without opening manifests. Human HTML still usable. MINOR.

**How it arises.** `_run_provenance` export subset.

**Confidence.** Medium (schema may intentionally slim the export).

**How to verify or refute.** Compare `provenance.runs[*]` keys to brief provenance section list.

**Fix direction.** Include `arch`, `setting`, `reader_model`, `mode`, `proxies`/`standins` on each provenance row.

### #4 plot_lint still skips bbox overlap (rule 7) — MINOR
**What's wrong.** Prior r4 kept missing automated bbox intersection checks. Visual screenshots did not show catastrophic overlap on these four reports, but the invariant is incomplete.

**Evidence.** `fix_plan.md` r4 #3; `python3 -m analysis.plot_lint --report s03_group_a07` prints OK without exercising rule 7.

**Why it matters for the goal.** Hygiene for future dense groups. MINOR while screens look clean.

**Confidence.** High that automation is incomplete; low that current SVGs are unreadable.

**How to verify or refute.** Read `analysis/plot_lint.py` for rule 7 coverage.

**Fix direction.** Add renderer bbox test or document residual waiver.

## What I could not check
- **I3/I4 measured token/call sums** on gate pins: no `calls.jsonl`, `usage_captured` false; only ESTIMATED path. Risk: estimator bias; mitigated by tags and CHEAPER gated on measured. Check when a fixture/new run has usage.
- **`cache/budget_day.json` unchanged:** file absent in this environment. Risk: none observed for report path (report does not touch it).
- **v2 cache `usage` on new entries:** no `cache/llm/**/v2/**/*.json` present here. Risk: accounting for future measured runs unverified in this snapshot.
- **Cursor-native browser chrome:** interactivity verified with headless Chrome + `puppeteer-core` on `file://` (theme, details, nav targets); not the Cursor IDE browser widget. Screenshots themselves were executor-provided PNGs (looked at, not re-captured).
- **Full human contrast audit of dark theme (≥4.5:1 on every token):** dark screenshots reviewed qualitatively (`full_1366x768_dark.png`); no WCAG meter run.
- **val40/confirm150 scale:** only debug8 pins. MDE/power story untested at target split sizes (expected values cite val40).

## Ambiguities and questions
1. **Card definition vs abstention.** Reading A: any abstention is interesting → keep in cards (contradicts brief “failures only”). Reading B: cards ≡ `failure_class is not None` ∪ fixed/broken → #1 stays BLOCKING until fixed. **Executor** should implement B unless **human** amends the brief.
2. **Accuracy table vs per-type plot.** Reading A: design freeze accepted plot-only types → #2 NOTE. Reading B: brief structure still binding → #2 MAJOR. **Human** if it requires template change after freeze (I13/CHANGELOG).
3. **PROXY baseline A07 for ablation groups.** By design (fix_plan); loop must not treat PROXY baseline comparisons as `SIGNIFICANT` (already enforced). Not an issue; record that headline A01 baseline report is the non-proxy baseline view.

## Outside the inventory
- Headless audit scratch: `/tmp/s03_i1_{a,b}/`, `/tmp/s03_regen/`, `/tmp/puppeteer_audit/` — not product artifacts.
- Prior audits `audits/2026-10-30-audit-base-r{1–4}.md` and planted-bug test (read **after** independent view). r4 BLOCKING id-space issue is **resolved** on `6b31210` (section 6 / recomputed FC / no `retrieval_miss` in primary fails). r3 measured-frontier / stable colours / TL;DR Δ CI remain fixed. The ABS card false positive was **not** called in r1–r4 (they noted four card type groups without checking `f4f1d8a4_abs` correctness).
- `cache/budget_day.json` missing (inventory expected it).

## What I checked and found clean
- Comprehension Q1–Q3 match `data.json` on all four reports; baselines named (I15); no `SIGNIFICANT`/`winner` overclaim (catalogue 1).
- Independent McNemar/Δ/CI/MDE for A05/A04/A01 vs A07 and A04/A12/A03 vs A01 equal `data.json` (catalogue 2–3); Holm only over non-PROXY primaries (A04 Holm 0.50 with 4 primaries under A07; 0.38 with 3 under A01).
- `failure_class` after id-space fix: 0 mismatches vs report counts; naive ∩ would still invent 26 false `retrieval_miss` → `evidence_present_wrong` (plus 1 `retrieval_partial` on A25) — repair holds (Vision Q4 classes / catalogue-adjacent to 16).
- n=8 in = 8 out on every pin; errors counted wrong; label-notes excl. path present (items 5, 17; I14).
- Same judge model + judge_prompt + `sets/debug8.json` on all compared S runs (item 6); oracle A02 only in §10 (catalogue 16/I9).
- Small-n honesty: MDE ~22 pt on n=8; tags `INCONCLUSIVE` (item 9) — infra does not fake power.
- Stand-ins recomputed via `proxies_for(config)` (avoids stale F-FULL PROXY); CHEAPER only if both arms `tokens_source=measured` (catalogue 19).
- I1 byte-identity for HTML+data on run/compare/group×2 baselines; audited trees match regen.
- I13 design asset sha256 identical to approval commit `4f10ab6`.
- Theme toggle, collapsed `<details>`, all nav href targets exist (Chrome); PROXY blocks collapsed.
- `pytest` `tests/test_stats.py` `test_report.py` `test_plot_lint.py`: 16 passed.
- Judge call `temperature=0` hardcoded in `lme/runner.py`.
- Registry rebuild idempotent; plot_lint OK on audited reports; ESTIMATED frontier omitted caption present.

## Extension items 5, 6, 9, 13, 16, 17, 18
| # | Result |
|---|---|
| 5 Denominator drops | **Pass** — n=8 predictions = manifest n; accuracy counts errors wrong; FC counts sum to n_wrong (excluding the card FP which is presentation-only). |
| 6 Judge/scorer drift | **Pass** — all pins `poolside/laguna-s-2.1:free` + same `judge_prompt` hash; temperature=0 hardcoded. |
| 9 Small n / variance | **Pass as instrument** — CIs wide, MDE large, verdicts INCONCLUSIVE; does not invent winners on debug8. |
| 13 Unfair comparison / baseline | **Pass with note** — default A07 is PROXY (tagged); A01 headline baseline available; like-for-like split/judge. |
| 16 Parsing / post-processing | **Mixed** — id-space FC **pass**; card abstention predicate **fail → #1**. |
| 17 Data/sampling drift | **Pass** — identical question_id order across all 21 pins; one split file. |
| 18 Irreproducibility | **Pass** — I1, pin file, provenance hashes, approval commit recorded. |

n per arm (extension report addition): **8 in / 8 out / 0 excluded** on every pinned arch; excl.-label-notes views drop 2 ids (`370a8ff4`, `0a995998`) → n=6. Headline deltas: compare A05−A07 **+0.0 pt** CI \[0,0\] p=1; group A04−A07 **−50.0 pt** \[−87.5,−12.5\] p=0.125 Holm 0.5 — both `INCONCLUSIVE`. PROXY components: yes on baseline A07 and most retrieval arches (tagged); A02 oracle excluded from §1–8.
