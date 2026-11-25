# fix_plan — s12-reader-fix

Deviations from `plan.md` (recorded before acting) and audit issue verdicts (CONFIRMED / REFUTED + evidence).
Where this file and `plan.md` disagree, this file wins.

## Open items
| ID | date | what | why / evidence | status |
|---|---|---|---|---|
| OP-PREP | 2026-11-23 | S0 prep gate (prompts, reasoning enable, replay CLI, JSON-CALC, plants, approvals, rescore import) | checks/prep-gate.json GREEN; 20 tests pass | done |
| OP-QUOTA | 2026-11-23 | Wait for UTC 2026-11-24 reset before S2 real calls | Reset observed 2026-11-24 00:02 UTC; ledger rolled to 0 | done |
| OP-S1 | 2026-11-23 | 0-call A62/A63/synthetic routing analysis | checks/zero-call-analysis.json (synthetic +4 vs A72) | done |
| OP-S2 | 2026-11-24 | smoke3 real + mechanics audit | mechanics TRUSTWORTHY WITH CAVEATS; no BLOCKING | done |
| OP-S3 | 2026-11-24 | debug8 real for S4/S5 configs | done 198 calls; JSON parse 0%; _abs rule:yes | done |
| OP-S4 | 2026-11-24 | mini abstention test | CUE wins OPEN5 (12/23 OVER-ABS); HARD falsifier fired; REASON-CUE 19/23 | done |
| OP-S5 | 2026-11-24 | hard30 wave 1 | done; TEMP/CON/COMB survivors; A53 run (+2 strict); budget 833 | done |
| OP-S6 | 2026-11-25 | pool120 CUR+TEMP+CON+COMB done; spend 771; TEMP +23/+19/+21 | s6-pool120-summary.json | done |
| OP-S6-EST | 2026-11-25 | Plan ~405 assumed batched judge (ceil n/8); harness is 1 reader+1 judge/non-abs ≈1.8/qid → ~640 for 3 arms + CUR ~100 ≈740; still ≤850 with 150 reserve | proceed all 3; note vs brief OPEN18 | done |


## Deviations
| ID | date | what | why / evidence | status |
|---|---|---|---|---|
| D1 | 2026-11-23 | Reuse s12-reader-abs Part A code/artifacts; re-home checks into this stage | Brief Part A already landed in sibling stage; avoid double-implement | done (plan SPEC-CHANGE-1) |
| D2 | 2026-11-23 | Defer all S2+ real calls to UTC 2026-11-24 | 710/1000 today; Day-1 plan ~512–546 needs fresh day + 150 reserve | done | |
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
| AV-M-r1 | 2026-11-24 | [s12 S2 mechanics audit](bc-7a557c23-da02-5104-8419-ad0ef6d2910d) → TRUSTWORTHY WITH CAVEATS | `audits/2026-11-24-audit-base-mechanics-r1.md` | done |
| AV-M-r1-#1 | 2026-11-24 | CONFIRMED NOTE JSON parse_fail 1/3 on smoke | debug8 ≤20% is the hard gate; proceed to S3 | done |
| AV-M-r1-#2 | 2026-11-24 | CONFIRMED MINOR no calls.jsonl on replay runs | s12_replay writes read|judge calls.jsonl (no retrieve) | done |
| AV-M-r1-#3 | 2026-11-24 | CONFIRMED NOTE no `_abs` on smoke3 | debug8 `f4f1d8a4_abs` → correct via rule:abstention | done |
| AV-M-r1-#4 | 2026-11-24 | CONFIRMED NOTE handoff timestamp drift | use s2-smoke-summary.json | done |
| AV-M-r1-#5 | 2026-11-24 | CONFIRMED NOTE plant5 eval throwaway only | production clean | done |
| AV-M-r1-#6 | 2026-11-24 | CONFIRMED NOTE ENUM quality smell | track on debug8; not S2 blocking | done |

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
| PN-S2-START | 2026-11-24 | Start S2 real smoke3 (8 arms) | budget day reset; approvals 1000; prep-gate green | done|
| PN-S4 | 2026-11-24 | Mini done; wave1 no-illegal=CUE | s4-mini-summary.json; HARD falsifier; REASON arms strong but leftover for wave1 prompt pick | done |
| PN-S5 | 2026-11-24 | hard30 boards vs A72 11/30 (strict 10/22): TEMP +10/+6, CON +8/+4, COMB +5/+3, CUE +3/+1, A71 ORACLE +4/+2, A53 +4/+2; ENUM/JSON dead | s5-hard30-summary.json; stop S6 for Day-2 | done |
| PN-S6 | 2026-11-25 | pool120 vs CUR 69/120: TEMP 92 (+23), CON 86 (+17), COMB 85 (+16); spend 771/1000; 74 flips; blind25 sampled | s6-pool120-summary.json | done |

| AV-V-r1-#1 | 2026-11-25 | CONFIRMED MAJOR gains-only blind25 | Rated all 9 losses (8/9 agree; combined 33/34=2.9%); disclosed in report | done |
| AV-V-r1-#2 | 2026-11-25 | CONFIRMED MAJOR no CIs | bootstrap 95% CI on ALL-gold deltas in checks/s6-pool120-bootstrap-ci.json + report | done |
| AV-V-r1-#3 | 2026-11-25 | CONFIRMED MAJOR n=120 vs reader-only | report primary board = ALL-gold; n=120 labelled all-scored | done |
| PN-S6b | 2026-11-25 | Validity TRUSTWORTHY WITH CAVEATS; blind combined PASS; CIs exclude 0 for TEMP/CON/COMB | audits/...validity-r1.md | done |

| AV-T-r1-#1 | 2026-11-25 | CONFIRMED MAJOR CUE "mostly correct" prose | report: 5/5 conversions; falsifier≠mostly-fixed | done |
| AV-T-r1-#2 | 2026-11-25 | CONFIRMED MAJOR stale open rows | D2 / PN-S2-START → done | done |
| AV-T-r1-#3 | 2026-11-25 | CONFIRMED MAJOR no EXPERIMENTS rows | append s12-reader-fix section | done |
| PN-CLOSE | 2026-11-25 | Trajectory ADJUST → hygiene then close; no scored re-runs | audits/...trajectory-close.md | done |
