# Packbug controls — fixed packs (CUR)

**dose0 ≈ gold-only gate: PASS** (Δ=-1.0, need |Δ|≤5).

| Cell | correct | mean | mean tok_in |
|------|--------:|-----:|------------:|
| gold-only A75 | [45] | 45 | 9300.8 |
| gold_fill FIXED | [40, 42] | 41.0 | 13398.3 |
| dose0 FIXED | [44, 44] | 44.0 | 7417.7 |
| dose10 FIXED | [40, 41] | 40.5 | 26299.6 |
| dose0 buggy (old) | [31, 31] | 31.0 | — |

## Deltas vs gold-only
- gold_fill − gold: -4.0 CI90=[-8.5, 0.5]
- dose0 − gold: -1.0 CI90=[-5.0, 3.0] within_noise=True
- dose10 − gold: -4.5 CI90=[-10.0, 0.5]
- dose10 − dose0: -3.5 CI90=[-8.0, 1.0]

Prior INVALID banners on absolute dose/gold_fill may be lifted for these fixed cells.
