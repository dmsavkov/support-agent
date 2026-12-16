# Phase 2 — distraction dose curve (NEM, union61 M)

Gold-first packs. CUR × 2 reps. Noise floor **≤5/61**.

## Pack builder defect (2026-12-16)

First dose packs capped the filler pool at **method A72 session count (~5)**. Consequence: `dose5_random`, `dose10_random`, and `dose20_random` had **identical** session lists (61/61), and the same for hard-10 vs that plateau. The curve above 2 fillers was invalid.

**Fix:** `scripts/s16_build_presentation_packs.py` `build_dose` now requests filler pool with `k=64`, then takes `fillers[:n_fillers]`. Decision rules unchanged (`plan.md` change-log). Rebuilt packs under new timestamps; re-running collapsed cells as tag **`p2b`**.

| dose | v1 median sessions | v2 (uncapped) median sessions |
|-----:|-------------------:|------------------------------:|
| 0 | 2 | 2 |
| 2 | 4 | 4 |
| 5 | 5 | 7 |
| 10 | 5 | 12 |
| 20 | 5 | 22 |

dose0 / dose2 / dose0_hard from v1 remain valid (session structure unchanged for 0; dose2 nearly identical).

## Scores so far (v1 valid cells + collapsed plateau — do not use ≥5 for C4)

| cell | rep1 | rep2 | mean | mean tokens_in | note |
|------|-----:|-----:|-----:|---------------:|------|
| dose0 random | 31 | 31 | 31.0 | 5826 | valid |
| dose2 random | 32 | 31 | 31.5 | 9616 | valid |
| dose5 random | 29 | 30 | 29.5 | 11656 | **collapsed = method-k** |
| dose10 random | 29 | 30 | 29.5 | 11656 | **collapsed** |
| dose20 random | 29 | 30 | 29.5 | 11656 | **collapsed** |
| dose0 hard | 32 | 33 | 32.5 | 5826 | valid (gold-only) |
| dose10 hard | 30 | 28 | 29.0 | 11667 | **collapsed** |

Baselines: CUR A72 **35/61**; CUR A75 gold-only **45/61**.

## Interim read (not final C4/C2)

On the valid prefix alone: dose0 → dose2 is flat (−0.5, inside noise). The collapsed plateau at ~29.5 sits **within 5/61 of A72 (35)** (−5.5 on the edge). Final C2/C4 labels wait on **`p2b`** uncapped dose5/10/20 (+ hard10) runs.

## Status

`p2b` re-run in progress. Final verdict + bootstrap table lands when those arms finish (`scripts/s16_p2_score.py`).
