# Distractor test, reader NEM, CUR, fresh_v2_noise40 +30k-matched (s14_distractor_report.py)

A = oracle + nearest non-gold (ranked retrieval). B = oracle + random sessions, per-qid `added_chars` matched to A.
net = A_correct − B_correct (paired). Positive ⇒ hard negatives hurt more than length-matched random.

| scope | n | ranked correct | random correct | W/L | net | p | floor | mean tokens_in A/B |
|---|---|---|---|---|---|---|---|---|
| S | 20 | 14 | 14 | 0/0 | +0 | 1.0 | 1.64 | 42561.8/44196.9 |
| M | 15 | 7 | 5 | 2/0 | +2 | 0.5 | 1.23 | 43555.2/43915.9 |
| primary39 | 35 | 21 | 19 | 2/0 | +2 | 0.5 | 2.87 | 42988/44077 |
| sensitivity40 | 35 | 21 | 19 | 2/0 | +2 | 0.5 | 2.87 | 42988/44077 |

Primary |net|=2 on n=35. Under the post-freeze rule (treat ≤3/35 or ≤5/61 as noise; replicate swings were ±3/35), this cell is **noise / inconclusive**.
