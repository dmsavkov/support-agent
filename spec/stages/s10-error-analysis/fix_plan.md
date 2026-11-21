# fix_plan — s10-error-analysis

## Open items

| ID | date | what | why / evidence | status |
|---|---|---|---|---|
| O1 | 2026-11-21 | Human approval of `plan.md` + SPEC-CHANGE-1..4 | Stage not frozen; no execution until confirmed | open |
| O2 | 2026-11-21 | Obtain `data/longmemeval_s_cleaned.json` on the executor VM | gitignored; missing here; blocks gold `has_answer` marking (P0) | open |
| O3 | 2026-11-21 | Confirm OPEN defaults in brief (deep arms, Ultra second rater, pool120 EPW deep) | brief OPEN 1–4 bold defaults; plan uses them | open |
| O4 | 2026-11-21 | Init `.cursor` submodule on every cloud VM before audits | agents live in submodule; brief written without reading it | open |

## Deviations

| ID | date | what | why / evidence | status |
|---|---|---|---|---|
| D1 | 2026-11-21 | Method cards SSOT kept at `context/v3/method-cards.md` (not copied into stage) | Avoids accidental coder exposure; matches where human added the file | open (SPEC-CHANGE-1) |
| D2 | 2026-11-21 | Canonical A72 hard30 = `20261106_100918` | G2 + explore already compare to it; twin `20261105_153035` is 0-flip | open (SPEC-CHANGE-3) |

## Audit verdicts

_(empty — no audits yet)_

## Approvals

| ID | date | what | why / evidence | status |
|---|---|---|---|---|
| — | — | Plan freeze start commit | after human confirmation | open |

## SPEC-CHANGE

| ID | date | what | why / evidence | status |
|---|---|---|---|---|
| SC1 | 2026-11-21 | Brief header: cards live at `context/v3/method-cards.md`, not “same folder” | File committed only under `context/v3/` | open |
| SC2 | 2026-11-21 | Redefine A72 “10→16” instability as construction baseline vs hard30 re-run (+ pool overlap flips); two hard30 runs have 0 judge flips | `sets/lme-hard30.meta.json` `a72_baseline.correct=10`; twin runs compared 2026-11-21 | open |
| SC3 | 2026-11-21 | Pin canonical hard30 A72 = `results/lme/A72/20261106_100918` | Matches s09 G2/explore | open |
| SC4 | 2026-11-21 | Dataset gate / prompts.md fallback if `data/` unavailable | Environment has no `data/`; prompts.md holds assembled context | open |
