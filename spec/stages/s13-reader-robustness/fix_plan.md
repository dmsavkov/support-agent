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
| AB1-2 | MAJOR | CONFIRMED | est = ceil(2.0n); plan cap 900 (reserve 100); kill switch est+10; partial calls persisted on reader/judge failure (`partial` ledger rows). Failed HTTP attempts (429/5xx) still not counted by `lme/llm.py` - mitigated by 2.0/qid margin and dashboard reconciliation after debug8 | fixed except failed-attempt counting (documented limit) |
| AB1-3 | MAJOR | CONFIRMED | rows now carry `finish_reason`, `tokens_in/out`, `prompt_sha256`; metrics `truncated_length` | fixed |
| AB1-4 | MINOR | PARTLY CONFIRMED | curly apostrophe normalised; `abstain_long` flag on rows (hedged abstentions reviewed in validity audit). Substring rule kept: changing it would break comparability with s12 and CUR-RERUN is scored by the same rule | fixed (flag) |
| AB1-5 | MINOR | CONFIRMED | no silent pin fallback; `fresh40` needs `--allow-fresh40` | fixed |
| AB1-6 | MAJOR | CONFIRMED | `scripts/s13_summarize.py` + `tests/test_s13_replay_mechanics.py` (13 tests incl. winner guard/tie-break/tie, ASM, heldout refusal, 0 retrieval) | fixed; summariser frozen before val40 (sha in plan) |
| AB1-7 | MINOR | ACCEPTED RISK | no `--resume`; a crashed arm is rerun (cache serves finished reader calls at 0 cost) | open (low) |
| AB1-8 | NOTE | RECORDED | prompt-wording differences (no "most recent fact" sentence in TEMP/CON/SCRATCH-SOFT) and per-question judge go in the report | open |
