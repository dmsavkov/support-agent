# Subagent reports

These files are the subagent answers. The executor commits them unchanged.

The prompt each subagent follows is not in this repository's file tree. `.cursor` is a git submodule (`dmsavkov/.cursor`). The parent pins commit `94415b9`. The prompts are `agents/run-analyst.md` and `agents/drift-planner.md` inside that commit. GitHub's view of `support-agent` shows `.cursor` as a link, so a search of this repo's source does not open those two files.

| Run | Who | File | Verdict |
|---|---|---|---|
| `results/lme/A02/20261028_165357` | run-analyst | [20261028_165357.md](20261028_165357.md) | Pass. 8 rows, 6 judged yes, 16 real calls. |
| same phase | drift-planner | [20261028_165357-planner.md](20261028_165357-planner.md) | Partial. Parser text in the plan lagged the accepted run. That lag was closed afterwards in METHODS §4.9 and `STAGE.md`. The report itself was not rewritten. |

Stage 2 appends one analyst file per real run and one planner file every fourth real run, under this folder, named `<run-id>.md` and `<run-id>-planner.md`.
