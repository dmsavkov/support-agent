# Phase 0 — turn-level position audit (0 calls)

Joined **2050** scored NEM/S13 prediction rows to pack runs with `gold_pack_status` and context ids.
Gold rank = 1-based index of evidence session in `reader_context_ids`. Answer-turn char offset = position of `has_answer` turn content inside the pack `prompts.md` body.

## ALL-gold: wrong vs right (mean min gold rank / answer offset)

| setting | n ALL-gold | wrong | mean min-rank wrong | mean min-rank right | mean ans-offset wrong | mean ans-offset right |
|---------|----------:|------:|--------------------:|--------------------:|----------------------:|----------------------:|
| S | 240 | 70 | 1.01 | 1.11 | 1810.31 | 3567.13 |
| M | 1287 | 445 | 1.91 | 1.52 | 16056.31 | 8521.01 |
| all | 1527 | 515 | 1.79 | 1.45 | 14160.79 | 7649.21 |

**Read:** On **M**, wrongs show deeper gold (higher min-rank) and later answer-turn offsets than rights — consistent with a position effect. On **S**, ranks are similar and wrongs’ answer offsets are *earlier* on average (no “deeper = worse” pattern).

JSON: `p0-position-audit.json`.
