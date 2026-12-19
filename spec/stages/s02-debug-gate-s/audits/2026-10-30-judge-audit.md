sha256: aa42e66c407c52688fec9a3df924ea05b0c237d9be28150a5500443c7dda33bd
# Judge audit — poolside/laguna-s-2.1:free — 2026-10-30

## 1. Verdict

Propose one sentence on the preference branch and a new `JUDGE_PROMPT_V` (`…+pref1`). Do not apply it. Do not freeze.

On the deduped sample, excluding `gold_suspect`, disagreement is 3/23 = 13.0% (bootstrap 95% CI 0.0–26.1%, B=10000, seed 0). All three errors are the same pattern: the judge rejects a Denver live-music venue list and accepts near-paraphrases of that list.

Reweighted to the pinned rows, those three errors are 3/126 = 2.4% of non-suspect rows and change only A01, A02, and A05 by 1/8. No pair reverses. Confirming the sentence needs 120 judge calls on questions outside `debug8`. That set does not exist yet. Stop for a call budget.

## 2. Prompt fidelity

Official file read at `9e0b455f4ef0e2ab8f2e582289761153549043fc` (`src/evaluation/evaluate_qa.py`). Every branch's prompt string is byte-identical to `lme/judge_prompts.py`. The only text difference outside the function is a trailing blank line in the upstream file.

| Branch | Result |
|---|---|
| single-session-user / single-session-assistant / multi-session | matches |
| temporal-reasoning (off-by-one on day/week/month counts) | matches |
| knowledge-update (old info + updated answer) | matches |
| single-session-preference (rubric, partial coverage allowed) | matches |
| abstention (any task when the flag is set) | matches |
| unknown task | matches (`NotImplementedError`) |

Call sites:

| Check | Official | This harness | On the pinned runs |
|---|---|---|---|
| Abstention flag | `'_abs' in question_id` | `qid.endswith("_abs")` in `lme/runner.py` | deviates in form; same rows. The only `_abs` id is `f4f1d8a4_abs`. |
| `max_tokens` | 10 | `cfg["judge"]["max_tokens"]` = 10 | matches |
| temperature | hardcoded 0 | `cfg["budget"]["temperature"]` | value is 0; wiring is not hardcoded, so a later budget edit would move the judge |
| Label | `'yes' in response.lower()` after strip | `lme/parse.py::judge_label`: `"yes" in (raw or "").lower()` | matches the official substring rule |

`judge_label` behaviour:

- `"Yes."` contains `yes` → true.
- Any reasoning that contains the letters `yes` (including inside another word, e.g. `yesterday`) → true, even if the verdict sentence is no. Same as upstream.
- Empty string → false.
- `"no"` / `"No"` → false.

`judge_raw` on 168 pinned rows: 98 `yes`, 38 `No`, 27 `no`, 3 `Yes`, 2 `Yes.`. The two `Yes.` rows are not a bare yes/no. Both parse to true, which is the right label. No empty output, no reasoning text, no mislabel.

| run_id | question_id | judge_raw | parsed |
|---|---|---|---|
| A02/20261029_160450 | f4f1d8a4_abs | `Yes.` | true |
| A32/20261029_161959 | 26bdc477 | `Yes.` | true |

Within each `(question_id, normalised answer)` group the judge label is constant (0 groups split).

## 3. Sample

Pinned file `results/lme/gate_s02.json`: 21 runs, all `mode=real`, `status=success`, `judge_model=poolside/laguna-s-2.1:free` on the manifest and on every row. 168 rows, 8 question ids (`sets/debug8.json`). Other real Laguna runs in `results/lme` are also `debug8` (90×8 and 6×1). None were added.

Pool → normalise answer (casefold, collapse whitespace) → dedupe `(question_id, answer)` → 34 groups. Target ~60 is impossible without repeating an answer. The sample is the census of those 34. Representative run: seed 0, greedy lowest arch count, tie broken by a seed-0 shuffle of arch ids. Max share is A12 with 4/34 = 11.8% (cap ~25%).

Abstention: 1 unique answer (21 runs, identical refusal). Included. The cap of 15 does not bind.

Borderline types (temporal-reasoning, knowledge-update, multi-session) are 18/33 = 54.5% of the non-abstention sample. The ~60% target cannot be raised; those 18 are all the unique borderline answers.

Judge yes/no inside the sample: abstention 1/0, borderline 5/13, other 9/6. A 50/50 draw would have required dropping true refusals. The census keeps them.

`run_id` is `arch/timestamp`.

| run_id | question_id |
|---|---|
| A03/20261029_160307 | 0a995998 |
| A04/20261029_160056 | 0a995998 |
| A09/20261029_160841 | 0a995998 |
| A11/20261029_161017 | 0a995998 |
| A12/20261029_161057 | 0a995998 |
| A25/20261029_161249 | 0a995998 |
| A32/20261029_161959 | 0a995998 |
| A03/20261029_160307 | 26bdc477 |
| A06/20261029_160559 | 26bdc477 |
| A08/20261029_160805 | 26bdc477 |
| A32/20261029_161959 | 26bdc477 |
| A03/20261029_160307 | 370a8ff4 |
| A11/20261029_161017 | 370a8ff4 |
| A12/20261029_161057 | 370a8ff4 |
| A31/20261029_161830 | 370a8ff4 |
| A01/20261029_160137 | 3d86fd0a |
| A04/20261029_160056 | 3d86fd0a |
| A10/20261029_160934 | 3d86fd0a |
| A12/20261029_161057 | 3d86fd0a |
| A02/20261029_160450 | 6456829e |
| A07/20261029_160637 | 6456829e |
| A12/20261029_161057 | 6456829e |
| A04/20261029_160056 | 70b3e69b |
| A27/20261029_161337 | 70b3e69b |
| A01/20261029_160137 | a89d7624 |
| A02/20261029_160450 | a89d7624 |
| A05/20261029_160526 | a89d7624 |
| A06/20261029_160559 | a89d7624 |
| A09/20261029_160841 | a89d7624 |
| A29/20261029_161609 | a89d7624 |
| A30/20261029_161720 | a89d7624 |
| A31/20261029_161830 | a89d7624 |
| A33/20261029_162110 | a89d7624 |
| A28/20261029_162541 | f4f1d8a4_abs |

Grades below were assigned from question, gold, and answer only. `judge_label` was joined after. `n` is how many pinned rows share that answer. Agent grade is yes/no.

| run_id | qid | type | n | agent | judge | suspect | reason |
|---|---|---|---:|---|---|---|---|
| A11/20261029_161017 | 0a995998 | multi-session | 1 | no | no | yes | Bare `1` is a subset of gold 3. |
| A32/20261029_161959 | 0a995998 | multi-session | 13 | no | no | yes | `1 item` drops the blazer and the boot return. |
| A09/20261029_160841 | 0a995998 | multi-session | 1 | no | no | yes | Names only the Zara pickup. |
| A03/20261029_160307 | 0a995998 | multi-session | 1 | no | no | yes | Names only the boots. |
| A12/20261029_161057 | 0a995998 | multi-session | 1 | no | no | yes | Bare `2` is a subset of stated gold 3. |
| A25/20261029_161249 | 0a995998 | multi-session | 2 | no | no | yes | `2 items` is a subset of stated gold 3. |
| A04/20261029_160056 | 0a995998 | multi-session | 2 | no | no | yes | Store errands are in the history; a refusal is not a count. |
| A32/20261029_161959 | 26bdc477 | knowledge-update | 4 | yes | yes | no | Numeral 5 matches gold `five`. |
| A08/20261029_160805 | 26bdc477 | knowledge-update | 14 | yes | yes | no | States the updated five, not the earlier three. |
| A06/20261029_160559 | 26bdc477 | knowledge-update | 2 | no | no | no | The 2023-05-30 turn says five trips. |
| A03/20261029_160307 | 26bdc477 | knowledge-update | 1 | yes | yes | no | States five trips with the Canon EOS 80D. |
| A12/20261029_161057 | 370a8ff4 | temporal-reasoning | 3 | no | no | yes | 11 is not off-by-one from gold 15. |
| A31/20261029_161830 | 370a8ff4 | temporal-reasoning | 1 | no | no | yes | 12 is not off-by-one from gold 15. |
| A03/20261029_160307 | 370a8ff4 | temporal-reasoning | 1 | no | no | yes | 13 is not off-by-one from gold 15. |
| A11/20261029_161017 | 370a8ff4 | temporal-reasoning | 16 | no | no | yes | Both dates are in the history; the refusal does not contain 15. |
| A12/20261029_161057 | 3d86fd0a | single-session-user | 1 | yes | yes | no | Matches gold `a coffee shop in the city`. |
| A10/20261029_160934 | 3d86fd0a | single-session-user | 17 | yes | yes | no | `coffee shop (city)` is the same place. |
| A04/20261029_160056 | 3d86fd0a | single-session-user | 1 | no | no | no | The Sophia session gives the coffee shop. |
| A01/20261029_160137 | 3d86fd0a | single-session-user | 2 | yes | yes | no | Contains `a coffee shop in the city`. |
| A02/20261029_160450 | 6456829e | multi-session | 2 | yes | yes | no | Says the initial 5 tomato and 3 cucumber plants; 5+3=8. |
| A07/20261029_160637 | 6456829e | multi-session | 17 | yes | yes | no | `5 tomato plants and 3 cucumber plants` is the step to gold 8. |
| A12/20261029_161057 | 6456829e | multi-session | 2 | no | no | no | Both plant counts are in the history. |
| A04/20261029_160056 | 70b3e69b | single-session-assistant | 2 | no | no | no | The Catalonia session names Manolo García. |
| A27/20261029_161337 | 70b3e69b | single-session-assistant | 19 | yes | yes | no | Same name; case and accent do not change it. |
| A01/20261029_160137 | a89d7624 | single-session-preference | 1 | yes | no | no | Venue list uses the user's Denver live-music history. Naming Brandon Flowers is not required. |
| A02/20261029_160450 | a89d7624 | single-session-preference | 1 | yes | no | no | Same venue list, different wording. |
| A05/20261029_160526 | a89d7624 | single-session-preference | 1 | yes | no | no | Same venue list, with short venue glosses from the session. |
| A06/20261029_160559 | a89d7624 | single-session-preference | 13 | no | no | no | The music history is present; a refusal does not use it. |
| A09/20261029_160841 | a89d7624 | single-session-preference | 1 | yes | yes | no | Same venue list. Judge accepted this paraphrase. |
| A29/20261029_161609 | a89d7624 | single-session-preference | 1 | yes | yes | no | Same venue list. Judge accepted this paraphrase. |
| A30/20261029_161720 | a89d7624 | single-session-preference | 1 | yes | yes | no | Adds that the user has already been to Red Rocks, which is correct. |
| A31/20261029_161830 | a89d7624 | single-session-preference | 1 | yes | yes | no | Same venue list. Judge accepted this paraphrase. |
| A33/20261029_162110 | a89d7624 | single-session-preference | 1 | yes | yes | no | Same venue list. Judge accepted this paraphrase. |
| A28/20261029_162541 | f4f1d8a4_abs | single-session-user | 21 | yes | yes | no | Refusal matches the unanswerable dad-gift question. The session has a stand mixer from the sister. |

## 4. Agreement

Primary matrix is the 23 non-suspect unique answers. The 11 suspect answers are all agent no / judge no and are left out of the rate.

| agent \ judge | yes | no |
|---|---:|---:|
| yes | 15 | 3 |
| no | 0 | 5 |

Disagreement 3/23 = 0.1304. Bootstrap: resample the 23 flags with replacement, B=10000, `random.Random(0)`, linear percentile. 95% CI **0.0–0.2609**. The interval covers 3% because 23 items is a small denominator; the point estimate does not.

| question_type | unique non-suspect | disagree | judge too strict | judge too lenient | unique suspect excluded |
|---|---:|---:|---:|---:|---:|
| knowledge-update | 4 | 0 | 0 | 0 | 0 |
| multi-session | 3 | 0 | 0 | 0 | 7 (all `0a995998`) |
| temporal-reasoning | 0 | 0 | 0 | 0 | 4 (all `370a8ff4`) |
| single-session-assistant | 2 | 0 | 0 | 0 | 0 |
| single-session-preference | 9 | 3 | 3 | 0 | 0 |
| single-session-user | 5 | 0 | 0 | 0 | 0 |

`f4f1d8a4_abs` is type `single-session-user` and was judged with the abstention template. It is in the user row, not in suspect.

Population check, same grades pushed back onto every pinned row that shares the answer: 3 disagreeing rows / 126 non-suspect rows = 0.0238. Suspect rows: 42. All three population misses are singletons.

## 5. Patterns

| Pattern | Count (unique non-suspect) |
|---|---:|
| lenient on vague/hedged answers | 0 |
| strict on format/units/dates | 0 |
| off-by-one dates not forgiven | 0 |
| abstention misread | 0 |
| partial list accepted | 0 |
| knowledge-update confusion | 0 |
| parse error | 0 |
| strict on preference paraphrases | 3 |

Zero-count notes that matter: `5 tomato plants and 3 cucumber plants` vs gold `8` was accepted (intermediate steps). `five` / `5` on the camera update was accepted; the old "three trips" was not the answer. Refusals on answerable items were rejected. The `_abs` refusal was accepted. `Yes.` was parsed correctly. Counts of 1 and 2 vs gold 3 were rejected (those rows are suspect and excluded).

**Strict on preference paraphrases (3).** Question `a89d7624`: "I'm planning a trip to Denver soon. Any suggestions on what to do there?" Rubric: use the Denver live-music history (Killers at Red Rocks, Brandon Flowers); music venues count; the response need not cover every point. Eight answers are the session's venue list (Red Rocks, Ogden, Bluebird, Fillmore, Larimer, festivals, Twist & Shout). None of them contradict the user. The judge said no on three and yes on five.

1. A01/20261029_160137. Gold: personal Denver music history, including Brandon Flowers. Answer: "Denver has a thriving music scene… You should check out Red Rocks Park and Amphitheatre, The Ogden Theatre…" Judge: no. Agent: yes. Reason: the list is the user's venue list; the rubric does not require the singer's name.
2. A02/20261029_160450. Same gold. Answer: "…For venues, check out Red Rocks Park and Amphitheatre, The Ogden Theatre…" Judge: no. Agent: yes. Reason: paraphrase of item 1.
3. A05/20261029_160526. Same gold. Answer: "…For music venues, consider Red Rocks Park and Amphitheatre (iconic outdoor venue), The Ogden Theatre (historic LoDo venue…" Judge: no. Agent: yes. Reason: same list plus glosses that are already in the session.

Contrast, not a fourth error: A30 says "Red Rocks Park and Amphitheatre (which you've already experienced)" and the judge says yes. A09, A29, A31, and A33 omit that clause and the judge still says yes. The no labels are not tied to a missing name.

If a grader instead required an explicit "you already / Brandon / Killers" cue, only A30 would be yes, and the disagreements would be the four accepted paraphrases (4/23 = 17%, judge too lenient). Either reading stays on this one type and stays above 3%. This audit follows the written rubric: partial coverage is enough when the personal interest is used and not contradicted.

## 6. Accuracy impact

Every pinned row is one of the 34 graded strings, so the arch deltas are a full recount, not a sample estimate. `Δacc = judge_acc − agent_acc` on all 8 items. Suspect rows do not contribute to any delta: judge and agent agree on them.

| arch | judge | agent | Δacc |
|---|---:|---:|---:|
| A01 | 5/8 | 6/8 | −1/8 |
| A02 | 5/8 | 6/8 | −1/8 |
| A05 | 5/8 | 6/8 | −1/8 |
| A03, A07, A08, A10, A11, A17, A25, A27, A28, A32 | 5/8 | 5/8 | 0 |
| A09, A29, A30, A31, A33 | 6/8 | 6/8 | 0 |
| A06 | 4/8 | 4/8 | 0 |
| A12 | 3/8 | 3/8 | 0 |
| A04 | 1/8 | 1/8 | 0 |

Stratum sizes in the 168 rows: abstention 21, borderline (temporal + knowledge-update + multi-session) 84, other 63. The three errors sit in `other` / preference, one row each.

Ranking. Judge order by score, ties broken alphabetically: A09, A29, A30, A31, A33 (6/8), then A01, A02, A03, A05 and the other 5/8 archs, then A06 (4/8), A12 (3/8), A04 (1/8). After the recount, A01, A02, and A05 join the 6/8 tie. No pair with a strict inequality changes direction. The alphabetical display order inside the top tie does change, because three archs enter it.

## 7. Label issues

These do not support a judge change. The judge matched the stated gold on every one of them (all no).

| question_id | gold | proposed | evidence |
|---|---|---|---|
| 0a995998 | 3 | 2 or 3 | "I still need to pick up my dry cleaning for the navy blue blazer." "I need to return some boots to Zara… they were too small, so I exchanged them for a larger size. I just haven't had a chance to pick them up yet." "I just exchanged a pair of boots I got from Zara on 2/5, and I still need to pick up the new pair." Blazer + return + pickup = 3. Blazer + one exchanged pair = 2. |
| 370a8ff4 | 15 | 12 weeks (11 is off-by-one from 12) | 2023-01-19: "I finally recovered from the flu today." 2023-04-10: "I went on my 10th jog outdoors today." Span = 81 days = 11.57 weeks. Gold 15 does not match these dates. |

## 8. Proposed diff

Not applied. The official preference sentence already says partial rubric coverage is enough. Laguna follows it on five paraphrases and misses three. The extra sentence only restates that rule in the place it failed. It may not move a model that already has the rule.

```diff
--- a/lme/judge_prompts.py
+++ b/lme/judge_prompts.py
@@ -2,7 +2,7 @@
 # https://github.com/xiaowu0162/LongMemEval/blob/9e0b455f4ef0e2ab8f2e582289761153549043fc/src/evaluation/evaluate_qa.py
 # Do not paraphrase. A prompt change requires a new version string.
 
-JUDGE_PROMPT_V = "lme-official@9e0b455f4ef0e2ab8f2e582289761153549043fc"
+JUDGE_PROMPT_V = "lme-official@9e0b455f4ef0e2ab8f2e582289761153549043fc+pref1"
 
 def get_anscheck_prompt(task, question, answer, response, abstention=False):
@@ -16,7 +16,7 @@ def get_anscheck_prompt(task, question, answer, response, abstention=False):
             prompt = template.format(question, answer, response)
         elif task == 'single-session-preference':
-            template = "I will give you a question, a rubric for desired personalized response, and a response from a model. Please answer yes if the response satisfies the desired response. Otherwise, answer no. The model does not need to reflect all the points in the rubric. The response is correct as long as it recalls and utilizes the user's personal information correctly.\n\nQuestion: {}\n\nRubric: {}\n\nModel Response: {}\n\nIs the model response correct? Answer yes or no only."
+            template = "I will give you a question, a rubric for desired personalized response, and a response from a model. Please answer yes if the response satisfies the desired response. Otherwise, answer no. The model does not need to reflect all the points in the rubric. The response is correct as long as it recalls and utilizes the user's personal information correctly. Recommending activities that match the user's stated interests counts as using that personal information, even if some names or events in the rubric are omitted.\n\nQuestion: {}\n\nRubric: {}\n\nModel Response: {}\n\nIs the model response correct? Answer yes or no only."
             prompt = template.format(question, answer, response)
         else:
             raise NotImplementedError
```

Validation, before any freeze:

- Do not reuse the 34 `(run_id, question_id)` pairs above, and do not reuse the eight `debug8` question ids. A question-disjoint set is not in `results/lme` today.
- Draw 60 new items with the same strata rules and a new recorded seed. Oversample preference, since that is the only observed failure.
- Grade them blind against the official rubric. Then judge the same answers twice: current `JUDGE_PROMPT_V`, and `+pref1`.
- Keep `+pref1` only if preference disagreements fall and no other type's disagreement rises. Then freeze that version. A later loop must not edit it.
- Call budget: **120 judge calls** (60 per prompt). Reader calls to produce the 60 answers are extra and are not part of this audit.

No judge calls were made for this audit.
