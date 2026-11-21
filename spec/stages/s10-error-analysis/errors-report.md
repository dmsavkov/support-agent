# errors-report — s10 error analysis (S)

## Conclusion

On the hard30 **screen** set, main-track failures are dominated by **reader** errors once evidence is in context: wave-1 deep codes are **TEMP 22 / AGG 16 / OVER-ABS 10 / STALE 7**, with assembly/retrieval (**ASM 11**) second. Wave-2 light rows (other arms' unique losses + pool120 remainder) are mostly **OVER-ABS (75/132)** and **ASM (30/132)** — arms that lose where A72 is correct often abstain or miss pack depth, not novel taxonomy.

Method-card verdicts (rule fixed before coding; mapping in `artifacts/card-to-category.json` committed first):

- **CONFIRMED (4):** A02 (oracle), A59 (dated facts), A62 (temporal prompt), A81 (round units).
- **REFUTED (8):** A03, A38, A48, A50, A63, A73, A75, A78 — target opportunities seen but rarely fixed, or target losses dominate.
- **MIXED (5):** A01, A74, A76, A77, A82 — some target wins canceled by non-target losses or <2/3 target share.
- **NO SIGNAL / FLOOR / NOT RUN:** remaining arms (including A04 floor; A14–A23 not run).

Judge spot-check disagreement **5/82 = 6.1%** (stop was >30%). Second-rater Cohen's κ **0.72** on 25 rows (stop <0.4). OpenRouter calls this stage: **107** (82 spot + 25 second-rater); **0** reader answer runs. Held-out 110 ids never loaded (exact-id checks).

## Taxonomy (A6)

Final primaries (definitions: `artifacts/taxonomy/categories.md`):

| primary | wave1 arm-rows | wave1 A72-hard30 q | wave2 light | example |
|---|---:|---:|---:|---|
| TEMP | 22 | 4 | 16 | `hard30__A72__982b5123` |
| AGG | 16 | 3 | 4 | `hard30__A72__a3838d2b` |
| ASM | 11 | 5 | 30 | `hard30__A82__a3838d2b` |
| OVER-ABS | 10 | 0 | 75 | `hard30__A02__d6233ab6` |
| STALE | 7 | 1 | 6 | `hard30__A72__ba61f0b9` |
| OVER-ANS | 3 | 1 | 0 | `hard30__A72__gpt4_fe651585_abs` |
| PREF | 2 | 0 | 0 | `hard30__A01__d6233ab6` |
| Q-MISREAD | 1 | 0 | 1 | `hard30__A01__eace081b` |
| GOLD | 1 | 0 | 0 | `val40__A72__370a8ff4` |

Wave-1 n=73; wave-2 n=132. Both-fail hard30 light-arm rows listed not coded: 231 (`artifacts/coding/wave2-both-fail-listed.json`).

## Card build & audits

- Cards: **454** failure cards; deterministic rebuild (`checks/card-build.json`).
- Mechanics: planted-bug r2 TRUSTWORTHY; clean mechanics r2 **TRUSTWORTHY WITH CAVEATS** (writer unmarked «GOLD» MAJOR) — `audits/2026-11-21-audit-base-mechanics-r2.md`.
- Quality-w1: 0/10 unsupported; quality-w2: 0/10 unsupported.
- S5: κ=0.723 (`checks/second-rater-summary.json`).
- S2: disagree_rate=0.0610 (`checks/judge-spotcheck-summary.json`).

## Verdicts (hard30 screen vs A72 `A72/20261106_100918`)

See `artifacts/card-verdicts.md` for the full table. Summary:

- **A01**: MIXED — target wins 3 but non-target losses 3 ≥ that
- **A02**: CONFIRMED — W=5, win_in_target=4 (≥2/3), target_losses=0 < target_wins
- **A03**: REFUTED — target A72 fails seen=3, fixed≤1 (0)
- **A04**: FLOOR — closed-book floor; only correct-row check in scope
- **A14**: NOT RUN — no hard30 saved run; A72 failures in targets≈10; A02≈5 (wave1 coded only)
- **A16**: NOT RUN — no hard30 saved run; A72 failures in targets≈10; A02≈5 (wave1 coded only)
- **A18**: NOT RUN — no hard30 saved run; A72 failures in targets≈9; A02≈3 (wave1 coded only)
- **A19**: NOT RUN — no hard30 saved run; A72 failures in targets≈9; A02≈3 (wave1 coded only)
- **A22**: NOT RUN — no hard30 saved run; A72 failures in targets≈9; A02≈3 (wave1 coded only)
- **A23**: NOT RUN — no hard30 saved run; A72 failures in targets≈9; A02≈3 (wave1 coded only)
- **A38**: REFUTED — target A72 fails seen=7, fixed≤1 (1)
- **A41**: NO SIGNAL — too few rows (W=0, target_opportunities=1)
- **A47**: NO SIGNAL — too few rows (W=1, target_opportunities=0)
- **A48**: REFUTED — target A72 fails seen=5, fixed≤1 (1)
- **A50**: REFUTED — target A72 fails seen=5, fixed≤1 (0)
- **A59**: CONFIRMED — W=3, win_in_target=2 (≥2/3), target_losses=0 < target_wins
- **A61**: NO SIGNAL — W=2 L=2 win_tgt=2 loss_tgt=2 opp=5 fixed=2
- **A62**: CONFIRMED — W=4, win_in_target=3 (≥2/3), target_losses=0 < target_wins
- **A63**: REFUTED — target A72 fails seen=3, fixed≤1 (1)
- **A64**: NO SIGNAL — too few rows (W=1, target_opportunities=1)
- **A73**: REFUTED — target A72 fails seen=4, fixed≤1 (1)
- **A74**: MIXED — target wins 2 but non-target losses 2 ≥ that
- **A75**: REFUTED — target A72 fails seen=5, fixed≤1 (1)
- **A76**: MIXED — W=5 but only 3 in target (<2/3)
- **A77**: MIXED — W=4 but only 2 in target (<2/3)
- **A78**: REFUTED — target A72 fails seen=5, fixed≤1 (0)
- **A79**: NO SIGNAL — too few rows (W=0, target_opportunities=1)
- **A80**: NO SIGNAL — too few rows (W=1, target_opportunities=1)
- **A81**: CONFIRMED — W=3, win_in_target=2 (≥2/3), target_losses=0 < target_wins
- **A82**: MIXED — target wins 2 but non-target losses 2 ≥ that

Numbers exclude A72-unstable qids and coded JUDGE/GOLD from W/L.

## Implications

### Reader solutions
1. **Abstention is the largest convertible light-arm failure** (OVER-ABS). Gates/self-consistency that increase abstention without better evidence use will look worse on hard30 losses vs A72.
2. **TEMP + AGG remain the reader ceiling** even with oracle context (A02 still has reading misses; A02 CONFIRMED mainly by fixing ASM/RET). Chronology prompts (A62 CONFIRMED) help TEMP; enumerate-then-count (A63) is REFUTED on this screen.
3. **k-extension alone is REFUTED (A75)** — retrieval depth without reader change does not convert ASM rows here.
4. **Writer/item memories** need better gold marking for analysis (mechanics caveat); fact-first A59 is CONFIRMED on targets.

### For M (and beyond S)
- hard30 is a **screen** built from A72 errors (TR overweight). Treat all hard30 rates as screen, not population.
- On M, expect ASM/RET-PART share to rise; S results understate retrieval value of k/MMR/HyDE-style arms that look REFUTED/MIXED here.
- Prefer reader fixes that target TEMP/AGG/OVER-ABS with short contexts (A02-like) before spending budget on deeper retrieval for S.

## Traceability

| claim | source |
|---|---|
| 454 cards / deterministic | `checks/card-build.json` |
| taxonomy counts | `artifacts/taxonomy/wave1-primary.json`, `wave2-primary.json` |
| verdicts | `artifacts/card-verdicts.json` |
| spot-check | `checks/judge-spotcheck-summary.json` |
| second-rater | `checks/second-rater-summary.json` |
| budget day count 107 | `results/lme/_budget/budget_day.json` + `checks/budget-s10.jsonl` |
| mapping before verdicts | `artifacts/card-to-category.json` (S6) |
| human packet | `artifacts/human-packet.md` |

## Human packet
`artifacts/human-packet.md` — 20 stratified cards for Dmitry review.
