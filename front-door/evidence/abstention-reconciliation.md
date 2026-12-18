# Abstention reconciliation — one definition, one verdict

*Added after the independent front-door review (F3-1 blocker): the pack previously carried two pools with opposite TEMP/SCRATCH safety tags and no published qid list. This note supersedes the safety *interpretation* (frozen stage checks remain as history). Recompute: `python audit/recompute/abstention_reconcile.py` (0 LLM calls).*

**Single definition (used everywhere below):** an **over-answer** = the model did *not* abstain on an `_abs` trap question, i.e. predictions field `abstained == False`. Rep averaging: per-question mean over the reps present in that arm's reused runs, then summed over questions.

## Prior pool (reused runs from `p3-abs.json`, 14 distinct `_abs` qids)

The stage check's "safe 11" subset IDs were never printed, so it is **not reproducible as stated**. On the full union of 14 qids present in the reused runs (which is also the intersection across arms — every arm's runs cover all 14), under the single definition:

| Arm | Over-answer sum (mean over reps) | Δ vs CUR |
|---|---:|---:|
| CUR (direct) | 4.0 / 14 | — |
| TEMP (structured listing) | 6.0 / 14 | **+2.0** |
| SCRATCH (generic scratchpad) | 6.0 / 14 | **+2.0** |
| FREE-COT (brief step-by-step) | 4.0 / 14 | 0.0 |

QIDs: `031748ae_abs, 2133c1b5_abs, 2311e44b_abs, 2698e78f_abs, 29f2956b_abs, 6456829e_abs, bc8a6e93_abs, c8090214_abs, edced276_abs, f4f1d8a4_abs, gpt4_372c3eed_abs, gpt4_70e84552_abs, gpt4_93159ced_abs, gpt4_fe651585_abs`.

The deltas (+2/+2/0) match the old pooled-11 deltas; the old absolute sums (3/5/5/3) came from an unpublished 11-subset. The old asymmetric tags ("TEMP ok / SCRATCH unsafe") came from CI position on n=11 and do **not** survive as a safety distinction: on the reproducible pool TEMP and SCRATCH over-answer identically (+2 each).

## Wrap-up pool (remain12, 2026-12-18, partial)

| Run | n trap rows present | Over-answers | Correct |
|---|---:|---:|---:|
| CUR remain12 rep1 | 12 | 0 | 12/12 |
| CUR remain12 rep2 | 12 | 0 | 12/12 |
| TEMP remain12 rep1 (stopped: provider quota) | 9 (of 12) | 2 | 7/9 |
| SCRATCH / FREE-COT remain12 | — | not run | — |

## Unified verdict (replaces all earlier per-pool tags in headlines)

**Abstention safety is NOT cleared for the listing family.** TEMP over-answers +2.0 vs CUR on the prior-14 pool and 2/9 vs CUR 0/12 on remain12; SCRATCH +2.0 on prior-14, remain12 not run. FREE-COT matches CUR on prior-14. No broad listing recommendation until the full 23-question pool completes under this single definition. (The wrap-up check's Δ+2.5/+1.0 figures are not reproducible under either definition tried — reviewer R12 — so they are superseded by the table above.)

