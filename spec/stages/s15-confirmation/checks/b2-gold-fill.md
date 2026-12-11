# Phase B2 — gold + random fillers (NEM; ERN halted)

Pack: gold sessions + random non-gold from the same haystack, padded to **A72 method session count**; gold positions shuffled with seed `hash(qid) ^ 20261211`.

## Overall

| arm | pack | rep | correct/n | mean | real_calls |
|-----|------|----:|----------:|-----:|-----------:|
| CUR | gold_fill | 1 | 32/61 |  | 98 |
| CUR | gold_fill | 2 | 31/61 |  | 96 |
| TEMP | gold_fill | 1 | 34/61 |  | 102 |
| TEMP | gold_fill | 2 | 35/61 |  | 100 |
| CUR | gold_fill | mean |  | **31.5/61** |  |
| TEMP | gold_fill | mean |  | **34.5/61** |  |

## Baselines

| arm | pack | correct/n |
|-----|------|----------:|
| CUR A72 method | — | 35/61 |
| CUR A75 gold-only | — | 45/61 |
| TEMP A75 | — | 34/61 |

## Per type (mean of 2 reps; correct/n)

| type | CUR r1 | CUR r2 | CUR mean | TEMP r1 | TEMP r2 | TEMP mean |
|------|-------:|-------:|---------:|--------:|--------:|----------:|
| knowledge-update | 9/12 | 9/12 | 9.0/12 | 10/12 | 10/12 | 10.0/12 |
| multi-session | 9/18 | 10/18 | 9.5/18 | 10/18 | 11/18 | 10.5/18 |
| single-session-assistant | 1/3 | 1/3 | 1.0/3 | 1/3 | 1/3 | 1.0/3 |
| single-session-preference | 1/4 | 0/4 | 0.5/4 | 1/4 | 1/4 | 1.0/4 |
| single-session-user | 6/8 | 6/8 | 6.0/8 | 6/8 | 6/8 | 6.0/8 |
| temporal-reasoning | 6/16 | 5/16 | 5.5/16 | 6/16 | 6/16 | 6.0/16 |

## Ceiling verdict (NEM)

- A72 CUR baseline: **35/61**
- gold-only CUR: **45/61** (gain vs A72: **+10**)
- gold_fill CUR mean: **31.5/61** (vs A72: **-3.5**)
- gold_fill TEMP mean: **34.5/61** (vs A72 CUR: **-0.5**; vs gold_fill CUR: **+3.0**)

**Verdict:** Surviving fraction of the gold-only gain (+10 over A72) is **~0**: gold_fill CUR is **−3.5** vs A72 (≤5/61 noise), while gold-only was **+10**. The leaked “few sessions, all relevant” structure was the gold-only ceiling. Real perfect-retrieval upper bound ≈ method A72 / gold_fill, not gold-only 45/61.

ERN arms not run (halted).
