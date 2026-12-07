# V6 truncation audit (s14 S1d)

0 LLM calls. Window = 512 tokens (bge-small `max_position_embeddings=512`; fastembed truncates there).

## Rule

- methods V6: large share truncated -> S4 (chunked-unit dense/reranker rerun) is mandatory before any saturation claim.
- Operational threshold used here: flag = share of units > 512 tokens >= 10% OR token-weighted cut-off share >= 10%, in S or M.
- Hybrid arms (A72/A75/A74/A82) also use BM25 over the full text, so truncation affects only the dense half of the RRF fusion.

## Tokenizer

- Embedder: BAAI/bge-small-en-v1.5 (fastembed cache: Qdrant/bge-small-en-v1.5-onnx-Q) (configs/base.yaml + archs A72/A75/A74/A82: `dense_backend: fastembed`).
- Tokenizer file: `cache/models/models--Qdrant--bge-small-en-v1.5-onnx-Q/snapshots/aa8f8b060edb00e03bfdd08813a2949946c8ba55/tokenizer.json` (sha256 `d241a60d5e8f04cc...`), special tokens counted, truncation off.
- Fallback tokenizer used: no. The cross-encoder (MiniLM) is not used by these arms.

## Sample

- S: 60 questions, stratified by type (seed 20261130), types {'knowledge-update': 10, 'multi-session': 17, 'single-session-assistant': 7, 'single-session-preference': 3, 'single-session-user': 7, 'temporal-reasoning': 16}.
- M: 20 questions from `data/bench/m_*.json`, types {'knowledge-update': 4, 'multi-session': 6, 'single-session-assistant': 1, 'single-session-preference': 1, 'single-session-user': 3, 'temporal-reasoning': 5}.
- Neither sample contains held-out ids (asserted, counts only).

## Results

| arm | setting | units | share > 512 | median tok | p90 tok | cut-off share (token-weighted) |
|---|---|---:|---:|---:|---:|---:|
| A72 | S | 2887 | 93.7% | 2222 | 3897 | 78.3% |
| A72 | M | 9492 | 93.4% | 2274 | 3923 | 78.5% |
| A75 | S | 2887 | 93.7% | 2222 | 3897 | 78.3% |
| A75 | M | 9492 | 93.4% | 2274 | 3923 | 78.5% |
| A74 | S | 22281 | 69.8% | 549 | 627 | 9.5% |
| A74 | M | 74304 | 70.5% | 550 | 628 | 9.3% |
| A82 | S | 14534 | 0.7% | 42 | 86 | 12.0% |
| A82 | M | 48126 | 0.6% | 43 | 85 | 9.9% |

## Verdict per arm

| arm | unit | truncation flag | triggered by (S / M) | S4 mandatory before saturation claim |
|---|---|---|---|---|
| A72 | A-SESSION | YES | units_over_share,token_weighted_cut_share / units_over_share,token_weighted_cut_share | YES |
| A75 | A-SESSION | YES | units_over_share,token_weighted_cut_share / units_over_share,token_weighted_cut_share | YES |
| A74 | A-SESSION + 400-word pieces | YES | units_over_share / units_over_share | YES |
| A82 | A-TURN | YES | token_weighted_cut_share / - | YES |

A72 and A75 index identical units (they differ only in k).
