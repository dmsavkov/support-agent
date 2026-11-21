# Card verdicts (S7)

Baseline A72 `A72/20261106_100918`. Rule: `analysis/s10/verdicts.py`.

Mapping: `artifacts/card-to-category.json` (committed before this file).

| arm | verdict | hard30 | W | L | win∈tgt | loss∈tgt | nontgt L | tgt opp | fixed | targets | reason |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| A01 | **MIXED** | 14 | 5 | 3 | 3 | 0 | 3 | 5 | 3 | ASM | target wins 3 but non-target losses 3 ≥ that |
| A02 | **CONFIRMED** | 18 | 5 | 1 | 4 | 0 | 1 | 8 | 4 | AGG,ASM | W=5, win_in_target=4 (≥2/3), target_losses=0 < target_wins |
| A03 | **REFUTED** | 16 | 6 | 2 | 0 | 0 | 2 | 3 | 0 | AGG | target A72 fails seen=3, fixed≤1 (0) |
| A04 | **NO SIGNAL** | 1 | 1 | 10 | 0 | 0 | 10 | 0 | 0 |  | closed-book floor; only correct-row check in scope (A04) |
| A14 | **NOT RUN** | — | — | — | — | — | — | — | — | ASM,STALE,TEMP | no hard30 saved run; A72 failures in targets≈10; A02≈5 (wave1 coded only) |
| A16 | **NOT RUN** | — | — | — | — | — | — | — | — | ASM,STALE,TEMP | no hard30 saved run; A72 failures in targets≈10; A02≈5 (wave1 coded only) |
| A18 | **NOT RUN** | — | — | — | — | — | — | — | — | AGG,ASM,STALE | no hard30 saved run; A72 failures in targets≈9; A02≈3 (wave1 coded only) |
| A19 | **NOT RUN** | — | — | — | — | — | — | — | — | AGG,ASM,STALE | no hard30 saved run; A72 failures in targets≈9; A02≈3 (wave1 coded only) |
| A22 | **NOT RUN** | — | — | — | — | — | — | — | — | AGG,ASM,STALE | no hard30 saved run; A72 failures in targets≈9; A02≈3 (wave1 coded only) |
| A23 | **NOT RUN** | — | — | — | — | — | — | — | — | AGG,ASM,STALE | no hard30 saved run; A72 failures in targets≈9; A02≈3 (wave1 coded only) |
| A38 | **REFUTED** | 11 | 1 | 1 | 1 | 0 | 1 | 7 | 1 | AGG,TEMP | target A72 fails seen=7, fixed≤1 (1) |
| A41 | **NO SIGNAL** | 10 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | OVER-ANS | too few rows (W=0, target_opportunities=1) |
| A47 | **NO SIGNAL** | 12 | 1 | 1 | 0 | 0 | 1 | 0 | 0 |  | no Should-fix targets mapped to final primaries |
| A48 | **REFUTED** | 12 | 2 | 1 | 1 | 0 | 1 | 5 | 1 | ASM | target A72 fails seen=5, fixed≤1 (1) |
| A50 | **REFUTED** | 13 | 1 | 2 | 0 | 1 | 1 | 5 | 0 | ASM | target A72 fails seen=5, fixed≤1 (0) |
| A59 | **CONFIRMED** | 17 | 3 | 0 | 2 | 0 | 0 | 7 | 2 | AGG,STALE,TEMP | W=3, win_in_target=2 (≥2/3), target_losses=0 < target_wins |
| A61 | **REFUTED** | 13 | 2 | 2 | 2 | 2 | 0 | 5 | 2 | ASM | target losses 2 ≥ target wins 2 |
| A62 | **CONFIRMED** | 17 | 4 | 1 | 3 | 0 | 1 | 4 | 3 | TEMP | W=4, win_in_target=3 (≥2/3), target_losses=0 < target_wins |
| A63 | **REFUTED** | 11 | 3 | 3 | 1 | 0 | 3 | 3 | 1 | AGG | target A72 fails seen=3, fixed≤1 (1) |
| A64 | **NO SIGNAL** | 12 | 1 | 0 | 0 | 0 | 0 | 1 | 0 | OVER-ANS | too few rows (W=1, target_opportunities=1) |
| A72 | **NO SIGNAL** | — | — | — | — | — | — | — | — | — | baseline comparator; no Should-fix targets (labelled baseline in report) |
| A73 | **REFUTED** | 10 | 1 | 5 | 1 | 4 | 1 | 4 | 1 | STALE,TEMP | target A72 fails seen=4, fixed≤1 (1) |
| A74 | **MIXED** | 14 | 4 | 3 | 2 | 1 | 2 | 5 | 2 | ASM | target wins 2 but non-target losses 2 ≥ that |
| A75 | **REFUTED** | 14 | 2 | 0 | 1 | 0 | 0 | 5 | 1 | ASM | target A72 fails seen=5, fixed≤1 (1) |
| A76 | **NO SIGNAL** | 15 | 5 | 1 | 3 | 0 | 1 | 5 | 3 | ASM | W=5 win_tgt=3/5 loss_tgt=0 nontgt_loss=1 opp=5 fixed=3 |
| A77 | **NO SIGNAL** | 15 | 4 | 1 | 2 | 0 | 1 | 5 | 2 | ASM | W=4 win_tgt=2/4 loss_tgt=0 nontgt_loss=1 opp=5 fixed=2 |
| A78 | **REFUTED** | 14 | 1 | 1 | 0 | 0 | 1 | 5 | 0 | ASM | target A72 fails seen=5, fixed≤1 (0) |
| A79 | **NO SIGNAL** | 10 | 0 | 1 | 0 | 0 | 1 | 1 | 0 | OVER-ANS | too few rows (W=0, target_opportunities=1) |
| A80 | **NO SIGNAL** | 9 | 1 | 3 | 1 | 0 | 3 | 1 | 1 | OVER-ANS | too few rows (W=1, target_opportunities=1) |
| A81 | **CONFIRMED** | 14 | 3 | 1 | 2 | 0 | 1 | 3 | 2 | AGG | W=3, win_in_target=2 (≥2/3), target_losses=0 < target_wins |
| A82 | **MIXED** | 18 | 5 | 2 | 2 | 0 | 2 | 3 | 2 | AGG | target wins 2 but non-target losses 2 ≥ that |
