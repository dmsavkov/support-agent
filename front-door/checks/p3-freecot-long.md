# Phase 3 wrap-up — length-matched FREECOTLONG (union61 A72)

**Length gate vs TEMP:** PASS (FREECOTLONG mean tok_out 159.6 vs TEMP 159.9).

**C6 (length-matched) not supported.**

| Arm | correct | mean | mean tok_out |
|-----|--------:|-----:|-------------:|
| CUR | [35] | 35.0 | 30.9 |
| TEMP | [35, 38] | 36.5 | 159.9 |
| FREECOT | [33, 32] | 32.5 | 45.9 |
| FREECOTLONG | [35, 33] | 34.0 | 159.6 |

## Paired deltas
- FREECOTLONG − CUR: -1.0 CI90=[-4.5, 2.5] excludes0=False
- FREECOTLONG − TEMP: -2.5 CI90=[-6.5, 1.0] excludes0=False
- FREECOTLONG − brief FREECOT: 1.5 CI90=[-2.0, 5.0]

## Decision

- Length rival to TEMP is now tested (tok_out matched).
- C6 still **not_supported**: length-matched CoT does not recover a TEMP-sized gain over CUR.
- Brief FREECOT results remain valid as the brief-CoT arm only.
