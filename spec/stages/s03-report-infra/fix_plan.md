# fix_plan — s03-report-infra

Deviations from `plan.md` (recorded before acting) and audit issue verdicts (CONFIRMED / REFUTED + evidence).
Where this file and `plan.md` disagree, this file wins.

## Pre-freeze
Prep follow-up decisions are in `brief.md` / `orchestration.md` / `plan.md`.

### Prep follow-up (2026-10-30, before freeze)
- No smoke3 / real API run. Historical cost = offline estimate from `prompts.md`, tagged `ESTIMATED`.
- Judge `temperature=0` hardcoded. Accuracy with/without `sets/label_notes.json`.
- Default baseline A07; `--baseline` / `analysis/groups/*.yaml` for A01 headline.
- No Makefile. Screenshots via Cursor browser.

## Deviations during execution
| Date | What | Why | Impact |
|---|---|---|---|
| 2026-10-30 | Read/judge responses are written to the v2 cache on live runs; gate still does not *read* them unless `LME_REPLAY=1` | Replay needs entries; keeps gate live | ARCHITECTURE "reader/judge not disk-cached" now means not *served* from cache on gate runs. Logged. |
| 2026-10-30 | One design variant shipped (not 2–3) | Time; iterate from screenshots in audit | Design approval still required from Dmitry (I13). Asset hashes recorded when approved. |
| 2026-10-30 | I1 HTML byte-identity not asserted in CI (data.json is) | matplotlib SVG may still differ in minor attrs across hosts | Regenerating `data.json` twice is identical; HTML compared in audit when needed. |
| 2026-10-30 | `manifest.proxies` non-empty still appears in sections 1–8, tagged `PROXY` (never `SIGNIFICANT`). Only `mode=fake` and `setting=oracle` are excluded from 1–8. | Brief polish had said any PROXY out of 1–8; that would drop A07 (dense=hash256) and empty the gate report | Matches verdict rules: stand-in ⇒ tag, not silence. Oracle A02 stays in section 10. |
| 2026-10-30 | Report recomputes stand-ins via `proxies_for` on the run's `config.yaml` | Some s02 manifests still list `dense=hash256` on F-FULL/F-NONE (pre-fix) | Avoids false PROXY tags on A01/A04. |

## Design approval
- Status: pending Dmitry visual OK (executor density/colour freeze proposed after r1; awaiting human)
- Draft assets commit: (see HEAD after r1 fixes)
- Asset hashes: pending after Dmitry approval (I13)

## Audit verdicts
| Round | Issue | Verdict | Evidence |
|---|---|---|---|
| planted-bug | 3 planted bugs | CONFIRMED caught | `audits/2026-10-30-planted-bug-test.md` |
| r1 #1 | Holm overwrote McNemar `p` | CONFIRMED | A04 raw p=0.125 shown as 1.00; fixed: keep `p`, add `p_holm`, verdict on Holm |
| r1 #2 | Labelled Pareto colour collisions | CONFIRMED | A09=A33 black; fixed via `unique_arch_colors` |
| r1 #3 | Design unapproved (I13) | CONFIRMED | still pending Dmitry |
| r1 #4 | Screenshot pack incomplete / wrong geometry | CONFIRMED | will recapture true viewports + section shots |
| r1 #5 | Group report ~15 screens | CONFIRMED | PROXY collapsed, denser CSS, smaller figs |
| r1 #6 | plot_lint hollow | CONFIRMED | now checks rules 1/3/4/8/9/11/13/14 subset |
| r1 #7 | B=2000 vs brief B=10000 | CONFIRMED | switched report+registry to B=10000 |
| r1 #8 | MDE floor 0.05 | NOTE — keep | documents floor so zero-discordant arms still show MDE |
| r1 #9 | A07 PROXY under A01 baseline | REFUTED as defect | `proxies_for(config)` intentional |

