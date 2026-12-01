# Q retrieval-recall screen: S14-PACK-A72-M on union61 (n=61, 0 model calls)

| method | ALL | ANY | ABSENT | dALL | dANY | dALL vs Q0+3 | dANY vs Q0+3 | dALL by type | fallback rate | mean chars added | pass to reader |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Q0 baseline | 37 | 50 | 11 | - | - | - | - | - | - | 0 | - |
| Q0+3 | 44 | 53 | 8 | +7 | +3 | +0 | +0 | knowledge-update +3, multi-session +2, single-session-preference +2 | 0.0 | 0 | yes |
| Q1 | 35 | 52 | 9 | -2 | +2 | -9 | -1 | temporal-reasoning -2 | 0.328 | 0 | yes |
| Q3 | 44 | 55 | 6 | +7 | +5 | +0 | +2 | knowledge-update +2, multi-session +1, single-session-preference +1, single-session-user +1, temporal-reasoning +2 | 0.0 | 37334 | yes |
| Q7 | 37 | 50 | 11 | +0 | +0 | -7 | -3 | - | 0.984 | 0 | no |

Status flips vs baseline: Q0+3: {'ABSENT->ALL': 2, 'ABSENT->ANY': 1, 'ANY->ALL': 5}; Q1: {'ABSENT->ANY': 2, 'ALL->ANY': 2}; Q3: {'ABSENT->ALL': 3, 'ABSENT->ANY': 2, 'ANY->ALL': 4}; Q7: {}
