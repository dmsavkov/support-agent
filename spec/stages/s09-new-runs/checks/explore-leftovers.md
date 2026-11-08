# Legal explore leftovers (2026-11-08)

## Dense within twinB-fb (hard40; val80 skipped — e5-large CPU)
| Arm | R@4 | R@16 | R@64 |
|---|---:|---:|---:|
| `D6-short-twinB-fb` | 13.4 | 38.2 | 67.5 |
| `D3-e5-twinB-fb` | 27.4 | 46.0 | 74.2 |
| `D4-rrf-twinB-fb` | 21.6 | 47.6 | 72.3 |
| `B3-2000-twinB-fb` | 28.3 | 64.4 | 88.1 |

## HyDE-cached comps (hard40, 0 new LLM)
| Arm | R@4 | R@16 | R@64 |
|---|---:|---:|---:|
| `HyDE+D6-short-twinB-fb` | 41.6 | 67.3 | 88.6 |
| `HyDE+G3-mmr-twinB-fb` | 43.6 | 65.6 | 87.9 |
| `HyDE+F1-xref-twinB-fb` | 41.6 | 67.3 | 89.0 |
| `HyDE+E2-template-twinB-fb` | 35.3 | 63.8 | 87.8 |

## Still deferred
- C2 contextual prefixes (LLM build-time; optional)
- Expensive main A14/A16/A22/A23/A18/A19; A55 missing
- Dense val80 full-split (CPU; hard40 screen is enough)

No held-out (no CANDIDATE).

