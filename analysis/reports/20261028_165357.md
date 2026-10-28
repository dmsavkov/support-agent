STATUS: done
RESULT: Pass. `results/lme/A02/20261028_165357` is a complete debug-gate run: 8 rows, 6 judged yes, abstention `f4f1d8a4_abs` refused and judged yes, 16 real calls inside the budget.
FILES CHANGED: none
EVIDENCE: results/lme/A02/20261028_165357 — 8 prediction rows
OPEN ISSUES: none

# Run 20261028_165357 (A02)

Verdict: pass. Debug-gate artifacts are complete and internally consistent. This check does not score whether oracle reading is a good research setup.

## Checks

1. `manifest.json` status is `success`, mode `real`. `n_questions` is 8. It is not `validation_failed` or partial.
2. `predictions.jsonl` has one row for each id in `sets/debug8.json`, in that order, with no extras and no duplicates: `3d86fd0a`, `70b3e69b`, `a89d7624`, `6456829e`, `26bdc477`, `370a8ff4`, `f4f1d8a4_abs`, `0a995998`.
3. Every row has a non-empty parsed `answer`, a `gold` string, `judge_raw` of `yes` or `no`, and a `judge_label` that matches that raw label. `reader_model` is `nvidia/nemotron-3.5-super-vl:free` and `judge_model` is `poolside/laguna-s-2.1` on every row. Those ids match the resolved `config.yaml` and the pinned ids in `configs/base.yaml`. The judge model is not the reader model. No row used a fallback model.
4. `prompts.md` is reader prompts only. It has no `Correct Answer:`, `Rubric:`, or `Explanation:` line. It has eight balanced `<memory>` blocks, one per id. Answer words that occur in the file sit inside those blocks: “a coffee shop in the city”, “manolo garcía”, the Denver / Brandon Flowers session, “5 tomato plants” and “3 plants” of cucumbers, and “five trips” on the Canon EOS 80D. The preference gold paragraph and the abstention gold sentence are not in the file. The only `15` outside the `370a8ff4` memory block is the question date `2023-10-15`, which is the current-date line, not a pasted gold label.
5. `real_calls` is 16, within `budget.max_calls` of 20. That is one reader call and one judge call per question. Mode is `real`. No row is marked cached or fake, and no cached or fake calls are included in the 16. `n_errors` is 0 and `n_parse_fallback` is 0. Parsed answers match the `ANSWER:` span of `reader_raw`, including the multi-paragraph Denver answer.
6. `metrics.json` matches the rows. `n` 8, `n_scored` 8, `n_correct` 6, accuracy 0.75, `n_abstained` 1, `n_parse_fallback` 0, `n_errors` 0, `real_calls` 16. Every row has `recall_at_k` 1.0, so `recall_mean_non_abs` is 1.0. Ability counts: IE 3 at 1.0, MS 2 at 0.5, KU 1 at 1.0, TR 1 at 0.0, ABS 1 at 1.0.
7. Abstention id `f4f1d8a4_abs` is present. The model answered: “I don't have enough information in our past conversations to answer this.” `evidence_cited` is `none`, `abstained` is true, and the judge label is yes. That is a visible, judged-correct refusal.

## Row outcomes

| id | ability | judge | answer |
| --- | --- | --- | --- |
| 3d86fd0a | IE | yes | Coffee Shop (City) |
| 70b3e69b | IE | yes | Manolo García |
| a89d7624 | IE | yes | Denver music-venue list from the session |
| 6456829e | MS | yes | 5 tomato plants and 3 cucumber plants |
| 26bdc477 | KU | yes | Five trips |
| 370a8ff4 | TR | no | 11 weeks (gold 15) |
| f4f1d8a4_abs | ABS | yes | refusal sentence above |
| 0a995998 | MS | no | 2 items (gold 3) |

The two `no` labels are reader mistakes with `recall_at_k` 1.0. They are not missing rows, parse failures, or gold leaks. `20261028_165105` is a different folder: its Denver answer was one line and that run scored 5/8. This folder stores the full Denver `ANSWER` body and scores 6/8. That earlier folder does not change this pass.
