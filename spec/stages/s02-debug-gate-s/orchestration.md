# orchestration — s02-debug-gate-s

## Agent graph

Executor runs Gates 0–1 and regenerates the story page. Audits use the `.cursor/agents/audit/` family (not the deleted `run-analyst` / `drift-planner`).

### audit-experiment-results
- **Trigger:** after each real Gate 1 batch that will be logged or compared; before new `spec/EXPERIMENTS.md` rows; before treating the story page as external evidence
- **Inventory:**
  - Stage files: this folder (`brief.md`, `plan.md`, `fix_plan.md`, this file)
  - Decision: `context/v1/DECISION-001-dataset-settings.md`
  - Domain: `context/v1/spec.html`, `context/v1/METHODS.md`
  - Configs: `configs/base.yaml`, `configs/archs/A01.yaml`–`A46.yaml`
  - Set: `sets/debug8.json`
  - Data: local `data/` LongMemEval S + oracle (gitignored); versions recorded in manifests
  - Runs: latest successful real folders under `results/lme/A*/` with `setting=s`; A02 oracle `results/lme/A02/20261028_165357/` + `rejudge_free.json`
  - Derived: `analysis/leaderboard.csv`, `analysis/story/index.html`
  - PROXY / stubs: FakeLLM only for Gate 0; real Gate 1 must not claim FakeLLM numbers; write/query disk cache is allowed; reader/judge are live (not disk-cached)
  - Gotchas: n=8 is smoke; free-pool rate limits vs daily 950 cap; B-CRUD must stay batched; cache key must include setting
- **Connections:** report → `audits/<date>-audit-experiment-results.md` → executor CONFIRMED/REFUTED in `fix_plan.md` → ledger
- **Why:** n=8 ranks are easy to over-trust; catches truncation, dropped errors, judge drift, stale cache, unfair comparisons

### audit-trajectory
- **Trigger:** after every fourth real architecture run during a live sweep; end of each phase (A/B/C/D); if accuracy collapses, call class blows up, or budget thrash appears
- **Inventory:**
  - All Gate 0/1 run dirs so far (fake + real), ordered by time
  - Budget: `cache/budget_day.json`; OpenRouter call counts in manifests
  - Cache: `cache/llm/` (write/query only)
  - Freeze commit for this plan; `git log` since freeze
  - `fix_plan.md` deviations as facts (read last per audit-base)
- **Connections:** CONTINUE / ADJUST / STEP BACK → executor; next trigger copied back here
- **Why:** 46 arches + free-model limits; executor context will not notice waste or broken writers mid-sweep

## Handoff template
```
Agent: audit-experiment-results | audit-trajectory
Stage: spec/stages/s02-debug-gate-s/
Inventory: orchestration.md#audit-experiment-results | orchestration.md#audit-trajectory
Decision it feeds: <e.g. before trusting story page / before opening val40>
Scope: <optional arch list>
Snapshot: commit <sha>, runs <ids>
```

## Audits folder
`spec/stages/s02-debug-gate-s/audits/` — currently empty (old STATUS reports deleted). Next audit writes here.
