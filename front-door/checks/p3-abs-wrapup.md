# Phase 3 wrap-up — abs pool expansion (partial)

**Stopped:** OpenRouter free-route exhausted (HTTP 429) mid TEMP remain12 rep1. SCRATCH/FREECOT remain12 not started.

| Pool | n `_abs` (safe) | notes |
|------|----------------:|-------|
| CUR (prior∪remain12) | 23 | remain12 CUR ×2 complete (12/12 + 12/12 correct) |
| TEMP vs CUR overlap | 20 | prior + 9 partial remain |
| SCRATCH / FREECOT | prior-11 only | remain12 not run |

## Safety vs CUR (over-answer sum Δ)

| Arm | Δ | CI90 | safety |
|-----|--:|------|--------|
| TEMP | 2.5 | [0.5, 5.0] | **unsafe** |
| SCRATCH | 1.0 | [0.0, 2.0] | **ok** |
| FREECOT | 0.0 | [0.0, 0.0] | **ok** |

## Decision

- CUR abstention on remain12 is clean (24/24 correct across 2 reps).
- Full 23-qid TEMP/SCRATCH/FREECOT comparison still incomplete (provider stop).
- Prior SCRATCH **unsafe** caveat on n=11 stands until remain12 SCRATCH runs.
