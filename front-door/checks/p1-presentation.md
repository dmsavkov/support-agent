> **INVALID absolute scores** — packs used unpadded `s{i}` (empty gold bodies). See `packbug-sid-padding.md`. Rebuild done; **re-run readers before citing.** Chrono-reorder (0 empties) still usable.

# Phase 1 — presentation factorial (NEM, union61 M)

Scorer: `scripts/s16_p1_score.py`. Bootstrap: question-clustered, B=10000, seed 20261211, 90% CI. Primary score is the mean of 2 reps per question (replicates do not multiply n). Noise floor **≤5/61**.

**C3 rule (pre-registered):** supported if any primary position contrast has CI excluding 0 **and** |Δ| > 5/61. Not supported if all such contrasts are within noise.

## Verdict

**C3 not supported.** Every primary position contrast is inside the 5/61 floor, and every 90% CI includes 0.

**fresh_v2 gate:** skip. Method chrono − normal does not support C3 (CUR Δ = −3.0; TEMP Δ = +1.0).

**Claim impact (proposal only):** weaken C3 (order/position is not a lever on this set). C1 then rests more on reading / mechanism (C5–C7). Do not rewrite `docs/audit/paper-core.md` from this check.

Prediction that gold-first and chrono beat shuffled/last by >5/61 is **not met**. Last-random CUR (32.0) is the factorial high, not gold-first.

## Cell scores (correct / 61)

| cell | rep1 | rep2 | mean | mean tokens_in | mean tokens_out | real_calls |
|------|-----:|-----:|-----:|---------------:|----------------:|-----------:|
| CUR first random | 30 | 30 | 30.0 | 11656 | 24.4 | 193 |
| CUR chrono random | 30 | 32 | 31.0 | 11656 | 29.8 | 197 |
| CUR last random | 32 | 32 | 32.0 | 11656 | 31.5 | 201 |
| CUR shuffled random | 31 | 30 | 30.5 | 11656 | 29.7 | 194 |
| CUR first hard | 29 | 29 | 29.0 | 11667 | 29.4 | 196 |
| CUR chrono hard | 29 | 30 | 29.5 | 11667 | 43.0 | 198 |
| CUR last hard | 30 | 29 | 29.5 | 11667 | 38.6 | 199 |
| CUR shuffled hard | 27 | 28 | 27.5 | 11667 | 33.2 | 190 |
| TEMP first random | 35 | 34 | 34.5 | 11701 | 135.4 | 197 |
| TEMP chrono random | 32 | 31 | 31.5 | 11701 | 140.8 | 201 |
| CUR A72 chrono | 32 | 32 | 32.0 | 14489 | 40.9 | 204 |
| TEMP A72 chrono | 36 | 39 | 37.5 | 14534 | 169.1 | 217 |

Baselines reused: CUR A72 normal **35/61** (1 rep, `S14-NEM-CUR__union61_A72__rep1`). TEMP A72 normal **35 and 38**, mean **36.5** (`S14-NEM-TEMPb3__union61_A72`).

## Primary position contrasts (treatment − base, rows)

| contrast | Δ | 90% CI | CI excludes 0 | \|Δ\| > 5 | C3 hit |
|----------|--:|--------|:-------------:|:---------:|:------:|
| CUR first_random − shuffled_random | −0.5 | [−4.5, 3.5] | no | no | no |
| CUR chrono_random − shuffled_random | +0.5 | [−1.5, 3.0] | no | no | no |
| CUR first_random − last_random | −2.0 | [−6.0, 2.0] | no | no | no |
| CUR chrono_random − last_random | −1.0 | [−3.0, 1.0] | no | no | no |
| CUR first_hard − shuffled_hard | +1.5 | [−1.5, 4.5] | no | no | no |
| CUR chrono_hard − shuffled_hard | +2.0 | [−2.0, 6.0] | no | no | no |
| CUR first_hard − last_hard | −0.5 | [−4.5, 3.0] | no | no | no |
| CUR chrono_hard − last_hard | 0.0 | [−4.0, 4.0] | no | no | no |
| CUR a72_chrono − A72 normal | −3.0 | [−8.0, 2.0] | no | no | no |
| TEMP a72_chrono − A72 TEMP normal | +1.0 | [−2.5, 4.0] | no | no | no |

Largest |Δ| among primary contrasts is 3.0.

## Hard vs random (prediction check, not the C3 gate)

Hard fillers scored lower than random at every CUR position. All |Δ| ≤ 3.0, so the direction matches the prediction and the size stays inside noise.

| contrast | Δ | 90% CI |
|----------|--:|--------|
| CUR first_hard − first_random | −1.0 | [−4.0, 2.0] |
| CUR chrono_hard − chrono_random | −1.5 | [−5.0, 2.0] |
| CUR last_hard − last_random | −2.5 | [−6.5, 1.5] |
| CUR shuffled_hard − shuffled_random | −3.0 | [−6.0, 0.0] |

## TEMP − CUR on the same packs (descriptive)

| contrast | Δ | 90% CI |
|----------|--:|--------|
| TEMP first_random − CUR first_random | +4.5 | [1.5, 7.5] |
| TEMP chrono_random − CUR chrono_random | +0.5 | [−2.0, 3.0] |
| TEMP first_random − TEMP chrono_random | +3.0 | [1.0, 6.0] |

TEMP−CUR on gold-first random is larger than any position contrast, still ≤5/61. CI excludes 0 but the pre-registered size gate is not met. Position effects stay smaller than this prompt gap.

## Type split (descriptive): CUR first_random − shuffled_random

Mean-of-reps correct counts. No type shows a position lift near the floor.

| type | n | first | shuffled | Δ |
|------|--:|------:|---------:|--:|
| multi-session | 18 | 8.0 | 8.5 | −0.5 |
| knowledge-update | 12 | 10.0 | 10.0 | 0.0 |
| temporal-reasoning | 16 | 5.0 | 4.0 | +1.0 |
| single-session-user | 8 | 6.0 | 6.0 | 0.0 |
| single-session-preference | 4 | 0.0 | 1.0 | −1.0 |
| single-session-assistant | 3 | 1.0 | 1.0 | 0.0 |

## Token band

Plan target was ±5% of A72 method median tokens. Built packs matched **session count**, not tokens (`token_budget` in pack manifests). Factorial CUR mean tokens_in ≈ **11656** vs A72 CUR **14489** (~20% shorter). Chrono-reorder arms keep the A72 token mean. Position null is measured on those factorial packs; the practical chrono arm is the token-matched method contrast, and it is also inside noise.

## Next

Phase 2 dose curve. Phase 1 fresh_v2 confirmation is skipped.
