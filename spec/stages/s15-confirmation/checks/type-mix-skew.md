# Type-mix skew check (s15 addendum, 0 LLM calls)

**Conclusion:** no winner flips; noise-threshold crossings: TEMP−CUR ERN M A72 (noise_threshold_cross); TEMP−CUR ERN M A75 (noise_threshold_cross); gold_fill−A72 CUR NEM (s15 B2) (noise_threshold_cross).

Natural mix from `data/longmemeval_s_cleaned.json` (sha256 matches s05 `d6f21ea9…`, n=500, `_abs`=30). Reweight = Σ_t (acc_B,t − acc_A,t) × natural_share_t. Paired bootstrap within type, B=5000, 90% CI. Noise threshold: 3/35 for n≤40 else 5/61 (as a fraction).

## Table 1 — type mix vs natural (TVD)

| set | n | `_abs` | knowledge-update | multi-session | single-session-assistant | single-session-preference | single-session-user | temporal-reasoning | TVD vs natural |
|-----|--:|------:|-----:|-----:|-----:|-----:|-----:|-----:|---------------:|
| natural (full S) | 500 | 30 | 78 (15.6%) | 133 (26.6%) | 56 (11.2%) | 30 (6.0%) | 70 (14.0%) | 133 (26.6%) | 0.000 |
| fresh_v1 | 40 | 4 | 6 (15.0%) | 10 (25.0%) | 5 (12.5%) | 3 (7.5%) | 6 (15.0%) | 10 (25.0%) | 0.038 |
| fresh_v2 | 70 | 5 | 11 (15.7%) | 17 (24.3%) | 8 (11.4%) | 4 (5.7%) | 11 (15.7%) | 19 (27.1%) | 0.026 |
| union61 | 61 | 9 | 12 (19.7%) | 18 (29.5%) | 3 (4.9%) | 4 (6.6%) | 8 (13.1%) | 16 (26.2%) | 0.075 |

TVD = ½ Σ |share_set − share_natural| over the six LongMemEval types.

## Table 2 — raw vs reweighted differences

| pair | set | n | raw | reweighted | 90% CI | noise thr | flags |
|------|-----|--:|----:|-----------:|--------|----------:|-------|
| TEMP−CUR | fresh_v1 | 40 | +2.5 pp | +2.0 pp | [-5.6 pp, +10.0 pp] | ±8.6 pp | unstable_type_n<single-session-preference:3 |
| TEMP−CUR (rep2) | fresh_v1 | 40 | -2.5 pp | -2.7 pp | [-12.0 pp, +7.0 pp] | ±8.6 pp | unstable_type_n<single-session-preference:3 |
| SCRATCH−CUR | fresh_v1 | 40 | +5.0 pp | +4.7 pp | [-3.0 pp, +12.3 pp] | ±8.6 pp | unstable_type_n<single-session-preference:3 |
| WORDS−CUR | fresh_v1 | 40 | +5.0 pp | +3.9 pp | [-6.4 pp, +14.4 pp] | ±8.6 pp | unstable_type_n<single-session-preference:3 |
| TEMP−CUR NEM S A72 | fresh_v2 | 35 | +8.6 pp | +8.0 pp | [-2.0 pp, +17.3 pp] | ±8.6 pp | unstable_type_n<single-session-assistant:4,single-session-preference:2, fresh_v2_abs_n=5 |
| TEMP−CUR ERN S A72 | fresh_v2 | 35 | +14.3 pp | +13.6 pp | [+3.9 pp, +24.2 pp] | ±8.6 pp | unstable_type_n<single-session-assistant:4,single-session-preference:2, fresh_v2_abs_n=5 |
| TEMP−CUR NEM M A72 | fresh_v2 | 35 | +11.4 pp | +11.6 pp | [+4.0 pp, +19.9 pp] | ±8.6 pp | unstable_type_n<single-session-assistant:4,single-session-preference:2, fresh_v2_abs_n=5 |
| TEMP−CUR ERN M A72 | fresh_v2 | 35 | +8.6 pp | +8.9 pp | [+3.0 pp, +14.8 pp] | ±8.6 pp | noise_threshold_cross, unstable_type_n<single-session-assistant:4,single-session-preference:2, fresh_v2_abs_n=5 |
| TEMP−CUR NEM M A75 | fresh_v2 | 35 | +15.7 pp | +15.7 pp | [+6.9 pp, +24.9 pp] | ±8.6 pp | unstable_type_n<single-session-assistant:4,single-session-preference:2, fresh_v2_abs_n=5 |
| TEMP−CUR ERN M A75 | fresh_v2 | 35 | +8.6 pp | +8.6 pp | [+0.9 pp, +16.8 pp] | ±8.6 pp | noise_threshold_cross, unstable_type_n<single-session-assistant:4,single-session-preference:2, fresh_v2_abs_n=5 |
| ERN−NEM CUR S A72 | fresh_v2 | 35 | +5.7 pp | +6.4 pp | [-5.5 pp, +18.0 pp] | ±8.6 pp | unstable_type_n<single-session-assistant:4,single-session-preference:2, fresh_v2_abs_n=5 |
| ERN−NEM CUR M A72 | fresh_v2 | 35 | +14.3 pp | +13.5 pp | [+5.3 pp, +21.8 pp] | ±8.6 pp | unstable_type_n<single-session-assistant:4,single-session-preference:2, fresh_v2_abs_n=5 |
| ERN−NEM CUR M A75 | fresh_v2 | 35 | +17.1 pp | +16.5 pp | [+5.3 pp, +28.3 pp] | ±8.6 pp | unstable_type_n<single-session-assistant:4,single-session-preference:2, fresh_v2_abs_n=5 |
| A75−A72 CUR NEM (M) | fresh_v2 | 35 | +0.0 pp | +0.0 pp | [-5.9 pp, +6.0 pp] | ±8.6 pp | unstable_type_n<single-session-assistant:4,single-session-preference:2, fresh_v2_abs_n=5 |
| A75−A72 CUR ERN (M) | fresh_v2 | 35 | +2.9 pp | +3.0 pp | [-5.9 pp, +11.9 pp] | ±8.6 pp | unstable_type_n<single-session-assistant:4,single-session-preference:2, fresh_v2_abs_n=5 |
| TEMP−CUR NEM A72 (s15 B3) | union61 | 61 | +2.5 pp | +2.8 pp | [-3.4 pp, +9.1 pp] | ±8.2 pp | unstable_type_n<single-session-assistant:3,single-session-preference:4 |
| SCRATCH−CUR NEM A72 (s15 B3) | union61 | 61 | +3.3 pp | +3.6 pp | [-2.2 pp, +9.7 pp] | ±8.2 pp | unstable_type_n<single-session-assistant:3,single-session-preference:4 |
| WORDS−CUR NEM A72 (s15 B3) | union61 | 61 | -2.5 pp | -2.3 pp | [-6.1 pp, +1.3 pp] | ±8.2 pp | unstable_type_n<single-session-assistant:3,single-session-preference:4 |
| TEMP−CUR NEM A75 | union61 | 61 | +3.3 pp | +2.9 pp | [-5.3 pp, +10.7 pp] | ±8.2 pp | unstable_type_n<single-session-assistant:3,single-session-preference:4 |
| ERN−NEM CUR A72 | union61 | 61 | +4.9 pp | +4.8 pp | [-2.4 pp, +12.2 pp] | ±8.2 pp | unstable_type_n<single-session-assistant:3,single-session-preference:4 |
| ERN−NEM CUR A75 | union61 | 61 | +8.2 pp | +7.0 pp | [-0.9 pp, +15.2 pp] | ±8.2 pp | unstable_type_n<single-session-assistant:3,single-session-preference:4 |
| A75−A72 CUR NEM | union61 | 61 | -4.9 pp | -3.9 pp | [-9.8 pp, +2.0 pp] | ±8.2 pp | unstable_type_n<single-session-assistant:3,single-session-preference:4 |
| A75−A72 CUR ERN | union61 | 61 | -1.6 pp | -1.6 pp | [-7.1 pp, +3.2 pp] | ±8.2 pp | unstable_type_n<single-session-assistant:3,single-session-preference:4 |
| gold_fill−A72 CUR NEM (s15 B2) | union61 | 61 | -5.7 pp | -9.5 pp | [-20.7 pp, +1.9 pp] | ±8.2 pp | noise_threshold_cross, unstable_type_n<single-session-assistant:3,single-session-preference:4 |
| TEMP−CUR gold_fill NEM (s15 B2) | union61 | 61 | +4.9 pp | +4.4 pp | [+0.7 pp, +8.5 pp] | ±8.2 pp | unstable_type_n<single-session-assistant:3,single-session-preference:4 |
| gold_only−A72 CUR NEM | union61 | 61 | +16.4 pp | +16.1 pp | [+8.1 pp, +24.0 pp] | ±8.2 pp | unstable_type_n<single-session-assistant:3,single-session-preference:4 |
| gold_only−A75 CUR NEM | union61 | 61 | +21.3 pp | +20.0 pp | [+12.6 pp, +27.4 pp] | ±8.2 pp | unstable_type_n<single-session-assistant:3,single-session-preference:4 |
| gold_only−A72 CUR ERN | union61 | 61 | +16.4 pp | +15.6 pp | [+7.6 pp, +24.2 pp] | ±8.2 pp | unstable_type_n<single-session-assistant:3,single-session-preference:4 |

## Proposed closeout limitation wording (list only; not applied)

- Add limitation: every method headline on fresh_v1 / fresh_v2 / union61 uses a **non-natural type mix** (TVD 0.038 / 0.026 / 0.075 vs full S). Report raw and type-reweighted deltas when the claim is about overall accuracy.
- Note `_abs` share is elevated on these sets vs natural (4/40, 5/70, 9/61 vs 30/500); **fresh_v2 `_abs` n=5 is always unstable** for abstention-weighted claims.
- Preference and assistant cells are thin on all three sets (often n<5) → per-type shares for those types are **unstable weights** under reweighting.
- After reweighting: **no winner flips**. Three **noise-threshold crossings** (same sign, magnitude only):
  - TEMP−CUR ERN M A72 / M A75 — raw exactly at 3/35; reweighted just above. Do not treat the “above noise” call as robust to mix.
  - gold_fill−A72 CUR NEM — raw −5.7 pp (inside ≤5/61); reweighted −9.5 pp (past noise). Strengthens the structure-leak reading of gold_fill, does not reverse it.
- Do **not** treat a selected-set accuracy gap as LongMemEval-population accuracy without the reweighted check (or a naturally stratified confirmation set).

JSON: `type-mix-skew.json`.
