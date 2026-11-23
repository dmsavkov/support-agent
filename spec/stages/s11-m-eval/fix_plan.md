# fix_plan — s11-m-eval

Deviations from `plan.md` (recorded before acting) and audit issue verdicts (CONFIRMED / REFUTED + evidence).
Where this file and `plan.md` disagree, this file wins.

## Open items
| ID | date | what | why / evidence | status |
|---|---|---|---|---|
| OP-MDATA | 2026-11-21 | M source download + sha verify | sha `9d79e552…` match; recorded in `checks/data-sha.txt` | done |
| OP-PREP | 2026-11-21 | S0 prep gate (sets, benches, lock, dense, caps, EVREC, pre unit tests, plants) | complete enough for S1; planted+EVREC+fake smokes done | done |
| OP-EVREC61 | 2026-11-21 | EVREC@P on m_union61 | P=50 any=0.967 all=0.934 PASS stop rule | done |

## Deviations
| ID | date | what | why / evidence | status |
|---|---|---|---|---|
| D1 | 2026-11-21 | Renamed stage folder `s11-m-expensive` → `s11-m-eval` | Brief OPEN-1 / headers; landing commit used wrong slug | done |
| D2 | 2026-11-21 | Reconstructed `m-eval-cost-inventory.md` from orchestration §7 | Cited file missing from `e19a163`; no new invented counts | done |
| D3 | 2026-11-21 | Raise `daily_cap` 950 → 1000 | Brief A7; ARCHITECTURE update deferred to Log/Close | done |
| D4 | 2026-11-21 | Stream M benches via `ijson` (added dep) | Full `json.load` of 2.7GB M OOMs; script streams needed 61 ids | done |
| D5 | 2026-11-21 | A18-pre harness estimate_calls debug8=552 vs inventory ~401 | Same formula as native CRUD; pad/batch assumptions differ — use ledger after smoke1 | done (noted) |

## Approvals
| ID | date | what | why / evidence | status |
|---|---|---|---|---|
| AP1 | 2026-11-21 | Soft-cap exceed allowed for UTC 2026-11-21 and 2026-11-22 (and 2026-11-23 if spill) up to hard 1000 | Brief A7 / Day-1~765 + Day-2~728 plan; prior day already 107 s10 calls; entries written in `approvals.json` | done |

## Audit verdicts
| ID | date | what | why / evidence | status |
|---|---|---|---|---|
| AV-M-r1 | 2026-11-21 | [audit-base](bc-7f954b53-b83d-55fa-a0a2-0524abc18bd9) mechanics r1 → NOT TRUSTWORTHY | report `audits/2026-11-21-audit-base-mechanics-r1.md` | done |
| AV-M-r1-#1 | 2026-11-21 | CONFIRMED plants 2/3/6 missing | planter only wrote 1/4/5/7–9 | done (fixed planter) |
| AV-M-r1-#2 | 2026-11-21 | CONFIRMED plant 1 not fatal | was post-fix note; now `plant1_broken_lock.py` raises on 3d86fd0a | done |
| AV-M-r1-#3 | 2026-11-21 | CONFIRMED resume unplanted | added `plant3-resume-leak` double-read calls.jsonl | done |
| AV-M-r1-#4 | 2026-11-21 | CONFIRMED plant 4 caught (expected) | held-out in throwaway union61 | done |
| AV-M-r1-#5 | 2026-11-21 | CONFIRMED plant 5 caught (expected) | A59 vs A59-pre mislabel | done |
| AV-M-r1-#6 | 2026-11-21 | CONFIRMED NOTE: real smoke3 infra-clean | A72/A82 contexts+raw OK | done |
| AV-M-r1-#7 | 2026-11-21 | CONFIRMED MINOR handoff sha drift | next handoff cites run git_shas | done |
| AV-M-r1-#8 | 2026-11-21 | CONFIRMED NOTE ARCHITECTURE 950 | Log/Close: ARCHITECTURE hard cap → 1000 | done |
| A7-tag | 2026-11-21 | Ambiguity: “tagged s11” | process ownership in fix_plan/budget notes; ledger stays `{day,count}` (no field invent) | done |
| A4-ctx | 2026-11-21 | Ambiguity: packed context = prompts.md + reader_raw | accepted for smoke3; matches plan | done |

## SPEC-CHANGE
| ID | date | what | why / evidence | status |
|---|---|---|---|---|
| SC1 | 2026-11-21 | Canonical folder `s11-m-eval/` | matches brief OPEN-1 | accepted (plan default) |
| SC2 | 2026-11-21 | Reconstruct cost inventory from orchestration | missing file | accepted (plan default) |
| SC3 | 2026-11-21 | `daily_cap` 1000 for s11 | brief A7 | accepted (plan default); ARCHITECTURE at close |
| SC4 | 2026-11-21 | Position-based `lock_clean_ids` for M dups | A6 | accepted (plan default) |
| SC5 | 2026-11-21 | Skip A22-pre unless trivial hook | brief OPEN-5 | accepted (plan default) |
| SC6 | 2026-11-21 | Defer A77 on Day 2 | brief OPEN-4 | accepted (plan default) |
| SC7 | 2026-11-21 | Second rater = Cursor subagent (0 OR) | brief OPEN-7 | accepted (plan default) |
| AV-P-r2 | 2026-11-21 | [audit-base](bc-0dee0cf7-9a96-5eb8-9209-4a878038c0f3) planted-bug r2 → TRUSTWORTHY | `audits/2026-11-21-planted-bug-test.md` | done |
| AV-M-r2 | 2026-11-21 | [audit-base](bc-aec58e9c-e59e-5605-be95-93650405d73d) mechanics r2 → TRUSTWORTHY | `audits/2026-11-21-audit-base-mechanics-r2.md` | done |
| AV-M-r2-#1 | 2026-11-21 | CONFIRMED NOTE mid-run resume unexercised | Reading A: ok for S2 retrieval arms | done |
| AV-M-r2-#2 | 2026-11-21 | CONFIRMED MINOR different git_sha A72 vs A82 | freeze preferred next gate pair | done |
| AV-P-r2-next | 2026-11-21 | Fire mechanics audit on real A72/A82 smoke3 (planted gate cleared) | S1 gate cleared; S2 next | done |
| S3-A59-1 | 2026-11-21 | A59 m_smoke1 validation_failed ×2 (56 then 18 real; cache 14→50) empty/refused on VL free | stop native A59; switch to A59-pre smoke1; defer A22 if refusals persist | done |
| AV-M-pre-r1 | 2026-11-21 | [audit-base](bc-3e8ebddd-2529-5360-bea2-f55f9bb6d236) mechanics-pre → TRUSTWORTHY WITH CAVEATS | `audits/2026-11-21-audit-base-mechanics-pre-r1.md` | done |
| AV-M-pre-r1-#1 | 2026-11-21 | CONFIRMED MAJOR A61 writer empty stubs / parse_fail=6 | Reading A: continue day; Reading B: no native A61 scale | done |
| AV-M-pre-r1-#2 | 2026-11-21 | CONFIRMED NOTE A59 empty/refused ×2 | native A59 stopped; A59-pre used | done |
| S4-A82-429 | 2026-11-22 | A82 m_union61 real aborted on 429; retried after UTC reset → success | `20261122_000607` | done |
| AV-P-val-r1 | 2026-11-22 | [audit-experiment-results](bc-2c8ea6f6-9fa7-5f0d-9103-eda45daca914) planted validity → TRUSTWORTHY | `audits/2026-11-22-planted-bug-validity.md` | done |
| AV-P-val-r1-next | 2026-11-22 | Fire full Day-1 validity on real A72/A82/A75/A81 m_union61 | after planted gate | done |
| AV-V-r1 | 2026-11-22 | [audit-experiment-results](bc-062e09a8-9679-5ea5-b5b7-2fb077f0f056) Day-1 validity → TRUSTWORTHY WITH CAVEATS | `audits/2026-11-22-audit-experiment-results-validity-r1.md` | done |
| AV-V-r1-#1 | 2026-11-22 | CONFIRMED MAJOR fake sibling union61 61/61 | pin only real folders in accuracy table; never newest-folder | done (process) |
| AV-V-r1-#2 | 2026-11-22 | CONFIRMED MAJOR no full-61 S for A82/A75/A81 | report hard30-screen only for those arms; A72 reconstruct val40∪hard30 | done (process) |
| AV-V-r1-#3 | 2026-11-22 | CONFIRMED MAJOR Day-1 budget_day overwritten at UTC reset | Day-1 cost from per-run manifests + fix_plan (~612); not live ledger | done (process) |
| AV-V-r1-#4 | 2026-11-22 | CONFIRMED NOTE small-n SE ~6pt | no winner language from Day-1 alone | done |
| AV-SR-w1 | 2026-11-22 | [second-rater](bc-59ee6741-982b-5102-8931-4803013b9930) κ=1.000 (25/25) | `checks/second-rater-summary.json` | done |
| AV-Q-w1-r1 | 2026-11-22 | [quality](bc-19f47f8e-b93c-56fa-8990-4fcc3c9375be) wave1 → TRUSTWORTHY WITH CAVEATS; 0/10 unsupported | `audits/2026-11-22-audit-experiment-results-quality-w1-r1.md` | done |
| AV-V-r1-#5 | 2026-11-22 | CONFIRMED NOTE some S→M flips are judge noise on S | filter flips to S non-abstained corrects | done (process) |

## Progress notes
| time (MSK) | note |
|---|---|
| 2026-11-21 19:20 | Plan drafted; folder renamed; M download started; timer nudge armed (25 min). |
| 2026-11-21 19:40 | M sha ok; lock_clean_ids position-based; 34 dense_backend; daily_cap 1000; approvals written; sets+benches double-build identical; pre hook + YAMLs; EVREC debug8 1.0; union61 EVREC running. |
| 2026-11-21 20:05 | Fake M smoke3 A72+A82 success; planted/ fixtures; PR #26 opened. Waiting EVREC@union61 then S1 real. |
| 2026-11-21 20:15 | EVREC@50 PASS (any 0.967, all 0.934). Starting S1 real smoke3 A72+A82. |
| 2026-11-21 20:25 | Mechanics r1 NOT TRUSTWORTHY (plants incomplete). Extended planter 1–6 live defects; re-audit. |
| 2026-11-21 20:20 | A72 real m_smoke3 2/3 (6 calls); contexts+raw saved. Committing before A82. |
| 2026-11-21 20:25 | A82 real m_smoke3 2/3 (6 calls). S1 smoke3 complete; launching mechanics planted-bug audit. |
| 2026-11-21 20:22 | Nudge: S0 done; S1 smoke3 done; budget 119/1000; ~6.6h to UTC reset; waiting planted-bug retest auditor; S2 blocked on gate. |
| 2026-11-21 20:25 | Planted-bug r2 TRUSTWORTHY (6/6 FOUND BLOCKING). Saving report; launching mechanics audit on real smoke3 before S2. |
| 2026-11-21 20:30 | Mechanics r2 TRUSTWORTHY on real smoke3. Starting S2 real debug8 A72 then A82. |
| 2026-11-21 20:32 | A72 real m_debug8 5/8 (16 calls); contexts+raw OK. Committing before A82. |
| 2026-11-21 20:35 | A82 real m_debug8 4/8 (16 calls). S2 complete. Plausibility: A72 M 5/8 vs S ~6/8; A82 M 4/8 (S debug8 TBD if present). Budget 151/1000. |
| 2026-11-21 20:40 | S3 prep: m_smoke1 + overlays; fake OK A61/A59/A22/A18-pre. Starting A61 real smoke1. Budget 151/1000. |
| 2026-11-21 20:55 | A61 real m_smoke1 success 56 calls (est 55); some empty/refused retries. Cost OK. Next A59. |
| 2026-11-21 21:35 | A59 real smoke1 in progress (~11 write caches / ~13min; first attempt hung 25min with 0 calls — killed/restarted). Budget still 207 until run ends. |
| 2026-11-21 22:07 | A59 real smoke1 FAILED validation_failed (empty/refused). Budget 263. Retrying once (write cache should skip ~14+ successful writes). |
| 2026-11-21 22:30 | A59 retry also failed (18 real / 50 cache). Stopping native A59. Next: A59-pre smoke1 + mechanics audit on A61 writer path. Budget 281/1000. A22 deferred pending free-route stability. |
| 2026-11-21 22:35 | A59-pre real m_smoke1 success 11 calls (est 12); correct. Native A59 stopped. A22 still deferred. A18-pre next if budget allows. |
| 2026-11-21 22:48 | A18-pre real m_smoke1 success 69 calls. S3 partial: A61 ok, A59 native fail→A59-pre ok, A22 deferred (316 would leave <150 reserve before S4). Budget 361/1000. Next S4 after mechanics-pre. |
| 2026-11-21 22:50 | Mechanics-pre TRUSTWORTHY WITH CAVEATS. Adopt A=continue day, B=no native A61 scale. Starting S4a A75/A81 smoke3+debug8. Budget 361/1000. |
| 2026-11-21 23:45 | S4a: A75 m_smoke3 2/3 (6 calls). Continuing A75 debug8 + A81. Budget 367/1000. |
| 2026-11-21 23:55 | S4b A72 m_union61 36/61 acc=0.590 (69 calls). Budget updated. Next A82/A75/A81 after fakes. |
| 2026-11-22 01:45 | A75+A81 union61 fakes done; A82 fake deferred (turn-level too slow). Running A75 then A81 real union61. Budget 474/1000. |
| 2026-11-22 01:55 | A75 m_union61 33/61 acc=0.541 (69). Starting A81 if time; A82 deferred to next UTC day. |
| 2026-11-22 02:00 | A81 m_union61 34/61 acc=0.557 (69). Day-1 scored: A72/A75/A81 done; A82 deferred (fake+real next UTC day). Budget after A81. |
| 2026-11-22 02:01 | Nudge: Day-1 A72/A75/A81 union61 done; budget 612/1000; ~1h to UTC reset; starting A82 union61 fake (0 calls) then real on 2026-11-22. |
| 2026-11-22 02:45 | A82 real hit free-route 429 exhaustion mid-run; killed incomplete folder. Waiting UTC reset then retry. Budget still 612 on 2026-11-21. |
| 2026-11-22 03:10 | A82 m_union61 35/61 acc=0.574 (69) on new UTC day. Day-1 scored complete (A72/A82/A75/A81). Next: validity audit. |
| 2026-11-22 03:11 | Nudge: Day-1 complete; budget 69/1000 on 2026-11-22; waiting validity planted 7–9 auditor; Day-2 Tier A next after validity. |
| 2026-11-22 03:15 | Validity planted 7–9 TRUSTWORTHY. Launching full Day-1 validity audit. Budget 69/1000. |
| 2026-11-22 03:45 | A05 real m_smoke3 2/3 (6) + m_debug8 5/8 (16). Budget 91. |
| 2026-11-22 03:55 | A47 real m_smoke3 2/3 (6) + m_debug8 5/8 (16). Budget 113. Fakes for A48/A74/A62/A63/A64/A30 smoke3+debug8 done. |
| 2026-11-22 03:50 | Day-1 validity TRUSTWORTHY WITH CAVEATS (no BLOCKING). Caveats #1–#3 process for report. Day-2 Tier A continues. |
| 2026-11-22 04:50 | Day-2 smoke3+debug8 complete for A05/A47/A48/A74/A62/A63/A64/A30. Budget 253. |
| 2026-11-22 05:40 | Day-2 union61: A05 35/61, A47 35/61, A48 34/61 (69 each). Budget 460. A74 fake deferred (session_pieces slow). Continuing A62/A63/A64/A30. |
| 2026-11-22 06:30 | Day-2 union61 real (excl A74): A05 35, A47 35, A48 34, A62 37, A63 26, A64 36, A30 30 /61. Budget 789/1000. A74 deferred — next 69 would leave reserve <150. S6/A74 next UTC day. |
| 2026-11-22 07:40 | A74 fake m_union61 success (0 calls). Real deferred to next UTC day (budget 789; +69 would leave reserve <150). |
| 2026-11-22 07:45 | S6 prep (0 calls): overlays A61-pre/A59-pre m_debug8 + A50/A78/A76 smoke3/debug8/union61; pinned accuracy table `checks/accuracy-table-m-union61.json` (11 real arms). Waiting UTC reset for A74 real. |
| 2026-11-22 07:35 | Nudge×N: budget 789/1000; A74 real blocked (reserve). S7 prep: `checks/m-failure-inventory.json` (A72 25 / A82 26 fails, 19 shared). S6 fakes: A61-pre/A59-pre m_debug8 + A50/A78/A76 smoke3+debug8+union61. Waiting UTC reset. |
| 2026-11-22 07:55 | Nudge: still 789/1000; A74 blocked. S7: built 85 M cards (deterministic) via `scripts/s11_build_m_cards.py`; `checks/budget-by-manifest.json` (day1 folder-sum 431 + day2 ledger 789). |
| 2026-11-22 08:20 | Nudge: budget 789; A74 still blocked. S7 wave1 open-coding complete: 85/85 cards across 8 blind coder batches. Next: quality audit sample. |
| 2026-11-22 08:25 | Quality w1 TRUSTWORTHY WITH CAVEATS (0/10 unsupported). Mapped wave1 → `artifacts/card-to-category.json` via s10 seed_map. |
| 2026-11-22 09:15 | Nudge×2: budget still 789; A74 blocked. Drafted `m-eval-report.md` (Vision 1–4; marks A74/S6/trajectory open). |
| 2026-11-22 09:35 | Nudge: budget 789. Second-rater (Cursor, 0 OR) κ=1.000 on 25 (25/25); pass≥0.4. |
| 2026-11-22 09:55 | Nudge: budget 789. Added A72 hard30 S→M category compare (ASM 5/14→11/16) + next-day runbook. |
| 2026-11-22 10:20 | Nudge: still 789/1000. Fakes ready A74+S6+TierB. Wrote next-day-budget-plan.json (A74 69 + pre×2 ~128 ≈197). Removed leftover packets/. |
| 2026-11-22 10:45 | Nudge: 789/1000. Approvals already include 2026-11-23=1000. A72 m_debug8 baseline 5/8 for S6 gate. Trajectory close handoff drafted. |
| 2026-11-22 11:10 | Nudge: 789/1000. Logged provisional s11 EXPERIMENTS rows; added scripts/s11_day3_ready.py (exits 1 until UTC 2026-11-23). |
| 2026-11-22 11:35 | Nudge: 789/1000. Added s11_pin_m_union61.py + s11_compare_debug8.py for Day-3 pin/scale gate. |
| 2026-11-22 12:00 | Nudge: 789/1000. README documents Day-3 helpers. Still blocked on UTC reset for A74/S6. |
| 2026-11-22 12:25 | Nudge: 789/1000. Runbook now has exact runner + pin/compare commands. Overlays committed. |
| 2026-11-22 12:50 | Nudge: 789/1000. Preflight: fakes OK, approvals OK, benches present; only UTC date blocks READY. |
| 2026-11-22 13:15 | Nudge: 789/1000. Idle on real spend; Day-3 runbook/helpers ready. ~13h45m to UTC reset. |
| 2026-11-22 13:40 | Nudge: 789/1000. No change — holding for UTC reset before A74/S6. |
| 2026-11-23 01:41 | User: wait ~2h then resume when quota resets. One-shot timer s11-day3-quota-resume @ ~7200s (~03:41 MSK / 00:41 UTC). |
| 2026-11-23 03:50 | Day-3: A74 m_union61 real 34/61 acc=0.557 (69 calls). Budget day=2026-11-23 count=69. Next S6 pre debug8. |
| 2026-11-23 04:25 | S6: A61-pre m_debug8 real 5/8 (=A72); NO_SCALE. writer_parse_fail=5. Budget 133. Next A59-pre. |
| 2026-11-23 05:40 | S6: A59-pre m_debug8 real 5/8 (=A72); NO_SCALE. 84 calls. Budget 217. Both pre arms no-scale. Next Tier B leftover. |
| 2026-11-23 08:50 | Day-3 done: A74 34/61; pre NO_SCALE (both 5/8); Tier B A78 32 / A50 31 / A76 30. Budget 710. Pins+report updated; launching trajectory close. |

| AT-close-#1 | 2026-11-23 | CONFIRMED MAJOR stale pin note / wrong real_calls | regenerated pins from metrics; note cleared; A30=122 A78=175 A76=122 | done |
| AT-close-#2 | 2026-11-23 | CONFIRMED MAJOR Day-3 missing from budget-by-manifest | appended day_2026_11_23 sum=710 = ledger | done |
| AT-close-#3 | 2026-11-23 | CONFIRMED MAJOR Day-2/3 validity coverage gap | executor attestation: all non-Day-1 pins mode=real, proxies=[], n=61, prompts.md present, metrics match; optional second validity deferred | done (caveat kept) |
| AT-close-#4 | 2026-11-23 | CONFIRMED MINOR EXPERIMENTS/ARCHITECTURE | EXPERIMENTS retitled; ARCHITECTURE hard cap 1000; AV-M-r1-#8 done | done |
| AT-close-#5 | 2026-11-23 | NOTE cards omit Day-3 arms | accept; Vision 2 uses A72/A82 deep + hard30 screen only | accepted |
| AT-close-#6 | 2026-11-23 | NOTE assumptions under strain | pre NO_SCALE; n=61 noisy; hard30-screen for A82/A75/A81; parse dirt on pre | accepted |
| 2026-11-23 08:56 | Trajectory close ADJUST (bc-12d398dd). Hygiene pass applied; no more scored runs. |

