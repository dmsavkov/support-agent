# s13 val40 summary (n=40, ALL-gold answerable n=30, selection-clean n=22)

| arm | board | correct | wrong | OVER-ABS | ASM | _abs ok | OVER-ANS | med len/gold | parse_fail | trunc | >3x gold |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| CUR-RERUN | allgold | 22/30 | 8 | 1 | 0 | 0/0 | 0 | 1.00 | 0 | 0 | 5 |
| CUR-RERUN | allgold_clean | 15/22 | 7 | 1 | 0 | 0/0 | 0 | 1.00 | 0 | 0 | 3 |
| CUR-RERUN | all40 | 30/40 | 10 | 2 | 2 | 8/8 | 0 | 1.00 | 0 | 0 | 6 |
| TEMP | allgold | 26/30 | 4 | 0 | 0 | 0/0 | 0 | 2.46 | 0 | 0 | 13 |
| TEMP | allgold_clean | 18/22 | 4 | 0 | 0 | 0/0 | 0 | 2.39 | 0 | 0 | 10 |
| TEMP | all40 | 34/40 | 6 | 1 | 2 | 8/8 | 1 | 2.59 | 0 | 0 | 15 |
| SCRATCH-SOFT | allgold | 23/30 | 7 | 0 | 0 | 0/0 | 0 | 5.59 | 0 | 0 | 18 |
| SCRATCH-SOFT | allgold_clean | 16/22 | 6 | 0 | 0 | 0/0 | 0 | 5.59 | 0 | 0 | 14 |
| SCRATCH-SOFT | all40 | 31/40 | 9 | 1 | 2 | 8/8 | 1 | 7.09 | 0 | 0 | 20 |
| REASON-CUE | allgold | 23/30 | 7 | 0 | 0 | 0/0 | 0 | 1.04 | 0 | 1 | 10 |
| REASON-CUE | allgold_clean | 16/22 | 6 | 0 | 0 | 0/0 | 0 | 1.00 | 0 | 1 | 7 |
| REASON-CUE | all40 | 31/40 | 9 | 1 | 2 | 8/8 | 1 | 1.19 | 0 | 1 | 12 |
| CON | allgold | 24/30 | 6 | 0 | 0 | 0/0 | 0 | 2.12 | 0 | 0 | 13 |
| CON | allgold_clean | 16/22 | 6 | 0 | 0 | 0/0 | 0 | 2.08 | 0 | 0 | 10 |
| CON | all40 | 32/40 | 8 | 1 | 2 | 8/8 | 1 | 2.30 | 0 | 0 | 15 |
| COMB | allgold | 22/30 | 8 | 2 | 0 | 0/0 | 0 | 2.50 | 0 | 0 | 14 |
| COMB | allgold_clean | 17/22 | 5 | 0 | 0 | 0/0 | 0 | 2.30 | 0 | 0 | 10 |
| COMB | all40 | 30/40 | 10 | 3 | 2 | 8/8 | 1 | 4.04 | 0 | 0 | 16 |

| arm | ALL-gold W/L (net) | sign p | clean W/L (net) | all-n W/L (net) | guard | inputs |
|---|---|---:|---|---|---|---|
| TEMP | 4/0 (+4) | 0.125 | 3/0 (+3) | 4/0 (+4) | ok | ok |
| SCRATCH-SOFT | 2/1 (+1) | 1.000 | 2/1 (+1) | 2/1 (+1) | ok | ok |
| REASON-CUE | 2/1 (+1) | 1.000 | 2/1 (+1) | 2/1 (+1) | ok | COMPROMISED |
| CON | 3/1 (+2) | 0.625 | 2/1 (+1) | 3/1 (+2) | ok | ok |
| COMB | 2/2 (+0) | 1.000 | 2/0 (+2) | 2/2 (+0) | ok | ok |

Winner: `{'winner': 'TEMP', 'status': 'WIN', 'ranked': ['TEMP', 'CON', 'SCRATCH-SOFT', 'REASON-CUE', 'COMB'], 'clean_claim_ok': True}`

Per-type net delta (ALL-gold):
- TEMP: {'single-session-preference': 1, 'knowledge-update': 2, 'multi-session': 1, 'temporal-reasoning': 0, 'single-session-user': 0, 'single-session-assistant': 0}
- SCRATCH-SOFT: {'single-session-preference': 1, 'knowledge-update': -1, 'multi-session': 1, 'temporal-reasoning': 0, 'single-session-user': 0, 'single-session-assistant': 0}
- REASON-CUE: {'single-session-preference': 1, 'knowledge-update': -1, 'multi-session': 1, 'temporal-reasoning': 0, 'single-session-user': 0, 'single-session-assistant': 0}
- CON: {'single-session-preference': 1, 'knowledge-update': 0, 'multi-session': 1, 'temporal-reasoning': 0, 'single-session-user': 0, 'single-session-assistant': 0}
- COMB: {'single-session-preference': 1, 'knowledge-update': -1, 'multi-session': 0, 'temporal-reasoning': 0, 'single-session-user': 0, 'single-session-assistant': 0}
