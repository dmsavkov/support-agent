# s13 m_union61_a82 summary (n=61, ALL-gold answerable n=39, selection-clean n=0)

| arm | board | correct | wrong | OVER-ABS | ASM | _abs ok | OVER-ANS | med len/gold | parse_fail | trunc | >3x gold |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| CUR-RERUN | allgold | 25/39 | 14 | 6 | 0 | 0/0 | 0 | 1.00 | 0 | 0 | 8 |
| CUR-RERUN | allgold_clean | 0/0 | 0 | 0 | 0 | 0/0 | 0 | - | 0 | 0 | 0 |
| CUR-RERUN | all40 | 34/61 | 27 | 14 | 12 | 8/9 | 1 | 1.00 | 0 | 0 | 12 |
| TEMP | allgold | 29/39 | 10 | 5 | 0 | 0/0 | 0 | 2.23 | 0 | 0 | 17 |
| TEMP | allgold_clean | 0/0 | 0 | 0 | 0 | 0/0 | 0 | - | 0 | 0 | 0 |
| TEMP | all40 | 38/61 | 23 | 10 | 12 | 8/9 | 2 | 1.87 | 0 | 0 | 22 |

| arm | ALL-gold W/L (net) | sign p | clean W/L (net) | all-n W/L (net) | guard | inputs |
|---|---|---:|---|---|---|---|
| TEMP | 4/0 (+4) | 0.125 | 0/0 (+0) | 4/0 (+4) | ok | ok |

Winner: `{'winner': 'TEMP', 'status': 'WIN', 'ranked': ['TEMP'], 'clean_claim_ok': False}`

Per-type net delta (ALL-gold):
- TEMP: {'multi-session': 0, 'knowledge-update': 0, 'single-session-user': 0, 'temporal-reasoning': 4, 'single-session-assistant': 0, 'single-session-preference': 0}
