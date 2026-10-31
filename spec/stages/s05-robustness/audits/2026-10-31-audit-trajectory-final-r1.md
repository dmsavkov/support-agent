sha256: 99447da83844cfe561b89417b3cd464fbdb9037114ba3cff1b77f79e05e5ce49

# audit-trajectory audit - s05-robustness - 2026-10-31

Snapshot: commit `177ac626db5c21fbd19d44a0429dc82d0dfc6356` (branch `cursor/s05-robustness-trial-f28d`; handoff named `~63743c1`, which is an ancestor; one later commit is the STOP→human packet). Auditor model: **inherit**. Runs / ledger: UTC-day `results/lme/_budget/budget_day.json` `{day:2026-10-31, count:249}` (sha256 prefix `4359515b…`, mtime frozen at last canary); soft approvals `{2026-10-31:700}`; S05 real canaries as in `checks/canaries.json` (sha `93af1525…`) plus orphan early `A72__d12_smoke3/20261031_125316` (Laguna). Key artifacts: LoCoMo EVREC `checks/evrec/locomo_full.json` (`n=1982`, `n_scored=1536`, `evidence_recall=0.8704427…`, `real_calls=0`); A59 clean `…/135218_b` write hits 6 / real write 0; A59 distractors `…/135904_b` write hits 6 / real write 1; post-fix A72 d12 Gemma `…/134540`; audits `d12_smoke3-r2` + `locomo-r3` + prior trajectory `mutations-datasets-r1`; `plan.md` sha256 `4089222c…` unchanged since freeze `426405c`.

Purpose: Given everything executed so far in this stage, should the executor continue as is, adjust, or step back? | Decision it feeds: CONTINUE / ADJUST / STEP BACK — final close checkpoint before human done-test.

Handoff note: the executor asserted “no new real calls; LoCoMo ~0.870; d12/locomo TRUSTWORTHY WITH CAVEATS; open = Approvals + deferred canaries.” Those claims were treated as pointers only and re-checked from raw manifests, budget file, EVREC metrics, and audit verdict lines.

## Verdict
**CONTINUE** — the execution trajectory is sound for handing the stage to human done-test review: free FakeLLM/EVREC path finished, S05 real traffic stayed canary-only, the prior ADJUST pause was honored (budget still 249; no real run after `2026-10-31T14:04:03Z`), A59 clean→distractors write-cache hits are demonstrated, LoCoMo scored-only EVREC ≈0.870 is committed, and remaining gaps are exactly the proposed human Approvals (AP6–AP8) plus deferred canaries—not further executor launch work today.

Overall picture: mutations + M + LoCoMo free signals exist; experiment-results audits for finished variants are TRUSTWORTHY WITH CAVEATS (d12 r2, LoCoMo r3 verified); trajectory ADJUST at mutations+datasets correctly stopped same-day free canaries under the cloud 200/day rule; offline follow-through (LoCoMo denom fix, EXPERIMENTS row, STOP packet) matches that ADJUST. Confidence **high** on call/budget/cache arithmetic and on “no unexpected post-pause real calls”; **medium** on done-test completeness until Dmitry closes AP6–AP8 (drop-rate, D5 noise, deferred canaries). This CONTINUE means *proceed to human review / do not launch more real calls*, not *resume the canary matrix today*.

Blocking, in order of impact:
None for this decision (final close → human). Standing constraints that would become BLOCKING if the executor launched more free canaries today are listed as MAJOR below.

Re-check: call `audit-trajectory` again **before the first real canary on the next UTC day** (or before any same-day canary if AP8 waives free-200); immediately on any non-canary real call, any `budget_day.count` increase without a matching canary success, or if A59 write hits regress to 0 on a clean→frozen-evidence mutation under Gemma.

## Issues

### #1 Free-day count still 249 > 200; pause must hold until UTC reset or AP8 - MAJOR
**What's wrong.** Cloud free-only cap is 200/UTC day (`orchestration.md` Mechanics; brief A12). `budget_day.json` remains `count:249` with mtime identical to the last canary (`A59__distractors_smoke3/20261031_135904_b` at `2026-10-31T14:04:03Z`). Soft architecture approval `700` does not erase the free-only rule. The prior mutations+datasets trajectory correctly ADJUST’d; since then there are **zero** `mode=real` manifests with `created_at >= 14:04:10Z`.

**Evidence.** `results/lme/_budget/budget_day.json` → `{"day":"2026-10-31","count":249}`; `approvals.json` → `"2026-10-31":700`. Scan of all `20261031_*` real manifests: last S05 success is distractors at 14:04; after ADJUST commit `23e2784` (14:18) only offline work (e.g. `A72B__d12_debug8` fake/proxy `141456`/`141457`, `real_calls=0`). S05 `__` canary real sum including early Laguna d12 = **29**; `canaries.json` lists 9 runs summing to **27** (omits early d12). Non-S05 morning real runs (~207 in surviving manifests) dominate the day count; ledger still **13** ahead of summed surviving real manifests (249−236)—same hole as traj2 #5.

**Why it matters for the goal.** For *this* decision (close → human), overage with pause honored is not a reason to STEP BACK. It remains MAJOR as a standing A12 constraint: any same-day canary without an explicit free-200 waiver would fail the brief day rule and undo the ADJUST.

**How it arises.** Pre-s05 s04/gate real traffic + S05 canaries on the same UTC day; free-only cloud policy stricter than soft 750/700.

**Confidence.** High on 249 and on no post-14:04 real runs. Medium on the 13-call hole (conservative over-count; no hidden S05 non-canary success found in `__` folders).

**How to verify or refute.** `cat results/lme/_budget/budget_day.json`; re-scan `mode==real` manifests for `created_at` after 14:04. If count rose without a new canary folder, promote to BLOCKING. If count ≤200 after UTC day change, this issue expires for next-day canaries.

**Fix direction.** Keep STOP; do not launch canaries today without AP8. Next UTC day: optional M / LoCoMo / A59-d12 under Gemma, replay for repeats.

### #2 Canary matrix incomplete by design; deferred under AP8 - MAJOR (done-test / A13, not launch)
**What's wrong.** Done-test / A13 still lack live canaries for `m_smoke3`, `locomo_smoke3`, and `A59__d12_smoke3`. `checks/done-test-snapshot.json` lists them under `canaries_missing_optional`. Offline A59-d12 session-identity proof exists (`checks/a59-d12-write-cache-offline.json`, `all_sessions_identical: true`) but is not a live hit-rate canary.

**Evidence.** `canaries.json` has A72 for clean+5 mutations and A59 for noise/clean/distractors only. No `A72__m_*` / `A72__locomo_*` / `A59__d12_*` real success dirs. LoCoMo r3 MAJOR #1: no real canary. fix_plan AP8 **PROPOSED** deferral.

**Why it matters for the goal.** Vision item (3) “real reader sane on each” is unmet for M/LoCoMo and for A59-on-d12. Severity MAJOR for claiming the done test fully green; **not** BLOCKING for CONTINUE→human because AP8 + STOP packet already escalate that gap to Dmitry, and free-day forbids finishing it today.

**How it arises.** Budget ADJUST + free 429/judge churn; executor chose offline close over more free calls.

**Confidence.** High that canaries are missing; high that deferral is recorded.

**How to verify or refute.** Grep `results/lme/A72__*locomo*` / `A59__d12*` for `mode=real` success. If found with Gemma and ≤40 calls, refute “missing.”

**Fix direction.** Human: accept AP8 or ask for next-day canaries. Executor: do not fill the gap today.

### #3 Drop-rate >25% and A59 noise 0 write hits still lack Approvals lines - MAJOR (brief stop / human)
**What's wrong.** `deletion_debug8` and `date_shift_debug8` each keep 4/8 (50% drop) — above brief stop “>25% dropped.” Continuation used kept-subset only (matrix notes this). A59 noise canary `20261031_124504` has `cache_hits.write=0` and `real_calls=10` (8 write); D5 documents batch-window misses. A59 clean→distractors later proves content-keyed hits (6/6 and 6+1). AP6/AP7 are **pending human**, not approved.

**Evidence.** `checks/deletion_debug8.log.json` `n_kept=4` `n_dropped=4`; `date_shift_debug8` same. `stability-matrix.md` rows for those variants. A59 noise manifest `cache_hits.write=0`. A59 clean/distractors manifests as above. fix_plan Approvals AP6/AP7 `pending human`.

**Why it matters for the goal.** Intent allows dropping doubtful items, but the stop line exists so narrowing is escalated. Trajectory already continued under AP4 “full build”; explicit waiver lines are still open. For final close, this is MAJOR for *done-test signoff*, not a reason to replan execution.

**How it arises.** Short-answer deletion filter; relative/weekday date-shift skips; A59 `batch_n=10` hashes noisy neighbours into the batch prompt (D5).

**Confidence.** High on rates and on missing Approval rows.

**How to verify or refute.** If Approvals gains signed AP6/AP7, demote to NOTE. If human rejects, STEP BACK on those variant claims and regenerate with softer rules.

**Fix direction.** Human sign AP6/AP7 (or rewrite). Do not spend more A59 noise canaries.

### #4 Second real A72 d12 canary (Laguna then Gemma) vs replay discipline - MAJOR (carried, process)
**What's wrong.** `A72__d12_smoke3` has two successful real runs: `125316` (Laguna, 2 calls) and `134540` (Gemma 26b fallback, 2 calls). A12/AP1: repeats should be `--mode replay` unless asked. SC8 judge change makes a post-fix re-canary understandable; it still burned 2 extra free calls on a day already over 200. `canaries.json` correctly points only at `134540` now (d12 r2’s registry complaint partially cleared).

**Evidence.** Both manifests `status=success`, `mode=real`, `real_calls=2`. Registry lists only Gemma path.

**Why it matters for the goal.** Small absolute waste; pattern risk under free-day pressure. Not BLOCKING for human close.

**How it arises.** SC8 replaced Laguna mid-stage after OpenRouter removal; executor re-ran real instead of replay+judge-only path.

**Confidence.** High.

**How to verify or refute.** If Dmitry asked for a new real d12 canary after SC8, demote to NOTE.

**Fix direction.** Future judge swaps: replay first; new real only with ask or when replay cannot validate the new judge.

### #5 Deletion debug8 headline EVREC 0.25 vs mean recall_at_k 0.0 - MAJOR (reporting hygiene, carried)
**What's wrong.** Matrix/summary show deletion_debug8 EVREC 0.250 while every kept row has `recall_at_k=0.0`. The 0.25 is `n_correct/n_scored` with one native `*_abs` row judged True (abstention polarity), not residual gold evidence.

**Evidence.** Predictions `A72B__deletion_debug8/20261031_123453`: four rows, all `recall_at_k=0.0`; metrics `evidence_recall=0.25`, `n_correct=1`. Matrix note already warns. Smoke3 deletion EVREC 0.0 as expected.

**Why it matters for the goal.** Naive reading trips “deletion EVREC > 0 → stop.” Mechanism is aggregation, not a failed deletion rule on those rows. Carried MAJOR for metric hygiene at close.

**How it arises.** Mixing deletion-abstention rows with native `_abs` polarity in one EVREC mean.

**Confidence.** High (recomputed from predictions).

**How to verify or refute.** If any deletion row without `_abs` has `recall_at_k>0` or gold string still in history, promote to BLOCKING label issue.

**Fix direction.** Report deletion as mean `recall_at_k` / abstention rows only; keep matrix footnote until then.

### #6 Done-test checklist artifact stale vs post-r3 reality - MINOR
**What's wrong.** `checks/done-test-checklist.json` (`generated_at` 14:23:21Z) still says item 7 “LoCoMo r3 in flight” and item 8 “LoCoMo pending r3”, while `audits/…-locomo-r3.md` exists (sha `fdfce761…`) and EXPERIMENTS has `s05-locomo` Keep (caveats). Snapshot sibling is more accurate (`open_human` lists Approvals + optional canaries).

**Evidence.** Checklist strings vs `locomo-r3` file present; EXPERIMENTS row at line for `s05-locomo` with EVREC 0.870.

**Why it matters for the goal.** Dmitry’s 2-minute matrix pass could mistrust ledger hygiene; does not change call/EVREC facts.

**How it arises.** Checklist written mid-close, not refreshed after r3 save / STOP packet.

**Confidence.** High.

**How to verify or refute.** If checklist regenerated to match r3 + AP6–AP8 open list, refute.

**Fix direction.** Executor: one offline refresh of checklist/snapshot after saving this audit (no API).

### #7 Gemma canaries used free→free 26B fallback, not primary 31B - NOTE
**What's wrong.** SC8/AP5 configure `google/gemma-4-31b-it:free` with fallback `gemma-4-26b-a4b-it:free`. Post-SC8 canaries (`A72__d12` 134540, `A59__clean` 135218_b, `A59__distractors` 135904_b) all show `judge_model_configured=…31b…`, `judge_model=…26b…`, `fallback_used=true`. Early A72 canaries remain Laguna (pre-SC8).

**Evidence.** Manifests and `checks/models-used.json` policy string.

**Why it matters for the goal.** Architecture flags fallbacks; canary answers still scored correct on n=1. Taste whether A13 “sane canary under SC8” requires primary 31B to serve once.

**How it arises.** Free-pool 429s after waits (executor policy: free→free after 3 waits).

**Confidence.** High on models used; low that this blocks done-test if human accepts fallback.

**How to verify or refute.** Next-day canary with `fallback_used=false` and judge 31B closes the note.

**Fix direction.** Optional one replay/new canary next day when 31B is healthy; do not thrash today.

## What I could not check
- **Live OpenRouter / whether 31B would serve now.** Read-only, no API. Risk: optional. Check: human or next-day canary.
- **Full original-byte A1 rehash of large HF dumps.** Relied on `checks/acceptance-offline.json` / `original-hashes*.json` already true. Risk: low if those files uncompromised.
- **Whether Dmitry verbally waived drop-rate/D5/free-200 in chat outside Approvals.** Only Approvals table visible; AP6–AP8 still `pending human`. Risk: false MAJOR if already waived verbally. Check: human one-line Approvals.
- **Complete provenance of the 13-call budget hole.** Surviving real manifests sum 236; counter 249. Risk: undocumented failed/deleted runs. Check: any deleted run dirs or budget increment logs (none found in tree).

## Ambiguities and questions
1. **Does CONTINUE here mean “done-test green”?** Reading A (this audit): no — CONTINUE means trajectory is fit for *human* done-test adjudication; open Approvals and deferred canaries keep the formal done test incomplete. Reading B: CONTINUE implies executor should keep building. **Implies:** A → stop launches; B → would be wrong under free-day. **Human/executor:** treat as A (matches STOP packet).
2. **AP4 “full build to completion” vs brief >25% drop / free-200?** Reading A: AP4 does not waive those stops → AP6–AP8 still required. Reading B: AP4 already waived → demote #1/#3. **Human decides** via AP6–AP8.
3. **Is offline A59-d12 proof enough for A11 on d12?** Reading A (AP8): yes for close. Reading B: live A59 d12 canary still required for A13. **Human decides.**

## Outside the inventory
- Untracked / incomplete run dirs: `A59__clean_smoke3/20261031_132518{_b}`, `A59__distractors_smoke3/20261031_130600`, early LoCoMo `20261031_131219` partial `items/` — not in canaries registry; mid-flight leftovers. Matter for hygiene; do not alter call totals if unused.
- Early Laguna `A72__d12_smoke3/20261031_125316` success not in `canaries.json` but real-billed — inventory gap (see #4).
- No `audits/*-audit-trajectory-final*` file yet (this report is the final trajectory checkpoint; executor saves it).
- Orchestration also schedules a final `audit-experiment-results` (whole stage); that is a sibling correctness audit, not substituted by this process audit.

## What I checked and found clean
- **Real calls = canaries only (S05 `__` arches):** every `mode=real` success under `A72__*` / `A59__*` is a listed canary arch; all FakeLLM/proxy `A72B__*` on 2026-10-31 have `real_calls=0`.
- **Post-ADJUST pause:** no real runs after last canary; budget mtime frozen; only offline fake/proxy (d12_debug8 refresh).
- **A59 clean→distractors write cache:** clean 6 hits / 0 real writes; distractors 6 hits / 1 real write (insert); offline `a59-write-cache-offline.json` `pass:true`.
- **Cache key construction:** `cache_key_prefix` omits variant/path (`lme/runner.py` L134–136); `_cache_path` blob is setting/model/prompt/messages/max_tokens/temperature (`lme/llm.py` L282–296); manifests `cache_key_prefix=setting=s|arch=A59|…` without variant string.
- **Judge SC8 config:** `configs/base.yaml` judge `google/gemma-4-31b-it:free` + 26b fallback; matches AP5/SC8.
- **LoCoMo EVREC scored-only ≈0.870:** metrics `1337/1536=0.8704427`; 446 rows `judge_raw=skip` / `deletion_abstention=true` / empty evidence = cat-5 adversarial count in `locomo_meta.json`; proxy `real_calls=0`, `source_tag=EVREC`, accuracy null.
- **EVREC vs clean trend (mutations):** deletion smoke3 0.0; distractors/noise/d12 flat vs clean on smoke3; date_shift kept-subset flat; debug8 drops only where kept-subset / reporting caveats apply — no unexpected free-signal collapse.
- **plan.md frozen:** sha256 match to `426405c` content.
- **d12 r2 + locomo r3 verdicts:** TRUSTWORTHY WITH CAVEATS (files present; EXPERIMENTS rows Keep caveats).
- **Run order:** FakeLLM/EVREC roughly clean → deletion → distractors → date_shift → noise → d12 → LoCoMo → M — matches `plan.md` full-build order more than the agent-graph’s date-shift-first line; small→large smoke then debug respected; no evidence of paid/non-canary drift.
- **Open items match human packet:** fix_plan open = Approvals AP6–AP8 + deferred canaries + done-test signoff + budget-hole document; STOP→human asks those three questions; no executor-owned BLOCKING left that requires more same-day real calls.

---

**CONTINUE** — hand to human done-test; do not launch more real/free canaries today (249>200) without AP8.

Blocking: None for this decision.

Report path: return-only (executor should save as `spec/stages/s05-robustness/audits/2026-10-31-audit-trajectory-final-r1.md` with `sha256:`).
