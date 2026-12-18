# Phase 3 — abs over-answer probe (pooled reuse)

**Pool:** 11 safe `_abs` across union61 + fresh_v2 S/M A72 (held-out 110 excluded; ids not printed).
**Reused runs only** (confirm SCRATCH/FREECOT included). Newly run for abs: none.

## Over-answer (qid-mean across available reps/sets)

| Arm | n_abs | Σ mean over-ans | vs CUR | safety |
|-----|------:|----------------:|--------|--------|
| CUR | 11 | 3.0 | — | — |
| TEMP | 11 | 5.0 | 2.0 CI90=[0.0, 4.0] | **ok** |
| SCRATCH | 11 | 5.0 | 2.0 CI90=[0.5, 4.0] | **unsafe** |
| FREECOT | 11 | 3.0 | 0.0 CI90=[0.0, 0.0] | **ok** |

## Decision (pre-reg)

Unsafe if over-answer − CUR > 3 **or** CI excludes 0 against CUR.
- TEMP: **ok**
- SCRATCH: **unsafe** — CI excludes 0 (Δ=2.0≤3); limitation on TEMP-family listing
- FREECOT: **ok** (matches CUR)

Union61-only slice (n=6): TEMP=ok, SCRATCH=ok, FREECOT=ok.

## Pending

Full safe `_abs` pool (23 qids) on dedicated S/M A72 packs — deferred; day budget after confirm leaves ~235 usable.
