# Phase 6 — failure anatomy (C9)

**0 LLM.** Residual = both reps wrong. Arms: TEMP A72 + CUR A72 chrono-reorder (all-gold-in-pack method cells).

**C9 supported** via typed hypotheses (≥3 with cheapest tests); also top type share 34% ≥30%.

| Pool | n |
|------|--:|
| TEMP both-wrong | 23 |
| CUR a72_chrono both-wrong | 28 |
| Union | 29 |

## Type distribution (union)

| question_type | n | share |
|---------------|--:|------:|
| multi-session | 10 | 34% |
| temporal-reasoning | 10 | 34% |
| single-session-preference | 4 | 14% |
| knowledge-update | 4 | 14% |
| single-session-user | 1 | 3% |

MS+TR together: **20/29 (69%)** — prediction “MS+TR dominate” **met**.

## Hypotheses

| ID | Claim | Verdict | Cheapest test |
|----|-------|---------|---------------|
| H1 | Multi-session aggregation (counts/sums across sessions) dominates residual MS wrongs | test next | Hand-label MS residuals for agg vs entity-miss; if ≥50% agg, add explicit count-table instruction on MS-only slice (n≤20, 1 rep) |
| H2 | Temporal-reasoning residuals are date-order / outdated-value errors, not missing gold | test next | On TR both-wrongs, check whether gold session text contains the dated fact the model missed; classify outdated vs never-stated (0 LLM) |
| H3 | Preference / single-session wrongs are question-misread or judge/gold ambiguity | defer | Spot-check ≤10 preference wrongs against gold; escalate only if ≥3 look like gold/judge issues |
| H4 | Knowledge-update residuals need later_mentions-style recency bias even in pack readers | test next | Add a one-line 'prefer latest dated mention' CUR variant on KU wrongs only (≤10 qids × 2) |
| H5 | Length-matched CoT (not brief FREE-COT) recovers a TEMP-sized slice of TR residuals | defer | Length-matched FREE-COT ×2 on union61 (audit P0-5); compare overlap with TEMP unique wins |

## Limits

- No judge-model primary-cause labels; no 20-item hand agreement this stage.
- Factorial/dose absolute wrongs excluded (packbug); method/chrono/TEMP cells only.
- fresh_v2 residuals not pooled (set is exposed; keep for confirmation stages).
