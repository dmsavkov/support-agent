# s13 fresh40 summary (n=40, ALL-gold answerable n=40, selection-clean n=40)

| arm | board | correct | wrong | OVER-ABS | ASM | _abs ok | OVER-ANS | med len/gold | parse_fail | trunc | >3x gold |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| CUR-RERUN | allgold | 36/40 | 4 | 0 | 0 | 0/0 | 0 | 1.00 | 0 | 0 | 8 |
| CUR-RERUN | allgold_clean | 36/40 | 4 | 0 | 0 | 0/0 | 0 | 1.00 | 0 | 0 | 8 |
| CUR-RERUN | all40 | 36/40 | 4 | 0 | 0 | 0/0 | 0 | 1.00 | 0 | 0 | 8 |
| TEMP | allgold | 39/40 | 1 | 0 | 0 | 0/0 | 0 | 2.38 | 0 | 0 | 17 |
| TEMP | allgold_clean | 39/40 | 1 | 0 | 0 | 0/0 | 0 | 2.38 | 0 | 0 | 17 |
| TEMP | all40 | 39/40 | 1 | 0 | 0 | 0/0 | 0 | 2.38 | 0 | 0 | 17 |

| arm | ALL-gold W/L (net) | sign p | clean W/L (net) | all-n W/L (net) | guard | inputs |
|---|---|---:|---|---|---|---|
| TEMP | 3/0 (+3) | 0.250 | 3/0 (+3) | 3/0 (+3) | ok | ok |

Winner: `{'winner': 'TEMP', 'status': 'WIN', 'ranked': ['TEMP'], 'clean_claim_ok': True}`

Per-type net delta (ALL-gold):
- TEMP: {'multi-session': 3, 'knowledge-update': 0, 'single-session-preference': 0, 'temporal-reasoning': 0, 'single-session-assistant': 0, 'single-session-user': 0}
