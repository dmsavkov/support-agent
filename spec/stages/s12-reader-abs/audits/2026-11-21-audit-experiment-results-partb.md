# Audit — s12 Part B results (experiment-results)

**Date.** 2026-11-21 (UTC) / 2026-11-22 Europe/Moscow  
**Scope.** Part B reader-only replay on saved A72 contexts; also spot-check Part A mechanics artifacts.  
**Verdict.** **Pass with notes** — numbers match artifacts; falsifier correctly non-triggered; Ernie arms dominate; one Ernie abs-guard format glitch.

## Inventory checked

| Artifact | Present |
|---|---|
| `artifacts/partb-set.json` | yes (23 OVER-ABS ALL + 6 abs) |
| `artifacts/partb-r{0,1,2,3}.jsonl` | yes (29 rows each) |
| `checks/partb-smoke3-report.json` | yes (smoke first, 5 calls) |
| `checks/partb-report.json` + `.md` | yes |
| `checks/budget-s12.jsonl` | yes (sum real_calls=152) |
| `checks/abstention-rescore.json` | yes |
| `checks/mechanics-plant.json` | ok=true |
| `artifacts/noisy-qids.json` | 8 qids |

## Recompute (independent)

From `partb-r*.jsonl` outcome fields:

| Arm | OVER correct/wrong/abs | Guard correct-abs / over |
|---|---|---|
| R0 | 7 / 1 / 15 | 5 / 1 |
| R1 | 12 / 6 / 5 | 5 / 1 |
| R2 | 21 / 1 / 1 | 5 / 1* |
| R3 | 21 / 1 / 1 | 5 / 1 |

Matches `partb-report.json`. Stage spend 152 ≤ 200. Day counter advanced (budget_day includes these calls).

\*R2 `f685340e_abs` answer is literally `<short answer>` with outcome `over_answer_but_correct` — judge said yes on a template stub. Treat as unreliable abs-guard point for R2, not evidence of better abstention.

## Falsifier

R0 OVER abstentions answered by R1: 10 total → 5 correct, 5 wrong. Report text: “prompt helped more than it hid.” Under the brief’s “mostly WRONG” bar, falsifier does **not** fire. Note: 50/50 is weak evidence for the soft prompt alone; Ernie (R2) on the **same** current prompt already gets 21/23 correct — reader model >> prompt on this set.

## Quote sample (trust)

1. **R1 win:** `10e09553` gold `7`; R0 abstain; R1 `7 largemouth bass` — gold bass count is in packed memory (card/context exists).  
2. **R1 fail:** `gpt4_21adecb5` gold `6 months`; R1 `12 months` — answered instead of abstaining but arithmetic wrong.  
3. **Abs guard:** `gpt4_fe651585_abs` R0 over-answers `Alex`; R2/R3 correctly abstain — soft prompt does not break Ernie abstention on this abs id (R3 also abstains). R3 fails `f685340e_abs` by answering tennis frequency (over-answer).

## Part A spot

- Planted non-`_abs` abstention → rule false: PASS.  
- A72 hard30 re-score Δ −0.167 from five non-abs abstentions previously judged correct; excl-noisy flat — flips are the unstable/noisy cluster.  
- A02 `overlay_s_dates: true` + unit tests present; no A02 re-run (as required).

## Issues / not blockers

1. Flips list includes answer-text-only changes with same outcome (e.g. `$12` → `$12 per mug`) — noisy for “material flip” reading; filter on outcome change when citing.  
2. R2 abs-guard format stub.  
3. Falsifier wording “helped more” at 5–5 is slightly overstated; equal split.

## Confidence

**High** on counts and budget. **Medium** on causal claim “soft prompt helps” given Ernie+current ≈ Ernie+soft and Nemotron soft is only +5 correct net with +5 wrong conversions.
