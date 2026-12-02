# NEM R4-low on hard30 oracle (A72) — Day 3 diagnostic

## Claim
Does `reasoning.max_tokens=800` improve NEM CUR on hard30 oracle vs reasoning-off?

## Runs
- Off (prior): `20261201_121526` under `S14-NEM-CUR__hard30_oracle_A72__rep1`
- On (R4-low): `S14-NEM-CUR__hard30_oracle_A72_r4low__rep1/20261202_204751`
- Pack: `S14-PACK-A72-M__hard30-oracle`; set_status=diagnostic; n=30

## Result
| cell | correct | notes |
|------|---------|-------|
| reasoning off | 19/30 | prior Day 2 cell |
| R4-low (800) | 24/30 | mean reasoning_tokens=555.3; nonzero 30/30 |

- Net: **+5** (gain 7, loss 2)
- Gains: e4e14d04, ef9cf60a, 5d3d2817, a3838d2b, gpt4_a56e767c, gpt4_21adecb5, 71017276
- Losses: eace081b, gpt4_2d58bcd6

## Reading
Movement present; still diagnostic — confirm on larger set before promote. Reasoning was exercised (nonzero tokens). Not a kill for R4; optional larger cell (union61 A75 R4-low) queued if Day 3 budget remains.
