# s13 deep_gold_a75 summary (n=12, ALL-gold answerable n=12, selection-clean n=0)

| arm | board | correct | wrong | OVER-ABS | ASM | _abs ok | OVER-ANS | med len/gold | parse_fail | trunc | >3x gold |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| CUR-RERUN | allgold | 3/12 | 9 | 1 | 0 | 0/0 | 0 | 1.00 | 0 | 0 | 2 |
| CUR-RERUN | allgold_clean | 0/0 | 0 | 0 | 0 | 0/0 | 0 | - | 0 | 0 | 0 |
| CUR-RERUN | all40 | 3/12 | 9 | 1 | 0 | 0/0 | 0 | 1.00 | 0 | 0 | 2 |
| TEMP | allgold | 7/12 | 5 | 0 | 0 | 0/0 | 0 | 2.70 | 0 | 0 | 6 |
| TEMP | allgold_clean | 0/0 | 0 | 0 | 0 | 0/0 | 0 | - | 0 | 0 | 0 |
| TEMP | all40 | 7/12 | 5 | 0 | 0 | 0/0 | 0 | 2.70 | 0 | 0 | 6 |
| E2 | allgold | 5/12 | 7 | 1 | 0 | 0/0 | 0 | 1.00 | 0 | 0 | 4 |
| E2 | allgold_clean | 0/0 | 0 | 0 | 0 | 0/0 | 0 | - | 0 | 0 | 0 |
| E2 | all40 | 5/12 | 7 | 1 | 0 | 0/0 | 0 | 1.00 | 0 | 0 | 4 |
| D2 | allgold | 1/12 | 11 | 5 | 0 | 0/0 | 0 | 1.46 | 0 | 0 | 5 |
| D2 | allgold_clean | 0/0 | 0 | 0 | 0 | 0/0 | 0 | - | 0 | 0 | 0 |
| D2 | all40 | 1/12 | 11 | 5 | 0 | 0/0 | 0 | 1.46 | 0 | 0 | 5 |

| arm | ALL-gold W/L (net) | sign p | clean W/L (net) | all-n W/L (net) | guard | inputs |
|---|---|---:|---|---|---|---|
| TEMP | 4/0 (+4) | 0.125 | 0/0 (+0) | 4/0 (+4) | ok | ok |
| E2 | 2/0 (+2) | 0.500 | 0/0 (+0) | 2/0 (+2) | ok | ok |
| D2 | 0/2 (-2) | 0.500 | 0/0 (+0) | 0/2 (-2) | ok | ok |

**Descriptive only: ALL-gold n=12 < 20, no sign-test or winner claim.**

Seen in smoke (prompt inspected on these): ['06878be2', '07741c45', '720133ac']

Winner: `{'winner': 'TEMP', 'status': 'WIN', 'ranked': ['TEMP', 'E2', 'D2'], 'clean_claim_ok': False}`

Per-type net delta (ALL-gold):
- TEMP: {'single-session-preference': 1, 'knowledge-update': 0, 'multi-session': 1, 'temporal-reasoning': 2}
- E2: {'single-session-preference': 0, 'knowledge-update': 1, 'multi-session': 0, 'temporal-reasoning': 1}
- D2: {'single-session-preference': 0, 'knowledge-update': 0, 'multi-session': -1, 'temporal-reasoning': -1}
