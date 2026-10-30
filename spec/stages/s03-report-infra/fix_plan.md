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
| 2026-10-30 | Audit soft-cap is 4 rounds; r4 found BLOCKING failure_class id-space bug → fix + r5 | Loop decision still blocked; done-test requires TRUSTWORTHY | Extra round logged; no SPEC-CHANGE |
| 2026-10-30 | Soft-cap extras continue: r5 BLOCKING card `_abs` → r6; r6 MAJOR `data.json` cards → r7 | Same done-test gate | Extra rounds logged; no SPEC-CHANGE |
| 2026-10-30 | Runner persists original-id `reader_context_ids` / `retrieved_session_ids`; remapped kept as `reader_context_ids_remapped` | Historical rows mixed spaces | Report always recomputes `failure_class`; legacy remapped rows use `recall_at_k` / history |

## Design approval
- Status: **approved** for s03 freeze (product owner `dmsavkov` / Dmitry; refreshed after audit r3 Majors — stable colours, measured frontier, baseline PROXY tag, Δ CI).
- Approval commit: `4f10ab6aa5d5cd9fdbcfcf8d92b70d3babf5b05f`
- Asset hashes (I13):
  - `report.css` sha256 `5ba997ff2ff73a7a64e4521770138b2b6f9952cee38cbb2fc25dad0359428dbc`
  - `template.html` sha256 `6459bad4dac816e1c12fbcbf392f5d0c4d2d2e2bf282cc3bd0197e948fc934cf`
  - `toggle.js` sha256 `e6d58fd9e25af12f5a4ed1d106ac37a9059552142a8e8501b0c72108d2b3cb06`
  - `plot_style.py` sha256 `2468891d4769b45615eebf61e547dc533f7ff8e5852b617faa95754c21fc99ef`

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
| r2 #6 | Baseline with stand-ins not PROXY-tagged | SUPERSEDED by r3 #4 | dual-tag BASELINE+PROXY when stand-ins |
| r3 #1 | Estimated points define Pareto frontier | CONFIRMED | measured-only frontier; caption when ESTIMATED-only |
| r3 #2 | `data.json` incomplete vs HTML | CONFIRMED | export acc CI, failures, per-type, Δ CI, standins, frontier |
| r3 #3 | Cross-report colour drift via remap | CONFIRMED | `stable_arch_colors` = ARCH_COLORS only; markers disambiguate |
| r3 #4 | Baseline stand-in not PROXY-tagged | CONFIRMED | BASELINE+PROXY + TL;DR stand-in note |
| r3 #5 | TL;DR missing Δ CI | CONFIRMED | paired_bootstrap `delta_lo`/`delta_hi` in TL;DR + data.json |
| r3 #6 | Latent SIGNIFICANT winner without frontier | CONFIRMED | winner line requires measured frontier membership |
| r3 #7 | Duplicate section screenshots | CONFIRMED | recapture with element clips |
| r3 #8 | Holm includes PROXY | CONFIRMED as product choice → fixed | Holm over non-PROXY primary only |
| r4 #1 | failure_class remapped ids → false retrieval_miss | CONFIRMED | original-id context in runner; recompute + recall/history fallback |
| r4 #2 | Provenance null split_sha256/config_hash | CONFIRMED | fill from set file / config.yaml bytes |
| r4 #3 | plot_lint missing bbox rule 7 | CONFIRMED keep MINOR | out of blocking path |
| r4 #4 | bootstrap CI order sensitivity | NOTE — keep | pins freeze row order; I1 holds |
| r5 #1 | Correct `_abs` abstention in failure cards | CONFIRMED | cards use `failure_class is not None` ∪ fixed/broken |
| r5 #2 | Accuracy table missing per-type columns | CONFIRMED | added “By question type” matrix under Accuracy |
| r5 #3 | Provenance omits arch/setting/reader | CONFIRMED | fields added to provenance export |
| r5 #4 | plot_lint bbox rule 7 | CONFIRMED keep MINOR | residual |
| r6 #1 | `data.json` omits card payloads | CONFIRMED | serialize `cards` (qid/type/gold/per-arch class/recall/answer); HTML from same payload |
| r6 #2 | Accuracy table vs per-type matrix | CONFIRMED keep MINOR | matrix under Accuracy; brief column layout not restored (I13) |
| r6 #3 | plot_lint bbox rule 7 | CONFIRMED keep MINOR | residual |
| r6 #4 | Interactive collapse/nav/theme unclick-tested | NOTE | screenshots + static HTML/JS only |
| r7 #1 | Accuracy sibling matrix vs single table | CONFIRMED keep MINOR | I13 freeze; amend brief or re-approve to merge |
| r7 #2 | Cost lacks per-stage / judge column | CONFIRMED keep MINOR | needs measured `calls.jsonl`; ESTIMATED path OK for loop tags |
| r7 #3 | MDE shown with delta-style `+` | CONFIRMED keep MINOR | cosmetic; does not change verdict |
| r7 #4 | “Primary (non-PROXY)” caption vs baseline+PROXY | CONFIRMED keep MINOR | caption wording only |
| r7 #5 | Interactive collapse/nav/theme unclick-tested | NOTE | static + dark screens only |

## Close
- Audit **r7** (`audits/2026-10-30-audit-base-r7.md`, sha256 `aa7f0d34614be265…`): **TRUSTWORTHY**, I12 passed, no BLOCKING/MAJOR.
- Soft-cap 4 exceeded (r5–r7 extras after BLOCKING/MAJOR); logged above; loop closed on TRUSTWORTHY.
- Open items for done-test: **none** (residual MINOR/NOTE accepted; no further action required for loop use).
- Done-test: pytest green; reports regen identical; design approval + I13 hashes recorded; auditor TRUSTWORTHY.

