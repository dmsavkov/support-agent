# Phase 4 — reasoning (union61 A75)

**C7 supported on union61** (high−off +8.5, CI excludes 0). **Not finalized** — fresh_v2 confirm still pending per plan.

## Means (correct / 61)

| Arm | correct | mean | mean reasoning_tokens |
|-----|--------:|-----:|----------------------:|
| off | [32, 30] | 31.0 | 0.0 |
| low | [37, 39] | 38.0 | 556.9 |
| high | [40, 39] | 39.5 | 854.4 |

## Paired deltas

- high − off: 8.5 CI90=[3.5, 13.5] excludes0=True
- low − off: 7.0 CI90=[2.5, 12.0] excludes0=True (pred ≤5: False)

## Decision

- **C7 on union61:** supported (high−off CI excludes 0 and |Δ|>5/61).
- **Paper C7:** not finalized until fresh_v2 M confirm agrees (plan rule). Overlap matrix still pending.
