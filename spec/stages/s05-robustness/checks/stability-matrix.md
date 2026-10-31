# Stability matrix (EVREC)

Free signal only. Accuracy columns are reserved; canary/debug numbers are not claims.
Deletion: use mean `recall_at_k` (0.0). Proxy `evidence_recall` inflates on `*_abs` items.
LoCoMo / transfer rows: no Δ vs LongMemEval clean. LoCoMo EVREC is scored-only
(cat-5 skips with empty evidence excluded from the denominator).

| Variant | Split | n | EVREC | Δ vs clean | Notes |
|---|---|---:|---:|---:|---|
| clean_debug8 | clean_debug8 | 8 | 0.875 |  |  |
| clean_smoke3 | clean_smoke3 | 3 | 1.000 |  |  |
| d12_debug8 | d12_debug8 | 8 | 0.875 | +0.000 |  |
| d12_smoke3 | d12_smoke3 | 3 | 1.000 | +0.000 |  |
| date_shift_debug8 | date_shift_debug8 | 4 | 1.000 | +0.125 | kept subset only (4/8); relative-date skips |
| date_shift_smoke3 | date_shift_smoke3 | 2 | 1.000 | +0.000 |  |
| deletion_debug8 | deletion_debug8 | 4 | 0.000 |  | kept subset only (4/8); short-answer drops; matrix uses mean recall_at_k=0.000; proxy evidence_recall=0.25 (may include *_abs polarity) |
| deletion_smoke3 | deletion_smoke3 | 3 | 0.000 |  | matrix uses mean recall_at_k=0.000; proxy evidence_recall=0.0 (may include *_abs polarity) |
| distractors_debug8 | distractors_debug8 | 8 | 0.875 | +0.000 |  |
| distractors_smoke3 | distractors_smoke3 | 3 | 1.000 | +0.000 |  |
| locomo_debug10 | locomo_debug10 | 10 | 0.857 |  | transfer; scored-only EVREC (cat5 skips excluded); n_scored=7 |
| locomo_full | locomo_full | 1982 | 0.870 |  | transfer; scored-only EVREC (cat5 skips excluded); n_scored=1536 |
| locomo_smoke3 | locomo_smoke3 | 3 | 0.333 |  | transfer; scored-only EVREC (cat5 skips excluded); n_scored=3 |
| locomo_val100 | locomo_val100 | 100 | 0.825 |  | transfer; scored-only EVREC (cat5 skips excluded); n_scored=80 |
| m_debug8 | m_debug8 | 8 | 0.875 |  | transfer (LongMemEval-M); Δ vs S clean N/A |
| m_smoke3 | m_smoke3 | 3 | 1.000 |  | transfer (LongMemEval-M); Δ vs S clean N/A |
| noise_debug8 | noise_debug8 | 8 | 0.875 | +0.000 |  |
| noise_smoke3 | noise_smoke3 | 3 | 1.000 | +0.000 |  |
