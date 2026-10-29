STATUS: done
RESULT: Pass. `results/lme/A44/20261029_005031` n=8 accuracy=0.125 real_calls=25 setting=s.
FILES CHANGED: none
EVIDENCE: results/lme/A44/20261029_005031 — 8 prediction rows
OPEN ISSUES: none

# Run 20261029_005031 (A44)

Verdict: pass. Checklist from `.cursor/agents/run-analyst.md`.

## Checks
1. manifest status `success`, mode `real`, setting `s`.
2. predictions cover debug8 ids in order: True.
3. models reader=`nvidia/nemotron-3.5-super-vl:free` judge=`poolside/laguna-s-2.1:free`.
4. prompts.md judge-block leak: no.
5. real_calls=25.
6. metrics accuracy=0.125 n_correct=1 n_abstained=7 recall_mean_non_abs=0.0.
7. Abstention: f4f1d8a4_abs: abstained=True judge=True answer="I don't have enough information in our past conversations to answer this."

## Row outcomes
| id | ability | judge | abstained | recall |
| --- | --- | --- | --- | --- |
| 3d86fd0a | IE | False | True | 0.0 |
| 70b3e69b | IE | False | True | 0.0 |
| a89d7624 | IE | False | True | 0.0 |
| 6456829e | MS | False | True | 0.0 |
| 26bdc477 | KU | False | True | 0.0 |
| 370a8ff4 | TR | False | True | 0.0 |
| f4f1d8a4_abs | ABS | True | True | 0.0 |
| 0a995998 | MS | False | False | 0.0 |
