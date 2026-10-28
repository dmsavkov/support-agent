# Stage 2 — all 46 architectures on S, debug 8

Status: plan, revised 2026-10-28. Decision: `project-intelligence/stage2/DECISION-001-dataset-settings.md`. Live checklist: `project-intelligence/stage2/fix_plan.md`. Spec stays `context/v1/spec.html`. Method detail stays `context/v1/METHODS.md`. Stage 1 is frozen in `project-intelligence/stage1/`.

This stage is the debug gate on S. `val40`, `confirm150`, `full500`, and the M file are later stages. A low score on 8 questions is a result. It is not a reason to skip the architecture or to start the 40-set.

## Done when

All of the following are on GitHub:

1. Gate 0: every architecture A01–A46 has a fake-LLM run on `sets/debug8.json`. Real calls are 0. Each run folder has config, manifest, metrics, predictions, and prompts.
2. Gate 1: a real run on those same 8 ids. Setting is S for A01 and A03–A46. A02 is the oracle run already accepted; it is not run again as a full-history copy of A01. Reader is `nvidia/nemotron-3.5-super-vl:free`. Judge is `poolside/laguna-s-2.1:free`. The daily cap stays 950 real calls. A run that would cross the cap is not started; it waits for the next UTC day.
3. The eight stored A02 answers are judged again with the free judge. The original predictions stay. The new labels are what the story page uses as the reading ceiling.
4. The cache key includes the history setting, so an oracle extraction cannot be reused as an S extraction.
5. `analysis/leaderboard.csv` has one row per run, with architecture, set, setting, and the judge id.
6. After every real run, `run-analyst` has a report at `results/lme/<arch>/<timestamp>/analyst.md`. After every fourth real run, and at the end of each phase below, `drift-planner` has a report at `results/planner/<timestamp>.md` that names the run folders it reviewed. The executor does not rewrite either.
7. `analysis/story/index.html` is one file that opens from disk with no server. It is generated from the committed run JSON and the committed subagent reports. It states what was run, the scores, which methods separated, which failed, and what the subagents said.

## What S changes

The 8 question ids do not change. What changes is the chat history attached to each id.

| Setting | History | What a score means |
|---|---|---|
| Oracle | Evidence sessions only | Can the model read the answer when it is handed the right sessions? |
| S | About 40–50 sessions, evidence hidden in filler | Can the method find the right sessions and then read them? |
| M | About 500 sessions | Not this stage. |

| Arch | Setting this stage | What is actually run |
|---|---|---|
| A02 | Oracle, already done | Evidence sessions only, direct answer. Full S history plus a direct answer is A01, so A02 is not repeated. The free judge labels the stored answers again. |
| A03 | S | Full S history, Chain-of-Note, JSON answer. Catalogue says oracle. This stage follows the later instruction to use S. |
| A45 | S | Full system with batched writes. Catalogue says M. This stage runs the method on S. The M question waits for the length experiment. |
| A01, A04–A44, A46 | S | The rest of the catalogue. |

Every manifest records `setting`. A score without a setting is not entered on the leaderboard. The S average does not include the A02 oracle row.

## Models and budget

Ids live in `configs/base.yaml`. Stage-1 run folders keep the judge id they were created with (`poolside/laguna-s-2.1`, paid). New runs use the free id.

| Role | Id |
|---|---|
| Reader | `nvidia/nemotron-3.5-super-vl:free`. Paid fallback `nvidia/nemotron-3.5-super-vl` on transport or billing errors only. |
| Judge | `poolside/laguna-s-2.1:free`. Paid fallback `poolside/laguna-s-2.1` on transport or billing errors only. Same model, so a free-pool error does not switch the judge to a smaller model. |

The judge never falls back to the reader. A "no" label is not an error. Temperature stays 0. The parser stays the span from `ANSWER:` until `EVIDENCE:`.

The free Laguna S route was previously expected to go away on 2026-10-31. It is the judge anyway, because that is the requested id. If the route errors, the paid id of the same model is the fallback, and the manifest records which id actually answered.

Billing is per request. A longer S history does not add read calls. It adds write calls only for methods that call the model once per session. Before a real run, the fake client counts the calls that run would make. If that count plus calls already made today would pass 950, the run is queued. If a heavy method's measured calls are far above its declared class, the next step is a batched variant (1 call per 5 sessions), logged as its own note, not a silent replacement.

Rough call count on these 8 questions, about 45 sessions each, little sharing across questions:

| Class | Architectures | Calls for 8 questions |
|---|---|---|
| Read only | A01, A03, A04, and the free retrieval and context rows (A05–A12, A17, A32, A33, A35, A36, A41) | 16 (one read + one judge). A01 and A03 send ~115k tokens per question. A40 sends 3 reads: 32 calls, and stays on this 8 only. |
| Re-judge A02 | stored answers only | 8 judge calls, 0 reader calls |
| Query add-on | A27–A31, A37 | 16 plus one extra call per question |
| Cheap write | A13–A16, A20, A42, A45 | on the order of 80–100, because extraction is batched |
| Expensive write | A18, A19, A21–A26, A43, A44, A46 | on the order of one call per session, a few hundred each |

Free and cheap rows fit in one or two budget-days. Expensive rows are spread across later days. Gate 1 is finished when each row has a real folder, not when a calendar day ends.

## Order of work

Four phases. The planner runs at the end of each phase, and also after every fourth real run inside a phase.

**Phase A — setting, judge, cost.** Download the cleaned S file. Add `setting` to the run config, the manifest, and the cache key. Point the judge at `poolside/laguna-s-2.1:free`. Teach the fake client to print the call estimate. Refuse a real start with an empty prediction, a missing setting, or a budget overrun. Re-judge the stored A02 answers. Tests cover the cache key, the judge id, and the refusal.

**Phase B — Gate 0.** One YAML per architecture under `configs/archs/`. Implement the method path far enough that fake mode executes it: local BM25, local embeddings, local reranker, batched extraction, and the expensive writers as real code paths with a fake model. A stub that only writes "not implemented" does not pass. Zero API calls. Analyst is not required on fake runs. The planner reviews the phase once.

**Phase C — Gate 1, cheap first.** Real runs in this order: closed book (A04), full history (A01), full history with Chain-of-Note and JSON (A03), free retrieval (A05–A12, A17), free context and abstention (A32, A33, A35, A36, A41), query add-ons (A27–A31, A37), then cheap writers including A45, then expensive writers. A40 is last among the read-only rows because it triples the reader calls. After each real folder is written, `run-analyst` reviews it and the report is saved inside that folder. After runs 4, 8, 12, and so on, `drift-planner` reviews the phase against this file, the decision, and `spec.html`.

**Phase D — the story page.** Generate `analysis/story/index.html` from the leaderboard, the prediction rows, `analyst.md` in each run, and `results/planner/`. Open it in a browser from disk. Click the architecture list, a single question, and the subagent section. Confirm the numbers match `metrics.json` and that the page has no network request.

## Subagents

Same two agents. Prompts are in the `.cursor` submodule, commit `d86c468`, files `agents/run-analyst.md` and `agents/drift-planner.md`.

| Agent | When | Where the answer is saved |
|---|---|---|
| `run-analyst` | After every real run | `results/lme/<arch>/<timestamp>/analyst.md` |
| `drift-planner` | End of each phase, and after every fourth real run | `results/planner/<timestamp>.md` |

The analyst report belongs to one run, so it lives in that run's folder. The planner report covers several runs, so it lives in its own folder and lists those run paths. The two are not mixed in one directory.

`run-analyst` is readonly. It checks counts, the model split, that gold labels are not pasted outside the memory block, and that metrics match the rows. On S, a prompt that contains the evidence session inside `<memory>` is the method working. A gold sentence outside `<memory>` is a leak.

`drift-planner` is readonly. It checks this file against `spec.html` and the decision, and checks that the YAML setting matches the table above. It does not edit the plan. An open flag stays open until a later commit closes it in `stage2/fix_plan.md`. A change to `project-intelligence/stage1/` is drift.

The executor writes the brief, launches the agent, and commits the returned report verbatim. A report the executor rewrote does not count.

## The story page

One HTML file. Data is embedded in the file. No server, no CDN, no fetch. Opening it from the repository is enough.

It has to answer, in this order:

1. What the experiment is: 500-question benchmark, frozen 8 ids, history setting S, reader and judge named, including the free judge id.
2. How a run is produced: YAML, fake gate, real calls, judge prompt, where the folder lives.
3. The scoreboard: one row per architecture, accuracy on the 8, ability breakdown, call count, cost class. The A02 row is marked oracle and is kept off the S average. Its score is the free-judge re-label.
4. Patterns: which free retrieval rows beat closed book, which write policies beat session BM25, which query or reading tricks move the same parent, and where the 8-question score is too thin to trust. Paired wins and losses on the same ids.
5. The misses: for each wrong answer, the question, the gold, what the method returned, and whether retrieval had the evidence session.
6. What the subagents said: analyst verdict per run, planner verdict per review, with the open flags. A disagreement between a score and a flag is shown.
7. What was not run: M, `val40`, and any architecture blocked by the budget or a planner flag.

The local dashboard stays for browsing a single run while the stage is in progress. The story page is the thing that still makes sense after the server is gone.

## What this stage will not do

- No `val40`. That starts in a later stage, after this gate.
- No M file.
- No second reader model.
- No mixed score that averages the A02 oracle row into S.
- No edit to `spec.html` or `METHODS.md`. The A03 and A45 setting disagreements stay as SPEC-CHANGE lines in the stage-2 fix plan.
- No new items in `project-intelligence/stage1/`.
