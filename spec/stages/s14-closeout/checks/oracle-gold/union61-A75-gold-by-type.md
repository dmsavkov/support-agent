# Gold-only CUR A75 union61 — gain by question type (0 calls)

Method baselines: `S14-{NEM,ERN}-CUR__union61_A75__rep1`. Gold-only: `S14-{NEM,ERN}-CURgold__union61_A75_gold__rep1`. Net = gold-only correct − method correct (paired W−L).

## NEM (+13 overall)

| type | n | method | gold | W/L | net | share of +13 |
|------|--:|-------:|-----:|----:|----:|-------------:|
| temporal-reasoning | 16 | 4/16 | 11/16 | 7/0 | **+7** | **54%** |
| multi-session | 18 | 10/18 | 13/18 | 3/0 | **+3** | **23%** |
| knowledge-update | 12 | 7/12 | 10/12 | 3/0 | +3 | 23% |
| single-session-* | 15 | 11/15 | 11/15 | 0/0 | 0 | 0% |

**multi-session + temporal = +10 / +13 (77%).** Flag: **structure-leak risk** — a gold-only pack makes every gold session present and contiguous, which can make counting/ordering/timeline questions artificially easy.

## ERN (+11 overall)

| type | n | method | gold | W/L | net | share of +11 |
|------|--:|-------:|-----:|----:|----:|-------------:|
| multi-session | 18 | 11/18 | 16/18 | 6/1 | **+5** | **45%** |
| temporal-reasoning | 16 | 5/16 | 9/16 | 4/0 | **+4** | **36%** |
| single-session-preference | 4 | 1/4 | 2/4 | 1/0 | +1 | 9% |
| single-session-user | 8 | 7/8 | 8/8 | 1/0 | +1 | 9% |
| knowledge-update | 12 | 10/12 | 10/12 | 0/0 | 0 | 0% |

**multi-session + temporal = +9 / +11 (82%).** Same structure-leak flag.

## Reading

The gold-only main finding (+13 / +11) **holds as retrieval headroom**, but most of the lift sits in multi-session and temporal types where omitting distractors may leak structure (every included session is relevant). Single-session types contribute ~0 NEM / ~+2 ERN. Treat the magnitude as an **upper bound** on recoverable retrieval gain until a control keeps non-gold fillers while guaranteeing gold coverage.

JSON: `union61-A75-gold-by-type.json`.
