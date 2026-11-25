sha256: b91ea303baa717034ebc8a718378cd443c50e2b44ff49e105c2df9c5997f33e8

# audit-trajectory audit - s12-reader-fix - 2026-11-25

Snapshot: branch `cursor/s12-reader-fix-plan-exec-6f28`; Day-1 **833**; Day-2 **771**; survivors TEMP/CON/COMB; report `reader-fix-report.md`; validity + mechanics + planted-bug audits closed. Auditor Task `bc-06ba8862-0fe9-5e33-a588-aed58fc47ef8` (executor saved).

Purpose: close the stage; what should val40 / stronger-model take?

## Verdict
**ADJUST** — close after hygiene (CUE prose, stale fix_plan opens, EXPERIMENTS rows); no scored re-runs.

Blocking: **None.**

Hygiene applied by executor in the same close commit: CUE conversion prose corrected to 5/5; D2/PN-S2-START marked done; EXPERIMENTS s12 section appended.

### What val40 should take
1. TEMP first (ALL-gold +21 [13,29]); CON second (+16 [7,25]).
2. Do not prioritize COMB as independent third (dominated by TEMP on hard30 strict and pool120).
3. Baseline = CUR / `_abs`-only (69/120), not old-judge 71.
4. Dead: ENUM, JSON-CALC, HARD.
5. REASON-on: mini-strong; controlled val40 arm, not mixed with model-swap.
6. Budget: ~1.8 calls/qid; keep ≥150 reserve.
7. A71 ORACLE only; A53 optional below TEMP/CON.

## Issues (summary)
| # | Sev | Status |
|---|---|---|
| 1 CUE "mostly correct" | MAJOR | CONFIRMED-fixed in report |
| 2 Stale open rows | MAJOR | CONFIRMED-fixed in fix_plan |
| 3 No EXPERIMENTS rows | MAJOR | CONFIRMED-fixed |
| 4 COMB dominated | NOTE | documented for val40 |
| 5 Day-2 1.9× plan | NOTE | OP-S6-EST; formula lesson |
| 6 hard30 no allgold board | NOTE | pool120 is the check |

## Plan conformance
S0–S7 executed in order; leftover REASON/A02/LW correctly skipped.

