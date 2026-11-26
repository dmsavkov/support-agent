# s13 debug8 summary (n=8, ALL-gold n=8)

| arm | board | correct | wrong | OVER-ABS | ASM | _abs ok | OVER-ANS | med len/gold | parse_fail | trunc | >3x gold |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| CUR-RERUN | allgold | 5/8 | 3 | 0 | 0 | 1/1 | 0 | 2.50 | 0 | 0 | 3 |
| CUR-RERUN | all40 | 5/8 | 3 | 0 | 0 | 1/1 | 0 | 2.50 | 0 | 0 | 3 |
| SCRATCH-SOFT | allgold | 5/8 | 3 | 0 | 0 | 1/1 | 0 | 13.75 | 0 | 0 | 6 |
| SCRATCH-SOFT | all40 | 5/8 | 3 | 0 | 0 | 1/1 | 0 | 13.75 | 0 | 0 | 6 |
| TEMP | allgold | 5/8 | 3 | 0 | 0 | 1/1 | 0 | 13.75 | 0 | 0 | 5 |
| TEMP | all40 | 5/8 | 3 | 0 | 0 | 1/1 | 0 | 13.75 | 0 | 0 | 5 |
| REASON-CUE | allgold | 5/8 | 3 | 0 | 0 | 1/1 | 0 | 4.47 | 0 | 0 | 4 |
| REASON-CUE | all40 | 5/8 | 3 | 0 | 0 | 1/1 | 0 | 4.47 | 0 | 0 | 4 |
| CON | allgold | 7/8 | 1 | 0 | 0 | 1/1 | 0 | 4.00 | 0 | 0 | 4 |
| CON | all40 | 7/8 | 1 | 0 | 0 | 1/1 | 0 | 4.00 | 0 | 0 | 4 |
| COMB | allgold | 5/8 | 3 | 0 | 0 | 1/1 | 0 | 13.75 | 0 | 0 | 4 |
| COMB | all40 | 5/8 | 3 | 0 | 0 | 1/1 | 0 | 13.75 | 0 | 0 | 4 |

| arm | ALL-gold W/L (net) | sign p | all-n W/L (net) | guard |
|---|---|---:|---|---|
| SCRATCH-SOFT | 0/0 (+0) | 1.000 | 0/0 (+0) | ok |
| TEMP | 0/0 (+0) | 1.000 | 0/0 (+0) | ok |
| REASON-CUE | 0/0 (+0) | 1.000 | 0/0 (+0) | ok |
| CON | 2/0 (+2) | 0.500 | 2/0 (+2) | ok |
| COMB | 0/0 (+0) | 1.000 | 0/0 (+0) | ok |

Winner: `{'winner': 'CON', 'status': 'WIN', 'ranked': ['CON', 'SCRATCH-SOFT', 'TEMP', 'REASON-CUE', 'COMB']}`

Per-type net delta (ALL-gold):
- SCRATCH-SOFT: {'multi-session': 0, 'knowledge-update': 0, 'temporal-reasoning': 0, 'single-session-user': 0, 'single-session-assistant': 0, 'single-session-preference': 0}
- TEMP: {'multi-session': 0, 'knowledge-update': 0, 'temporal-reasoning': 0, 'single-session-user': 0, 'single-session-assistant': 0, 'single-session-preference': 0}
- REASON-CUE: {'multi-session': 0, 'knowledge-update': 0, 'temporal-reasoning': 0, 'single-session-user': 0, 'single-session-assistant': 0, 'single-session-preference': 0}
- CON: {'multi-session': 1, 'knowledge-update': 0, 'temporal-reasoning': 0, 'single-session-user': 0, 'single-session-assistant': 0, 'single-session-preference': 1}
- COMB: {'multi-session': 0, 'knowledge-update': 0, 'temporal-reasoning': 0, 'single-session-user': 0, 'single-session-assistant': 0, 'single-session-preference': 0}
