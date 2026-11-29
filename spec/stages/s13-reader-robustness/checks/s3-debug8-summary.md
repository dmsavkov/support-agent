# s13 debug8 summary (n=8, ALL-gold answerable n=7, selection-clean n=7)

| arm | board | correct | wrong | OVER-ABS | ASM | _abs ok | OVER-ANS | med len/gold | parse_fail | trunc | >3x gold |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| CUR-RERUN | allgold | 4/7 | 3 | 0 | 0 | 0/0 | 0 | 2.50 | 0 | 0 | 3 |
| CUR-RERUN | allgold_clean | 4/7 | 3 | 0 | 0 | 0/0 | 0 | 2.50 | 0 | 0 | 3 |
| CUR-RERUN | all40 | 5/8 | 3 | 0 | 0 | 1/1 | 0 | 2.50 | 0 | 0 | 3 |
| SCRATCH-SOFT | allgold | 4/7 | 3 | 0 | 0 | 0/0 | 0 | 13.75 | 0 | 0 | 6 |
| SCRATCH-SOFT | allgold_clean | 4/7 | 3 | 0 | 0 | 0/0 | 0 | 13.75 | 0 | 0 | 6 |
| SCRATCH-SOFT | all40 | 5/8 | 3 | 0 | 0 | 1/1 | 0 | 13.75 | 0 | 0 | 6 |
| TEMP | allgold | 4/7 | 3 | 0 | 0 | 0/0 | 0 | 13.75 | 0 | 0 | 5 |
| TEMP | allgold_clean | 4/7 | 3 | 0 | 0 | 0/0 | 0 | 13.75 | 0 | 0 | 5 |
| TEMP | all40 | 5/8 | 3 | 0 | 0 | 1/1 | 0 | 13.75 | 0 | 0 | 5 |
| REASON-CUE | allgold | 4/7 | 3 | 0 | 0 | 0/0 | 0 | 4.47 | 0 | 0 | 4 |
| REASON-CUE | allgold_clean | 4/7 | 3 | 0 | 0 | 0/0 | 0 | 4.47 | 0 | 0 | 4 |
| REASON-CUE | all40 | 5/8 | 3 | 0 | 0 | 1/1 | 0 | 4.47 | 0 | 0 | 4 |
| CON | allgold | 6/7 | 1 | 0 | 0 | 0/0 | 0 | 4.00 | 0 | 0 | 4 |
| CON | allgold_clean | 6/7 | 1 | 0 | 0 | 0/0 | 0 | 4.00 | 0 | 0 | 4 |
| CON | all40 | 7/8 | 1 | 0 | 0 | 1/1 | 0 | 4.00 | 0 | 0 | 4 |
| COMB | allgold | 4/7 | 3 | 0 | 0 | 0/0 | 0 | 13.75 | 0 | 0 | 4 |
| COMB | allgold_clean | 4/7 | 3 | 0 | 0 | 0/0 | 0 | 13.75 | 0 | 0 | 4 |
| COMB | all40 | 5/8 | 3 | 0 | 0 | 1/1 | 0 | 13.75 | 0 | 0 | 4 |

| arm | ALL-gold W/L (net) | sign p | clean W/L (net) | all-n W/L (net) | guard | inputs |
|---|---|---:|---|---|---|---|
| SCRATCH-SOFT | 0/0 (+0) | 1.000 | 0/0 (+0) | 0/0 (+0) | ok | ok |
| TEMP | 0/0 (+0) | 1.000 | 0/0 (+0) | 0/0 (+0) | ok | ok |
| REASON-CUE | 0/0 (+0) | 1.000 | 0/0 (+0) | 0/0 (+0) | ok | ok |
| CON | 2/0 (+2) | 0.500 | 2/0 (+2) | 2/0 (+2) | ok | ok |
| COMB | 0/0 (+0) | 1.000 | 0/0 (+0) | 0/0 (+0) | ok | ok |

Winner: `{'winner': 'CON', 'status': 'WIN', 'ranked': ['CON', 'SCRATCH-SOFT', 'TEMP', 'REASON-CUE', 'COMB'], 'clean_claim_ok': True}`

Per-type net delta (ALL-gold):
- SCRATCH-SOFT: {'multi-session': 0, 'knowledge-update': 0, 'temporal-reasoning': 0, 'single-session-user': 0, 'single-session-assistant': 0, 'single-session-preference': 0}
- TEMP: {'multi-session': 0, 'knowledge-update': 0, 'temporal-reasoning': 0, 'single-session-user': 0, 'single-session-assistant': 0, 'single-session-preference': 0}
- REASON-CUE: {'multi-session': 0, 'knowledge-update': 0, 'temporal-reasoning': 0, 'single-session-user': 0, 'single-session-assistant': 0, 'single-session-preference': 0}
- CON: {'multi-session': 1, 'knowledge-update': 0, 'temporal-reasoning': 0, 'single-session-user': 0, 'single-session-assistant': 0, 'single-session-preference': 1}
- COMB: {'multi-session': 0, 'knowledge-update': 0, 'temporal-reasoning': 0, 'single-session-user': 0, 'single-session-assistant': 0, 'single-session-preference': 0}
