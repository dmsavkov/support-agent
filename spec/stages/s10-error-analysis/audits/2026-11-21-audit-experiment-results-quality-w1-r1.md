sha256: afc9e81eaec8e1856da5545b163de6885480c8b4c894321b5bfe68e16069cbf7

# quality-w1 audit — s10-error-analysis — 2026-11-21

Snapshot: commit `4d42b6e`; wave1 `artifacts/coded/wave1/` (73 cards); seed **42**.
Auditor: bc-de50abad-7a46-5f5c-9520-2d1db5271505 (audit-experiment-results quality-w1).

## Verdict
**TRUSTWORTHY WITH CAVEATS** — wave-1 codes may be counted. A4: **0/10 unsupported** (pass ≤2). Blocking: none.

n: 73 in / 73 out / 0 excluded. 0 OpenRouter calls in coding step.

## Sample (seed=42, ≥1 per batch)
1. batch01 `hard30__A02__a3838d2b` — SUPPORTED
2–5. batch02 `hard30__A01__gpt4_a56e767c`, `hard30__A72__gpt4_a56e767c`, `hard30__A82__d6233ab6`, `hard30__A82__gpt4_a56e767c` — SUPPORTED
6. batch03 `hard30__A72__3a704032` — SUPPORTED
7. batch04 `hard30__A02__gpt4_21adecb5` — SUPPORTED
8. batch05 `hard30__A01__gpt4_7de946e7` — SUPPORTED
9. batch06 `val40__A72__370a8ff4` — SUPPORTED (GOLD-flagged)
10. batch07 `pool120__A72__gpt4_fa19884c` — SUPPORTED

## Caveats (MINOR, not blocking count)
1. Reader-line join vs byte-verbatim `reader_raw` (~69/73) — wave-2: quote ANSWER/EVIDENCE separately or keep newline.
2. One rank/index wording slip on `hard30__A72__gpt4_a56e767c` (said index 9; 0-based is 8) — no recode.
3. Two rows use `Gold:` instead of `Gold span:` — form drift only.

## Open-code type sketch from sample
AGG undercount, ASM drop, wrong evidence ids, abstain-with-gold, TEMP arithmetic/order, GOLD label/math.

## Decision
Proceed to S4 taxonomy on wave-1 codes. Wave-2 instructions should tighten Reader quote form.
