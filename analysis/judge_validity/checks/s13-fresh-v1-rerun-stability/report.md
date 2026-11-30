# Judge validity: s13-fresh-v1-rerun-stability

- Type: `stability_agreement`
- Agreement kind: `run_rerun_stability`
- Judge: `nvidia/nemotron-3-ultra-550b-a55b:free` (labels used for comparison)
- Sample: 40q fresh_v1, two rerun pairs at temperature 0

## Agreement

| Pair | n | Same label | Flips | Agreement | Scores |
|---|---:|---:|---:|---:|---|
| CUR-RERUN vs CUR-RERUN-2 | 40 | 40 | 0 | 100.0% | 30/40 vs 30/40 |
| TEMP vs TEMP-2 | 40 | 38 | 2 | 95.0% | 31/40 vs 29/40 |

- TEMP primary-label flips: 1/32 (`b0479f84`, blind-correct in both runs per close note).
- TEMP-vs-CUR net moved from +2 to +1 between the two pairings.

## Caveats
- This is **run-to-run stability**, not judge-vs-human validity.
- Single replicate pair per arm per spec; same day, same judge.
- Small n (40); do not generalize as a universal stability bound.
