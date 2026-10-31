# audit-trajectory audit - s04-advanced - 2026-10-31

Snapshot: branch `cursor/s04-phase1-d1-evrec-823a` @ `2f8f353b…` (HEAD ref); phase-2 claimable free reals `A72/20261030_230800`, `A62/20261030_230923`, `A47/20261030_231155`; EVREC/ORACLE screens `A62–A64/A52/A72/A47/A71` @ `20261030_2132*`; budget `results/lme/_budget/budget_day.json` day=`2026-10-30` count=`602`; approvals soft override to `950` for 2026-10-30/31. Handoff conclusions noted and disregarded after raw review. Shell unavailable in Ask mode — counts from file reads/greps only.

Purpose: Given phase-2 execution so far, continue / adjust / step back before more spend? | Decision it feeds: before phase-3 D3 A59/A61 real calls

## Verdict
**ADJUST** — phase 2 largely hit its goal (D5+D4 built, EVREC screen, A53 correctly skipped, free-only ultra debug8 for top configs, budget under soft 750 with human hard-cap approval), but execution order and D3 screening quality need fixes before more real spend.

Phase 2 is answering the brief: oracle routing did not beat A72 on EVREC, so skipping LLM classifier/A53 matches A6 and the expected-value stop; free reals exist for A47 (EVREC 1.0), A72 (baseline), and A62 (D4 temporal among the 0.875 ties); contaminated super-vl fallback runs were identified and set aside. The main process risks are (1) phase-3 fake/EVREC already started while phase-2 end audits are incomplete, and (2) A59’s EVREC-degraded 0.375 under FakeLLM extracts is not a trustworthy D3 screen. Confidence high on plan-fit and A53 skip; medium on exact day call composition (no shell sum).

Blocking, in order of impact:
1. Do not launch D3 real debug8 until phase-2 `audit-experiment-results` closes and A59 screen is not FakeLLM-degraded (#1)
2. None further for “phase 2 itself is broken”

### Alternatives (ADJUST)
**(a) Freeze D3 real; finish phase-2 audits only.** Cost ~0 API. Risk: delay. Tells you whether ultra free reals and A71/A52 tags are claim-safe before EXPERIMENTS. **Recommend first.**

**(b) Keep 0-call D3 prep, but re-proxy A59/A61 only with real write-cache / non-FakeLLM extracts before choosing real arms.** Cost 0–low. Risk: cache miss → still degraded. Tells you whether b10/tree deserve real debug8. **Recommend before any D3 real.**

**(c) Jump to D3 real A61 only (proxy EVREC-degraded 1.0) and skip A59.** Cost ~64–120+ calls. Risk: wrong ladder pick; A7 write-count unchecked. Low information relative to budget. **Not recommended.**

## Issues

### #1 Phase-3 work started before phase-2 end audits — MAJOR
**What's wrong.** Orchestration/plan: phase 2 ends with `audit-trajectory` then `audit-experiment-results` before EXPERIMENTS and before phase 3. `fix_plan.md` records that during the free-answerer outage, “phase 3 continues on fake/EVREC (0 calls).” Disk shows A59/A61 fake+proxy at `22:56` and an incomplete `A61/20261030_231402/` (config only, ultra reader) after phase-2 ultra reals.
**Evidence.** `fix_plan.md` “Free answerer outage”; `A59/20261030_225623`, `A61/20261030_225628` mode proxy; `A61/20261030_231402/config.yaml` present without metrics/manifest.
**Why it matters for the goal.** Cheap-first and audit-before-next-phase prevent spending D3 write budget on an unclosed phase-2 picture. 0-call prep is recoverable; starting D3 real now is not.
**How it arises.** Parallelism during reader outage; handoff still says “after audits,” but artifacts already lean forward.
**Confidence.** High.
**How to verify or refute.** If no D3 real folders with `mode=real` and `real_calls>0` exist, refute “real launched early”; confirm “prep started early” from the proxy timestamps. If `A61/231402` gains predictions before experiment-results audit lands, escalate.
**Fix direction.** Pause any D3 real; complete phase-2 experiment-results + fix_plan dispositions; only then open phase 3 real.

### #2 A59 EVREC-degraded 0.375 is FakeLLM-assembly noise — MAJOR (for phase-3 ranking)
**What's wrong.** A59 proxy reports `source_tag: EVREC-degraded`, `evidence_recall: 0.375`, `failure_class_counts.assembly_drop: 5`, `writer_calls: 41`. Same pattern as phase-1 A22: FakeLLM extracts make a bad retrieve/store screen. Using this to skip or deprioritize D3-b10 would mis-order the ladder.
**Evidence.** `results/lme/A59/20261030_225623/metrics.json`; contrast A61 same wave `evidence_recall: 1.0` but also `EVREC-degraded`. Brief expected D3-b10 ≈ 5 write calls/Q; 41 on n=8 is ladder-scale under batch, but quality metric is degraded.
**Why it matters for the goal.** Must-have A7/D3: real b10 after a meaningful screen; Vision “cheap configs first” assumes the free screen ranks the named method.
**How it arises.** Proxy replaces write LLM with FakeLLM/rule fallback when no cache.
**Confidence.** High that 0.375 is not about B-EXTRACT quality; medium whether A61’s 1.0 is luck vs tree path.
**How to verify or refute.** Replay A59 proxy with populated write cache / real extracts; if EVREC rises and assembly_drop falls, confirm. If still 0.375 with real facts, then method failure.
**Fix direction.** Do not pick phase-3 real arms from FakeLLM EVREC-degraded; require cache replay or a labeled non-ranking table (as with A22).

### #3 A53 skip is correct; document it as A6 evidence — NOTE (positive)
**What's wrong.** Nothing process-wrong; claim needs a durable artifact.
**Evidence.** No `results/lme/A53/`. A71 proxy `source_tag=ORACLE`, `evidence_recall=0.875`, `by_question_type` matches A72’s 0.875 pattern (SSU 0.5 miss on ABS side). Standalone A62–A64 EVREC all 0.875. Plan 2.3 / brief: no branch win → skip LLM classifier. `route.py::branch_overrides` does apply G-TEMPORAL / G-AGG / etc. on A71; EVREC still tied → retrieval context not improved; A62 free real also 0.75 vs A72 0.75.
**Why it matters.** Confirms cheap-first routing logic worked.
**Confidence.** High for skip; note EVREC cannot see answer-prompt gains, but A62 real covers temporal answer branch.
**Fix direction.** Write a one-page oracle step-1 / skip-A53 note into `_evrec/` or report before EXPERIMENTS rows.

### #4 Paid/fallback contamination burned calls; free-only path recovered — MAJOR (handled, watch next)
**What's wrong.** Early “success” reals used paid/stripped free reader: A72/`221842` and A62/`222746` have `fallback_used: true`, `reader_model: nvidia/nemotron-3.5-super-vl` (no `:free`). A47/`220915` `validation_failed` with 3 infra errors. Ultra re-runs are clean (`fallback_used: false`, `:free` ids).
**Evidence.** Manifests cited; `fix_plan.md` Free-only / Answerer swap; `phase2_free_ultra.md` marks contaminated runs non-claimable; budget day count 602 with soft override approval to 950.
**Why it matters.** A8 + user free-only; repeating this on D3 (~5× write calls/Q) wastes the day.
**Confidence.** High.
**Fix direction.** Before D3 real: assert `LME_ALLOW_PAID` unset, `fallback_used=false` on every scored row, abort run if reader model loses `:free`.

### #5 Rules classifier 0.54 is barely above the stop line — MINOR
**What's wrong.** S500 accuracy 0.54; KU recall ≈ 0.10; SSA recall ≈ 0.21. Expected value: stop if < 50%. Not a phase-2 blocker because step 2 is already skipped, but it is weak evidence for “rules ≫ chance.”
**Evidence.** `results/lme/_evrec/rules_classifier_s500.json`.
**Why it matters.** Must-have #5 wants the matrix; quality is marginal for any future routing revive.
**Confidence.** High on number; low that fixing rules changes phase-2 outcomes now.
**Fix direction.** Log matrix as done; do not reopen A53 on this score alone.

### #6 A62 manifest `real_calls=17` vs `calls.jsonl` 16 lines — MINOR
**What's wrong.** Accounting mismatch on the claimable temporal real.
**Evidence.** `A62/20261030_230923/manifest.json` `real_calls: 17`, `read: 9`; `calls.jsonl` has 8 read + 8 judge.
**Why it matters.** Per-role cost (A9) for EXPERIMENTS rows.
**Confidence.** Medium (could be unlogged retry).
**Fix direction.** Reconcile in experiment-results audit; don’t treat 17 vs 16 as a method signal.

### #7 Ultra free answerer: accuracy flat 0.75 across A47/A72/A62 — NOTE
**What's wrong.** Not a trajectory failure: n=8, same TR/MS misses (TR wrong or abstain; MS clothing count wrong). Shows debug8 cannot separate these methods under ultra.
**Evidence.** Three ultra `metrics.json` accuracy 0.75; predictions for `370a8ff4`, `0a995998`.
**Why it matters.** Don’t spend more phase-2 reals hoping for separation; phase 3 should stay b10-first and cache-aware.
**Confidence.** High.

## What I could not check
- Exact sum of all day’s `real_calls` into 602 (Ask mode blocked shell). Risk: residual unlisted real folders. Check: aggregate `manifest.real_calls` for `mode=real` on 2026-10-30.
- Whether `A61/231402` is an in-flight process (only config on disk). Risk: silent real start. Check: process list / new files under that stamp.
- Full git freeze-commit integrity vs dirty manifests (`git_dirty: true` on claimable runs). Risk: unreproducible pins. Check: `git status` at run time vs recorded sha.
- Cache hit rates across arches for shared writes (D3-relevant; phase 2 had write=0).

## Ambiguities and questions
1. **Is 0-call phase-3 prep during a phase-2 outage allowed?** Reading A (orchestration literal): no work past phase-2 end gate. Reading B (fix_plan outage note): yes if 0 calls. Verdict assumes B for past prep, A for any real D3. Executor/human should confirm.
2. **Among EVREC 0.875 ties, was A62 the right sole D4 real?** Reasonable (temporal branch + real check of answer overlay). A63/A64 reals would be low-value given flat ultra scores.

## Outside the inventory
- `results/lme/_evrec/phase2_free_ultra.md`, `rules_classifier_s500.json` (useful; add to orchestration inventory).
- Premature A59/A61 proxy dirs and `A61/20261030_231402/`.
- Contaminated/failed reals A47/`220915`, A47/`230216`, A72/`221842`, A62/`222746`, A47/`230155` (canary-sized).

## What I checked and found clean
- Plan frozen intent vs phase-2 tasks 2.1–2.4: done in substance; A53 absent.
- Human phase-1 approval and free-only / ultra swap recorded in `fix_plan.md` Approvals.
- Budget soft 602 ≤ 750; hard-cap override approved; no evidence of >950.
- Claimable ultra runs: `mode=real`, `sets/debug8.json`, same 8 qids, judge `lme-official@9e0b455f…`, `proxies=[]`, free models, `fallback_used=false`.
- A71 tagged `ORACLE`; D4/A52/A72/A47 proxy tagged `EVREC`; accuracy null on later EVREC metrics (phase-1 #4 fix visible on 2132* runs).
- Skipping further phase-2 reals is consistent with tied EVREC and tied ultra accuracy.

---

**Verdict: ADJUST**

**Blocking for next spend:** (1) no D3 real until phase-2 experiment-results audit + dispositions; (2) no A59 ranking from FakeLLM EVREC-degraded — replay with real/write-cache extracts first.

**Report path:** (text only; Ask mode — executor should save verbatim to `spec/stages/s04-advanced/audits/2026-10-31-audit-trajectory-r1.md` with sha256)

**Next trigger for audit-trajectory:** after phase-2 experiment-results is disposed in `fix_plan.md` and **before** any D3 `mode=real` with `real_calls>0`; also if day `budget_day.json` count exceeds 750 without a matching approval line, or if any scored run shows `fallback_used=true` / non-`:free` reader under the free-only constraint.
