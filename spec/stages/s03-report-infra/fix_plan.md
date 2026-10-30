# fix_plan — s03-report-infra

Deviations from `plan.md` (recorded before acting) and audit issue verdicts (CONFIRMED / REFUTED + evidence).
Where this file and `plan.md` disagree, this file wins.

## Pre-freeze
`plan.md` is still a draft. Path corrections and the follow-up decisions below live in `brief.md` / `orchestration.md` / `plan.md`. No execution deviations yet.

### Prep follow-up (2026-10-30, before freeze)
Recorded here so they are not lost if someone only reads this file:
- No smoke3 / real API run in this stage. Historical cost = offline estimate from `prompts.md`, tagged `ESTIMATED`. Measured usage when `usage_captured`.
- Judge `temperature=0` hardcoded in the runner (one line). Not a judge audit.
- Accuracy with and without `sets/label_notes.json`.
- Default baseline A07; override with `--baseline` / `analysis/groups/*.yaml` (headline uses A01).
- No Makefile. Screenshots via Cursor browser. Playwright only if audits are flaky.

(none yet as execution deviations)
