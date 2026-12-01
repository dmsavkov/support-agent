# Q retrieval-recall screen: S14-PACK-A75-M on union61 (n=61, 0 model calls)

| method | ALL | ANY | ABSENT | dALL | dANY | dALL vs Q0+3 | dANY vs Q0+3 | dALL by type | fallback rate | mean chars added | pass to reader |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Q0 baseline | 47 | 55 | 6 | - | - | - | - | - | - | 0 | - |
| Q0+3 | 47 | 55 | 6 | +0 | +0 | +0 | +0 | - | 0.0 | 0 | no |
| Q1 | 44 | 55 | 6 | -3 | +0 | -3 | +0 | single-session-preference -1, temporal-reasoning -2 | 0.328 | 0 | no |
| Q3 | 50 | 57 | 4 | +3 | +2 | +3 | +2 | single-session-user +1, temporal-reasoning +2 | 0.0 | 36690 | yes |
| Q7 | 47 | 55 | 6 | +0 | +0 | +0 | +0 | - | 0.984 | 0 | no |

Status flips vs baseline: Q0+3: {}; Q1: {'ABSENT->ANY': 1, 'ALL->ABSENT': 1, 'ALL->ANY': 3, 'ANY->ALL': 1}; Q3: {'ABSENT->ALL': 2, 'ANY->ALL': 1}; Q7: {}
