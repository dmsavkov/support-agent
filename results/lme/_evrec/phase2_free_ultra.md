# Phase 2 free-only debug8 (ultra answerer)

Reader: `nvidia/nemotron-3-ultra-550b-a55b:free` · Judge: `poolside/laguna-s-2.1:free` · `LME_ALLOW_PAID` unset.

| arch | run | accuracy | real_calls | notes |
|------|-----|----------|------------|-------|
| A47 | 20261030_231155 | 0.75 | 16 | dense fastembed |
| A72 | 20261030_230800 | 0.75 | 16 | hybrid baseline |
| A62 | 20261030_230923 | 0.75 | 17 | G-TEMPORAL; does not beat A72 |

D5: A71 EVREC tied A72 (0.875); no branch win → skip A53/H-CLS-LLM.
Rules classifier S500 accuracy 0.54 (see rules_classifier_s500.json).
Paid-contaminated runs A72/20261030_221842 and A62/20261030_222746 are not claimable.
