# s13 m_union61 summary (n=61, ALL-gold answerable n=34, selection-clean n=0)

| arm | board | correct | wrong | OVER-ABS | ASM | _abs ok | OVER-ANS | med len/gold | parse_fail | trunc | >3x gold |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| CUR-RERUN | allgold | 22/34 | 12 | 4 | 0 | 0/0 | 0 | 1.00 | 0 | 0 | 10 |
| CUR-RERUN | allgold_clean | 0/0 | 0 | 0 | 0 | 0/0 | 0 | - | 0 | 0 | 0 |
| CUR-RERUN | all40 | 31/61 | 30 | 13 | 17 | 7/9 | 2 | 1.14 | 0 | 0 | 16 |
| TEMP | allgold | 25/34 | 9 | 0 | 0 | 0/0 | 0 | 2.00 | 0 | 0 | 15 |
| TEMP | allgold_clean | 0/0 | 0 | 0 | 0 | 0/0 | 0 | - | 0 | 0 | 0 |
| TEMP | all40 | 33/61 | 28 | 8 | 19 | 7/9 | 3 | 2.29 | 0 | 0 | 23 |

| arm | ALL-gold W/L (net) | sign p | clean W/L (net) | all-n W/L (net) | guard | inputs |
|---|---|---:|---|---|---|---|
| TEMP | 6/3 (+3) | 0.508 | 0/0 (+0) | 7/5 (+2) | ok | ok |

Winner: `{'winner': 'TEMP', 'status': 'WIN', 'ranked': ['TEMP'], 'clean_claim_ok': False}`

Per-type net delta (ALL-gold):
- TEMP: {'multi-session': 0, 'knowledge-update': 0, 'single-session-user': 0, 'temporal-reasoning': 3, 'single-session-assistant': 0}
