# X1 ERN on dev_x30 — extract + TEMP compose vs method TEMP ref

## Extract
- Notes: `S14-X1-NOTES-ERN__dev_x30__rep1/20261202_095405`
- Packed-gold recall: **39/43** (0.907); 30/30 qids; 533 extract usable calls

## Reader (TEMP)
| cell | correct | pack |
|------|---------|------|
| X1 notes compose | 19/30 | notes pack |
| Method TEMP ref | 23/30 | A75-M union61 method |

- Net notes−ref: **-4** (gain 1, loss 5)
- Gains (notes only): edced276_abs
- Losses (ref only): 0100672e, 2133c1b5_abs, 3a704032, ef9cf60a, gpt4_7de946e7

## Reading
Extraction recall is high (39/43), but TEMP accuracy on notes is **below** method TEMP on this 30-qid diagnostic set (19 vs 23). Treat as diagnostic; confirm on larger/fresh sets before promoting X1. ERN Q3 reader still in flight.
