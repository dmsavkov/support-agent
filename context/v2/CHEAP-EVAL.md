# Cheap evaluation (batched judge and answerer) — LongMemEval track
Owner: Dmitry Savkov. Written 2026-11-01 (Europe/Moscow, UTC+3). Persistent record of the chat discussion on making evaluation cheaper (2026-10-31 to 2026-11-01). It records decisions and reasons only. Paths, layout, CLI and schemas live in the stage plan (`spec/stages/s06-performance/plan.md`, drafted by the coding agent). The stage folder on master is `spec/stages/s06-performance/` (the discussion name was s06-cheap-eval). Repo state checked: master `52d4f81`, s05 branch `cursor/s05-robustness-trial-f28d` @ `d6ed5ff` (PR #16).

## Conclusion
- **Goal:** make evaluation about 5–10x cheaper in real calls, so debug8 on every s04 arm, and later val40 on the top 3–5 arms, fit the daily budget. Then failure analysis over saved raw outputs is free.
- **Batching is a run switch, not a method.** Like the stability dimension, any architecture runs in single or batched mode. One switch per role (judge, answerer, later within-method). Single mode stays the default and stays valid. Every run records its mode.
- **Order:** (1) batched judge, 8–20 answers per call; (2) rule judging for number/date/name answers, 0 calls; (3) batched answerer, optional, with its own debug8 check; (4) within-method batching last.
- **Mechanism: three passes** (build → answer → judge), mapped back by item ID (method + question), resumable. Cache stays per item, so both modes share hits.
- **Validation before any use:** re-judge ~80 saved question-answer pairs at batch sizes 16 and 8 (4 only if 8 fails), ~15 calls. Pass = ≥95 % agreement with single-mode verdicts on the same items, <2 lenient flips, no position effect, canaries unchanged. This also validates the new Gemma judge against saved Laguna verdicts.
- **The agent picks the batch size itself** by fixed rules; it stops for Dmitry only if batch size 4 fails or results are not monotonic in batch size, and then gives a diagnosis, not a decision.
- **Orchestration:** plain executor + 2 audits (mechanics early, validity at the end) + `audit-trajectory` once at close.

## Verdict summary
| # | Option | Verdict | Reason |
|---|---|---|---|
| 1 | Batched judge (8–20 answers/call) | Recommended now (first) | Safest: the judge only grades; biggest call saving per risk. |
| 2 | Rule judging for number/date/name answers | Recommended now (second) | 0 calls; exact answers do not need an LLM. Must agree with the judge. |
| 3 | Batched answerer/reader | Later, optional (third) | Changes the answer itself, so it needs its own debug8 check (~4–8 calls). |
| 4 | Within-method batching (e.g. writer, query calls) | Later (last), note only | Touches method internals; never batch across methods inside a method. |
| 5 | Cross-method answer batching via 3 passes | Chosen | No method waits for others; each pass reads what the earlier pass saved. |
| 6 | Per-batch cache key | Discarded | A changed batch would miss every item; modes could not share hits. Per-item cache chosen. |
| 7 | Batching built into each architecture | Discarded | Mixes cost tooling with method results; breaks single-mode comparability. |
| 8 | Validation on 150 pairs, 2 shuffles, sizes 16/8/4 | Replaced | User judged it too big. Lighter: ~80 pairs, 1 shuffle, 16 and 8 (4 only if 8 fails), ~15 calls. |
| 9 | Validation by accuracy only | Discarded | Accuracy can stay flat while verdicts flip both ways and cancel. Per-item agreement chosen. |
| 10 | Rely on an audit alone against false positives | Discarded as sole guard | Audits catch method errors, not sampling noise; sample size handles noise. Both used. |
| 11 | Judge `google/gemma-4-31b-it:free` + `gemma-4-26b-a4b-it:free` fallback | Chosen (already in config) | Laguna free removed from OpenRouter 2026-10-31; approved replacement (s05 AP5/SC8). |
| 12 | Judge `dots-3-note-preview` | Discarded | Preview, expires 2026-12-31 (user-supplied, unconfirmed), no seed. |
| 13 | Judge `nemotron-3-ultra` | Discarded | Self-preference risk: the reader is Nemotron. |
| 14 | Judge `inkling` | Discarded for now | Untested. |
| 15 | Agent finds batch-size sweet spot by fixed rules | Chosen | Clear evidence → agent decides; ambiguity → human with diagnosis. |
| 16 | Human picks the batch size every time | Discarded | Slow; not needed when pass rules are fixed in advance. |
| 17 | One audit only, at the end | Discarded | Mapping/resume bugs would spend calls before being caught. |
| 18 | Executor + mechanics audit (early) + validity audit (end) + trajectory once | Chosen | Mechanics bugs caught before calls; measurement soundness checked last. |
| 19 | Many audits (per batch / per arm) | Discarded | Little extra catch; invariant checks after every pass cover per-batch risk. |
| 20 | New auditor agent file | Discarded | Reuse `audit-base` with stage instructions. |
| 21 | Latency as a priority | Later | Measured as its own axis, not optimised now. |

## Theory (short)
**Why batching can bias a judge.** With many answers in one prompt, the judge sees them side by side. Known effects of LLM judges: *position bias* (items early or late in the prompt get different treatment), *anchoring* (one clearly right or wrong answer shifts the grade of its neighbours), and *leniency drift* (later items in a long list get graded more loosely, or attention degrades over a long prompt). Single-mode grading has none of these cross-item effects. So batching must be validated per item, and shuffling the order is the test for position effects.

**Why agreement beats accuracy as the check.** Accuracy is an average. If batched mode turns 3 wrong answers into "correct" and 3 right ones into "wrong", accuracy does not move but 6 verdicts are wrong. The check is per-item agreement with the single-mode verdict on the same items, with flips counted by direction. Lenient flips (wrong → correct) matter most, because they inflate scores.

**Noise vs method errors.** An audit catches mistakes in the method: wrong mapping, wrong comparison, flips that cancel. It cannot remove sampling noise. With 40 pairs, one flip moves agreement by 2.5 pt, so 95 % and 90 % cannot be told apart. ~80 pairs is the agreed minimum; at 80, one flip = 1.25 pt. On small samples report the interval, not only the number.

**Why a per-item cache.** The cache key is the item content (question, context, answer, model, prompt version), not the batch. Then a resumed or re-batched run reuses every item already graded, and single and batched modes can share hits. A per-batch key misses whenever batch composition changes. Note (repo fact): today reader/judge outputs are written to cache but read back only in replay mode (`spec/ARCHITECTURE.md`, `lme/llm.py`); how batched mode keys and reads per-item entries is a plan decision.

**Why it is cheaper.** Re-judging saved answers needs no answering. Single-mode verdicts for those answers already exist, so the baseline side of the comparison costs 0 calls.

## 1. Batching as an independent switch
- **WHAT.** A run-level setting, separate per role: batched judge, batched answerer, later within-method. Single mode is the default.
- **WHY.** Results must stay comparable to all past single-mode runs; methods must not change.
- **HOW.** Every run records the mode and batch size per role. Methods and existing results stay unchanged. Never batch across methods inside a method. **Verdict:** chosen.

## 2. Priority order
1. **Judge batching**, 8–20 answers per call.
2. **Rule judging** for number, date and name answers, 0 calls; must agree with the judge where both apply.
3. **Answerer batching**, optional; its own debug8 check (~4–8 calls) before use.
4. **Within-method batching**, last; a note only in this stage.

## 3. Three passes
- **WHAT.** Build pass: each method builds and saves its contexts, then stops. Answer pass: collects pending contexts across methods, batches them, maps replies back by item ID (method + question). Judge pass: batches answers, maps verdicts back by item ID.
- **WHY.** Solves "wait for the other methods": no method waits; each pass reads what is saved. Resumable after a crash or 429.
- **HOW.** Invariants after every pass: each item answered exactly once; no reply mapped to the wrong item; cache hit rate as expected. Alarm on unexpected real calls or low hit rate. Caching stays top priority: content-keyed, report hit rate and new vs cached calls. Raw writer/answer outputs saved, for free failure analysis later.

## 4. Judge model change
- **WHAT.** `poolside/laguna-s-2.1:free` was removed from OpenRouter on 2026-10-31. Judge is now `google/gemma-4-31b-it:free`, fallback `google/gemma-4-26b-a4b-it:free` after 429s (verified in `configs/base.yaml` on the s05 branch). During s05, one canary-only exception also used `nvidia/nemotron-3.5-lightning:free` (s05 fix_plan D6).
- **WHY.** Old (Laguna) and new (Gemma) accuracy are not comparable until checked.
- **HOW.** Every verdict logs the judge model that produced it. The fallback is validated too, or disabled for scoring runs. The discussion used the batched re-judge as the Gemma-vs-Laguna check. The locked check is a 16-pair Gemma single-mode spot check first (brief, 2026-11-01).

## 5. Validation (lighter version, agreed; call order superseded)

The call order below is the 2026-11-01 discussion. The locked order is the brief decision log of the same date: a 16-pair Gemma single-mode spot check first (stop under 90 % vs Laguna), then batch 16 and 8 with item-cache reads off, then one shuffle of the winning size. See `spec/stages/s06-performance/brief.md` and `plan.md`. Do not spend calls from this section's "~15 calls" sentence.

## 5b. Validation as discussed on 2026-11-01
- **Sample:** ~80 saved past question-answer pairs across arms; no answering. Same set for every batch size; one shuffle.
- **Sizes:** 16 and 8; add 4 only if 8 fails. ~15 calls total.
- **Pass rules, fixed in advance:** agreement ≥95 % vs single-mode verdicts on the same items; lenient and strict flips counted separately, stop at ≥2 lenient flips; no position effect after shuffle; rule matcher agrees with the judge; leniency canaries `6456829e`, `a89d7624` and questionable golds `370a8ff4`, `0a995998` unchanged or stricter; 2–3 known reference answers inside every batched run as a guard.
- **Sweet spot:** largest batch size passing all rules. Stop to human only if 4 fails or results are not monotonic in batch size; the agent then gives a diagnosis. Measure first; never report a pass that was not measured.

## 6. Orchestration and audits
- Plain executor + `audit-base` invoked twice with stage instructions: **mechanics audit** after the first small batched run on smoke3 (resume, ID mapping, configs recorded, cache shared between modes, nothing mixed across methods; one planted wrong mapping it must catch), and **validity audit** after the re-judge (agreement, flips, position, canaries, reference guard, sound comparison). `audit-trajectory` once at close.
- In batched mode, audit triggers move from "a method finished" to "a pass finished for a group", expressed as settings so the same audits work in both modes.
- Auditors: fresh `generalPurpose` Task, model `inherit`. Same-model audits accepted; s05 planted-bug test caught 3/4 plants, so auditor model stays an open item.

## 7. After validation, and test workflow
- Test flow: FakeLLM → EVREC → one real canary, then the validation. smoke3 = code-validity gate only.
- After validation passes: debug8 on every s04 arm with a method card, canary-only arms first, raw outputs saved. val40 on the top arms is the next stage.
- Runs in parallel with the messy-documents track; both keep the shared core frozen (main-track tests pass unchanged).
- Out: self-improving loop, prompt optimisation, new methods, within-method batching beyond a note.

## Open questions
- Auditor model: default `inherit` (same model); revisit if the planted-bug test misses the wrong-mapping plant.
- Judge fallback in scoring runs: default disabled unless it passes the same validation.
- Answerer batching in this stage: default build the switch, run only its debug8 check if judge validation passes with budget left.
- Batch size above 16: default not tested (stay within the agreed 8–20 range, start at 16).

## Links (checked 2026-11-01)
- LongMemEval: [paper, arXiv 2410.10813](https://arxiv.org/abs/2410.10813) · [code](https://github.com/xiaowu0162/LongMemEval)
- Judge models: [Gemma 4 31B (free), OpenRouter](https://openrouter.ai/google/gemma-4-31b-it:free) · [Gemma 4 26B A4B (free), OpenRouter](https://openrouter.ai/google/gemma-4-26b-a4b-it:free)
- LLM-as-judge bias: [Zheng et al., Judging LLM-as-a-Judge (position, verbosity, self-enhancement bias)](https://arxiv.org/abs/2306.05685) · [Wang et al., LLMs are not Fair Evaluators (position bias)](https://arxiv.org/abs/2305.17926) · [Ye et al., Justice or Prejudice? Biases in LLM-as-a-Judge](https://arxiv.org/abs/2410.02736)
- Batch-wise evaluation: [BatchEval, arXiv 2401.00437](https://arxiv.org/abs/2401.00437) (argues batch evaluation can help; we still validate per item)
