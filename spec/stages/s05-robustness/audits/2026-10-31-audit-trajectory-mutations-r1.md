sha256: b4b58312323d32db89063d8b67f7b306037fa3f3e13df5d3df6f78e2e9386a0a

# audit-trajectory audit - s05-robustness - 2026-10-31

Snapshot: commit `87ffb01e67f6abfafb27064750c790b298d31b46` on `cursor/s05-robustness-trial-f28d` (dirty: `spec/EXPERIMENTS.md`, `checks/canaries.json`; untracked `configs/archs/A59__clean_smoke3.yaml`, `A72__d12_smoke3.yaml`); runs as listed below; key artifacts:
- `results/lme/_budget/budget_day.json` (sha256 `cca4eb0c53e947be…`, count **242**, day `2026-10-31`)
- `checks/canaries.json` (sha256 `6d49dddad2bc55d3…`, 7 success rows, Σ real_calls **22**)
- `checks/models-used.json` (sha256 `ba09ad3d37ee1747…`, Σ **35** incl. missing failed A59 clean)
- `checks/evrec/summary.json` (sha256 `e41aa7a20cd3e1e7…`)
- `checks/done-test-snapshot.json` (sha256 `17b96dcf2eaf95a3…`)
- A59 noise canary `results/lme/A59__noise_smoke3/20261031_124504` (manifest sha256 `bad935ab5dd1ed22…`)
- `plan.md` frozen vs mini-trial start (`426405c` content hash match `4089222c…`)
- Auditor model: **inherit** (fresh context; no resume)

Purpose: Given execution so far in s05, should the executor continue, adjust, or step back? | Decision it feeds: continue, adjust, or step back before more calls?

Handoff note: the executor pasted a status summary (mutations built; A59 blocked on Gemma 429; budget 242). Treated as pointers only; conclusions below are from raw artifacts.

## Verdict
**ADJUST** — mutation builds + free signals are on course for the stage goal, but do **not** launch more real/free calls until the free-judge path, free-day budget, A59 canary order/cache claim, and open variant BLOCKINGs are sorted.

The FakeLLM → EVREC → A72 canary flow worked for all five smoke3 mutations under Laguna. EVREC vs clean on smoke3 matches the brief’s free-signal expectations (deletion 0.0; others flat). Datasets (M, LoCoMo) have FakeLLM/EVREC progress. What is off-course is the *call* layer: free-only day count already **242 > 200**, Laguna→Gemma (SC8) is rate-limiting remaining canaries, three incomplete Gemma-era `A72__d12_smoke3` dirs show retry thrash, A59 was run on noise before clean with **write cache_hits=0** (brief stop / alarm), and drop rates on date_shift/deletion debug8 (and date_shift smoke3) exceed the brief’s >25% stop while work continued on kept subsets. Confidence **high** on call/budget/cache facts; **medium** on whether noise A59 batch misses are an accepted exception (plan/D5) or a stop (brief).

Blocking, in order of impact:
1. Free-only day over cap + judge 429 thrash — pause real calls (#1)
2. A59 write-cache alarm / plan-order violation on noise (#2)
3. Brief drop-rate stop exceeded without human close (#3)

## Issues

### #1 Free-only budget exceeded; Gemma judge outage; incomplete re-canary attempts - BLOCKING
**What's wrong.** Orchestration records free-only cloud runs with a **200/day** cap. `budget_day.json` is **242** for `2026-10-31`. Remaining A59 (clean/distractors) and d12 re-canary are blocked on Gemma free 429s after Laguna removal (SC8). At least three incomplete `A72__d12_smoke3` run dirs (`20261031_132807`, `133418`, `134540`) have Gemma judge in `config.yaml` but no `manifest.json`/`calls.jsonl` — aborted mid-flight. `models-used.json` still lists `A59__clean_smoke3/20261031_125711` as `validation_failed` with **13** real calls, but that directory is **missing** from disk (accounting hole).

**Evidence.**
- `results/lme/_budget/budget_day.json`: `{"day":"2026-10-31","count":242}`
- `orchestration.md` L90: free-only 200/day cap; brief A12 free-only 200/day
- `configs/base.yaml` L42–50: judge `google/gemma-4-31b-it:free` (+ 26b fallback); comment Laguna removed
- Successful canaries in `checks/canaries.json` all still show `judge_model: poolside/laguna-s-2.1:free` (pre-SC8)
- Incomplete dirs: only `config.yaml` + `items/` (retrieval store present; no completed call log)
- `checks/done-test-snapshot.json` `canaries_missing`: A59 clean/distractors, d12 re-canary, m_smoke3, locomo_smoke3; `open_blocking_fixes` includes Gemma 429
- `approvals.json` has `2026-10-31: 700` (soft paid/general cap path), **not** a free-only 200 waiver

**Why it matters for the goal.** Decision is “before more calls?” Launching more free canaries today violates A12’s free-only day rule and repeats a known 429 failure mode. Severity BLOCKING for that decision (would be MAJOR for “are mutation labels valid?” alone).

**How it arises.** Pre-s05 work already spent most of the free day (~207 before ~35 s05-tagged calls in `models-used.json`). Laguna free removed → SC8 Gemma → free-pool 429s → retries without completed manifests.

**Confidence.** High on count and missing canaries; medium on whether every incomplete d12 attempt incremented `budget_day` (no `calls.jsonl`).

**How to verify or refute.** Re-read `budget_day.json`; sum `real_calls` in `models-used.json` (expect 35) vs live success canaries (22) vs missing 125711 (13). Probe Gemma with a 1-token judge outside the harness. If day count ≤200 and Gemma answers without 429, refute the “pause for budget/outage” part.

**Fix direction.** Pause real calls for the rest of the UTC day (or get an explicit free-day exception in `fix_plan.md` + approvals). Wait for Gemma 429 cool-down or human-approved judge route. Do not spawn further incomplete canary dirs. Restore or document the missing `125711` folder for audit trail.

### #2 A59 noise canary: 0 write-cache hits; clean fill after noise; frozen evidence re-paid in dirty batches - BLOCKING (for A59 cache claim / alarm)
**What's wrong.** The one completed A59 mutation canary (`noise_smoke3`) reports `cache_hits.write=0` with 8 write calls. Brief expected values: high write-cache hit on frozen-evidence mutations; “hit rate unexpectedly low → stop”; orchestration alarm → trajectory. A59 clean real canary was attempted *after* noise and failed; offline distractor prompt match does not prove live noise hits. With `batch_n=10`, the frozen evidence session shares a window with noisy neighbours, so the batch prompt misses and frozen text is re-sent.

**Evidence.**
- `A59__noise_smoke3/20261031_124504/manifest.json`: `real_calls_by_role.write=8`, `cache_hits.write=0`
- `calls.jsonl`: 8 writes all `"cached": false`; first write `tokens_out=8000` (hits `max_tokens`)
- `writer.jsonl`: row0 `finish_reason=length`, `parse_ok=false`; rows1–7 `cached=false`
- `noise_smoke3.log.json`: qid `3d86fd0a` — `n_noisy_sessions=54`, `n_frozen_evidence=1`
- Timestamps: noise canary `124504` before clean attempt `125711` (models-used); current tree only has later fake `132518`
- `a59-write-cache-offline.json`: distractor survivor prompt match only (not noise live hits)
- Plan L43–44 claims “Distractors and noise: base write-batches must match clean”; `fix_plan` D5 calls noise batch miss “expected”
- Prior experiment-results noise audit already marked this MAJOR for bench entry; for *trajectory/alarm* the brief stop + 0 hits elevates it

**Why it matters for the goal.** A11 / Vision require unchanged content not re-paid. A59 exists specifically to demonstrate write-cache. A 0-hit noise canary does not answer that must-have; continuing A59 canaries without resolving order + batching wastes the scarce free budget. Severity BLOCKING for “more A59 calls / cite cache hit rates”; not a reason to discard mutation *labels* (A72 canaries + EVREC still hold).

**How it arises.** Content-keyed cache hashes the **full batch** prompt (`lme/llm.py` `_cache_path`). Noise mutates non-evidence in the same `write_index` windows (`iter_batch_windows` only isolates *new* `WRITE_INDEX_SUFFIX` sessions — distractors — not in-place noisy peers). Running A59 noise before a successful A59 clean fill removes any chance of warm hits on unchanged windows.

**Confidence.** High on 0 hits and batch mechanism; medium on product intent (brief stop vs D5 accepted exception) — human must pick.

**How to verify or refute.** After a successful A59 clean_smoke3 write fill, run A59 distractors (expect high hits on base windows). For noise: set `batch_n=1` or isolate frozen sessions; if frozen-only windows then hit, the batching diagnosis is confirmed. If noise with batch_n=10 somehow shows write hits >0 on frozen windows, refute.

**Fix direction.** (1) Human: accept noise A59 batch misses as documented exception **or** change batching so unchanged sessions stay cache-identical. (2) Canary order: A59 clean → distractors (cache proof) before any more A59 noise. (3) Do not report canary accuracy as a robustness claim.

### #3 Drop rates above brief stop; continued on kept subsets without human close - BLOCKING (stop-trigger / human)
**What's wrong.** Brief expected values: “Items dropped per mutation small | > 25 % dropped → stop”. Observed: `date_shift_smoke3` 1/3 ≈ **33%**; `deletion_debug8` and `date_shift_debug8` **50%** (4/8). `fix_plan` open item continues with kept-subset-only claims. Orchestration: brief stop trigger → audit-trajectory, then human.

**Evidence.**
- `checks/date_shift_smoke3.log.json`: n_in=3, n_kept=2, n_dropped=1
- `checks/deletion_debug8.log.json` / `date_shift_debug8.log.json`: n_in=8, n_kept=4, n_dropped=4
- `checks/stability-matrix.md`: notes “kept subset only” for those rows
- `fix_plan.md` open: “Brief stop is >25%. Continuing with the kept subset only…”

**Why it matters for the goal.** Intent prefers dropping doubtful items, but the stop line exists so a too-strict rule is escalated rather than silently narrowing the bench. Severity BLOCKING for unchecked continuation past the stop; MAJOR if human already approved kept-subset (not visible in Approvals table).

**How it arises.** Short numeric answers fail deletion “answer remains” filter; relative/weekday dates skip date_shift.

**Confidence.** High on rates; low on whether chat AP4 (“full build to completion”) was meant to override the drop stop — Ambiguity #1.

**How to verify or refute.** Recompute drop fractions from `*.log.json`. If `fix_plan` Approvals gains an explicit “continue past >25% drop on kept subset” line from Dmitry, demote to NOTE.

**Fix direction.** Escalate to human: soften rules, accept smoke3-only for those two, or formally waive the 25% stop for debug8. Do not scale those variants.

### #4 Required canary matrix incomplete; datasets not canary-closed - MAJOR
**What's wrong.** Checkpoint (1) is “after all 5 mutations.” A72 smoke3 canaries exist for clean + five mutations. A59 only noise succeeded. M and LoCoMo have EVREC/FakeLLM but no real canaries (`done-test-snapshot` lists them missing). d12 and LoCoMo experiment-results audits are still NOT TRUSTWORTHY / re-audit pending after BLOCKING fixes.

**Evidence.** `checks/canaries.json` (7 rows, no A59 clean/distractors/d12, no m/locomo); `fix_plan` Audit verdicts table; `evrec/summary.json` has LoCoMo ladders + full (n=1982, recall≈0.675) but **omits** `m_smoke3`/`m_debug8` even though `checks/evrec/m_*.json` exist (matrix includes M).

**Why it matters.** Done test needs one canary per variant + A59 where write cache is the point. Incomplete matrix is expected mid-stage but must gate further calls behind judge/budget health and offline re-audits. Severity MAJOR (not BLOCKING for “stop mutation generation”) — decision framing moved it down from BLOCKING because FakeLLM/EVREC already exist.

**How it arises.** Judge outage + budget + parallel dataset work before mutation canaries finished.

**Confidence.** High.

**How to verify or refute.** List `results/lme/A59__*` and `A72__{m,locomo}*`; any successful `mode=real` manifests refute “missing.”

**Fix direction.** Finish offline d12/LoCoMo re-audits first; then one canary each when judge/budget allow; A59 clean→distractors before noise claims.

### #5 Deletion debug8 headline EVREC 0.25 vs expected 0 - MAJOR (reporting)
**What's wrong.** Brief: deletion EVREC = 0. `summary.json` / matrix show `deletion_debug8` evidence_recall **0.25**. Per-item `recall_at_k` is 0.0 on all four kept rows; the 0.25 comes from keeping native `f4f1d8a4_abs` (already `_abs` in clean debug8) under deletion_abstention, which flips proxy polarity. Smoke3 deletion is cleanly 0.0.

**Evidence.** `A72B__deletion_debug8/20261031_123453/predictions.jsonl` ids include `f4f1d8a4_abs` with `abstained: true`; metrics `evidence_recall: 0.25`, `recall_mean_non_abs: 0.0`; matrix note about `_abs` polarity.

**Why it matters.** A stop trigger if read naively as “deletion EVREC > 0.” Mechanism is reporting/aggregation, not gold sessions remaining (recall_at_k=0). Severity MAJOR for trajectory metrics hygiene.

**Confidence.** High.

**How to verify or refute.** Mean `recall_at_k` over deletion_debug8 predictions; if any >0, promote to BLOCKING label issue.

**Fix direction.** Report deletion with mean `recall_at_k` / exclude native ABS from deletion kept set; don’t put proxy `evidence_recall` alone in the stop check.

### #6 Real-call discipline otherwise held; s05 spend small vs day total - NOTE
**What's wrong.** Nothing wrong — recording a pass. Live successful real runs in the s05 window are exactly the seven canary folders (Σ 22). No FakeLLM/proxy run shows real_calls>0. Laguna-era A72 canaries are 2 calls each (read+judge). Day total 242 is mostly pre-s05 (fix_plan note matches independent split: ~35 s05-tagged in models-used including failed clean).

**Evidence.** Manifest scan of `20261031_12*`/`13*` real modes; canaries.json; budget_day vs models-used.

**Why it matters.** Shows the trajectory is not randomly burning calls outside canaries — the problem is *retrying under outage* and *A59 order*, not uncontrolled sweeps.

**Confidence.** High for on-disk successes; medium for deleted `125711`.

## What I could not check
- **Contents of deleted `A59__clean_smoke3/20261031_125711`:** referenced with 13 calls / validation_failed; directory absent. Risk: unknown judge/ truncation behavior; budget attribution. Need restore from git/backup or executor attestation.
- **Whether incomplete Gemma d12 attempts billed HTTP calls:** no `calls.jsonl`. Risk: small undercount/overcount vs 242.
- **Live OpenRouter 429 state now:** read-only, no API probe. Risk: judge may already be healthy.
- **Full pre-s05 composition of the 242:** not itemized; only s05 vs rest split inferred.
- **HTML diff / stability matrix in a browser:** files exist; not opened in UI (noise audit already noted Q/A-only HTML for noise).

## Ambiguities and questions
1. **Drop-rate stop vs “full build to completion” (AP4).** Reading A: >25% drop requires human before continuing (brief/orchestration) → #3 BLOCKING until approval. Reading B: AP4 implicitly allows kept-subset continuation → demote #3. **Human decides.**
2. **Noise A59 cache: brief stop vs plan/D5.** Reading A: 0 hits → stop / fix batching before A59 noise claims. Reading B: document exception; prove cache on distractors only. **Human/executor; affects #2 severity for done test A11.**
3. **Checkpoint scope.** Handoff mixes mutations checkpoint (1) with datasets progress. Mutations A72 path is largely done; datasets are mid-flight with open BLOCKINGs. Verdict applies to “more calls” globally, not “regenerate mutations.”

## Outside the inventory
- Incomplete `A72__d12_smoke3/{132807,133418,134540}` abort dirs (matter: retry thrash).
- `checks/evrec/m_smoke3.json` + `m_debug8.json` on disk but missing from `summary.json` (matrix has them — summary drift).
- Prior LoCoMo full run `20261031_131306` (n=1986, recall≈0.882) superseded by `133555` (n=1982, ≈0.675) after cat-5/ladder fix — good that latest is lower/stricter; don’t cite the old number.
- Untracked arch YAMLs and dirty `canaries.json` / `EXPERIMENTS.md` (snapshot hygiene).
- `spec/ARCHITECTURE.md` still pins judge Laguna — drifts from SC8/`configs/base.yaml` (fix_plan already notes ARCHITECTURE lag).

## What I checked and found clean
- `plan.md` byte-identical to freeze content since `426405c` (no silent plan edit).
- Cache key code: `_cache_path` / `cache_key_prefix` omit variant/history_path; setting retained (A11 key construction).
- FakeLLM/proxy mutation + LoCoMo/M EVREC runs: `real_calls=0`, `source_tag=EVREC` where checked.
- A72 smoke3 canaries: 2 real calls each, sane accuracy-on-n=1 (not used as robustness claim here).
- Deletion smoke3 EVREC 0.0 with all `recall_at_k=0` and `deletion_abstention`.
- Distractors/noise/d12 smoke3 EVREC flat vs clean (1.0).
- Planted-bug test exists; live cache-key plant absent (A11 code path).
- Original hash acceptance file present (`acceptance-offline.json` A1 true).
- No evidence of non-canary real s05 successes on disk beyond the seven canary runs.

### Alternatives (ADJUST required)
**(a) Pause real calls; offline-only until next UTC day / judge healthy — then A59 clean→distractors, finish d12/LoCoMo re-audits, then missing canaries.** Cost: wall-clock wait; ~0 added calls now. Risk: low. Tells you: cache proof on the arm where hits are expected; clean audit slate before spend. **Recommend.**

**(b) Ask human now for free-day waiver and/or alternate judge (paid or different free) to unblock canaries today.** Cost: approval latency + possible paid spend / SPEC-CHANGE. Risk: medium (judge swap mid-stage). Tells you: same canary matrix sooner. Use if wait is unacceptable.

**(c) Keep retrying Gemma canaries / more A59 noise under current 429s and 0-hit batching.** Cost: burns remaining free headroom; more empty run dirs. Risk: high waste, low new information. **Do not.**

### Re-check trigger (copy into orchestration.md)
Call `audit-trajectory` again: **before the next real canary after judge recovery**, or immediately if any non-canary real call appears, if A59 write hits stay 0 on **distractors** after a clean fill, if free-day count rises without a canary success, or at scheduled checkpoint (2) after M+LoCoMo canaries + TRUSTWORTHY re-audits — sooner if drop-rate waiver is denied and generation continues.

---

**ADJUST** — pause real/free calls; fix judge/budget/A59 order/cache claim before more canaries.  
Blocking: #1 free-day + judge thrash; #2 A59 write-cache alarm; #3 drop-rate stop without human close.  
Report path: return-only (executor should save as `spec/stages/s05-robustness/audits/2026-10-31-audit-trajectory-mutations-r1.md` with `sha256:`).
