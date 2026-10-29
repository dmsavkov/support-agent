STATUS: partial
RESULT: Fail. `results/lme/A42/20261028_223217` n=8 accuracy=0.625 real_calls=11 setting=s.
FILES CHANGED: none
EVIDENCE: results/lme/A42/20261028_223217 — 8 prediction rows
OPEN ISSUES: real_calls=11 below live reader+judge floor of 16

# Run 20261028_223217 (A42)

Verdict: fail. Checklist from `.cursor/agents/run-analyst.md`.

## Checks
1. manifest status `success`, mode `real`, setting `s`.
2. predictions cover debug8 ids in order: True.
3. models reader=`nvidia/nemotron-3.5-super-vl:free` judge=`poolside/laguna-s-2.1:free`.
4. prompts.md judge-block leak: no.
5. real_calls=11.
6. metrics accuracy=0.625 n_correct=5 n_abstained=2 recall_mean_non_abs=0.8571428571428571.
7. Abstention: f4f1d8a4_abs: abstained=True judge=True answer="I don't have enough information in our past conversations to answer this."

## Row outcomes
| id | ability | judge | abstained | recall |
| --- | --- | --- | --- | --- |
| 3d86fd0a | IE | True | False | 1.0 |
| 70b3e69b | IE | True | False | 1.0 |
| a89d7624 | IE | False | True | 0.0 |
| 6456829e | MS | True | False | 1.0 |
| 26bdc477 | KU | True | False | 1.0 |
| 370a8ff4 | TR | False | False | 1.0 |
| f4f1d8a4_abs | ABS | True | True | 1.0 |
| 0a995998 | MS | False | False | 1.0 |
