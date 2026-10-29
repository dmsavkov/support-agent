# DECISION-001: LongMemEval settings and frozen sets

- **Status:** accepted (2026-10-28)
- **Scope:** all runs of the LongMemEval harness (architectures A01–A46)
- **Related:** `spec.html` (D1 sets ladder, D2 S vs M), `METHODS.md`

## 1. Conclusion

1. Every run uses the **S** history by default.
2. The frozen sets are **lists of question IDs**. They do not depend on the history setting.
3. The history setting (oracle / S / M) is a **run parameter**. It is not part of a set.
4. Run **all 46 architectures** on S, on the frozen sets.
5. History length is a **separate, small experiment** on 3–5 key architectures only.
6. Do **not** mix settings inside one set or one score.

## 2. How the dataset works

LongMemEval has 500 questions. Each question has one ID, one gold answer and one question date.

The dataset ships the **same 500 question IDs** in three files. The files differ only in the chat history that comes with each question:

| Setting | History per question | Size | What it tests |
|---|---|---|---|
| **Oracle** | Only the evidence sessions (1–6, mostly 2) | Very small | Reading only. Retrieval has nothing to do. |
| **S** | ≈40–50 sessions, mostly filler (≈115k tokens max) | Medium | Retrieval + reading. Fits in a long-context model. |
| **M** | ≈500 sessions (≈1.5M tokens) | Large | Real memory. Does not fit in context. |

Example: question `X` in oracle = `X` + its 2 evidence sessions. Question `X` in S = the same `X` + ≈45 sessions, with the same 2 evidence sessions hidden inside.

Use the cleaned release (`xiaowu0162/longmemeval-cleaned`, Sep 2025). Results on the old release are not exactly comparable.

## 3. Frozen sets

| Set | Size | Use |
|---|---|---|
| `debug8` | 8 | Smoke test. Checks that a method runs end to end. Read every answer by hand. |
| `val40` | 40 | Daily learning loop. Stratified across question types. |
| `confirm150` | 150 | Confirm a result that looks interesting. |
| `full500` | 500 | Final numbers for the report. |

Rules:
- Each set is a fixed list of IDs, built once with a fixed seed. Do not change it.
- Smaller sets are subsets of larger sets (8 ⊂ 40 ⊂ 150 ⊂ 500).
- A run = (architecture, set, setting). The log records all three.
- A set is **not** multiplied by 3. You pay only for the settings you run.

## 4. Cost model (billing per request, not per token)

- **Read:** 1 call per question, in every setting. A longer history does not cost more calls.
- **Judge:** 1 call per question.
- **Write:** methods that call the LLM per session (fact extraction, graph, summaries, reflection) cost calls for **every session in the history**. This is the only cost that grows with S or M.
- Batching (for example 1 call per 5 sessions) is a valid way to make a heavy method affordable. It is a separate variant, not a replacement.
- Example: a simple method on `val40` / S costs ≈80 calls (40 read + 40 judge).

## 5. Why S

- **Oracle is too easy** for the main loop. It removes retrieval, so most methods cannot show a difference.
- **M is too heavy** for now. Write-heavy methods cost too many calls per question.
- **S is hard enough** that retrieval matters, and cheap enough to run all 46 architectures.
- Simplicity for debugging comes from **set size** (`debug8`), not from an easy setting.

## 6. Options considered

| Option | Decision | Reason |
|---|---|---|
| All runs on oracle | Rejected | Too easy. No retrieval signal. |
| All runs on M | Rejected for now | Too many write calls. |
| Mixed set (oracle + S + M in one score) | Rejected | One score blends three difficulties. You cannot tell what changed. |
| Every architecture on all 3 settings | Rejected | Triples cost. Most of the result is not needed. |
| **S default + separate length experiment** | **Accepted** | Comparable runs, controlled cost, length effect still measured. |

## 7. Debug gate (on S)

1. **Gate 0, fake LLM:** all 46 architectures, 0 calls. Catches crashes, config, cache-key and log errors.
2. **Gate 1, real model:** all 46 on `debug8` / S. Run cheap architectures first. Run write-heavy ones on the next day if the budget runs out.
3. Measure the real calls per question for each heavy architecture. If one is far over budget, add a batched variant.
4. Only architectures that pass Gate 1 run on `val40`.

## 8. Already done

- **A02 oracle on `debug8`:** reader `nvidia/nemotron-3.5-super-vl:free`, judge `poolside/laguna-s-2.1`, 16 calls, 6/8 correct. The two misses were reading failures (date arithmetic, counting across sessions). This is the reading ceiling. Do not repeat it for every architecture.

## 9. Later / open

- **Length experiment:** 3–5 key architectures (full context, best BM25 or hybrid, best memory system) on oracle, S and M-lite (a few M questions, cheap methods only). Goal: a degradation curve.
- **M for real:** only for free or batched methods, on a subset.
- **Judge check:** about 30 answers labelled by hand. Include preference, arithmetic, temporal and abstention items. Keep the judge if agreement is ≈90% or more.
- **Cache key must include the setting** (oracle / S / M) so oracle extractions never leak into S runs.
- **Pin exact model IDs** in every run. Free OpenRouter models can change. Rerun the baseline if a model changes.
- **Noise:** `val40` gives a wide interval (about ±15 points). Use paired wins/losses for comparisons. Use `confirm150` before any claim.

## 10. Addendum (2026-10-28, stage 2 / s02)

The s02 debug-gate contract applies this decision as follows. `spec.html` and `METHODS.md` are not edited. The two disagreements are recorded as SPEC-CHANGE lines in `spec/stages/s02-debug-gate-s/fix_plan.md`.

1. **A03 runs on S.** Chain-of-Note plus JSON over the full S history. The catalogue gives A03 oracle context. On S it is a different question: does that reading method help when the model sees the filler too? It stays distinct from A01, which is the same full history with a direct answer.
2. **A45 runs on S.** The method is the full system with batched writes. The catalogue evaluates that method on M. This stage runs it on S. Whether it survives M is the later length experiment.
3. **A02 stays oracle.** Its method is “evidence sessions only.” The same direct answer on the full S history is already A01. A second copy would not be a new method. The accepted oracle run remains the reading ceiling and is not mixed into the S average.
4. **Judge for every stage-2 label** is `poolside/laguna-s-2.1:free`. The stage-1 ceiling was labeled by the paid id `poolside/laguna-s-2.1`. Stage 2 re-judges those eight stored answers with the free id and does not call the reader again.
