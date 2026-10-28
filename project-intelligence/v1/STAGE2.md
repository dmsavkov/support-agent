# Stage 2 — all 46 architectures on S, debug 8

Status: plan, 2026-10-28. Accepted decision: `project-intelligence/v1/DECISION-001-dataset-settings.md`. Spec stays `context/v1/spec.html`. Method detail stays `context/v1/METHODS.md`. Stage 1 stays `project-intelligence/v1/STAGE.md` and is closed.

This stage stops at the debug gate on S. `val40`, `confirm150`, `full500`, and the M file are later stages. A low score on 8 questions is a result. It is not a reason to skip the architecture or to start the 40-set.

## Done when

All of the following are on GitHub:

1. Gate 0: every architecture A01–A46 has a fake-LLM run on `sets/debug8.json`. Real calls are 0. Each run folder has config, manifest, metrics, predictions, and prompts.
2. Gate 1: a real run of each architecture on those same 8 ids, on the setting in the table below. Reader and judge stay the stage-1 models. The daily cap stays 950 real calls. A run that would cross the cap is not started; it waits for the next UTC day.
3. The cache key includes the history setting, so an oracle extraction cannot be reused as an S extraction.
4. `analysis/leaderboard.csv` has one row per run, with architecture, set, and setting.
5. After every real run, `run-analyst` has a committed report in `analysis/reports/`. After every fourth real run, and at the end of each phase below, `drift-planner` has a committed report. The executor does not rewrite either.
6. `analysis/story/index.html` is one file that opens from disk with no server. It is generated from the committed run JSON and the committed subagent reports. It states what was run, the scores, which methods separated, which failed, and what the subagents said.

## What S changes

The 8 question ids do not change. What changes is the chat history attached to each id.

| Setting | History | What a score means |
|---|---|---|
| Oracle | Evidence sessions only | Can the model read the answer when it is handed the right sessions? A02 already measured this: 6/8. |
| S | About 40–50 sessions, evidence hidden in filler | Can the method find the right sessions and then read them? |
| M | About 500 sessions | Not this stage. |

A02 on S would no longer be A02. A02's definition is oracle context. It stays the reading ceiling and is not rerun. Two other catalogue rows are also not S, because the method table defines them that way:

| Arch | Setting this stage | Why |
|---|---|---|
| A02 | Oracle, already done | Reading ceiling. Decision §8: do not repeat it. |
| A03 | Oracle, one real debug8 run | The catalogue defines it as oracle plus Chain-of-Note plus JSON. That is a second reading bound, not a retrieval method. |
| A45 | Not run | The catalogue defines it as the full system with cheap writes on M. M is a later stage. |
| A01, A04–A44, A46 | S | Retrieval, write policy, query, context, abstention, and the combinations. |

Every manifest records `setting`. A score without a setting is not entered on the leaderboard.

## Models and budget

Unchanged from stage 1. Ids live in `configs/base.yaml`.

| Role | Id |
|---|---|
| Reader | `nvidia/nemotron-3.5-super-vl:free`, paid fallback `nvidia/nemotron-3.5-super-vl` on transport or billing errors only |
| Judge | `poolside/laguna-s-2.1`, fallback `poolside/laguna-xs-2.1:free` on transport or billing errors only |

The judge never falls back to the reader. Temperature stays 0. The parser stays the approved span from `ANSWER:` until `EVIDENCE:`.

Billing is per request. A longer S history does not add read calls. It adds write calls only for methods that call the model once per session. Before a real run, the fake client counts the calls that run would make. If that count plus calls already made today would pass 950, the run is queued. If a heavy method's measured calls are far above its declared class, the next step is a batched variant (1 call per 5 sessions), logged as its own architecture note, not a silent replacement.

Rough call count on these 8 questions, about 45 sessions each, little sharing across questions:

| Class | Architectures | Calls for 8 questions |
|---|---|---|
| Read only | A01, A03, A04, and the free retrieval and context rows (A05–A12, A17, A32, A33, A35, A36, A41) | 16 (one read + one judge). A01 sends ~115k tokens per question. A40 sends 3 reads: 32 calls, and stays on this 8 only. |
| Query add-on | A27–A31, A37 | 16 plus one extra call per question |
| Cheap write | A13–A16, A20, A42 | on the order of 80–100, because extraction is batched |
| Expensive write | A18, A19, A21–A26, A43, A44, A46 | on the order of one call per session, a few hundred each |

Free and cheap rows fit in one or two budget-days. Expensive rows are spread across later days. Gate 1 is finished when each row has a real folder, not when a calendar day ends.

## Order of work

Four phases. The planner runs at the end of each phase, and also after every fourth real run inside a phase.

**Phase A — setting and cost.** Download the cleaned S file. Add `setting` to the run config, the manifest, and the cache key. Teach the fake client to print the call estimate. Refuse a real start with an empty prediction or a missing setting. Tests cover the cache key and the refusal.

**Phase B — Gate 0.** One YAML per architecture under `configs/archs/`. Implement the method path far enough that fake mode executes it: local BM25, local embeddings, local reranker, batched extraction, and the expensive writers as real code paths with a fake model. A stub that only writes "not implemented" does not pass. Zero API calls. Analyst is not required on fake runs. The planner reviews the phase once.

**Phase C — Gate 1, cheap first.** Real runs in this order: closed book (A04), full history (A01), oracle CoN (A03), free retrieval (A05–A12, A17), free context and abstention (A32, A33, A35, A36, A41), query add-ons (A27–A31, A37), then cheap writers, then expensive writers. A40 is last among the read-only rows because it triples the reader calls. After each real folder is committed, `run-analyst` reviews it. After runs 4, 8, 12, and so on, `drift-planner` reviews the phase against this file, the decision, and `spec.html`.

**Phase D — the story page.** Generate `analysis/story/index.html` from the leaderboard, the prediction rows, and the report index. Open it in a browser from disk. Click the architecture list, a single question, and the subagent section. Confirm the numbers match `metrics.json` and that the page has no network request.

## Subagents

Same two agents as stage 1. Prompts: submodule `.cursor` commit `94415b9`, files `agents/run-analyst.md` and `agents/drift-planner.md`. Answers: `analysis/reports/`, listed in `analysis/reports/INDEX.md`.

`run-analyst` is readonly. It checks counts, the model split, that gold labels are not pasted outside the memory block, and that metrics match the rows. On S, evidence text is hidden among filler, so a prompt that contains only the gold sentence outside `<memory>` is a leak. A prompt that contains the evidence session inside `<memory>` is the method working.

`drift-planner` is readonly. It checks this file against `spec.html` and the decision, and checks that the YAML setting matches the table above. It does not edit the plan. An open flag stays open until a later commit closes it in `fix_plan.md`.

The executor writes the brief, launches the agent, and commits the returned report verbatim. A report the executor rewrote does not count.

## The story page

One HTML file. Data is embedded in the file. No server, no CDN, no fetch. Opening it from the repository is enough.

It has to answer, in this order:

1. What the experiment is: 500-question benchmark, frozen 8 ids, history setting S, reader and judge named.
2. How a run is produced: YAML, fake gate, real calls, judge prompt, where the folder lives.
3. The scoreboard: one row per architecture, accuracy on the 8, ability breakdown, call count, cost class, parent. A02 sits on the board as the oracle ceiling, marked oracle, not mixed into the S average.
4. Patterns: which free retrieval rows beat closed book, which write policies beat session BM25, which query or reading tricks move the same parent, and where the 8-question score is too thin to trust. Paired wins and losses on the same ids, not a claim about the 500.
5. The misses: for each wrong answer, the question, the gold, what the method returned, and whether retrieval had the evidence session.
6. What the subagents said: verdict and open flags, linked to the report files. Disagreement between a score and a subagent flag is shown, not smoothed.
7. What was not run: A45, M, val40, and any architecture blocked by the budget or a planner flag.

The local dashboard stays for browsing a single run while the stage is in progress. The story page is the thing that still makes sense after the server is gone.

## What this stage will not do

- No `val40` until Gate 1 is complete and a later stage says so. Decision §7.4.
- No M file, and no A45.
- No second model for the reader. A model change restarts the baseline.
- No mixed score that averages oracle and S.
- No edit to `spec.html`. A conflict is a SPEC-CHANGE line in `fix_plan.md`.
