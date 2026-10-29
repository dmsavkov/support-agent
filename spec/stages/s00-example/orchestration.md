# orchestration — s00-example

## Agent graph

Plain executor, no subagents — until a concrete miss justifies one.

Or list each subagent:

Audits run per group (or batch named in the brief), not per run. Next group starts only after the report is saved and every blocking issue has a verdict in `fix_plan.md`.

### audit-experiment-results
- **Trigger:** after a group’s runs pass invariants, before writing `spec/EXPERIMENTS.md`
- **Inventory:** paths to run folders, configs, datasets, PROXY list, known gotchas
- **Check against:** brief expected values, parents/baselines, known bad labels, proxy list, known-issue file
- **Connections:** executor saves report verbatim to `audits/`, processes into `fix_plan.md`, then may log ledger rows
- **Why:** catches empty/truncated/wrong-denominator results the executor misses

### audit-trajectory
- **Trigger:** after the experiment audit for a group, or when scores/cost/caching look off
- **Inventory:** run list so far, cost/token records, cache stats, freeze commit
- **Check against:** group estimates, budget, open prerequisite IDs for later groups
- **Connections:** CONTINUE / ADJUST / STEP BACK → executor updates `fix_plan.md`
- **Why:** mid-stage step-back the long executor context cannot do well
