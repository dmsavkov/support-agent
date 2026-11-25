# fix_plan — s13-reader-robustness

## Ops

| ID | Date | Item | Detail | Status |
|---|---|---|---|---|
| OP-S0 | 2026-11-25 | Stage scaffold + branch | `cursor/s13-reader-robustness-plan-exec-6f28` from s12 close | done |
| OP-QUOTA | 2026-11-25 | Phase A deferred | Day count 771; remaining 229 < 510+100 | open |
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
