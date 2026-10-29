# orchestration — s00-example

## Agent graph

Plain executor, no subagents — until a concrete miss justifies one.

Or list each subagent:

### audit-experiment-results
- **Trigger:** after a real batch finishes, before writing `spec/EXPERIMENTS.md`
- **Inventory:** paths to run folders, configs, datasets, PROXY list, known gotchas
- **Connections:** executor processes report into `fix_plan.md`, then may log ledger rows
- **Why:** catches empty/truncated/wrong-denominator results the executor misses

### audit-trajectory
- **Trigger:** after every N real runs, or when scores/cost/caching look off
- **Inventory:** run list so far, cost/token records, cache stats, freeze commit
- **Connections:** CONTINUE / ADJUST / STEP BACK → executor updates `fix_plan.md`
- **Why:** mid-stage step-back the long executor context cannot do well
