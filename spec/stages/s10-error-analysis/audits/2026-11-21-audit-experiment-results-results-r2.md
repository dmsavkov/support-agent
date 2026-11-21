sha256: abc006e0f2bb2b16cd2bcb9aea9cb3cffc10b30852f338b6d064dfcd41d820cc

# results audit r2 — s10-error-analysis — 2026-11-21

Snapshot: commit `57fb126` (verdict fix + `verdicts.py` checked in); mapping `26f7937`; baseline A72 `20261106_100918`.
Auditor: bc-a9ffd3ae-be63-5526-ba98-3dbea2ace70e (audit-experiment-results, results lens).
Round: r2 of 3. Prerequisites: r1 blocking fixed.

## Decision
**Yes — the report may be written from these counts and verdicts.**

## Verdict
**TRUSTWORTHY** — r1 blockers cleared; independent `decide_verdict` + full `build_verdicts` rebuild match committed JSON; `errors-report.md` tallies match.

## Blocking
None.

## Major
None.

## r1 blockers — cleared

| Item | r1 | r2 check |
|---|---|---|
| A61 → REFUTED | labelled wrong | `loss_in_target=2 ≥ win_in_target=2` → **REFUTED** via brief second REFUTED clause |
| A76 / A77 → NO SIGNAL | labelled MIXED | win_tgt frac 3/5 and 2/4 both &lt; 2/3; nontgt_loss &lt; win_tgt; fixed&gt;1 → **NO SIGNAL** (failed 2/3 is not MIXED) |
| A80 MIXED vs NO SIGNAL | ambiguous | policy explicit: MIXED needs `win_in_target≥2`; W=1 opp=1 → **NO SIGNAL** |
| `verdicts.py` committed | missing | tracked; last commit `57fb126` |
| A6 question-level counts | incomplete | `overall_unique_qid` + `by_set_unique_qid` present; recomputed from primaries **equal** |
| A41 / A64 quotes empty | empty | all arms (incl. A41/A64) have non-empty quotes |

## Independent recomputes

Rule order in `analysis/s10/verdicts.py::decide_verdict`: CONFIRMED → REFUTED → MIXED → NO SIGNAL. Brief + A80 soft floor (`win_in_target≥2` before MIXED).

### Required sample (must-include)

| arm | W | win_tgt | loss_tgt | nontgt | opp | fixed | targets | committed | recomputed |
|---|---:|---:|---:|---:|---:|---:|---|---|---|
| **A61** | 2 | 2 | 2 | 0 | 5 | 2 | ASM | REFUTED | REFUTED |
| **A76** | 5 | 3 | 0 | 1 | 5 | 3 | ASM | NO SIGNAL | NO SIGNAL |
| **A77** | 4 | 2 | 0 | 1 | 5 | 2 | ASM | NO SIGNAL | NO SIGNAL |
| **A02** | 5 | 4 | 0 | 1 | 8 | 4 | AGG,ASM | CONFIRMED | CONFIRMED |
| **A80** | 1 | 1 | 0 | 3 | 1 | 1 | OVER-ANS | NO SIGNAL | NO SIGNAL |

Gate notes:
- **A61:** not CONFIRMED (W&lt;3); REFUTED on `loss_tgt ≥ win_tgt` (2≥2). Wins/losses both ASM.
- **A76:** CONFIRMED fails (3/5 &lt; 2/3); REFUTED fails (fixed=3); MIXED fails (nontgt 1 &lt; win_tgt 3) → NO SIGNAL.
- **A77:** same pattern (2/4 &lt; 2/3; nontgt 1 &lt; 2) → NO SIGNAL.
- **A02:** W≥3, 4/5≥2/3, loss_tgt&lt;win_tgt → CONFIRMED.
- **A80:** sparse (W&lt;3, opp&lt;3); MIXED blocked by policy → NO SIGNAL.

### Extra sample (≥6 cards; include CONFIRMED / REFUTED / NOT RUN / MIXED)

| arm | committed | recomputed |
|---|---|---|
| A01 | MIXED | MIXED |
| A03 | REFUTED | REFUTED |
| A59, A62, A81 | CONFIRMED | CONFIRMED |
| A74, A82 | MIXED | MIXED |
| A14 (NOT RUN) | upper_bound A72=10 A02=5 | match |
| A18 (NOT RUN) | upper_bound A72=9 A02=3 | match |

Full `build_verdicts(root)` vs committed `artifacts/card-verdicts.json`: all keys (verdict, reason, W/L, win/loss targets, wins/losses qid sets, category_counts, counts_by_verdict) **identical** for the sample arms and globally for counts.

## Tallies: errors-report ↔ JSON

### Verdict bags
JSON `counts_by_verdict`: CONFIRMED 4 / REFUTED 9 / MIXED 3 / NO SIGNAL 9 / NOT RUN 6.

Report conclusion lists match arm sets except NO SIGNAL prose lists 8 method arms and omits **A72** (stored as NO SIGNAL baseline; counted in the 9). Per-arm section labels A72 BASELINE. Numbers otherwise match; every per-arm reason string in the report matches JSON.

### Taxonomy (A6)
`category-counts.json` == embedded `card-verdicts.json.category_counts` == `question_level_counts(primaries)`.

Report table (arm-level / unique qid) matches JSON for all 9 primaries. Wave1 n=73 / wave2 n=132; wave1 TEMP22 AGG16 OVER-ABS10 STALE7 ASM11 match report conclusion. A72-hard30 column: TEMP4 AGG3 ASM5 STALE1 OVER-ANS1 OVER-ABS0 — recomputed OK. Example card_ids resolve to claimed primaries.

### Spot / second-rater / budget (A5, A10, Expected)
| check | value | source | stop |
|---|---|---|---|
| spot disagree | 5/82 = 0.0610 (6.1%) | `checks/judge-spotcheck-summary.json` | &gt;30% — pass |
| κ | 0.722736 (19/25) | recomputed from `second-rater.jsonl`; summary 0.7227 | &lt;0.4 — pass |
| OpenRouter | 107 (82 judge + 25 second_rater) | `budget-s10.jsonl` + `budget_day.json` count=107 | ≤300; target ≤150 — pass |
| reader answer runs | 0 | ledger roles only judge/second_rater | A10 |

### Mapping / exclusions / quotes (A7)
- `card-to-category.json` commit `26f7937` before first verdicts `f06c591` / fix `57fb126`.
- W/L exclude GOLD, JUDGE, unstable (7 A72-unstable qids listed per arm).
- Quotes non-empty for every non-baseline arm (incl. A41/A64 fallbacks).

## Minor (non-blocking)
1. Conclusion **NO SIGNAL (9)** arm list omits A72 (baseline counted in JSON bag). Prefer “8 + A72 baseline” or list A72.
2. A80 MIXED floor (`win_in_target≥2`) is documented in JSON/`verdicts.py` and report line 79; slightly stronger than bare brief MIXED wording — explicit and applied consistently.

## Clean (carried from r1, still OK)
mapping-before-verdicts; taxonomy n; κ 0.72; spot 6.1%; budget 107; CONFIRMED A02/A59/A62/A81; REFUTED A61; NO SIGNAL A76/A77/A80.

## Decision for executor
Proceed: treat `errors-report.md` counts/verdicts as reportable; trajectory-close may run. No further results-audit round required unless artifacts change.
