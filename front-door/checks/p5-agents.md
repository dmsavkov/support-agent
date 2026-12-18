# Phase 5 — G0-seeded agents (C8) — **not_checked**

## Status

**not_checked.** No `G0-seeded` harness variant was wired (plan: gold sessions already open at start; tools still available). Soft-day remainder after slim controls (~296 with `S14_RESERVE=50`) cannot fit pre-registered **30 × 2 × ~8** ≈ 480 usable calls.

## Existing evidence (P0 relabel — not a C8 decision)

Same G0 full30 pack (`S14-PACK-A75-M__union61`), remapped gold ids:

| Arm | n | never opened gold | opened, not cited | opened+cited, still wrong |
|-----|--:|------------------:|------------------:|--------------------------:|
| G0 | 30 | 10 | 3 | 10 |
| G3 | 30 | 8 | 4 | 9 |

Pack CUR on the same 30 qids (reuse, not same-day): A72 **20/30**, A75 **18/30**, gold-only A75 **24/30**. Raw G0 correct **7/30**.

## Implication for C8 (proposal only)

Do **not** claim “mainly navigation.” Mixed navigation + post-open reading failure is already visible without G0-seeded. C8 stays **open / not_checked** until a forced-open arm runs.

## Cheapest next test

Add `G0SEEDED` to `scripts/s14_agent_run.py`: pre-`open_session` every gold id into `Controller.opened` and inject bodies into the tool transcript before the model acts; run NEM × 30 × 2 vs existing G0 + pack CUR on the same 30.
