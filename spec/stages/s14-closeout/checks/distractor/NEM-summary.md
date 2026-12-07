# NEM distractor test (post-freeze) — ranked vs random @ +30k-matched

**Question:** do similar (retrieval-neighbour) distractors, not length, explain the gold-only gap?

| arm | n | score | mean tokens_in |
|-----|--:|------:|---------------:|
| A ranked +30k S | 20 | 14/20 | ~42.6k |
| B random matched S | 20 | **14/20** | ~44.2k |
| A ranked +30k M | 20 | 8/20 | (S3) |
| B random matched M | **15**/20 (soft cut) | 5/15 | ~43.9k |

Paired A−B (overlap, drop `_abs` if present): S **net 0** (W/L 0/0); M **net +2** (2/0); pooled n=35 **net +2**.

Under the post-freeze noise rule (≤3/35 = noise): **inconclusive** — no evidence that hard negatives hurt more than length-matched random on this slice. Tokens matched within ~4%. Full M (5 remaining qids) and R4-high rep2 **not funded** (soft rem **4** at stop; 7-day window ends 2026-12-06).

Details: `NEM-ranked-vs-random.md`. Packs: `*-noise30k_random/20261206_1909*`.
