# orchestration — s01-debug-gate-oracle

Status: closed. Historical note: stage 1 originally used deleted agents `run-analyst` / `drift-planner`. Going forward, audits use the agents below. No new audits expected for this closed stage.

## Agent graph

### audit-experiment-results
- **Trigger:** after the real A02 run (already done historically); before ledger rows for new work on this stage
- **Inventory:**
  - Stage: `spec/stages/s01-debug-gate-oracle/`
  - Accepted run: `results/lme/A02/20261028_165357/` (`config.yaml`, `manifest.json`, `metrics.json`, `predictions.jsonl`, `prompts.md`)
  - Set: `sets/debug8.json`
  - Config: `configs/base.yaml`, `configs/archs/A02.yaml`
  - PROXY: none on the real run (FakeLLM only on Gate 0)
  - Domain: `context/v1/spec.html`, `context/v1/METHODS.md`
- **Connections:** executor → `fix_plan.md` verdicts → optional `spec/EXPERIMENTS.md` row
- **Why:** verifies counts, model split, no gold outside memory block, metrics match rows

### audit-trajectory
- **Trigger:** not needed for a one-run stage; would fire after every fourth real run in longer stages
- **Inventory:** same run list as above; freeze commit on `master`
- **Connections:** CONTINUE / ADJUST / STEP BACK → `fix_plan.md`
- **Why:** n/a for closed single-run stage

## Audits folder
`spec/stages/s01-debug-gate-oracle/audits/` — empty after reorg (prior short STATUS reports discarded).
