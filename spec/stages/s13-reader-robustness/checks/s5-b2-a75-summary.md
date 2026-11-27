# s13 m_union61_a75 summary (n=60, ALL-gold answerable n=42, selection-clean n=0)

| arm | board | correct | wrong | OVER-ABS | ASM | _abs ok | OVER-ANS | med len/gold | parse_fail | trunc | >3x gold |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| CUR-RERUN | allgold | 24/42 | 18 | 3 | 0 | 0/0 | 0 | 1.00 | 0 | 0 | 11 |
| CUR-RERUN | allgold_clean | 0/0 | 0 | 0 | 0 | 0/0 | 0 | - | 0 | 0 | 0 |
| CUR-RERUN | all40 | 31/60 | 29 | 6 | 10 | 7/9 | 2 | 1.00 | 0 | 0 | 12 |
| TEMP | allgold | 31/42 | 11 | 1 | 0 | 0/0 | 0 | 2.51 | 0 | 0 | 20 |
| TEMP | allgold_clean | 0/0 | 0 | 0 | 0 | 0/0 | 0 | - | 0 | 0 | 0 |
| TEMP | all40 | 39/60 | 21 | 5 | 10 | 8/9 | 2 | 2.39 | 0 | 0 | 23 |

| arm | ALL-gold W/L (net) | sign p | clean W/L (net) | all-n W/L (net) | guard | inputs |
|---|---|---:|---|---|---|---|
| TEMP | 9/2 (+7) | 0.065 | 0/0 (+0) | 10/2 (+8) | ok | ok |

Winner: `{'winner': 'TEMP', 'status': 'WIN', 'ranked': ['TEMP'], 'clean_claim_ok': False}`

Per-type net delta (ALL-gold):
- TEMP: {'multi-session': 1, 'single-session-preference': 1, 'knowledge-update': 1, 'single-session-user': 0, 'temporal-reasoning': 4, 'single-session-assistant': 0}
