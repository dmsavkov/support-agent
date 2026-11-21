# s12 Part B — abstention mini test

**Set.** 23 OVER-ABS with `gold_pack_status=ALL` on saved A72 context + 6 `_abs` guard (hard30∪pool120). Smoke3 clean (5 real calls). Stage spend **152 / 200**.

## Per-arm (OVER-ABS / `_abs` guard)

| Arm | Reader | Prompt | OVER correct | OVER wrong | OVER abstained | Guard correct-abstain | Guard over-answer |
|---|---|---|---:|---:|---:|---:|---:|
| R0 | saved A72 | current | 7 | 1 | 15 | 5 | 1 |
| R1 | Nemotron free | abs-soft | 12 | 6 | 5 | 5 | 1 |
| R2 | Ernie free | current | 21 | 1 | 1 | 5 | 1* |
| R3 | Ernie free | abs-soft | 21 | 1 | 1 | 5 | 1 |

\*R2 `f685340e_abs` emitted a format stub (`<short answer>`); judge still marked yes — counted as over-answer/garbled.

## Falsifier (R1 vs R0 abstentions)

Of **15** R0 OVER-ABS abstentions, R1 answered **10**: **5 correct / 5 wrong**. Not “mostly wrong” — prompt is not only hiding reading failures, but half of conversions are still wrong answers (TEMP/AGG style).

## Flips vs R0 (outcome or answer change)

See `partb-report.json` → `flips_vs_r0` (57 rows). Material R1 abstention→answer flips:

| qid | R0 → R1 | gold | R1 answer (short) |
|---|---|---|---|
| 10e09553 | abstained → **correct** | 7 | 7 largemouth bass |
| 2ebe6c92 | abstained → **correct** | The Nightingale… | The Nightingale |
| 505af2f5 | abstained → **correct** | creamer pref rubric | almond-milk creamer variants |
| a96c20ee | abstained → **correct** | Harvard | Harvard University |
| af8d2e46 | abstained → **correct** | 7 | 7 shirts |
| 60159905 | abstained → **wrong** | three | 2 |
| 9a707b81 | abstained → **wrong** | 21 days | 25 days ago |
| cc6d1ec1 | abstained → **wrong** | Two months | three months |
| gpt4_21adecb5 | abstained → **wrong** | 6 months | 12 months |
| gpt4_cd90e484 | abstained → **wrong** | Two weeks | three weeks |

Ernie (R2/R3) converts nearly all OVER-ABS abstentions to correct answers on the same contexts; abs-soft vs direct does not change OVER counts (21/1/1 both).

## Part A pointers

- Abstention re-score: `checks/abstention-rescore.md` (A72 hard30 0.533→0.367; excl-noisy unchanged 0.455)
- Noisy qids: `artifacts/noisy-qids.json`
- Mechanics plant: `checks/mechanics-plant.json` PASS
- Gold pack: OVER-ABS unique 25 → ALL 23 / ABSENT 2 (`5d3d2817`, `d6233ab6`)
