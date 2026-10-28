# Stage 1 — debug gate on real oracle questions

Status: frozen 2026-10-28. This folder is the archive. Do not add checklist items here. The live contract is `project-intelligence/stage2/STAGE.md`.

Accepted run `results/lme/A02/20261028_165357` (6/8). Spec stays `context/v1/spec.html`. Method detail stays `context/v1/METHODS.md`. `context/v1/plan.txt` stays your notes. The analyst report now sits in that run folder as `analyst.md`. The planner report is `results/planner/20261028_165357.md`. The text of both reports is unchanged.

## Done when

All of the following are on GitHub:

1. A fake-LLM pass of architecture **A02** on 8 real LongMemEval oracle questions, 0 API calls.
2. A real pass of the same 8. Reader and judge are different models. Hard stop at 20 real calls.
3. The run folder is committed: resolved config, manifest, metrics, per-question predictions, and the prompts.
4. `analysis/leaderboard.csv` has that run, and the local dashboard serves those 8 rows.
5. `run-analyst` has reviewed the run, and `drift-planner` has reviewed the phase. Both reports are committed. The executor did not rewrite them.

The 40 / 150 / 500 ladder does not start in this stage. The folders, the config files, and the two subagents are already the ones later stages will keep using.

## What A02 is

A02 puts only the evidence sessions into the reader prompt, in date order, and asks for a direct answer. It uses real chat text. It does not need BM25, embeddings, or the S/M files.

The prediction is stored in `configs/archs/A02.yaml` before the run and is not edited after: most of the 8 should be judged yes, and the abstention item should be refused. This is an upper bound on reading, not a retrieval result.

## Models

Ids live in `configs/base.yaml`, not in code. Every run copies the resolved YAML into its folder, including the id that actually answered.

| Role | Id | Why |
|---|---|---|
| Reader | `nvidia/nemotron-3.5-super-vl:free` | Your choice. 1M context. On a transport or billing error only, the paid id `nvidia/nemotron-3.5-super-vl` is the fallback. |
| Judge | `poolside/laguna-s-2.1` | Different company from the reader. Paid, so it does not depend on a free pool. Cost on 8 short judge calls is negligible. |
| Fallback, only on transport or billing errors | `poolside/laguna-xs-2.1:free` | Still Poolside, still not the reader. |

`thinkingmachines/inkling:free` is in the OpenRouter catalog and is still not used. A listed free model is not a model that answers. Laguna S free is also unused: that free endpoint is marked as going away on 2026-10-31.

The judge never falls back to the reader. A "no" from the judge is a label, not an error, and does not trigger a fallback. Reader temperature is 0. The parser keeps every line from `ANSWER:` until `EVIDENCE:`. The judge sees that parsed answer, not the raw completion. METHODS §4.9 matches this (approved 2026-10-28).

## Config, tracking, dashboard

One architecture is one YAML delta over `configs/base.yaml`. Later architectures add a file under `configs/archs/`. They do not add a new Python script.

Each real or fake run writes a new directory. Nothing is overwritten.

```text
results/lme/<arch>/<YYYYMMDD_HHMMSS>/
  config.yaml        resolved config, including the prediction
  manifest.json      status, git sha, data version, real call count, model ids used
  metrics.json       accuracy, abstentions, call counts
  predictions.jsonl  one row per question: ids, answer, gold, judge, evidence ids
  prompts.md         reader prompts, so gold leakage is visible
```

`manifest.status` is `success` or `validation_failed`. A crashed question does not delete the folder.

`analysis/leaderboard.csv` is regenerated from those folders and committed. `analysis/dashboard/` is a local page (stdlib HTTP server, one HTML file) that reads the same folders. Stage 1 shows the runs table and the per-question rows. The other spec cards (paired test, risk-coverage, budget) wait until more than one run exists. The page is not a second copy of the numbers; the JSONL is the record.

Gold answers are in `predictions.jsonl` so a run can be read on GitHub without the dataset. The dataset itself stays in `data/` and is not committed.

## The 8 questions

Generated once from the oracle file with seed 42, using the sampler in `METHODS.md` §5.5. Commit the id lists and do not regenerate them:

- `sets/debug8.json` — the only set this stage runs
- `sets/val40.json`, `sets/confirm150.json`, `sets/full500.json` — ids only

Shape of the 8: 3 information-extraction (one user, one assistant, one preference), 2 multi-session, 1 knowledge-update, 1 temporal, 1 abstention.

LongMemEval is not shuffled. The set file is the order. Generic experiment rules that say "shuffle on load" do not apply here.

The loader may read `question_type` to build the sets. Methods receive question, question date, sessions, and opaque session ids. No `answer`, no `has_answer`, no `question_type`, no branching on `_abs`.

## Code this stage adds

- `requires-python` becomes `>=3.12`. Cloud CPython is 3.12. That is accepted.
- Dependencies: the OpenAI client pointed at OpenRouter. No embedding or BM25 libraries yet.
- Loader, public instance, A02 prompt from `METHODS.md` §4.6, fake LLM, the 20-call cap, the official judge prompt copied verbatim from LongMemEval `get_anscheck_prompt` with the upstream commit hash in the file header.
- The run directory above, the leaderboard script, and the dashboard page.
- Fake run first. The real run refuses to start if the fake manifest is missing or the prediction is empty.

Out of this stage: A01 and A03–A46, the S and M files, a multi-day budget queue, a saved Cursor install image. The install image is worth saving after this run succeeds.

## Who does what

**Executor (this cloud agent).** Implements, runs fake then real, updates `fix_plan.md` in the same commit as the code, commits run folders and reports. Does not edit `spec.html` or `METHODS.md`. Does not rewrite a subagent report.

When something breaks (model error, parse failure, missing file), the executor fixes the cause, records it on `fix_plan.md`, and continues. A disagreement with the spec stops as a `SPEC-CHANGE?` line instead of a silent change.

**`run-analyst`** (`.cursor/agents/run-analyst.md`). Readonly. After every real run. Sanity of the artifacts: counts, model split, no gold annotation outside the memory block, metrics matching the rows. Evidence sessions may contain the answer words; that is the oracle context, not a leaked label. The scientific question is not its job.

**`drift-planner`** (`.cursor/agents/drift-planner.md`). Readonly. At the end of a phase, and after every fourth real run. Checks drift from `spec.html`, and drift between `STAGE.md`, `fix_plan.md`, and the YAML. Stage 1 is one phase and one real run, so both agents run once, at the end. The every-fourth-run rule is what keeps this from being skipped once the ladder starts.

The executor writes the brief, waits for the report, saves it under `analysis/reports/`, and commits it unchanged. Subagents do not run in parallel and do not spawn their own agents.

`.cursor` is the submodule `github.com/dmsavkov/.cursor`. These two files live there because that is the `.cursor/agents` directory Cursor loads. The parent repo pins the submodule commit.

## What GitHub shows

Committed: code, `configs/`, `sets/*.json`, `results/lme/**` (the run folder above), `analysis/leaderboard.csv`, `analysis/dashboard/`, `analysis/reports/*.md`, `project-intelligence/v1/STAGE.md`, `fix_plan.md`, and a one-row entry in `project-intelligence/EXPERIMENTS.md` after the real run.

Not committed: `data/`, `cache/`, `.env`, plots, sqlite. `results/` outside `results/lme/` stays scratch.

## Order of work

1. This plan, the YAML, and the two agent files.
2. Download the oracle file into `data/`. Commit the four id lists.
3. Implement the slice. Fake run. Commit code, `fix_plan.md`, and the fake run folder together.
4. Real run. Commit the run folder and `analysis/leaderboard.csv`.
5. `run-analyst`, then `drift-planner`. Commit both reports untouched.
6. Open the dashboard on the 8 rows. Stop. Do not open the 40-set.
