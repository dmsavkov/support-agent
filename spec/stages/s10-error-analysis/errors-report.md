# errors-report — s10 error analysis (S)

## Conclusion

On the hard30 **screen** set, main-track failures are dominated by **reader** errors once evidence is in context: wave-1 deep codes are **TEMP 22 / AGG 16 / OVER-ABS 10 / STALE 7**, with assembly/retrieval (**ASM 11**) next. Wave-2 light rows (other arms' unique losses + pool120 remainder) are mostly **OVER-ABS (75/132)** and **ASM (30/132)**.


**Vision share (wave-1):** treating TEMP/AGG/STALE/OVER-ABS/OVER-ANS/PREF/Q-MISREAD as reading, ASM as retrieval, GOLD/JUDGE as judge-gold — A72 hard30 deep codes: **9/14 reading, 5/14 ASM, 0 judge/gold**; all wave-1 rows: **61/73 reading, 11/73 ASM, 1/73 GOLD** (val40). Wave-2 light is mostly OVER-ABS/ASM on unique losses, not a new share of the A72 screen.

Method-card verdicts (brief rule in `analysis/s10/verdicts.py`; mapping `artifacts/card-to-category.json` committed first):

- **CONFIRMED (4):** A02, A59, A62, A81.
- **REFUTED (9):** A03, A38, A48, A50, A61, A63, A73, A75, A78.
- **MIXED (3):** A01, A74, A82.
- **NO SIGNAL (8 + A72 baseline row):** A04, A41, A47, A64, A76, A77, A79, A80 (A04 = closed-book floor). A72 is stored as NO SIGNAL with `baseline: true` in the counts bag, not a scored card.
- **NOT RUN (6):** A14, A16, A18, A19, A22, A23.

Judge spot-check disagreement **5/82 = 6.1%** (stop >30%). Second-rater Cohen's κ **0.72** on 25 rows (stop <0.4). OpenRouter calls this stage: **107** (82 spot + 25 second-rater); **0** reader answer runs. Held-out 110 ids never loaded.

## Taxonomy (A6)

Definitions: `artifacts/taxonomy/categories.md`. Counts: `artifacts/taxonomy/category-counts.json`.

| primary | arm-level rows (w1+w2) | unique qid (all sets) | wave1 rows | wave2 rows | A72-hard30 rows | example |
|---|---:|---:|---:|---:|---:|---|
| TEMP | 38 | 15 | 22 | 16 | 4 | `hard30__A72__982b5123` |
| AGG | 20 | 13 | 16 | 4 | 3 | `hard30__A72__a3838d2b` |
| ASM | 41 | 21 | 11 | 30 | 5 | `hard30__A82__a3838d2b` |
| OVER-ABS | 85 | 25 | 10 | 75 | 0 | `hard30__A02__d6233ab6` |
| STALE | 13 | 6 | 7 | 6 | 1 | `hard30__A72__ba61f0b9` |
| OVER-ANS | 3 | 1 | 3 | 0 | 1 | `hard30__A72__gpt4_fe651585_abs` |
| PREF | 2 | 2 | 2 | 0 | 0 | `hard30__A01__d6233ab6` |
| Q-MISREAD | 2 | 2 | 1 | 1 | 0 | `hard30__A01__eace081b` |
| GOLD | 1 | 1 | 1 | 0 | 0 | `val40__A72__370a8ff4` |

Wave-1 n=73; wave-2 n=132. Both-fail hard30 light-arm rows listed not coded: 231 (`artifacts/coding/wave2-both-fail-listed.json`).

## Card build & audits

- Cards: **454**; deterministic (`checks/card-build.json`).
- Mechanics: planted-bug r2 TRUSTWORTHY; clean mechanics r2 TRUSTWORTHY WITH CAVEATS — `audits/2026-11-21-audit-base-mechanics-r2.md`.
- Quality-w1/w2: 0/10 unsupported each.
- Results audit r1 NOT TRUSTWORTHY (mislabelled A61/A76/A77) → fixed; **results r2 TRUSTWORTHY** (`audits/2026-11-21-audit-experiment-results-results-r2.md`). Trajectory close: ADJUST → hygiene then Dmitry.
- S5: κ=0.723. S2: disagree_rate=0.0610.

## Verdicts (hard30 screen vs A72 `A72/20261106_100918`)

Full table: `artifacts/card-verdicts.md`.

- **A01**: MIXED — target wins 3 but non-target losses 3 ≥ that
- **A02**: CONFIRMED — W=5, win_in_target=4 (≥2/3), target_losses=0 < target_wins
- **A03**: REFUTED — target A72 fails seen=3, fixed≤1 (0)
- **A04**: NO SIGNAL — closed-book floor; only correct-row check in scope (A04)
- **A14**: NOT RUN — no hard30 saved run; A72 failures in targets≈10; A02≈5 (wave1 coded only)
- **A16**: NOT RUN — no hard30 saved run; A72 failures in targets≈10; A02≈5 (wave1 coded only)
- **A18**: NOT RUN — no hard30 saved run; A72 failures in targets≈9; A02≈3 (wave1 coded only)
- **A19**: NOT RUN — no hard30 saved run; A72 failures in targets≈9; A02≈3 (wave1 coded only)
- **A22**: NOT RUN — no hard30 saved run; A72 failures in targets≈9; A02≈3 (wave1 coded only)
- **A23**: NOT RUN — no hard30 saved run; A72 failures in targets≈9; A02≈3 (wave1 coded only)
- **A38**: REFUTED — target A72 fails seen=7, fixed≤1 (1)
- **A41**: NO SIGNAL — too few rows (W=0, target_opportunities=1)
- **A47**: NO SIGNAL — no Should-fix targets mapped to final primaries
- **A48**: REFUTED — target A72 fails seen=5, fixed≤1 (1)
- **A50**: REFUTED — target A72 fails seen=5, fixed≤1 (0)
- **A59**: CONFIRMED — W=3, win_in_target=2 (≥2/3), target_losses=0 < target_wins
- **A61**: REFUTED — target losses 2 ≥ target wins 2
- **A62**: CONFIRMED — W=4, win_in_target=3 (≥2/3), target_losses=0 < target_wins
- **A63**: REFUTED — target A72 fails seen=3, fixed≤1 (1)
- **A64**: NO SIGNAL — too few rows (W=1, target_opportunities=1)
- **A72**: BASELINE (stored as NO SIGNAL comparator) — baseline comparator; no Should-fix targets (labelled baseline in report)
- **A73**: REFUTED — target A72 fails seen=4, fixed≤1 (1)
- **A74**: MIXED — target wins 2 but non-target losses 2 ≥ that
- **A75**: REFUTED — target A72 fails seen=5, fixed≤1 (1)
- **A76**: NO SIGNAL — W=5 win_tgt=3/5 loss_tgt=0 nontgt_loss=1 opp=5 fixed=3
- **A77**: NO SIGNAL — W=4 win_tgt=2/4 loss_tgt=0 nontgt_loss=1 opp=5 fixed=2
- **A78**: REFUTED — target A72 fails seen=5, fixed≤1 (0)
- **A79**: NO SIGNAL — too few rows (W=0, target_opportunities=1)
- **A80**: NO SIGNAL — too few rows (W=1, target_opportunities=1)
- **A81**: CONFIRMED — W=3, win_in_target=2 (≥2/3), target_losses=0 < target_wins
- **A82**: MIXED — target wins 2 but non-target losses 2 ≥ that

W/L exclude A72-unstable qids and JUDGE/GOLD primaries. A80 policy: MIXED requires ≥2 target wins (else NO SIGNAL when sparse).

## Implications

### Reader solutions
1. **OVER-ABS** dominates convertible light-arm losses vs A72 — abstention gates without better evidence use look worse here.
2. **TEMP + AGG** are the reader ceiling even with short/oracle context; A02 is CONFIRMED mainly via ASM/RET fixes, not by eliminating reading errors.
3. **A75 (k=10) REFUTED** — more sessions alone did not convert ASM on this screen.
4. **A63 REFUTED** for AGG on this screen; **A62 CONFIRMED** for TEMP.

### For M
- hard30 is a **screen** from A72 errors (TR overweight). Do not treat rates as population.
- On M, ASM/RET-PART should rise; S understates retrieval methods that look REFUTED/MIXED/NO SIGNAL here.

## Traceability

| claim | source |
|---|---|
| 454 cards | `checks/card-build.json` |
| category counts | `artifacts/taxonomy/category-counts.json` |
| verdicts | `artifacts/card-verdicts.json` via `scripts/s10_verdicts.py` |
| spot-check / second-rater | `checks/judge-spotcheck-summary.json`, `second-rater-summary.json` |
| budget 107 | `results/lme/_budget/budget_day.json` |
| mapping before verdicts | `artifacts/card-to-category.json` |
| human packet | `artifacts/human-packet.md` |
