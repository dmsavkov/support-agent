> **INVALID absolute scores (this pre-fix curve)** — packs used unpadded `s{i}` (empty gold bodies). See `packbug-sid-padding.md`.  
> **Fixed-pack slim controls:** see `p2-controls-fixed.md` (dose0≈gold-only gate **PASS**; cite fixed gold_fill / dose0 / dose10 only). Full rebuilt dose2/5/20 + hard curve not re-run.

# Phase 2 — distraction dose curve (NEM, union61 M)

Gold-first packs. CUR × 2 reps. Scorer: `scripts/s16_p2_score.py`. Bootstrap B=10000, seed 20261211, 90% CI. Noise **≤5/61**.

## Pack builder note

v1 packs capped fillers at method session count (~5), so dose5/10/20 were identical. Fixed (`k=64`); collapsed cells re-run as tag **`p2b`**. dose0 / dose2 / dose0_hard keep v1 scores (session structure valid). Final curve uses p2b for dose≥5 and hard10.

## Curve (mean of 2 reps)

| n_fillers | kind | rep1 | rep2 | mean | mean tokens_in |
|----------:|------|-----:|-----:|-----:|---------------:|
| 0 | random | 31 | 31 | **31.0** | 5826 |
| 2 | random | 32 | 31 | **31.5** | 9616 |
| 5 | random (p2b) | 29 | 31 | **30.0** | 15082 |
| 10 | random (p2b) | 30 | 30 | **30.0** | 24884 |
| 20 | random (p2b) | 29 | 30 | **29.5** | 43589 |
| 0 | hard | 32 | 33 | **32.5** | 5826 |
| 10 | hard (p2b) | 30 | 30 | **30.0** | 24853 |

Baselines: CUR A72 **35/61**; CUR A75 gold-only **45/61**.

## Drops

| step | Δ (rows) |
|------|---------:|
| 0 → 2 | −0.5 |
| 0 → 20 | +1.5 |
| 2 → 5 | +1.5 |
| 5 → 10 | 0.0 |
| 10 → 20 | +0.5 |

No step ≥ 3/61. dose2 − dose20 = +2.0, 90% CI [−0.5, 5.0] (includes 0).

## Verdicts (pre-registered rules)

### C4 — gradual distraction fade → **not supported**

dose2 (31.5) is already within 5/61 of dose20 (29.5) and of A72 (35). The curve is flat: total 0→20 drop is only 1.5 rows. Adding the first distractors does not create a measured gradual fade; accuracy is already near the method floor before fillers accumulate.

### C2 — structure leak / dose≥10 ≈ method → **reinforced**

dose10 mean **30** is within 5 of A72 **35** (Δ = −5.0, CI includes 0). dose20 **29.5** is −5.5 (just past the band; CI still includes 0). Neither dose≥10 stays near gold-only 45. Method packing, not gold-only structure, is the usable ceiling.

### Hard vs random at 10

hard10 mean **30.0** = random10 **30.0** (Δ 0, CI [−3.0, 2.5]). Prediction “hard ≤ random” holds as equality; no extra hard-negative hurt beyond noise.

## Claim impact (proposal only)

- Strengthen C2 (structure leak): gold-first + many fillers does not recover gold-only 45; lands at method level.
- Weaken / do not promote C4: no gradual distraction fade on this set — the drop is too small to separate from noise.
- Do not rewrite `docs/audit/paper-core.md` from this check.

## Next

Phase 3 FREE-COT / TEMP mechanism (budget rolls at UTC midnight; today spent ~978/1000).
