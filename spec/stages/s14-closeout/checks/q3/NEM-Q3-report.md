# NEM Q3 (query rewrite) — Day 3 diagnostic

## Claim (diagnostic)
Does Q3 (token-drop rewrite) improve NEM CUR on A75-M union61 vs the method-pack baseline?

## Runs
- Baseline: `S14-NEM-CUR__union61_A75__rep1/20261202_201506` — pack `S14-PACK-A75-M__union61`
- Q3: `S14-NEM-CUR__union61_A75_q3__rep1/20261202_202406` — pack `S14-PACK-A75-M__union61-sweep3`
- Both set_status=diagnostic; 61 qids paired.

## Result
| cell | correct | real_calls |
|------|---------|------------|
| method baseline | 32/61 | 108 |
| Q3 rewrite | 34/61 | 108 |

- Net: **+2** (gain 5, loss 3)
- Gains: gpt4_65aabe59, gpt4_1e4a8aeb, gpt4_468eb063, 6456829e_abs, 59524333
- Losses: 06878be2, 87f22b4a, gpt4_21adecb5

## Reading
Small net movement on NEM (+2). Not a Tier-1 claim; ERN Q3 reader remains the planned card cell after X1 resume. No promote/kill for ERN from this cell alone.

## Next
ERN Q3 after X1 compose+TEMP ref (Day 4+). Optional: Jeffreys / Wilson if we want a bound; not required for diagnostic.
