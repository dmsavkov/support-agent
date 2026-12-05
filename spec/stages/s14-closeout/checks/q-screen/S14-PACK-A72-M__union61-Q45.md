# Q retrieval-recall screen: S14-PACK-A72-M on union61 (n=61, 0 model calls)

| method | ALL | ANY | ABSENT | dALL | dANY | dALL vs Q0+3 | dANY vs Q0+3 | dALL by type | fallback rate | mean chars added | pass to reader |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Q0 baseline | 37 | 50 | 11 | - | - | - | - | - | - | 0 | - |
| Q0+3 | 44 | 53 | 8 | +7 | +3 | +0 | +0 | knowledge-update +3, multi-session +2, single-session-preference +2 | 0.0 | 0 | yes |
| Q4 | 37 | 51 | 10 | +0 | +1 | -7 | -2 | - | 0.0 | 12884 | no |
| Q5 | 37 | 50 | 11 | +0 | +0 | -7 | -3 | - | 0.0 | 11451 | no |

Status flips vs baseline: Q0+3: {'ABSENT->ALL': 2, 'ABSENT->ANY': 1, 'ANY->ALL': 5}; Q4: {'ABSENT->ANY': 1}; Q5: {}
