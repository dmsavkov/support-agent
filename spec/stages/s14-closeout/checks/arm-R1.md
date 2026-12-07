# Arm card R1: CUR baseline, both readers

- **Finding / paper section:** F3 (NEM vs ERN on identical packs); baseline for every later delta.
- **Sets:** `fresh_v2` (35 S pack A72-S, 35 M pack A72-M, 35 M pack A75-M); R1, S2 and S3 read it as designed in `plan.md` (no method is selected on it).
  CUR prompt (`INSTR_DIRECT_V1`), reasoning off, `fallbacks: []` for ERN, judge = Ultra `:free`, `_abs`-only rule.
- **`--set-name` values (pinned, audit r3 #6):** `fresh_v2_s_A72` (pack `S14-PACK-A72-S__fresh_v2_*`), `fresh_v2_m_A72`, `fresh_v2_m_A75`; `--set-status clean`. Replicate 2 of ERN uses `--replicate 2` with the same names.
- **Baseline:** NEM CUR on the same packs (paired).
- **Rule (methods.md R1):** ERN vs NEM paired on ALL-gold rows, per A6. Net <= +2 on S (A72) -> F3 refuted on S. Fixed floor `0.082*n` and exact sign test (`lme/s14_stats.py`). Replicate 2 for ERN follows immediately (SC-3).
- **Estimate:** about 1.8 requests/question; 105 rows per reader ~ 190 requests per reader, 380 for both.
- **STD-ACC / STD-COST columns:** as `scripts/s14_summarize.py` (correct, OVER-ABS, OVER-ANS, `_abs` correct, ALL/PARTIAL/ABSENT split, per type, W/L vs baseline, answer-length ratio; tokens in/out per q, reasoning tokens, calls per q by role, context size, latency p50/p95, finish_reason, parse failure).
- **Note:** PARTIAL/ABSENT rows stay in the table but are excluded from reader-gain tests (`exclude_non_all_gold`).
