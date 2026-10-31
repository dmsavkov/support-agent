# EVREC table — s04 phase 1 screen (debug8, 0 API calls)

## Primary (comparable)

| arch | EVREC | mean recall@k (non-ABS) | tag | proxies | note |
|---|---:|---:|---|---|---|
| A05 | 0.875 | 1.0 | EVREC | — | BM25 baseline |
| A06 | 0.500 | 0.5714285714285714 | EVREC | dense=hash256 | hash256 dense stand-in |
| A07 | 0.750 | 0.7857142857142857 | EVREC | dense=hash256 | hash256 hybrid stand-in (old baseline) |
| A08 | 0.750 | 0.8571428571428571 | EVREC | dense=hash256, rerank=overlap | hash256 + overlap rerank |
| A47 | 1.000 | 1.0 | EVREC | — | real dense (bge-small) |
| A48 | 0.875 | 0.8571428571428571 | EVREC | — | A72 + MiniLM cross-encoder |
| A49 | 0.875 | 1.0 | EVREC | — | A72 + chrono + dates |
| A50 | 0.875 | 0.9047619047619048 | EVREC | — | A72 + MMR |
| A51 | 0.875 | 1.0 | EVREC-degraded | — | A72 + compact (rule fallback → degraded) |
| A72 | 0.875 | 1.0 | EVREC | — | real hybrid = Okapi BM25 + fastembed (bm25s deferred) |

## EVREC-degraded (not for ranking)

| arch | EVREC | mean recall@k (non-ABS) | tag | note |
|---|---:|---:|---|---|
| A22 | 0.375 | 0.2857142857142857 | EVREC-degraded | NOT COMPARABLE — FakeLLM extracts; see degraded section |

EVREC = evidence recall at context (not accuracy). Never put these numbers in an accuracy column.
mean recall@k uses `metrics.recall_mean_non_abs` (ABS excluded).
Sparse half of A72 is in-repo Okapi BM25, not the bm25s package (documented deviation).
n=8 debug8; no ranking claims.
