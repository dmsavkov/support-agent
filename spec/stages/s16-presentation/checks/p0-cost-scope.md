# Phase 0 — cost-scope table

Scope: **reader total** usable calls (`real_calls`) and summed `tokens_in` / `tokens_out` per question. Attempts may exceed usable when retries occur; reasoning tokens included when present.

| family | n_runs | mean calls/q | mean tok_in/q | mean tok_out/q | example |
|--------|-------:|-------------:|--------------:|---------------:|---------|
| `S14-ERN-CUR` | 19 | 1.90 | 34205 | 37 | `S14-ERN-CUR__dev_debug8_pack__rep1` |
| `A72B` | 18 | 0.00 | 0 | 0 | `A72B__clean_debug8` |
| `S14-NEM-CUR` | 17 | 1.82 | 37399 | 63 | `S14-NEM-CUR__dev_debug8_pack__rep1` |
| `A72` | 12 | 1.59 | 0 | 0 | `A72` |
| `S13-CUR-RERUN` | 8 | 1.81 | 14071 | 46 | `S13-CUR-RERUN__debug8` |
| `S13-TEMP` | 8 | 1.85 | 14116 | 174 | `S13-TEMP__debug8` |
| `A59` | 6 | 6.16 | 0 | 0 | `A59` |
| `S14-ERN-TEMPp6hl1` | 6 | 1.92 | 18190 | 167 | `S14-ERN-TEMPp6hl1__fresh_v2_m_A72_temp__rep1` |
| `S14-NEM-TEMPp6hl1` | 6 | 1.83 | 18964 | 163 | `S14-NEM-TEMPp6hl1__fresh_v2_m_A72_temp__rep1` |
| `A05` | 4 | 1.28 | 0 | 0 | `A05` |
| `A30` | 4 | 2.19 | 0 | 0 | `A30` |
| `A47` | 4 | 1.57 | 0 | 0 | `A47` |
| `A48` | 4 | 1.57 | 0 | 0 | `A48` |
| `A50` | 4 | 1.78 | 0 | 0 | `A50` |
| `A62` | 4 | 1.57 | 0 | 0 | `A62` |
| `A63` | 4 | 1.57 | 0 | 0 | `A63` |
| `A64` | 4 | 1.57 | 0 | 0 | `A64` |
| `A74` | 4 | 1.57 | 0 | 0 | `A74` |
| `A75` | 4 | 1.57 | 0 | 0 | `A75` |
| `A76` | 4 | 2.02 | 0 | 0 | `A76` |
| `A78` | 4 | 2.65 | 0 | 0 | `A78` |
| `A81` | 4 | 1.57 | 0 | 0 | `A81` |
| `A82` | 4 | 1.57 | 0 | 0 | `A82` |
| `S12-COMB` | 4 | 1.85 | 0 | 0 | `S12-COMB__debug8` |
| `S12-CON` | 4 | 1.90 | 0 | 0 | `S12-CON__debug8` |
| `S12-CUE` | 4 | 1.87 | 0 | 0 | `S12-CUE__debug8` |
| `S12-CUR` | 4 | 0.75 | 0 | 0 | `S12-CUR__debug8` |
| `S14-ERN-TEMP` | 4 | 1.82 | 7491 | 149 | `S14-ERN-TEMP__dev_x30_temp_ref__rep1` |
| `S14-G0-NEM` | 4 | 5.83 | 0 | 0 | `S14-G0-NEM__union61_g0_full30__rep1` |
| `S12-A71` | 3 | 1.27 | 0 | 0 | `S12-A71__debug8` |
| `S12-ENUM` | 3 | 1.99 | 0 | 0 | `S12-ENUM__debug8` |
| `S12-HARD` | 3 | 1.77 | 0 | 0 | `S12-HARD__debug8` |
| `S12-JSON` | 3 | 1.50 | 0 | 0 | `S12-JSON__debug8` |
| `S12-REASON-CUR` | 3 | 1.82 | 0 | 0 | `S12-REASON-CUR__debug8` |
| `S12-TEMP` | 3 | 1.86 | 0 | 0 | `S12-TEMP__debug8` |
| `S13-E2` | 3 | 2.86 | 329 | 98 | `S13-E2__debug8` |
| `S13-REASON-CUE` | 3 | 1.89 | 9411 | 333 | `S13-REASON-CUE__debug8` |
| `S13-SCRATCH-ONLY` | 3 | 1.91 | 13500 | 173 | `S13-SCRATCH-ONLY__debug8` |
| `S13-SCRATCH-SOFT` | 3 | 1.89 | 9428 | 121 | `S13-SCRATCH-SOFT__debug8` |
| `S13-TEMP-WORDS-ONLY` | 3 | 1.94 | 13510 | 60 | `S13-TEMP-WORDS-ONLY__debug8` |

JSON: `p0-cost-scope.json` (all families).
