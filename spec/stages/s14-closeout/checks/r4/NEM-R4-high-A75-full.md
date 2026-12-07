# NEM R4-high A75 union61 — Day 6 burn

Same CUR prompt and A75-M method pack as R4-low; `reasoning.max_tokens=3000` (low used 800). Harness fix: `max_tokens = READER_MAX_TOKENS + reasoning_max_tokens` so the completion budget is not eaten entirely by reasoning.

## Result (paired)

| cell | correct |
|------|---------|
| reasoning off | 32/61 |
| R4-low (800) | 37/61 |
| R4-high (3000) | **40/61** |

- High vs off: net **+8** (see run predictions for discordant pairs).
- High vs low: net **+3**.
- Floor(n)=0.082·61≈5.0 — high−off exceeds floor; high−low does not.
- Run: `results/lme/S14-NEM-CURr4high__union61_A75_r4high__rep1/20261205_111402` (resumed after first infra_error on the length trap).

## Reading

More reasoning helps beyond low on this diagnostic set (+3), but the step from low→high is inside the noise floor. Prefer freezing **R4-low** for Phase 6 unless a fresh_v2 cell later justifies high (cost/latency higher; completion budget 4200 vs 2000).
