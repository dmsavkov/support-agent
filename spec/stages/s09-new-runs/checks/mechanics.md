# Mechanics (P6)

| Arm | Prompt / method slot vs A72 | Role counts (cold est.) | A5 field | Set hash | Cache |
|---|---|---|---|---|---|
| A75 | `k: 10` (was 5) | 30 read + 4 judge | context size = 10 | hard30 `19457d1e27a623c6` | read/judge off |
| A76 | parent A30: `D-DECOMP` + `k: 10` | ~30 query + 30 read + 4 judge | non-empty query rows | hard30 | off |
| A77 | parent A29: `D-HYDE` + `dense_backend: fastembed` | ~30 query + 30 read + 4 judge | non-empty query rows | hard30 | off |
| A78 | parent A31: `D-MULTI` + `dense_backend: fastembed` | ~30 query + 30 read + 4 judge | non-empty query rows | hard30 | off |
| A79 | parent A40: `G-SC` n=3 + `dense_backend: fastembed` | 90 read + 4 judge | 3 samples/row | hard30 | off |
| A80 | `G-VERIFY` second read may abstain | 60 read + 4 judge | verify pass every row | hard30 | off |
| A64-retrieval | rule on A64 rows (verbal&lt;0.4 or RRF&lt;0.55) | 0 read + ≤4 judge | abstain rule fired | hard30 | n/a |
| D6-*-twinB-fb | `route_fallback_threshold` from P3 | 0 LLM | fallback rate &gt; 0 | legal hashes | n/a |

Frozen hashes: hard30 `19457d1e27a623c6`, hard40 `f68974c2a829d3bb`, route-miss9 `4ddc17c4aa2f0dba`.
