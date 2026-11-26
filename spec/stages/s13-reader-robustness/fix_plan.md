# fix_plan — s13-reader-robustness

## Ops

| ID | Date | Item | Detail | Status |
|---|---|---|---|---|
| OP-S0 | 2026-11-25 | Stage scaffold + branch | `cursor/s13-reader-robustness-plan-exec-6f28` from s12 close | done |
| OP-QUOTA | 2026-11-25 | Phase A deferred | Day count 771; remaining 229 < 510+100 | closed 2026-11-26 (UTC reset, count 0, approval 1000) |
| OP-S1 | 2026-11-25 | 0-call selection-corrected + fresh40 | TEMP +7/71 ALL-gold fresh; fresh40 frozen | done |
| OP-FREEZE | 2026-11-25 | Freeze plan after S0 prep green | winner rule + fresh40 sha in plan | done |
| AP1 | 2026-11-25 | Soft-cap exceed for UTC 2026-11-26 (and 27–28 as needed) up to hard 1000 | Brief reserve 100; Phase A~510; approvals written | done |

## Decisions / SPEC-CHANGE

| ID | Date | Item | Reason | Status |
|---|---|---|---|---|
| D1 | 2026-11-25 | Branch from s12 execution HEAD (not bare master) | master lacks s12_replay/prompts; s13 reuses them | accepted |
| D2 | 2026-11-25 | Expand uploaded s13 note into full brief/orch/plan | Spec system needs Vision/acceptance/winner rule | accepted |
| D3 | 2026-11-25 | Winner rule = paired net ALL-gold vs CUR-RERUN + `_abs` guard + length tie-break | Brief OPEN 3 | accepted |
| D4 | 2026-11-25 | Reserve 100 (brief), not s12's 150 | Follow s13 brief | accepted |

## Progress notes

| ID | Date | Note | Evidence | Status |
|---|---|---|---|---|
| PN-0 | 2026-11-25 | Selection-corrected preview: TEMP ALL-gold fresh +7/71 (CUR 59→TEMP 66); matches brief claim | preview script | done |
| PN-PREP | 2026-11-25 | Prep gate green; Phase A blocked on quota (229<610); timer for 2026-11-26 | checks/status-note.md | done |

## Audit verdicts

### audit-base r1 (mechanics, after smoke3) - TRUSTWORTHY WITH CAVEATS
Report: `audits/2026-11-26-audit-base-r1.md`. Smoke3: 4 arms x 3 qids, 24 calls, 0 parse fallback by inspection.

| ID | Sev | Verdict | Fix (commit: this PR) | Status |
|---|---|---|---|---|
| AB1-1 | MAJOR | CONFIRMED | `parse_fail` wired to `parse_reader` fallback flag; `parse_fallback` per row; test `test_parse_fail_counted` | fixed, re-audit r2 |
| AB1-2 | MAJOR | CONFIRMED | est = ceil(2.0n); plan cap 900 (reserve 100); kill switch est+10; partial calls persisted on reader/judge failure (`partial` ledger rows). Uncounted by `lme/llm.py` (r2 #3): 429/5xx, timeouts/connection errors, empty bodies, length-without-ANSWER retries, reasoning-fallback second request. Mitigation: 2.0/qid margin vs ~1.8 measured, dashboard check after each scored phase. The est+10 kill switch bounds only counted calls | fixed except attempt counting (documented limit) |
| AB1-3 | MAJOR | CONFIRMED | rows now carry `finish_reason`, `tokens_in/out`, `prompt_sha256`; metrics `truncated_length` | fixed |
| AB1-4 | MINOR | PARTLY CONFIRMED | curly apostrophe normalised; `abstain_long` flag on rows (hedged abstentions reviewed in validity audit). Substring rule kept: changing it would break comparability with s12 and CUR-RERUN is scored by the same rule | fixed (flag) |
| AB1-5 | MINOR | CONFIRMED | no silent pin fallback; `fresh40` needs `--allow-fresh40` | fixed |
| AB1-6 | MAJOR | CONFIRMED | `scripts/s13_summarize.py` + `tests/test_s13_replay_mechanics.py` (13 tests incl. winner guard/tie-break/tie, ASM, heldout refusal, 0 retrieval) | fixed; summariser frozen before val40 (sha in plan) |
| AB1-7 | MINOR | ACCEPTED RISK | no `--resume`; a crashed arm is rerun and re-bills the full arm: reader/judge cache is read only under `LME_REPLAY=1` (r2 #4 corrected the earlier wrong 'cache serves at 0 cost'). Start-up now refuses `LME_REPLAY=1` so CUR-RERUN stays a live read | accepted risk (<=~80 calls per crash) |
| AB1-8 | NOTE | RECORDED | prompt-wording differences (no "most recent fact" sentence in TEMP/CON/SCRATCH-SOFT) and per-question judge go in the report | open |

### audit-base r2 (after fixes + debug8) - TRUSTWORTHY WITH CAVEATS
Report: `audits/2026-11-26-audit-base-r2.md`. Debug8: 6 arms x 8 qids, 90 calls, ledger 114 = `budget_day.json`.

| ID | Sev | Verdict | Disposition | Status |
|---|---|---|---|---|
| AB2-1 | MAJOR | CONFIRMED (9 val40 qids are hard30/mini; 8 in the ALL-gold answerable board; 22 selection-clean rows) | SC1 below: report a selection-clean board; a winner counts as confirmation only if clean net > 0 | fixed |
| AB2-2 | MAJOR | CONFIRMED | summariser rejects fake runs, requires qids == set file, missing pack status -> abort, records run dirs, flags `inputs_compromised` (parse_fail/truncation) | fixed |
| AB2-3 | MINOR | CONFIRMED | disposition text corrected (AB1-2) | fixed |
| AB2-4 | MINOR | CONFIRMED | AB1-7 text corrected; `LME_REPLAY=1` refused at start | fixed |
| AB2-5 | MINOR | CONFIRMED | `NO-GAIN` status if best net <= 0. Length ratio and >3x flag are noisy on short golds (debug8: 13.75 for three arms); blind rater will use net-win answers only, flag is context, not a gate | fixed / noted |
| AB2-6 | MINOR | ACCEPTED | after val40: 0-call check of label disagreements among identical answers | open |
| AB2-7 | MINOR | RECORDED | knowledge-update deltas for TEMP/CON/SCRATCH/COMB confounded with dropped recency sentence | report |
| AB2-8 | MINOR | CONFIRMED | actual count: 16 tests pass (`tests/test_s13_*.py`) | fixed |
| AB2-9 | MINOR | ACCEPTED | after val40: count rows lacking `ANSWER:` per arm vs tokens_out | open |

## SPEC-CHANGE (before any scored s13 call)

| ID | Date | Change | Reason |
|---|---|---|---|
| SC1 | 2026-11-26 | (a) Primary paired-net board = ALL-gold **answerable** (non-`_abs`) val40 rows, n=30; `_abs` rows enter only via the OVER-ANS guard and are reported separately. (b) Add selection-clean sub-board (ALL-gold answerable minus hard30 ∪ mini, n=22). Winner ranking unchanged (full primary board); a winner is a *confirmation* claim only if clean net > 0. (c) `NO-GAIN` when best eligible net <= 0. | audit r2 #1, #5; an arm abstaining more must not win on `_abs` rows; val40 contains selection movers. |
