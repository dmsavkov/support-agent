# fix_plan — s06-performance

Where this file and `plan.md` disagree, this file wins. Entries: ID | date | what | why / evidence | status.

## Open items
| ID | Date | What | Why / evidence | Status |
|---|---|---|---|---|
| O1 | 2026-11-01 | Implement plan steps 1–4 (switch, ledger, parser, rule judge, FakeLLM, rejudge driver). No real calls. | Stage is specified; code is not written. | open |
| O2 | 2026-11-01 | Mechanics audit after smoke3 FakeLLM and one A72 canary, including the planted swap. | Orchestration: before the spot check spends calls. | open |
| O3 | 2026-11-01 | Spot check, then batch 16 → 8 (→ 4), then one shuffle of the winner, then ledger replay. | Brief A9, A11. Do not start until O2 is TRUSTWORTHY. | open |
| O4 | 2026-11-01 | Validity audit of `checks/validation/`. | Brief A8–A12. | open |
| O5 | 2026-11-01 | Batched debug8 sweep under the 200/UTC-day free cap. Write `checks/sweep-remaining.json`. | Brief A13, A14. | open |
| O6 | 2026-11-01 | `audit-trajectory`, done test, empty this section. | Stage close. | open |

## Deviations
| ID | Date | What | Why / evidence | Status |
|---|---|---|---|---|
| — | — | none | — | — |

## Audit verdicts
| ID | Date | What | Why / evidence | Status |
|---|---|---|---|---|
| — | — | none yet | — | — |

## Approvals
| ID | Date | What | Why / evidence | Status |
|---|---|---|---|---|
| AP1 | 2026-11-01 | Stage id `s06-performance`. Guards in every batch, outside the 80. Sweep stops at the 200/day free cap and lists the rest. ARCHITECTURE judge id and transport-cache sentence corrected to the code. | Chat confirmation. | done |
| AP2 | 2026-11-01 | 16-pair Gemma single-mode spot check (A07, A72) before any batched call. Stop if agreement with saved Laguna is under 90 %. Measurement does not read the item ledger. One shuffle of the winning size only. | Chat confirmation, amending the call order. | done |
| AP3 | 2026-11-01 | Frozen sample, pass rules, and guards: `checks/sample-ids.json`, `checks/pass-rules.json`, `checks/reference-guards.json`. Written before any s06 call. | Brief A7. Hashes are in the sample file. | done |
| AP4 | 2026-11-01 | Plan start commit `2eed256a37ad936ba51c339448cbbd79d2f7a33c`. Later plan changes go in this file. | Commit that adds `plan.md` and the frozen checks. | done |

## SPEC-CHANGE
| ID | Date | What | Why / evidence | Status |
|---|---|---|---|---|
| SC1 | 2026-11-01 | Brief A5 and A7–A14, expected values, done test, decision log, and the closed OPEN items match AP1 and AP2. | The drafted brief still described the ~15-call order and an open 90 % threshold. | done |
