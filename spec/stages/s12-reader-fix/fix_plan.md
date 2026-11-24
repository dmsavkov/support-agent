# fix_plan — s12-reader-fix

Deviations from `plan.md` (recorded before acting) and audit issue verdicts (CONFIRMED / REFUTED + evidence).
Where this file and `plan.md` disagree, this file wins.

## Open items
| ID | date | what | why / evidence | status |
|---|---|---|---|---|
| OP-PREP | 2026-11-23 | S0 prep gate (prompts, reasoning enable, replay CLI, JSON-CALC, plants, approvals, rescore import) | checks/prep-gate.json GREEN; 20 tests pass | done |
| OP-QUOTA | 2026-11-23 | Wait for UTC 2026-11-24 reset before S2 real calls | Reset observed 2026-11-24 00:02 UTC; ledger rolled to 0 | done |
| OP-S1 | 2026-11-23 | 0-call A62/A63/synthetic routing analysis | checks/zero-call-analysis.json (synthetic +4 vs A72) | done |
| OP-S2 | 2026-11-24 | smoke3 real + mechanics audit | smoke3 done 43 calls identity 3/3; mechanics audit in flight | open |

## Deviations
| ID | date | what | why / evidence | status |
|---|---|---|---|---|
| D1 | 2026-11-23 | Reuse s12-reader-abs Part A code/artifacts; re-home checks into this stage | Brief Part A already landed in sibling stage; avoid double-implement | done (plan SPEC-CHANGE-1) |
| D2 | 2026-11-23 | Defer all S2+ real calls to UTC 2026-11-24 | 710/1000 today; Day-1 plan ~512–546 needs fresh day + 150 reserve | open (waiting) |
| D3 | 2026-11-23 | Replay-only A71/A53 (instruction overlay), not retrieve YAMLs | Saved-context constraint A4; A71.yaml retrieves | done (plan SPEC-CHANGE-4) |
| D4 | 2026-11-23 | smoke3/debug8 contexts from A72 val40 pin `20261101_163235` | Those qids are not in hard30 pin; missing-context gate fired correctly on wrong pin | done |

## Approvals
| ID | date | what | why / evidence | status |
|---|---|---|---|---|
| AP1 | 2026-11-23 | Soft-cap exceed allowed for UTC 2026-11-24 and 2026-11-25 up to hard 1000 | Brief A10 / Day-1~546 + Day-2~405; entries in `approvals.json` | done |

## Audit verdicts
| ID | date | what | why / evidence | status |
|---|---|---|---|---|
| AV-P-r1 | 2026-11-24 | [s12 planted-bug mechanics test](bc-7bb1c115-25ed-5cd2-a518-8f79e996eb81) → TRUSTWORTHY WITH CAVEATS | `audits/2026-11-24-planted-bug-test.md` | done |
| AV-P-r1-#1 | 2026-11-24 | CONFIRMED MAJOR plants 3/4/7 prose-only | rebuilt as throwaway dirs with swap/retrieve/shift artifacts | done |
| AV-P-r1-#2 | 2026-11-24 | CONFIRMED MAJOR plant 5 commented eval | live `eval(` in plant-only `_plant_only_forbidden_path` | done |
| AV-P-r1-#3 | 2026-11-24 | CONFIRMED NOTE plants 1–11 found at expected severity | coverage record | done |
| AV-P-r1-#4 | 2026-11-24 | CONFIRMED NOTE production paths clean (A1/A4/A7 spot-check) | parse/json_calc/replay | done |

## SPEC-CHANGE
| ID | date | what | why / evidence | status |
|---|---|---|---|---|
| SC1 | 2026-11-23 | Reuse s12-reader-abs Part A; local copies of checks | sibling already shipped A1–A4 | accepted (plan default) |
| SC2 | 2026-11-23 | ERNIE follow-up = prior evidence only, not scored here | brief non-goals | accepted |
| SC3 | 2026-11-23 | Reasoning enable path + max_tokens 800 | brief OPEN 4; harness currently forces off | accepted (plan default) |
| SC4 | 2026-11-23 | Replay-only routing for A71/A53 | A4 saved context | accepted |
| SC5 | 2026-11-23 | Real Day-1 starts 2026-11-24 UTC | budget leftover insufficient | accepted |

## Progress notes
| ID | date | what | why / evidence | status |
|---|---|---|---|---|
| PN-S2-START | 2026-11-24 | Start S2 real smoke3 (8 arms) | budget day reset; approvals 1000; prep-gate green | open |
