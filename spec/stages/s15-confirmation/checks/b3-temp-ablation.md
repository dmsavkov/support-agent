# Phase B3 — TEMP ablation (NEM; ERN halted)

Pack: M A72 on union61 (S A72 N/A — union61 is M). CUR reused: `S14-NEM-CUR__union61_A72__rep1` (35/61). TEMP / SCRATCH / WORDS × 2 reps.

## Overall

| arm | rep1 | rep2 | mean | real_calls r1/r2 | tokens_in (sum) | tokens_out r1/r2 |
|-----|-----:|-----:|-----:|------------------:|----------------:|-----------------:|
| CUR (existing) | 35/61 | — | 35.0 | 106 | 883807 | 1885 |
| TEMP | 35/61 | 38/61 | **36.5** | 109 / 108 | 886552 | 10476 / 9036 |
| SCRATCH | 39/61 | 35/61 | **37.0** | 106 / 106 | 884844 | 7136 / 6997 |
| WORDS | 35/61 | 32/61 | **33.5** | 111 / 111 | 885454 | 2252 / 2185 |

TEMP−CUR mean **+1.5** (≤5/61 → **noise**). SCRATCH−CUR **+2.0** (noise). WORDS−CUR **−1.5** (noise).

## Per type (correct/n)

| type | CUR | TEMP r1/r2 (mean) | SCRATCH r1/r2 (mean) | WORDS r1/r2 (mean) |
|------|----:|------------------:|---------------------:|-------------------:|
| knowledge-update | 10/12 | 9/12, 10/12 (9.5) | 10/12, 9/12 (9.5) | 11/12, 9/12 (10.0) |
| multi-session | 11/18 | 10/18, 11/18 (10.5) | 11/18, 10/18 (10.5) | 10/18, 10/18 (10.0) |
| single-session-assistant | 3/3 | 3/3, 3/3 (3.0) | 3/3, 3/3 (3.0) | 3/3, 3/3 (3.0) |
| single-session-preference | 0/4 | 0/4, 0/4 (0.0) | 0/4, 0/4 (0.0) | 0/4, 0/4 (0.0) |
| single-session-user | 7/8 | 7/8, 7/8 (7.0) | 7/8, 7/8 (7.0) | 7/8, 7/8 (7.0) |
| temporal-reasoning | 4/16 | 6/16, 7/16 (**6.5**) | 8/16, 6/16 (**7.0**) | 4/16, 3/16 (**3.5**) |

TR is the only type with a clear directional move: scratchpad ≥ TEMP ≫ WORDS≈CUR.

## `_abs` correct abstention (over-answer = 9 − correct)

| arm | r1 | r2 | mean correct abstain |
|-----|---:|---:|---------------------:|
| CUR | 8/9 | — | 8.0 |
| TEMP | 7/9 | 8/9 | 7.5 |
| SCRATCH | 8/9 | 7/9 | 7.5 |
| WORDS | 7/9 | 6/9 | 6.5 |

WORDS over-answers slightly more; differences are small.

## Attribution (plan rule: component ≥70% of TEMP net and ≥+1)

TEMP net vs CUR = **+1.5** (noise overall). On the slice that moves (TR): SCRATCH mean +3.0 vs CUR, WORDS −0.5. Scratchpad meets the ≥+1 rule and exceeds 70% of the TEMP TR lift; wording does not.

**Verdict:** gain is **mostly the scratchpad** (list-relevant-records step). TEMP wording alone does not help on union61; full TEMP ≈ scratchpad within noise.
