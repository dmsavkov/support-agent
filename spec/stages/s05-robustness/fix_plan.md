# fix_plan — s05-robustness

## Open items
- [done] Human review of the mini-trial — approved; full build in progress.
- [done] Auditor planted-bug test (`orchestration.md`) — saved `audits/2026-10-31-planted-bug-test.md` (NOT TRUSTWORTHY on fixtures, as expected; 3/4 plants caught; cache-key plant absent in live code).
- [done] Mini-trial commit: `426405c03825bcaf0e8b575858423dcea990e7c1`.
- [ ] `spec/ARCHITECTURE.md` still says auditors live at `.cursor/agents/audit/`. s05 uses the flat files. Leave ARCHITECTURE until stage close.
- [done] Deletion/date_shift kept-subset under AP6. Counts: deletion smoke3 n_in=3 n_kept=3 n_dropped=0; deletion debug8 n_in=8 n_kept=4 n_dropped=4 (50%); date_shift smoke3 n_in=3 n_kept=2 n_dropped=1; date_shift debug8 n_in=8 n_kept=4 n_dropped=4 (50%). No full-debug8 robustness claim.
- [done] A59 clean→distractors canary under Gemma judge (configured 31B; used 26B free fallback after 429s). Runs `A59__clean_smoke3/20261031_135218_b` (acc 1.0, write cache hits 6) and `A59__distractors_smoke3/20261031_135904_b` (acc 1.0, real_calls 3, write hits 6). A72 d12 re-canary `A72__d12_smoke3/20261031_134540` acc 1.0.
- [done] d12 r2 audit TRUSTWORTHY WITH CAVEATS (`audits/2026-10-31-audit-experiment-results-d12_smoke3-r2.md`); mutation-diff HTML regenerated.
- [done] LoCoMo r3 TRUSTWORTHY WITH CAVEATS (`audits/2026-10-31-audit-experiment-results-locomo-r3.md`); r2 denom BLOCKING fixed; MAJOR: no real canary (deferred).
- [done] Trajectory mutations checkpoint ADJUST (`audits/2026-10-31-audit-trajectory-mutations-r1.md`); A59 clean/distractors later landed under Gemma — partial supersession of #1/#4.
- [done] audit-trajectory mutations+datasets checkpoint ADJUST (`audits/2026-10-31-audit-trajectory-mutations-datasets-r1.md`): pause more real calls (budget 249>200); LoCoMo EVREC scored-only already committed; no M/LoCoMo/A59-d12 live canaries today.
- [done] EXPERIMENTS LoCoMo row after r3 TRUSTWORTHY WITH CAVEATS.
- [done] Final trajectory CONTINUE (`audits/2026-10-31-audit-trajectory-final-r1.md`) — hand to human; no more same-day canaries without AP8.
- [open] Final done-test human signoff after AP6–AP8 execution. Arm table: `checks/arm-coverage.md`.
- [open] Budget ledger hole (~13 calls vs surviving logs) — document only; do not lower counter without evidence. Surviving 2026-10-31 real manifests sum ~236; `budget_day.count`=249. Keep counter.
- [done] Free-only soft note: UTC-day `budget_day.count` 249 (mostly pre-s05); s05 real calls = canaries only; recorded in trajectory mutations+datasets r1.

## Deviations
| ID | Date | What | Why / evidence | Status |
|---|---|---|---|---|
| D1 | 2026-10-31 | A59 deletion batches miss the write cache when the removed session sat in the window. Per-session extract prompts of survivors still match. Distractor base batches match. | `tests/test_robustness_trial.py::test_survivor_ids_stable_and_batch_prompts`. A59 caches the whole batch prompt. | done (expected) |
| D2 | 2026-10-31 | Date shift also rewrites absolute dates in the question text. | Probe below. Leaving the question text unshifted makes BM25 prefer the unshifted competitor. | done in the rule text; generator built |
| D3 | 2026-10-31 | Proxy trial uses `C-BM25`, not A72's fastembed hybrid. | A72 would download a model. Deletion EVREC is 0 for any retriever once the gold sessions are gone. A72/A59 yaml is pinned, not executed. | done for the trial |
| D4 | 2026-10-31 | Judge free route: `poolside/laguna-s-2.1:free` removed from OpenRouter. Approved replacement: `google/gemma-4-31b-it:free` (fallback `google/gemma-4-26b-a4b-it:free`). Reader/writer stay nemotron VL. | OpenRouter `/models` 2026-10-31; human approval after outage. Prior A72 canaries keep Laguna in their manifests. | done (SPEC-CHANGE SC8) |
| D5 | 2026-10-31 | A59 noise replay vs clean failed (`validation_failed`) — expected when noisy non-evidence sessions share a batch window with frozen evidence (batch prompt changes). Survivor frozen evidence still content-keyed. A59 noise canary write hits=0; write-cache claim rests on clean→distractors (hits=6). AP7 accepted. | `results/lme/A59__noise_smoke3/20261031_124504`; AP7. | done (accepted) |
| D6 | 2026-10-31 | AP8 canary arch YAMLs only: after Gemma 31B→26B free both upstream-429 (Google AI Studio shared pool), allow one extra free judge `nvidia/nemotron-3.5-lightning:free` (≠ reader VL). `configs/base.yaml` unchanged (AP5). | OpenRouter 429 body `upstream_provider_shared_pool` on both Gemma free ids; m_smoke3 already landed on Gemma 31B. | done (canary-only) |

## Audit verdicts
| Variant | Report | Verdict | Issues |
|---|---|---|---|
| planted-bug fixtures | `audits/2026-10-31-planted-bug-test.md` | NOT TRUSTWORTHY (expected) | deletion leak BLOCKING; date-unshift MAJOR; noise-in-frozen BLOCKING; cache-key plant absent |
| deletion_smoke3 | `audits/2026-10-31-audit-experiment-results-deletion_smoke3-r1.md` | TRUSTWORTHY WITH CAVEATS | #1–#3 harness/tooling → fixed |
| distractors_smoke3 | `audits/…-distractors_smoke3-r1.md` | TRUSTWORTHY WITH CAVEATS | A59 canary landed (Gemma 26b fallback) |
| noise_smoke3 | `audits/…-noise_smoke3-r1.md` | TRUSTWORTHY WITH CAVEATS | A59 batch write miss MAJOR (documented D5) |
| date_shift_smoke3 | `audits/…-date_shift_smoke3-r1.md` | TRUSTWORTHY WITH CAVEATS | drop rate MAJOR; kept-subset only |
| d12_smoke3 | `audits/…-d12_smoke3-r2.md` | TRUSTWORTHY WITH CAVEATS | r1 BLOCKING paraphrase fixed; MAJOR: A59 d12 cache demo, acceptance semantics, judge-fallback canary |
| longmemeval-m | `audits/…-longmemeval-m-r1.md` | TRUSTWORTHY WITH CAVEATS | canary/repro MAJOR |
| locomo | `audits/…-locomo-r3.md` | TRUSTWORTHY WITH CAVEATS | scored-only EVREC ~0.870; MAJOR no real canary (deferred per trajectory ADJUST) |

## Confirmed / refuted (trajectory mutations+datasets r1)
| # | Finding | Status | Evidence |
|---|---|---|---|
| traj2 #1 | free-day 249>200 | CONFIRMED → pause real calls | `budget_day.json`; no more canaries this UTC day |
| traj2 #2 | M/LoCoMo/A59-d12 canaries missing | CONFIRMED (defer) | offline A59 d12 proof + LoCoMo EVREC fix landed; live canaries after UTC reset or waiver |
| traj2 #2b | LoCoMo EVREC mid-repair | CONFIRMED → fixed pre-audit commit | `2d7fadc` scored-only ≈0.870; r3 audit still in flight |
| traj2 #3 | drop-rate / D5 without Approvals waiver | OPEN | needs human AP line |
| traj2 #4 | second real d12 canary vs replay | CONFIRMED (SC8 justified) | Gemma re-canary after Laguna removal |
| traj2 #5 | budget 13-call hole | CONFIRMED (accounting) | document; keep counter |
| locomo-r3 | EVREC scored-only + ladders valid | CONFIRMED TRUSTWORTHY WITH CAVEATS | r3 audit; real canary MAJOR deferred |
| traj-final | Final close trajectory | CONFIRMED CONTINUE → human | no post-pause real calls; open = AP6–AP8 + deferred canaries |

## Confirmed / refuted (d12 r2 + LoCoMo r2 + trajectory)
| # | Finding | Status | Evidence |
|---|---|---|---|
| d12-r1 #1 | 70b3e69b speaker/constraint paraphrase | CONFIRMED → fixed | regenerated bench + r2 TRUSTWORTHY WITH CAVEATS |
| d12-r2 #1 | stale mutation-diff HTML | CONFIRMED → fixed | regenerated `checks/mutation-diff-smoke3.html` |
| locomo-r2 #1 | cat5 skip in EVREC denominator | CONFIRMED → fixed | `runner.py` uses `accuracy_scored`; full EVREC 0.870 on n_scored=1536 |
| traj #1 | free-day >200 + Gemma thrash | CONFIRMED (partial) | day count high; canaries later completed via 26b fallback |
| traj #2 | A59 noise 0 write hits | CONFIRMED / documented D5 | A59 clean→distractors later proved write hits=6 |
| traj #3 | drop-rate >25% without human close | OPEN | kept-subset continuation under AP4; still needs explicit waiver line |

## Confirmed / refuted (from deletion_smoke3 r1)
| # | Finding | Status | Evidence |
|---|---|---|---|
| 1 | Correct deletion abstention → `abstention_error` | CONFIRMED → fixed | `lme/metrics.py` `_expects_abstention` + `summarize` retrieval_fail; `tests/test_accounting.py::test_deletion_abstention_not_abstention_error`; canary row now `failure_class is None` |
| 2 | Acceptance `_abs` guard tautology | CONFIRMED → fixed | `scripts/check_variant_acceptance.py` compares to clean ids (native ABS allowed) |
| 3 | `n_in` null in mutation logs | CONFIRMED → fixed | `scripts/build_robustness_bench.py` + patched existing `*.log.json` |

## Approvals
| ID | Date | What | Why / evidence | Status |
|---|---|---|---|---|
| AP1 | 2026-10-31 | Mini-trial approved. SPEC-CHANGEs below approved. Auditor model inherit. Canary A72 + A59. Re-runs are replay unless asked. Stop after the trial. | Chat confirmation, 2026-10-31 14:58 Moscow. | done |
| AP2 | 2026-10-31 | Trial tests: 10 passed in `tests/test_robustness_trial.py`. Plus `test_core`, `test_runner`, `test_proxy_mode` (23 passed, 2 skipped). | Local `python3 -m pytest` on this branch. | done |
| AP3 | 2026-10-31 | Start commit `426405c`. Plan is frozen at that commit. | `git rev-parse HEAD` after the trial commit. | done |
| AP4 | 2026-10-31 | Full build approved after trial review. | Chat: continue full build to completion. | done |
| AP6 | 2026-10-31 | Accept kept-subset claims for deletion/date_shift past >25% drop stop. Report n_kept with every number: deletion smoke3 n_in=3 n_kept=3 n_dropped=0; deletion debug8 n_in=8 n_kept=4 n_dropped=4; date_shift smoke3 n_in=3 n_kept=2 n_dropped=1; date_shift debug8 n_in=8 n_kept=4 n_dropped=4. No full-debug8 robustness claim. | Chat accept 2026-10-31 ~18:59 Europe/Moscow. | done |
| AP7 | 2026-10-31 | Accept A59 noise batch write misses as D5 (batch prompt includes noisy neighbours). Write-cache claim proved on A59 clean→distractors (hits=6). Do not spend more A59 noise canaries. Documented in Deviations D5 + arm-coverage. | Chat accept 2026-10-31 ~18:59 Europe/Moscow. | done |
| AP8 | 2026-10-31 | Waive free-only soft 200 for UTC 2026-10-31. Run live canaries today: A72 `m_smoke3`, A72 `locomo_smoke3`, A59 `d12_smoke3` under Gemma 31B judge. Soft architecture approvals remain `approvals.json` 700. | Chat: waive soft cap today + run those three canaries. | done |

| AP5 | 2026-10-31 | Free judge remains `google/gemma-4-31b-it:free` (fallback `google/gemma-4-26b-a4b-it:free`). Poolside/Laguna free removed; do not revert. | Chat: "Use Gemma 4 31B as the judge form now on" (reconfirmed 2026-10-31 ~16:24 Europe/Moscow after Poolside removal). | done |

## SPEC-CHANGE
Applied to `brief.md` and `orchestration.md` under AP1.

| ID | Date | What | Why / evidence | Status |
|---|---|---|---|---|
| SC1 | 2026-10-31 | Brief link points at `context/infra/ROBUSTNESS-GENERALISATION.md`. s04 path is `spec/stages/s04-advanced/`. | The old relative link resolved to a missing file. | done |
| SC2 | 2026-10-31 | Auditor paths are `.cursor/agents/audit-experiment-results.md` and `audit-trajectory.md`. Invocation is a fresh `generalPurpose` Task, model inherit, no resume. | Submodule `dddbbef` is flat. The Task tool has no type named audit-experiment-results. | done |
| SC3 | 2026-10-31 | `sets/smoke3.json` does not exist yet. Full build adds it as the first three debug8 ids. | `sets/` on `52d4f81` has debug8, val40, confirm150, full500. | done (file exists) |
| SC4 | 2026-10-31 | Deletion ids do not gain `_abs`. | Approved. Proxy polarity stays `_abs`-only. | done |
| SC5 | 2026-10-31 | Date-shift stop is mean EVREC drop > ~0.15 on debug8, not any difference. Question text dates shift too. | Probe: offset 400 days, `10 April 2023` → `14 May 2024`. Unshifted question ranks the competitor first. Shifted question ranks gold first (drop 0 on this one pair). | done as the provisional line |
| SC6 | 2026-10-31 | Variants stay `setting: s` with stable survivor ids. | Approved. Cache-key test: variant name and history path do not change `cache_key_prefix`; a different setting does. | done |
| SC7 | 2026-10-31 | Canaries are A72 and A59. Re-runs use `--mode replay`. | A72 write is `B-STOREALL`. Reader/judge cache is read only in replay. | done (A72 smoke3 + A59 clean/distractors/noise under Gemma) |
| SC8 | 2026-10-31 | Free judge model: `google/gemma-4-31b-it:free` (was `poolside/laguna-s-2.1:free`). | Laguna free removed from OpenRouter; human approved Gemma 4 31B (AP5 reconfirmed). | done in `configs/base.yaml` |


## AP6–AP8 execution complete
AP6–AP8 accepted 2026-10-31 ~18:59 Europe/Moscow. Free-200 waived; canary trio landed (budget day count 259).

**n_kept (AP6):** deletion smoke3 n_in=3 n_kept=3 n_dropped=0; deletion debug8 n_in=8 n_kept=4 n_dropped=4 (reason: answer string in remaining history ×4); date_shift smoke3 n_in=3 n_kept=2 n_dropped=1; date_shift debug8 n_in=8 n_kept=4 n_dropped=4 (reason: relative/weekday/season/holiday in evidence).

**AP8 canaries:** A72 `m_smoke3` `20261031_160249` judge Gemma 31B acc 1.0; A72 `locomo_smoke3` `20261031_171749` judge lightning (D6) acc 1.0; A59 `d12_smoke3` `20261031_172224` judge lightning (D6) acc 1.0 write hits 6.

**Planted-bug miss:** auditor caught deletion-leak (BLOCKING), date-unshift (MAJOR), noise-in-frozen-evidence (BLOCKING). **Missed / not present to catch:** planted bug #4 (cache key includes dataset/variant/`history_path`) — never injected into live code; A11 holds.

**Ask remaining:** done-test signoff.

**Evidence:** PR #17; `checks/arm-coverage.md`; `checks/canaries.json`; `checks/judge-models-by-verdict.json`

## Trial measurements
- Deletion proxy: `evidence_recall=0.0`, `accuracy=null`, `real_calls=0`, `setting=s`, both kept rows `recall_at_k=0` and `deletion_abstention=true`.
- Writer-shaped proxy (`B-EXTRACT`, batch 10): `source_tag=EVREC-degraded`, `real_calls=0`.
- `q_leak` dropped: answer string still in the non-gold session. Planted leak on a kept row fails the checker.
- `q_span` distractors: 0 inserted (gap is between gold sessions). `q_kettle`: 1 insert, other question type, base batch prompt equal to clean.
- Renumbered control: `k_late` becomes `s001` and the batch prompt changes. Stable id keeps `s002`.
