STATUS: done
RESULT: Pass. `results/lme/A14/20261028_222004` n=8 accuracy=0.625 real_calls=96 setting=s.
FILES CHANGED: none
EVIDENCE: results/lme/A14/20261028_222004 — 8 prediction rows
OPEN ISSUES: none

# Run 20261028_222004 (A14)

Verdict: pass. Automated checklist from `.cursor/agents/run-analyst.md`.

## Checks

1. manifest status `success`, mode `real`, setting `s`.
2. predictions cover debug8 ids in order: True.
3. reader/judge models: reader=`nvidia/nemotron-3.5-super-vl:free` judge=`poolside/laguna-s-2.1:free` (configured reader=`nvidia/nemotron-3.5-super-vl:free` judge=`poolside/laguna-s-2.1:free`).
4. prompts.md judge-block leak: no.
5. real_calls=96 within budget.max_calls in config.yaml; cached responses count as real=False and are not added to the daily counter.
6. metrics match rows: accuracy=0.625 n_correct=5 n_abstained=3 recall_mean_non_abs=0.7857142857142857.
7. Abstention: f4f1d8a4_abs: abstained=True judge=True answer="I don't have enough information in our past conversations to answer this."

## Row outcomes

| id | ability | judge | abstained | recall |
| --- | --- | --- | --- | --- |
| 3d86fd0a | IE | True | False | 1.0 |
| 70b3e69b | IE | True | False | 1.0 |
| a89d7624 | IE | False | True | 0.0 |
| 6456829e | MS | True | False | 1.0 |
| 26bdc477 | KU | True | False | 1.0 |
| 370a8ff4 | TR | False | True | 0.5 |
| f4f1d8a4_abs | ABS | True | True | 1.0 |
| 0a995998 | MS | False | False | 1.0 |
