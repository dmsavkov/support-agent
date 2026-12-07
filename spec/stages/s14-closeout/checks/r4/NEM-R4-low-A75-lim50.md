# NEM R4-low A75 union61 lim50 — Day 3 remainder

## Why lim50
Full 61-qid R4-low estimate was 122; Day 3 remaining was 113. Ran `--limit 50` (~100 calls).

## Result (paired vs method baseline on same qids)
| cell | correct |
|------|---------|
| reasoning off (subset) | 28/50 |
| R4-low lim50 | 33/50 |

- Net **+5** (gain 9, loss 4); mean reasoning_tokens=548.1; nonzero 50/50
- Run: `results/lme/S14-NEM-CURr4low50__union61_A75_r4low50__rep1/20261202_210434`
- Gains: 2788b940, gpt4_65aabe59, 71017276, 6456829e_abs, 982b5123, gpt4_88806d6e, e4e14d04, gpt4_fe651585_abs, 10e09553
- Losses: 06878be2, 67e0d0f2, eace081b, gpt4_21adecb5

## Reading with hard30 R4 (+5)
Hard30 oracle showed clear R4-low gain; this lim50 cell is aligned on the denser union61 slice. Still diagnostic; Day 4+ can finish the remaining 11 qids or full replicate if budget allows.
