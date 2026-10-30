# EVREC table — s04 phase 1 screen (debug8, 0 API calls)

| arch | EVREC | mean recall@k | tag | proxies | note |
|---|---:|---:|---|---|---|
| A05 | 0.875 | 1.0 | EVREC | — | BM25 baseline |
| A06 | 0.500 | 0.625 | EVREC | dense=hash256 | hash256 dense stand-in |
| A07 | 0.750 | 0.8125 | EVREC | dense=hash256 | hash256 hybrid stand-in (old baseline) |
| A08 | 0.750 | 0.875 | EVREC | dense=hash256, rerank=overlap | hash256 + overlap rerank |
| A22 | 0.375 | 0.25 | EVREC-degraded | — | graph walk; FakeLLM extracts → EVREC-degraded, not comparable |
| A47 | 1.000 | 0.875 | EVREC | — | real dense (bge-small) |
| A48 | 0.875 | 0.75 | EVREC | — | A72 + MiniLM cross-encoder |
| A49 | 0.875 | 1.0 | EVREC | — | A72 + chrono + dates |
| A50 | 0.875 | 0.9166666666666666 | EVREC | — | A72 + MMR |
| A51 | 0.875 | 1.0 | EVREC-degraded | — | A72 + compact (rule fallback → degraded) |
| A72 | 0.875 | 1.0 | EVREC | — | real hybrid = new baseline |

EVREC = evidence recall at context (not accuracy). Never put these numbers in an accuracy column.
n=8 debug8; no ranking claims.
