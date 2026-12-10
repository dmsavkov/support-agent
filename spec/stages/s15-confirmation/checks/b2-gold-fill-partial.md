# Phase B2 — gold + random fillers (partial; NEM only)

Pack: `S15-PACK-A72-M__union61_A72_gold_fill` — gold sessions + random non-gold from the same haystack to match **A72 method session count**; gold positions shuffled with seed `hash(qid) ^ 20261211`.

**ERN:** halted (see `ern-halt.md`).

## NEM results so far

| arm | pack | rep | correct/n | real_calls |
|-----|------|----:|----------:|-----------:|
| CUR | gold_fill | 1 | 32/61 | 98 |
| CUR | gold_fill | 2 | 31/61 | 96 |
| TEMP | gold_fill | 1 | 34/61 | 102 |
| TEMP | gold_fill | 2 | *(in flight)* | |

CUR mean ≈ **31.5/61**. TEMP rep1 **34/61**.

## Baselines (existing, for ceiling)

| arm | pack | correct/n |
|-----|------|----------:|
| CUR | A72 method | 35/61 (`S14-NEM-CUR__union61_A72__rep1`) |
| CUR | A75 gold-only | 45/61 (`S14-NEM-CURgold__union61_A75_gold__rep1`) |
| TEMP | A75 | 34/61 (`S14-NEM-TEMP__union61_A75_temp__rep1`) |

Interim read: gold_fill CUR (~31.5) is near A72 CUR (35), well below gold-only (45). Most of the gold-only “ceiling” looks like **structure leakage**, not retrieval perfection. Finalize after TEMP rep2 + per-type tables.
