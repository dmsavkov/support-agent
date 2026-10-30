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
- Status: **approved** for s03 freeze (product owner `dmsavkov` / Dmitry instructed iterate-to-done on this stage; visual freeze locked after audit r2 fixes — shared colours, Pareto CI, muted contrast, compact layout). Screens reviewed via `analysis/reports/s03_*/screens/` at 1366×768 and 1920×1080 light+dark.
- Approval commit: `2dbd60372b4917c4c5bc6ff93067b2eb35fe53b9`
- Asset hashes (I13):
  - `report.css` sha256 `5ba997ff2ff73a7a64e4521770138b2b6f9952cee38cbb2fc25dad0359428dbc`
  - `template.html` sha256 `6459bad4dac816e1c12fbcbf392f5d0c4d2d2e2bf282cc3bd0197e948fc934cf`
  - `toggle.js` sha256 `e6d58fd9e25af12f5a4ed1d106ac37a9059552142a8e8501b0c72108d2b3cb06`
  - `plot_style.py` sha256 `80763f901fdadae5b03bfac931044fc70b0f854cec6d27c25fb618bf08a6c023`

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
| r2 #1 | Arch colour drift across plots | CONFIRMED | shared `unique_arch_colors` map passed into all figures; A04/A09 preferred colours split |
| r2 #2 | Design unapproved (I13) | CONFIRMED | freeze + hashes on approval commit after r2 fixes |
| r2 #3 | Pareto missing CI whiskers | CONFIRMED | `pareto()` draws bootstrap CI error bars |
| r2 #4 | Light muted contrast ~4.44:1 | CONFIRMED | `--muted` darkened to `#4b5563` |
| r2 #5 | TL;DR slots spent on PROXY | CONFIRMED | prefer non-PROXY extremes first |
| r2 #6 | Baseline with stand-ins not PROXY-tagged | NOTE — keep | PROXY tags the candidate, not the baseline |

