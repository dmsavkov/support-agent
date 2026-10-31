sha256: a55b42c2b8f8f01f1d72a2bc94e2929034d65dfda4b1af02dc3996ea5c947fb9

# audit-trajectory audit - s05-robustness - 2026-10-31

Snapshot: commit `33d2bc73f7af61ffff2e7f9dba9fe8b3ca5d46e7` on `cursor/s05-robustness-trial-f28d` (working tree dirty: LoCoMo/d12 EVREC metric edits in `lme/runner.py`, `checks/evrec/*`, `stability-matrix.md`, untracked incomplete `A59__clean_smoke3/20261031_132518{_b}`); prior mutations-block trajectory at `audits/2026-10-31-audit-trajectory-mutations-r1.md` (commit `87ffb01`, budget 242). Key artifacts:
- `results/lme/_budget/budget_day.json` sha256 `4359515b6a676132…` — `{"day":"2026-10-31","count":249}`
- `checks/canaries.json` sha256 `93af1525617953e2…` — 9 success rows, Σ `real_calls` **27**
- `checks/models-used.json` sha256 `9f0cfa28e438827a…` — same 9 runs, Σ **27**
- `checks/done-test-snapshot.json` sha256 `d032a62193f89b31…` — missing canaries: `m_smoke3`, `locomo_smoke3`, `A59__d12_smoke3`
- Gemma canaries: `A72__d12_smoke3/20261031_134540` (manifest `958fd99b…`), `A59__clean_smoke3/20261031_135218_b` (`a3cd1781…`), `A59__distractors_smoke3/20261031_135904_b` (`39f755aa…`)
- Pre-SC8 Laguna A72 canaries + `A59__noise_smoke3/20261031_124504` (`bad935ab…`); extra Laguna d12 real `…/20261031_125316` (`afb86a2f…`, **not** in `canaries.json`)
- Cache code `lme/llm.py` `_cache_path` sha256 `fe344e79…`; judge policy `configs/base.yaml` sha256 `01841943…`
- `plan.md` unchanged vs freeze `426405c` (`git diff 426405c -- plan.md` → empty)
- Auditor model: **inherit** (fresh context; no resume)

Purpose: Given everything executed so far in this stage, should the executor continue as is, adjust, or step back? | Decision it feeds: CONTINUE / ADJUST / STEP BACK before more calls?

Handoff note: the executor listed facts to verify (canaries-only, budget ~249, SC8/AP5 Gemma+fallback, recent Gemma canaries, Laguna historical, A59 noise D5, free 429→26B). Treated as pointers only; conclusions below are from raw manifests/`calls.jsonl`/budget/code.

## Verdict
**ADJUST** — the stage’s free path (FakeLLM → EVREC → one canary) and content-keyed write cache are working where tested, and there are **no unexpected non-canary real calls** in s05 variant arches; but do **not** launch more real/free calls on this UTC day: free-only day count is **249 > 200**, missing M/LoCoMo (and A59 d12) canaries remain, LoCoMo EVREC is mid-fix and still not trustworthy as a headline, and open brief stop-triggers (drop rates; noise A59 0 write hits under D5) still need an explicit human close before citing the matrix as done.

Since the mutations-block trajectory (ADJUST at budget 242), the executor correctly landed the three Gemma canaries that unblock the A59 write-cache claim (`clean` 6/6 hits; `distractors` 6 hits + 1 insert miss) and refreshed d12 under SC8. That improves cache evidence. It does **not** clear the free-day overage or finish the datasets canary matrix. Confidence **high** on call/cache/budget arithmetic; **medium** on whether AP4 “full build to completion” was meant to waive the >25% drop stop and the free-200 line (not in Approvals).

Blocking, in order of impact:
1. Free-only day over cap — pause further real calls (#1)
2. Datasets / A59-d12 canary matrix still open while LoCoMo EVREC dirty (#2)
3. Brief stop-triggers (drop rates; noise A59 0 write hits) still without human waiver (#3)

## Issues

### #1 Free-only cloud day still over 200 after Gemma canaries - BLOCKING
**What's wrong.** Brief A12 and `orchestration.md` Mechanics set free-only cloud runs at **≤200/UTC day**. `budget_day.json` is **249** for `2026-10-31`. Approvals file has `"2026-10-31": 700` (soft/general path toward the 750/950 caps), **not** a free-200 waiver. Summing every `mode=real` manifest with `created_at` on 2026-10-31 yields **236** HTTP-accounted calls; s05 `__` arches contribute **29** (canaries.json’s 27 plus the extra Laguna d12 `125316`). Pre-s05 base arches alone are ~207. The executor nonetheless continued Gemma canaries after the prior trajectory already flagged pause-at-242.

**Evidence.**
- `results/lme/_budget/budget_day.json`: `{"day":"2026-10-31","count":249}`
- Manifest sum 2026-10-31 real: **236**; `__` real: **29**; gap **13** vs budget (see #5)
- Git budget trail: `3f4b57c`→207, `5e3487d`→242, `33d2bc7`→249 (+7 matches Gemma trio 2+2+3)
- `results/lme/_budget/approvals.json`: `2026-10-31: 700`
- `orchestration.md` L90; brief A12 free-only 200/day

**Why it matters for the goal.** The decision is explicitly “before more calls?”. Launching M/LoCoMo/A59-d12 canaries today repeats a known rule breach. Severity BLOCKING for that decision (would be MAJOR if the question were only “are mutation labels OK?”).

**How it arises.** Most of the day was spent before s05 (`~207`). s05 kept to canaries but did not stop at 200; SC8 Gemma 429s burned wall-clock and incomplete dirs; three successful Gemma canaries added +7 after the mutations trajectory pause recommendation.

**Confidence.** High on 249>200 and on canary-only shape of s05 real spend; medium on whether Dmitry’s chat AP4 silently waived free-200 (not recorded under Approvals).

**How to verify or refute.** Re-read `budget_day.json`. If count ≤200 or `fix_plan` Approvals gains an explicit free-day exception line + matching approvals entry, demote. If a new `__` `mode=real` run appears before UTC rollover without that waiver, promote toward STEP BACK.

**Fix direction.** Pause real calls until next UTC day (or get an explicit free-200 exception in `fix_plan` + approvals). Spend the pause on offline LoCoMo EVREC/denominator fix and stale HTML. When resuming: only missing canaries, prefer `--mode replay` where the judge/model pin allows.

**Alternatives (for ADJUST #1–#2 jointly).**
- **(a) Pause real until UTC reset; offline-first.** Cost: ~0 calls today; risk: slips canary close by one free-day; tells you LoCoMo EVREC truth before paying. **Recommend.**
- **(b) Human free-day waiver now; launch M+LoCoMo A72 canaries (~4 calls) under Gemma 26B fallback.** Cost: small; risk: another 429 thrash / incomplete dirs; tells you reader sanity on transfer sets today.
- **(c) STEP BACK / freeze stage until drop-rate + LoCoMo metric + free-cap policy are human-closed.** Cost: delay; risk: over-stopping a mostly-healthy canary machine; tells you policy clarity before any more spend.

### #2 Required canary matrix still incomplete; LoCoMo free signal mid-repair - BLOCKING (for “more calls / done-test close”)
**What's wrong.** Combined mutations+datasets checkpoint expects the canary story for finished variants. `done-test-snapshot.json` still lists missing: `m_smoke3`, `locomo_smoke3`, `A59__d12_smoke3`. No `A72__m_*` / `A72__locomo_*` real run dirs exist (only `A72B__*` fake/proxy at `real_calls=0`). LoCoMo experiment-results r2 is **NOT TRUSTWORTHY** (cat-5 rows still deflate headline `evidence_recall`); working tree shows an in-flight fix (`locomo_full` dirty metrics now `evidence_recall≈0.870` on `n_scored=1536` vs committed matrix **0.675**). d12 r2 is TRUSTWORTHY WITH CAVEATS but A16 HTML was stale at audit time (dirty tree now touches `mutation-diff-smoke3.html`).

**Evidence.**
- `checks/done-test-snapshot.json` `canaries_missing` / `canaries_success` (9 listed; no M/LoCoMo/A59 d12)
- `ls results/lme/A72B__m_*` / `A72B__locomo_*`: fake+proxy only, `real_calls=0`
- Locomo r2 audit: BLOCKING denominator; dirty `A72B__locomo_full/20261031_133555/metrics.json` now `evidence_recall: 0.870…`, `n_scored: 1536`
- No `results/lme/A72__m_*` or `A72__locomo_*` directories

**Why it matters for the goal.** A13/done-test need one canary per variant and EVREC that can be trusted. Calling more A72 mutation canaries would be wasteful; calling M/LoCoMo canaries before the EVREC denominator is committed answers the wrong free signal. Severity BLOCKING for launching dataset canaries or declaring the datasets block closed; MAJOR only if the question were “may mutation FakeLLM continue” (already done).

**How it arises.** Free-pool pressure + parallel mutation canaries; LoCoMo cat-5 exclude semantics landed in predictions but not in the headline aggregator; M canary deferred as “optional under free-pool pressure” in the snapshot’s open list.

**Confidence.** High.

**How to verify or refute.** Any successful `mode=real` under `A72__m_smoke3` / `A72__locomo_smoke3` with ≤40 calls and free-only models refutes “missing.” A committed LoCoMo full EVREC that equals scored-only (~0.87) with cat-5 excluded from the denominator refutes the “mid-repair” half.

**Fix direction.** Finish and commit LoCoMo EVREC aggregation + regenerate `checks/evrec/locomo_*.json` / matrix **before** any LoCoMo real canary. Then one A72 canary each for `m_smoke3` and `locomo_smoke3`. Treat `A59__d12` as optional unless the write-cache claim must cover paraphrases (A72 d12 already exists; A59 d12 is write-cache theatre on question-text-only change — expect near-full write hits).

### #3 Brief stop-triggers still open without Approvals waiver - BLOCKING (process / human)
**What's wrong.** Brief expected values: drop >25% → stop; frozen-evidence write-cache hit unexpectedly low → stop. Observed and previously escalated: `date_shift_smoke3` drop 1/3≈33%; `deletion_debug8` / `date_shift_debug8` drop 4/8=50%; A59 noise canary `cache_hits.write=0` with 8 write misses. `fix_plan` continues “kept subset only” and documents noise batch misses as D5, but Approvals has no line that waives the brief stop. Orchestration: brief stop → trajectory → human.

**Evidence.**
- `checks/date_shift_smoke3.log.json` / `deletion_debug8.log.json` / `date_shift_debug8.log.json` (drop counts)
- `A59__noise_smoke3/20261031_124504/manifest.json`: `real_calls_by_role.write=8`, `cache_hits.write=0`; `calls.jsonl` all eight writes `"cached": false` (one `tokens_out=8000` truncated)
- `fix_plan.md` open item on >25% drops; D5 row; Approvals table has AP1–AP5 only (no drop/cache waiver)
- Prior trajectory mutations-r1 Issues #2–#3

**Why it matters for the goal.** Intent allows dropping doubtful items, but the stop line exists so a too-strict rule is escalated, not silently narrowed. Noise 0-hits under `batch_n=10` means the live A59 noise canary does **not** demonstrate A11 “frozen evidence never re-written” for batched writers (content-key hashes the whole batch prompt). Severity BLOCKING for claiming the stability bench “done” or launching more A59 noise; not a reason to discard A72 mutation labels or the new A59 clean/distractors cache proof.

**How it arises.** Short-answer deletion filter; relative/weekday date skips; batch windows mix frozen + noisy sessions so prompts diverge (plan L43–44 vs D5 tension).

**Confidence.** High on rates and 0 noise hits; medium on product intent (D5 vs brief stop) — human must pick.

**How to verify or refute.** If Approvals gains “continue past >25% on kept subset” and “accept A59 noise batch misses as D5,” demote both to NOTE. If a `batch_n=1` (or frozen-isolated) A59 noise canary then shows write hits on frozen windows, the batching diagnosis is confirmed and the brief stop can be met without waiving A11.

**Fix direction.** Escalate to Dmitry in one packet: (i) kept-subset-only for deletion/date_shift debug8, (ii) D5 accepted for noise batch misses **or** change batching. Do not spend more free calls on A59 noise until that returns.

### #4 Second real d12 canary after SC8 instead of replay discipline - MAJOR
**What's wrong.** Brief/SC7: re-runs use `--mode replay` unless Dmitry asks. `A72__d12_smoke3` has two successful real canaries: Laguna `20261031_125316` (2 calls) and Gemma `20261031_134540` (2 calls). `canaries.json` keeps only the Gemma row. Judge model change (SC8) makes a pure replay of the Laguna judge cache the wrong pin, so a new real judge call is understandable — but reader could still have been replayed, and the double real spend was not recorded as an approval exception.

**Evidence.**
- Both manifests `mode=real`, `real_calls=2`, same `question_ids=['3d86fd0a']`
- `125316` judge `poolside/laguna-s-2.1:free`; `134540` configured `google/gemma-4-31b-it:free`, used `google/gemma-4-26b-a4b-it:free`, `fallback_used=true`
- `calls.jsonl` on both: read+judge only (A72 `B-STOREALL`)
- AP5/SC8 approve Gemma going forward; no AP line for “re-canary d12 real”

**Why it matters for the goal.** Small absolute waste (2 extra calls) but sets a pattern that burns the free day. Severity MAJOR for process hygiene; not BLOCKING given SC8 necessity for a valid post-fix judge.

**How it arises.** Paraphrase rewrite + Laguna removal forced a fresh real path; incomplete Gemma dirs (`132807`, `133418`) show retry thrash before `134540` succeeded.

**Confidence.** High.

**How to verify or refute.** If `fix_plan` records Dmitry asking for a new real d12 canary under Gemma, demote to NOTE.

**Fix direction.** Future pin changes: replay reader/writer where cache allows; real only for roles that must move; log the exception before launch. Delete or archive incomplete config-only run dirs so they are not mistaken for live attempts.

### #5 Budget counter 13 ahead of surviving call logs - MAJOR (accounting)
**What's wrong.** Day budget **249** vs sum of uncached non-fake/proxy rows across all `20261031*/calls.jsonl` = **236** (gap **13**). Prior trajectory cited a missing `A59__clean_smoke3/20261031_125711` `validation_failed` with **13** real calls; that directory is absent from git history and from current `models-used.json` (now cleaned to the 9 successes). The gap magnitude matches that claim but the artifact is gone, so today’s tree cannot prove where the 13 went.

**Evidence.**
- Budget 249; calls.jsonl real-looking sum 236; manifest real sum 236
- Mutations-r1 text citing `125711` / 13 calls; `git log -- **/20261031_125711/**` → empty
- Current `models-used.json` Σ 27 (success canaries only)

**Why it matters for the goal.** Over-count is conservative for caps (safer), but destroys auditability of “real calls = canaries only” at the day ledger. Severity MAJOR for budget trust; not evidence of a hidden non-canary success run in surviving `__` folders (those reconcile).

**How it arises.** Likely a failed/removed real attempt that called `add_calls` then lost its run folder (or a two-VM counter race). `add_calls` runs at runner end from `http_calls`.

**Confidence.** Medium on the 125711 explanation; high that a 13-call hole exists relative to surviving logs.

**How to verify or refute.** Recover `125711` from backup/cloud volume or show another deleted run with `http_calls=13`. If budget is reset/reconciled to 236 with a logged correction, refute as active risk.

**Fix direction.** After each real run: commit run folder + budget together. Document the 13-call hole in `fix_plan`. Do not lower the counter without evidence (would under-enforce caps).

### #6 Judge path is free-only Gemma with 31B→26B fallback; Laguna rows are historical - NOTE (clean)
**What's wrong.** Nothing blocking — recorded so the handoff claim is checked, not trusted.

**Evidence.**
- `configs/base.yaml` judge: `google/gemma-4-31b-it:free` with fallback `google/gemma-4-26b-a4b-it:free`; reader/writer `nvidia/nemotron-3.5-super-vl:free`
- Recent three canaries: `judge_model_configured=google/gemma-4-31b-it:free`, `judge_model=google/gemma-4-26b-a4b-it:free`, `fallback_used=true`; `calls.jsonl` judge rows match; `LME_ALLOW_PAID` unset; no non-`:free` models in `__` real runs
- Earlier A72 mutation canaries + A59 noise: Laguna configured and used — git_sha `7c027b3` era, pre-SC8; not drift on post-SC8 runs
- A59 clean: 6 write lines all `cached:true` (prompt shas reused); distractors: same 6 shas cached + one new sha `75dfd849…` miss (`tokens_in=2250`); offline `a59-write-cache-offline.json` `pass: true`
- Cache blob (`lme/llm.py` L282–296): `setting`, `prompt_version`, `model`, `role`, `messages`, `max_tokens`, `temperature` — **no** variant name or `history_path`; manifests show `cache_key_prefix=setting=s|arch=A59|…` (arch id without `__variant`)

**Why it matters.** Confirms SC8/AP5, free-only, and that frozen-survivor write reuse works for clean→distractors. Noise 0-overlap of write shas with clean is consistent with D5, not with a dataset-name cache key bug.

**Confidence.** High.

**How to verify or refute.** N/A (passing check).

**Fix direction.** Keep reporting configured vs used judge; never cite canary accuracy as robustness.

### #7 Run-order deviations vs agent graph - MINOR
**What's wrong.** Planned order: clean → date shift → deletion → distractors → noise → D12 → M → LoCoMo; A59 clean fill before mutations that need write-cache proof. Actual A72 canary timestamps: clean → deletion → noise → distractors → date_shift → d12 (Laguna) → … → d12 (Gemma); A59 noise **before** successful A59 clean/distractors. FakeLLM/proxy for M/LoCoMo interleaved early (all `real_calls=0`). Deviations are recorded indirectly (D5, fix_plan) more than as pre-declared order changes.

**Evidence.** Manifest `created_at` ordering in the real-run enumeration above; A59 noise `12:52` vs clean `13:59`.

**Why it matters.** Cost the A59 noise canary its chance at warm hits; otherwise free signals still answer the stage questions. Severity MINOR going forward now that clean→distractors proof exists.

**Confidence.** High.

**Fix direction.** For any further A59 work: clean (or replay) → distractors → only then noise/date_shift.

### #8 Deletion debug8 headline EVREC 0.25 vs recall_at_k 0 - MAJOR (reporting hygiene; carried)
**What's wrong.** Brief stop “deletion EVREC=0.” Matrix/summary show `deletion_debug8` evidence_recall **0.25**. Per-item `recall_at_k=0.0` on all four kept rows; inflation is native clean id `f4f1d8a4_abs` kept under deletion_abstention (proxy polarity). Smoke3 deletion is cleanly 0.0. `recall_mean_non_abs=0.0`.

**Evidence.** `A72B__deletion_debug8/20261031_123453/metrics.json` + `predictions.jsonl` (`f4f1d8a4_abs`, `abstained: true`).

**Why it matters.** Naive reading trips a stop trigger; mechanism is aggregation, not residual gold sessions. Severity MAJOR for trajectory metrics; experiment-results owns the label question.

**Confidence.** High.

**Fix direction.** Report deletion with mean `recall_at_k` / `recall_mean_non_abs`; exclude pre-existing `_abs` from deletion EVREC headline or split ABS rows.

## What I could not check
- **Live OpenRouter 429 body / wait loops** inside the client for the Gemma canaries: only per-call `latency_ms` and `fallback_used` in `calls.jsonl` (distractors wall ~5 min config→manifest; write miss ~27s). Risk: underestimating queue pain. Check: harness debug logs if retained.
- **Contents of deleted `125711` (if it existed):** not on disk/git. Risk: mis-attribution of the 13-call budget hole. Check: volume snapshots / prior `models-used` commit blobs.
- **Whether dirty working-tree LoCoMo EVREC fix is complete and tested:** metrics files moved, but I did not re-run tests (read-only). Risk: partial fix. Check: pytest + regenerate matrix, then re-audit experiment-results.
- **Human chat intent behind AP4 vs brief stops / free-200:** only `fix_plan` Approvals text. Risk: false BLOCKING if already waived verbally. Check: Dmitry one-line confirmations in Approvals.

## Ambiguities and questions
1. **Does AP4 “full build to completion” waive free-200 and >25% drop stops?** Reading A: no — those are brief stop triggers needing their own approval → this report’s BLOCKING #1/#3 stand. Reading B: yes — then demote #1/#3 to MAJOR/NOTE and CONTINUE offline+canaries under 700 soft cap. **Human decides.**
2. **Is A59 noise batch miss an accepted D5 exception or an A11 failure?** Reading A (executor D5): CONTINUE without more noise canaries; document. Reading B (brief stop): change batching or re-canary with isolated frozen windows. **Human decides**; until then do not spend calls on A59 noise.
3. **Are M/LoCoMo real canaries required before stage close or deferrable under free-pool pressure?** Snapshot lists them missing and “optional under pressure.” Brief A13 says each variant gets one canary. **Human/executor:** if deferring, record SPEC-CHANGE; else schedule after UTC reset + LoCoMo EVREC commit.

## Outside the inventory
- Incomplete/config-only run dirs: `A72__d12_smoke3/{132807,133418}`, `A59__clean_smoke3/20261031_132518_b` (untracked) — matter as thrash evidence, not as successful calls.
- Extra real canary `A72__d12_smoke3/20261031_125316` omitted from `canaries.json` — matters for budget/reconcile (#4).
- Dirty in-progress LoCoMo/d12 metric + HTML edits — inventory pointed at committed checks; live tree is ahead. Matters for #2.
- Prior `audits/2026-10-31-audit-trajectory-mutations-r1.md` — earlier checkpoint; this report is the combined mutations+datasets checkpoint (orchestration’s two middle trajectory gates collapsed).
- `approvals.json` 700 for today — not listed in handoff; matters for #1 (does not waive free-200).

## What I checked and found clean
- All s05 `__` FakeLLM/proxy runs: `real_calls=0` (no silent paid/real leak in free path).
- Surviving successful real `__` runs are canaries only (A72 clean+5 mutations, A59 noise/clean/distractors); per-canary `n_questions=1`, none >40 calls.
- Reader/writer remain nemotron VL `:free` on real canaries; no `LME_ALLOW_PAID`.
- Post-SC8 canaries use Gemma configured 31B with free→free 26B fallback only.
- A59 clean→distractors write-cache: 6/6 survivor hits; exactly one new-window miss; prompt shas prove reuse (A11 for that pair).
- Cache key code content-based; prefix uses `setting`+`arch`+data version, not variant path.
- `plan.md` still frozen at mini-trial commit `426405c`.
- Deletion smoke3 EVREC 0.0; other smoke3 mutation EVRECs flat vs clean on free proxy signal.
- M FakeLLM/proxy present with `real_calls=0`; ID/EVREC work is an experiment-results concern, not a stray-call concern.

---

**Verdict: ADJUST** — pause more real/free calls (249>200); finish LoCoMo EVREC offline; then only missing canaries after UTC reset or an explicit free-day waiver.  
**Blocking:** #1 free-day over cap; #2 incomplete canary matrix + LoCoMo EVREC mid-repair; #3 unwaved brief stop-triggers (drops; noise A59 0 write hits).  
**Report path:** not written to disk (read-only invocation); executor should save this message verbatim to `spec/stages/s05-robustness/audits/2026-10-31-audit-trajectory-mutations-datasets-r1.md` with `sha256:`.  

**Re-check trigger:** call audit-trajectory again before the next real call, or immediately on any non-canary real call / write-cache hit rate surprise / free-day count crossing another soft threshold — and once more at final stage close after M+LoCoMo canaries (or after a recorded deferral).
