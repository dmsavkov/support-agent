# m-eval-cost-inventory — s11-m-eval

**Status:** reconstructed 2026-11-21 from `orchestration.md` §7 and `brief.md` Expected values / Option inventory. The original inventory file was not present in master `e19a163` (see `fix_plan.md` SC2). **No request counts were invented beyond those sources.**

Bands: 0-request / cheap (≤ ~2 req/q) / expensive native write. Day split at 03:00 MSK (= 00:00 UTC). Plan ≤ 800/day; hard cap 1000; keep ≥150 reserve before a 2/q union61.

## Per-step estimates (OpenRouter requests; judge batch 8 included)

| Step | What | Estimate | Cap |
|---|---|---|---|
| S0 | benches, fixes, EVREC, prewarm, dry-run, unit tests | 0 | 0 |
| S1 | smoke3 A72 + A82 | 8 | 16 |
| S2 | debug8 A72 + A82 | 18 | 30 |
| S3 | smoke1 A61 + A59 + A22 + A18-pre | 437 (67+117+202+51) | 650 |
| S4a | smoke3+debug8 A75 + A81 | 26 | 40 |
| S4b | union61 A72, A82, A75, A81 | 276 | 350 |
| **Day 1 planned** | S1–S4 | **765** | hard 1000 |
| S5a | smoke3+debug8 Tier A without A77 | 115 | 160 |
| S5b | union61 of those that passed (no A77) | 613 | 700 |
| **Day 2 planned** | S5, A77 deferred | **728** | hard 1000 |
| S5 if A77 kept | +24 debug +130 union61 | 882 Day 2 | only with fix_plan line |
| S6 leftover | A61-pre debug8 ~50; A59-pre ~87; A18-pre ~401 only if remaining ≥501; then A50 69, A78 130, A76 130 | 0 planned | leftover |
| S7 | cards + report; optional spot-check | 0 planned (spot-check ≤40 leftover) | 40 leftover |
| **Two-day planned** | | **~1493** of 2000 (A77 deferred) | |

## Expensive smoke1 (native M, ~500 sessions) — inventory point estimates

| Arm | Est. req / smoke1 | Notes |
|---|---|---|
| A61 | 67 | two-layer tree |
| A59 | 117 | dated fact ladder (S saw write blow-up risk) |
| A22 | 202 | entity graph |
| A18-pre | 51 | CRUD on top-P≈50 only (native A18 ~520/q out of scope) |

Stop if real > 1.5× estimate or parse/truncation blow-up → no native debug8; switch to `pre` or human.

## `pre` cost band (EXPECTATION from brief/method-cards)

| Arm | Est. /q | debug8 (≈8× + judge) |
|---|---|---|
| A61-pre | ~6 | ~50 |
| A59-pre | ~11 | ~87 |
| A18-pre | ~50 | ~401 |
| A22-pre | (if built) scales with 50-session write | — |

## Blockers called out by the brief

1. Duplicate M session ids vs `lock_clean_ids` (writers).
2. 34 legacy configs missing `dense_backend`.
3. Day cap still 950 until raised to 1000 + approvals.
4. M source / benches must exist before any real smoke.
5. `pre` undefined until this stage.

## Day plan (MSK)

- Day 1: S1–S4; stop before 03:00 MSK reset if next run crosses UTC day with reserve <150.
- Day 2: S5 without A77 by default; leftover → S6 order (`pre` debug8 first, then Tier B).
