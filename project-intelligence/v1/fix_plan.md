# fix_plan

Stage 1 only. Spec: `context/v1/spec.html`. Contract: `project-intelligence/v1/STAGE.md`. Keep this list under 30 lines. The executor updates it in the same commit as the code. The executor does not edit the spec.

1. [plan] Stage contract, `configs/base.yaml`, `configs/archs/A02.yaml`, and `.cursor/agents/{drift-planner,run-analyst}.md` updated.
2. [R-data] Download oracle JSON into `data/`. Commit `sets/debug8.json` and the nested id lists. Do not commit `data/`.
3. [R-harness] A02 + fake LLM. Run folder under `results/lme/A02/<timestamp>/` with status success. 0 real calls.
4. [R-real] Same 8, real reader + judge from `configs/base.yaml`. Stop at 20 real calls. Commit the run folder and `analysis/leaderboard.csv`.
5. [R-dashboard] Local dashboard serves those 8 rows from the run folder.
6. [R-analyst] `run-analyst` report committed as written.
7. [R-planner] `drift-planner` report committed as written. Stage 1 is the first phase review.

SPEC-CHANGE? none
