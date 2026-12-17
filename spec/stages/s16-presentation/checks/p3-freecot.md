# Phase 3 — FREE-COT mechanism (union61 A72)

**C6 not supported.** **C5 not reinforced** (SCRATCH−FREE = 4.5, threshold >5).

FREECOT mean **32.5/61** sits at/below CUR (35) and below TEMP/SCRATCH. Length target missed: FREECOT mean tok out **45.9** vs TEMP **159.9** (instruction says “briefly”).

## Means (correct / 61)

| Arm | reps | correct | mean | mean tok out |
|-----|-----:|--------:|-----:|-------------:|
| CUR | 1 | [35] | 35.0 | 30.9 |
| TEMP | 2 | [35, 38] | 36.5 | 159.9 |
| SCRATCH | 2 | [39, 35] | 37.0 | 115.8 |
| WORDS | 2 | [35, 32] | 33.5 | 36.3 |
| FREECOT | 2 | [33, 32] | 32.5 | 45.9 |

## Paired deltas (qid-bootstrap 90% CI)

- FREECOT − CUR: -2.5 CI90=[-5.0, -0.5] excludes0=True (|Δ|≤5 → not C6-supported)
- FREECOT − TEMP: -4.0 CI90=[-9.0, 0.5] excludes0=False
- SCRATCH − FREECOT: 4.5 CI90=[0.0, 9.0] excludes0=False
- SCRATCH ≥ TEMP ≥ WORDS: True (means 37.0 / 36.5 / 33.5)

## Decision

- **C6:** not_supported — FREE not above CUR by >5/61 with excluding CI; FREE≥TEMP−3=False.
- **C5:** not_reinforced — SCRATCH−FREE=4.5 (need >5). Direction favors listing over brief CoT, but below pre-reg threshold.

## Next

Confirm (fresh_v2 S/M A72: SCRATCH + FREECOT ×2) + abs probe as budget allows.
