# X1 / X2 losses vs method TEMP — fixed taxonomy

Taxonomy (mutually exclusive): **dropped operand** (needed fact absent from notes), **wrong compose** (facts present; TEMP wording/abstention/arithmetic fails), **wrong item picked** (notes include a distractor or duplicate that steers the answer).

Baseline: ERN TEMP on A75-M method pack `dev_x30` = **23/30**. X1 notes TEMP = **19/30** (−4). X2 notes TEMP = **20/30** (−3).

## X1 losses (TEMP correct, X1 wrong) — 5

| qid | type | label | reason |
|-----|------|-------|--------|
| `0100672e` | multi-session | **dropped operand** | Gold `$12` needs mug count (5) or per-mug price; notes only keep `$60` total and explicitly say quantity unknown. |
| `2133c1b5_abs` | knowledge-update (`_abs`) | **wrong compose** | Notes correctly place residence in Harajuku not Shinjuku; TEMP abstains, X1 answers a duration instead of the required abstention. |
| `3a704032` | multi-session | **wrong item picked** | Notes list snake + peace-lily-brought-home + nursery peace-lily+succulent as four acquisitions; method TEMP counts three in-window plants. |
| `ef9cf60a` | multi-session | **wrong compose** | Notes hold `$100` spa + `~$200` Tiffany (sum `$300`); X1 answer is near-identical to TEMP but judge rejects the hedging about the unpriced downtown necklace. |
| `gpt4_7de946e7` | temporal-reasoning | **dropped operand** | Persistent-cough / 2023-02-10 visit never lands in notes; only skin-tag removal remains, so order is undecidable. |

**X1 counts:** dropped operand 2 · wrong compose 2 · wrong item picked 1.

## X2 losses (TEMP correct, X2 wrong) — 4

| qid | type | label | reason |
|-----|------|-------|--------|
| `0100672e` | multi-session | **dropped operand** | Same as X1: `$60` total without mug count / `$12`. |
| `3a704032` | multi-session | **wrong compose** | Notes include the snake plant with an approximate 2023-04-25 date; compose excludes it from the one-month window and answers 2 instead of 3. |
| `gpt4_2d58bcd6` | temporal-reasoning | **wrong compose** | Both finish events are in notes with relative dates; compose orders Nightingale before Hate U Give (gold: Hate U Give first). |
| `gpt4_7de946e7` | temporal-reasoning | **dropped operand** | Same as X1: cough evidence missing from notes. |

**X2 counts:** dropped operand 2 · wrong compose 2 · wrong item picked 0.

## Shared pattern

Both extractors drop the coffee-mug quantity and the cough timeline. Remaining misses are compose/judge fragility (`ef9cf60a`, abstention) or over-/under-counting plants — not a broad “wrong session retrieved” failure mode on this set.
