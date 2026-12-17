# Phase 3 — abs over-answer probe (union61 A72 reuse)

**Pool:** 6 safe `_abs` on union61 A72 (held-out 110 excluded; ids not printed).
**Reused:** CUR / TEMP / SCRATCH / FREECOT — **0 new LLM calls.** Newly run: none.

## Over-answer (mean of reps)

| Arm | over_ans / n_abs | mean | vs CUR | safety |
|-----|----------------:|-----:|--------|--------|
| CUR | [0.0] / 6 | 0.0 | — | — |
| TEMP | [2.0, 2.0] / 6 | 2.0 | 2.0 CI90=[0.0, 4.0] | **ok** |
| SCRATCH | [1.0, 2.0] / 6 | 1.5 | 1.5 CI90=[0.0, 3.0] | **ok** |
| FREECOT | [0.0, 0.0] / 6 | 0.0 | 0.0 CI90=[0.0, 0.0] | **ok** |

## Decision (pre-reg)

Unsafe if over-answer − CUR > 3 on the abs pool (or CI excludes 0 against CUR).
- TEMP: **ok**
- SCRATCH: **ok**
- FREECOT: **ok** (matches CUR over-answer)

## Pending

Full safe `_abs` pool (23 qids) on S A72 & M A72 for all four arms ×2 — after confirm, budget permitting.
