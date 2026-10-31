# fix_plan — s05-robustness

## Open items
- [ ] Human review of the mini-trial. Full build (real S/M download, smoke3 file, date shift, noise, D12, LoCoMo, canaries, auditor planted-bug test, stability matrix) stays stopped until that review.
- [ ] Auditor planted-bug test (`orchestration.md`) has not been run. The trial's planted bug is the unit checker `deletion_leak`, not a subagent.
- [done] Mini-trial commit: `426405c03825bcaf0e8b575858423dcea990e7c1`.
- [ ] `spec/ARCHITECTURE.md` still says auditors live at `.cursor/agents/audit/`. s05 uses the flat files. Leave ARCHITECTURE until stage close.

## Deviations
| ID | Date | What | Why / evidence | Status |
|---|---|---|---|---|
| D1 | 2026-10-31 | A59 deletion batches miss the write cache when the removed session sat in the window. Per-session extract prompts of survivors still match. Distractor base batches match. | `tests/test_robustness_trial.py::test_survivor_ids_stable_and_batch_prompts`. A59 caches the whole batch prompt. | done (expected) |
| D2 | 2026-10-31 | Date shift also rewrites absolute dates in the question text. | Probe below. Leaving the question text unshifted makes BM25 prefer the unshifted competitor. | done in the rule text; generator not built |
| D3 | 2026-10-31 | Proxy trial uses `C-BM25`, not A72's fastembed hybrid. | A72 would download a model. Deletion EVREC is 0 for any retriever once the gold sessions are gone. A72/A59 yaml is pinned, not executed. | done for the trial |

## Audit verdicts
None. No auditor has been started.

## Approvals
| ID | Date | What | Why / evidence | Status |
|---|---|---|---|---|
| AP1 | 2026-10-31 | Mini-trial approved. SPEC-CHANGEs below approved. Auditor model inherit. Canary A72 + A59. Re-runs are replay unless asked. Stop after the trial. | Chat confirmation, 2026-10-31 14:58 Moscow. | done |
| AP2 | 2026-10-31 | Trial tests: 10 passed in `tests/test_robustness_trial.py`. Plus `test_core`, `test_runner`, `test_proxy_mode` (23 passed, 2 skipped). | Local `python3 -m pytest` on this branch. | done |
| AP3 | 2026-10-31 | Start commit `426405c`. Plan is frozen at that commit. | `git rev-parse HEAD` after the trial commit. | done |

## SPEC-CHANGE
Applied to `brief.md` and `orchestration.md` under AP1.

| ID | Date | What | Why / evidence | Status |
|---|---|---|---|---|
| SC1 | 2026-10-31 | Brief link points at `context/infra/ROBUSTNESS-GENERALISATION.md`. s04 path is `spec/stages/s04-advanced/`. | The old relative link resolved to a missing file. | done |
| SC2 | 2026-10-31 | Auditor paths are `.cursor/agents/audit-experiment-results.md` and `audit-trajectory.md`. Invocation is a fresh `generalPurpose` Task, model inherit, no resume. | Submodule `dddbbef` is flat. The Task tool has no type named audit-experiment-results. | done |
| SC3 | 2026-10-31 | `sets/smoke3.json` does not exist yet. Full build adds it as the first three debug8 ids. | `sets/` on `52d4f81` has debug8, val40, confirm150, full500. | open until the file exists |
| SC4 | 2026-10-31 | Deletion ids do not gain `_abs`. | Approved. Proxy polarity stays `_abs`-only. | done |
| SC5 | 2026-10-31 | Date-shift stop is mean EVREC drop > ~0.15 on debug8, not any difference. Question text dates shift too. | Probe: offset 400 days, `10 April 2023` → `14 May 2024`. Unshifted question ranks the competitor first. Shifted question ranks gold first (drop 0 on this one pair). | done as the provisional line |
| SC6 | 2026-10-31 | Variants stay `setting: s` with stable survivor ids. | Approved. Cache-key test: variant name and history path do not change `cache_key_prefix`; a different setting does. | done |
| SC7 | 2026-10-31 | Canaries are A72 and A59. Re-runs use `--mode replay`. | A72 write is `B-STOREALL`. Reader/judge cache is read only in replay. | done in the brief; canaries not run |

## Trial measurements
- Deletion proxy: `evidence_recall=0.0`, `accuracy=null`, `real_calls=0`, `setting=s`, both kept rows `recall_at_k=0` and `deletion_abstention=true`.
- Writer-shaped proxy (`B-EXTRACT`, batch 10): `source_tag=EVREC-degraded`, `real_calls=0`.
- `q_leak` dropped: answer string still in the non-gold session. Planted leak on a kept row fails the checker.
- `q_span` distractors: 0 inserted (gap is between gold sessions). `q_kettle`: 1 insert, other question type, base batch prompt equal to clean.
- Renumbered control: `k_late` becomes `s001` and the batch prompt changes. Stable id keeps `s002`.
