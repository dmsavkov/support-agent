# Lens: confounds

## Major confounds

| Confound | Where it bites | Evidence |
|---|---|---|
| Pack baseline mixing | C1/C2 | Gold-only +13 vs A75 method; gold_fill -3.5 vs A72 method. Different k/token budgets. |
| Token budget | C1/C2/P1/S3 | Gold_fill mean input tokens 11,858 vs A72 method 14,489 vs gold-only 9,301 vs A75 method 28,520. |
| Gold position | C1/C2/S2 | Method packs relevance-order gold early; gold_fill shuffles; oracle-at-k puts gold first. |
| Filler hardness | C2/S3/distractor | Random fillers are easy negatives; ranked distractors may hurt differently. Distractor test underpowered/incomplete. |
| Output length | C3/C4 | TEMP output tokens ~150-177 vs CUR ~23-33. Judge sees parsed answer only, but TEMP answers are more specific. |
| Type mix / thin cells | C1-C5 | TVD small overall, but preference/assistant cells often n<5; _abs n=5 on fresh_v2. |
| Model route drift | C5/M | ERN free route removed 2026-12-10; historical ERN cannot be extended. NEM served-model must be checked per run. |
| Set selection | C3/C5 | TEMP selected on dev; fresh_v1 contaminated; union61/hard30/val40/pool120 are diagnostic, not clean. |

## Implication

Several claims need factorial controls, not more narrative. The cheapest decisive controls are token-matched/position-controlled gold_fill and a forced-open-gold agent test.
