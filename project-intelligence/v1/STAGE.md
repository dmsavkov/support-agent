# Stage 1 — debug gate on real oracle questions

Status: agreed plan, not started. Spec stays `context/v1/spec.html`. Method detail stays `context/v1/METHODS.md`. This file is only the contract for the first stage. `context/v1/plan.txt` stays your notes.

Date: 2026-10-28.

## Done when

All of the following are on `master` (or the stage PR merged):

1. A fake-LLM pass of architecture **A02** on 8 real LongMemEval oracle questions, 0 API calls, valid JSONL.
2. A real pass of the same 8: one reader call and one judge call each (16 calls, hard stop at 20).
3. You can open, on GitHub, the log, the prompts that were sent, a short reflection, and a subagent review. No API key, no dataset dump, no embedding cache.

That is the debug gate from your notes. The 40 / 150 / 500 ladder does not start in this stage.

## What A02 is, and why it is the first real run

A02 puts only the evidence sessions (the ones that contain the answer) into the reader prompt, in date order, and asks for a direct answer. It uses real chat text from the dataset. It does not need BM25, embeddings, the S file, or the M file.

A04 (no history) would not exercise the dataset. A01 (full S history) needs the large file and ~115k tokens per question. Both wait.

Prediction written before the run, and not edited after: A02 should answer most of the 8, including the abstention item by refusing. This is an upper bound on reading, not a retrieval result.

## Models

Pinned in code and copied into every log line.

| Role | OpenRouter id | Why |
|---|---|---|
| Reader | `nvidia/nemotron-3.5-super-vl:free` | Your choice. 1M context. Free. Different company from the judge. |
| Judge | `thinkingmachines/inkling:free` | Different lab from the reader. Free. Easy yes/no task. |
| Fallback judge, only if Inkling fails the first call | `poolside/laguna-s-2.1:free` | Your other candidate. The free poolside endpoint is marked as going away on 2026-10-31, so it is not the default. |

Reader calls use temperature 0. If the model returns reasoning text, the parser keeps only the line after `ANSWER:`. The judge sees that parsed answer, not the notes. Both ids are logged even when a fallback is used.

## The 8 questions

Generated once from the oracle file with seed 42, using the sampler in `METHODS.md` §5.5. Commit the id lists:

- `sets/debug8.json` — the only set we run
- `sets/val40.json`, `sets/confirm150.json`, `sets/full500.json` — ids only, so the ladder cannot be silently regenerated later

Shape of the 8: 3 information-extraction (one user, one assistant, one preference), 2 multi-session, 1 knowledge-update, 1 temporal, 1 abstention.

The loader may read `question_type` to build these sets. Methods receive a public view: question, question date, sessions, opaque session ids. No `answer`, no `has_answer`, no `question_type`, no `_abs` branching.

## Code we will add, and nothing else

- Relax `requires-python` to `>=3.12`. Cloud image is CPython 3.12. That is accepted. `.python-version` may keep `3.13.5` as the preferred local pin.
- Dependencies for this stage: the OpenAI client pointed at OpenRouter. No `sentence-transformers`, `faiss`, `bm25s`, or `ijson`. The oracle file is one JSON array and loads with the stdlib.
- Loader, public instance, A02 prompt (`INSTR_DIRECT_V1` / `READER_USER_TEMPLATE_V1` from METHODS §4.6), fake LLM, a 20-call cap, official judge prompt copied verbatim from LongMemEval `get_anscheck_prompt` with the upstream commit hash in the file header.
- One command path: fake run, then real run. The real run refuses to start if the fake log is missing or the prediction line is empty.

Out of this stage: architectures A01 and A03–A46, the S and M files, the dashboard, a budget queue across days, a spec-keeper subagent, a saved Cursor install image. The install image is worth saving after this run succeeds, so the script matches what actually worked.

## Who does what

**Executor (this cloud agent).** Writes the code, runs fake then real, updates `fix_plan.md` in the same commit as the code, writes the reflection. Does not edit `spec.html` or `METHODS.md`. A disagreement with those files is a `SPEC-CHANGE?` line in `fix_plan.md`.

**Verifier (one subagent, once, after the real 8).** Readonly. It does not edit files and does not call the API. The executor writes the brief; the verifier returns the status block and a review file under `project-intelligence/v1/reviews/`. The executor commits that file as the verifier wrote it. Definition: `project-intelligence/v1/agents/verifier.md`. It does not live in `.cursor/agents/` yet, because `.cursor` is an uninitialized submodule of a different repo (`dmsavkov/.cursor`). Moving it there is a later decision.

No parallel subagents per architecture. No spec-keeper until several real runs exist.

## What you can see on GitHub

Committed:

| Path | Contents |
|---|---|
| `context/v1/spec.html`, `METHODS.md`, `plan.txt` | Already there. Unchanged by this stage except if you approve a spec edit. |
| `project-intelligence/v1/STAGE.md` | This contract. |
| `project-intelligence/v1/fix_plan.md` | Living checklist, under 30 lines. |
| `project-intelligence/v1/agents/verifier.md` | The one subagent brief. |
| `project-intelligence/v1/debug-gate/<run_id>.jsonl` | One line per question: ids, parsed answer, gold answer, judge label, token counts, model ids. Gold is here so you can read the run without the dataset. |
| `project-intelligence/v1/debug-gate/<run_id>.prompts.md` | The exact reader prompts, so you can see that gold was not inside them. |
| `project-intelligence/v1/reviews/<run_id>.md` | Verifier report. |
| `project-intelligence/v1/reflections/<run_id>.md` | What the executor noticed, including judge disagreements. |
| `sets/*.json` | Question ids only. |
| Code, tests | The harness slice. |

Not committed (already ignored, or ignored by the update in this change):

| Path | Why |
|---|---|
| `data/` | Oracle JSON is hundreds of megabytes and contains every gold answer. Re-downloadable from Hugging Face. |
| `cache/` | SQLite of raw API responses. Regenerable. `*.sqlite` was already ignored; the directory is now named. |
| `results/*`, `analysis/reports/*` | Local scratch. Do not put anything you need to read on GitHub here. |
| `.env` | The key is a Cursor secret. It is already present in this VM as `OPENROUTER_API_KEY`. |

`.gitignore` ignores any directory named `runs/` or `logs/` anywhere in the tree, and any `*.log` file. Records for this project therefore use `debug-gate/`, `reviews/`, and `reflections/`, and they are Markdown or JSONL. Root `/runs/` and `/logs/` stay ignored as scratch names.

## Order of work once this plan is accepted

1. Land this plan.
2. Download the oracle file into `data/` (gitignored). Build and commit the four id lists.
3. Implement the slice. Fake-LLM run. Commit code, `fix_plan.md`, and the fake log together.
4. Real 16-call run. Commit the JSONL, prompts, and a reflection.
5. Run the verifier subagent. Commit its review untouched.
6. Stop. Report the 8 outcomes. Do not open the 40-set.
