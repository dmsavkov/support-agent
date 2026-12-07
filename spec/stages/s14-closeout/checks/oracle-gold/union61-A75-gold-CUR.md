# Gold-only oracle CUR on A75-M union61 — Day 6 burn

Pack: `S14-PACK-A75-M__union61-gold/20261205_110318` (gold sessions only; no same-k fill). Status: ALL 57 / PARTIAL 2 / ABSENT 2. Same CUR prompt as method baselines.

| reader | method CUR | gold-only | paired W/L | net | floor(61)=5.0 | >floor? |
|--------|------------:|----------:|------------|----:|--------------:|:-------:|
| NEM | 32/61 | **45/61** | 13/0 | **+13** | 5.0 | yes |
| ERN | 37/61 | **48/61** | 12/1 | **+11** | 5.0 | yes |

ALL-gold pack rows only (n=57): NEM gold 42/57 vs method 29/57; ERN gold 45/57 vs method 34/57.

## Reading

Gold-only packs lift both readers well above the noise floor (+13 NEM, +11 ERN). Retrieval still leaves accuracy on the table vs method packs — consistent with S2 ERN headroom on M. ABSENT/PARTIAL rows (4/61) are an upper bound the reader cannot recover without better retrieval.

**Type split (0-call):** 77% (NEM) / 82% (ERN) of the net is **multi-session + temporal-reasoning** — structure-leak risk on gold-only packs. See `union61-A75-gold-by-type.md`.

Runs: NEM `S14-NEM-CURgold__union61_A75_gold__rep1/20261205_110348` (113 calls); ERN `S14-ERN-CURgold__union61_A75_gold__rep1/20261205_111330` (114 calls).
