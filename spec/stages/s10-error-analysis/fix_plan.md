# fix_plan — s10-error-analysis

## Open items

| ID | date | what | why / evidence | status |
|---|---|---|---|---|
| O1 | 2026-11-21 | Human approval of `plan.md` + SPEC-CHANGE-1..4 | Chat: “that's good enough. do it.” | done |
| O2 | 2026-11-21 | Obtain `data/longmemeval_s_cleaned.json` on the executor VM | Downloaded HF cleaned; sha `d6f21ea9…` matches s05/s09 | done |
| O3 | 2026-11-21 | Confirm OPEN defaults in brief (deep arms, Ultra second rater, pool120 EPW deep) | Proceeding with bold defaults | done |
| O4 | 2026-11-21 | Init `.cursor` submodule on every cloud VM before audits | Inited this VM; note kept in orchestration | done |

## Deviations

| ID | date | what | why / evidence | status |
|---|---|---|---|---|
| D1 | 2026-11-21 | Method cards SSOT kept at `context/v3/method-cards.md` (not copied into stage) | Avoids accidental coder exposure; matches where human added the file | done (SPEC-CHANGE-1) |
| D2 | 2026-11-21 | Canonical A72 hard30 = `20261106_100918` | G2 + explore already compare to it; twin `20261105_153035` is 0-flip | done (SPEC-CHANGE-3) |
| D3 | 2026-11-21 | Full card JSON bodies (`artifacts/cards/`) gitignored; regenerate via `scripts/s10_build_cards.py` (~12s). Index + checks committed. | 89 MB context text; still local for coders/audits | done |
| D4 | 2026-11-21 | S2 spot-check targets = 82 (75 discordant + 7 A72 instability). Orchestration S2 cap was 80. | Brief A5 requires the listed arms; 82 ≪ stage 300 / day 750 | done — accepted (82 calls; A5 > soft 80) |

## Audit verdicts

| ID | date | what | why / evidence | status |
|---|---|---|---|---|
| AV1 | 2026-11-21 | Planted-bug mechanics r1 ([s10 planted-bug mechanics audit](bc-6fa9909c-afee-599b-8562-8eef917504e2)): plants 1–2–4 CONFIRMED findable BLOCKING; plant 3 judge-shift no-op on all-False failure batch | `audits/2026-11-21-planted-bug-test.md` #4 | CONFIRMED — re-plant mixed yes/no |
| AV1-fix | 2026-11-21 | Re-plant judge shift with 4 failure + 4 correct_stub cards; rotate labels | `analysis/s10/planted_bugs.py`; re-run planted-bug auditor | done |
| AV2 | 2026-11-21 | Planted-bug r2 TRUSTWORTHY — all 4 plants BLOCKING-findable | `audits/2026-11-21-planted-bug-test-r2.md` | CONFIRMED — proceed to clean mechanics audit |
| QW1 | 2026-11-21 | Wave-1 quality A4 0/10 unsupported → codes countable | `audits/2026-11-21-audit-experiment-results-quality-w1-r1.md` | CONFIRMED — proceed S4 |
| AV3 | 2026-11-21 | Mechanics r1 NOT TRUSTWORTHY: A02 remapped_id from full-haystack; fix gold_mark to use reader zip; rebuild; r2 | `gold_mark.py` + rebuild + `audits/2026-11-21-audit-base-mechanics-r1.md` | done |
| AV4 | 2026-11-21 | Mechanics r2 TRUSTWORTHY WITH CAVEATS (writer unmarked GOLD MAJOR) | `audits/2026-11-21-audit-base-mechanics-r2.md` | CONFIRMED — S1 closed |
| S4 | 2026-11-21 | Wave-1 taxonomy: 9 primaries over 73 rows (TEMP 22…GOLD 1) | `artifacts/taxonomy/categories.md`, `wave1-primary.json` | CONFIRMED — proceed wave-2 light / S5 |
| S6 | 2026-11-21 | card→category seed map committed before verdicts | `artifacts/card-to-category.json` | CONFIRMED |
| QW2 | 2026-11-21 | Wave-2 quality A4 0/10 unsupported → codes countable | `audits/2026-11-21-audit-experiment-results-quality-w2.md` | CONFIRMED — proceed S5 |
| S5 | 2026-11-21 | Second-rater κ=0.723 on 25 rows (19/25 agree); stop rule clear | `checks/second-rater-summary.json` | CONFIRMED |
| S7 | 2026-11-21 | Verdicts recomputed via verdicts.py (CONFIRMED 4 / REFUTED 9 / MIXED 3 / NO SIGNAL 9) | `artifacts/card-verdicts.json` | fixed after results-r1 |
| S8 | 2026-11-21 | Human packet 20 stratified cards | `artifacts/human-packet.md` | open — awaiting Dmitry |
| S9 | 2026-11-21 | errors-report.md drafted | `errors-report.md` | open — trajectory audit |

## Approvals

| ID | date | what | why / evidence | status |
|---|---|---|---|---|
| A1 | 2026-11-21 | Plan freeze + SPEC-CHANGE-1..4 | Human: implement now | done |

## SPEC-CHANGE

| ID | date | what | why / evidence | status |
|---|---|---|---|---|
| SC1 | 2026-11-21 | Brief header: cards live at `context/v3/method-cards.md`, not “same folder” | File committed only under `context/v3/` | accepted (plan default; brief edit optional later) |
| SC2 | 2026-11-21 | Redefine A72 “10→16” instability as construction baseline vs hard30 re-run (+ pool overlap flips); two hard30 runs have 0 judge flips | `sets/lme-hard30.meta.json` `a72_baseline.correct=10`; twin runs compared 2026-11-21 | accepted |
| SC3 | 2026-11-21 | Pin canonical hard30 A72 = `results/lme/A72/20261106_100918` | Matches s09 G2/explore | accepted |
| SC4 | 2026-11-21 | Dataset gate / prompts.md fallback if `data/` unavailable | Data downloaded; sha matches; prompts.md still primary assembled context | accepted (data present) |


## Progress notes
| ID | date | what | why / evidence | status |
|---|---|---|---|---|
| N1 | 2026-11-21 | P0–P1 done; 454 cards built; S2 spotcheck running (82 targets); wave1 coding batches 01–07 launched | executor | open |
| RR1 | 2026-11-21 | Results r1 NOT TRUSTWORTHY — A61/A76/A77 mislabelled; fixed | `audits/2026-11-21-audit-experiment-results-results-r1.md` | done |
| RR2 | 2026-11-21 | Results r2 TRUSTWORTHY — report may be written | `audits/2026-11-21-audit-experiment-results-results-r2.md` | CONFIRMED — trajectory close |
| AV3-recode | 2026-11-21 | Card rebuild after wave1; A02 not recoded (codes used s000… headers) | mechanics-r2 NOTE | accepted caveat |
| mech-writer-gold | 2026-11-21 | Writer/item unmarked «GOLD» MAJOR | mechanics-r2 | accepted caveat for close |
| TRAJ | 2026-11-21 | Trajectory close ADJUST → hygiene then Dmitry | `audits/2026-11-21-audit-trajectory-close.md` | CONFIRMED hygiene done; Done#9 awaits Dmitry |
