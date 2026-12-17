# S15/S16 review — missed bugs, inflation, and what remains irreducible

Scope: `spec/stages/s15-confirmation/*`, `spec/stages/s16-presentation/*`, their scripts/runs/checks, the F2/F4 wording change (`72f4afcb`), and post-merge P4 remainder note (`5cab1499`). Method: re-read briefs/plans/checks/scripts and recomputed key cells from raw predictions/packs/calls. No LLM calls. Held-out 110 not read.

Bottom line: S15/S16 asked the right questions and S16 P0 audits are genuinely good. But the new pack builders introduced a critical rendering bug that invalidates the perfect-retrieval/dose/factorial absolute scores. Several other verdicts are overstated because negative controls failed and were not treated as stopping conditions.

**Master update (`c3f84a05`):** builder fixed (padded ids + render asserts + `tests/test_pack_sid_padding.py`), packs rebuilt and pass the empty-body gate, prior scores explicitly invalidated in S16 checks. Reader reruns on rebuilt packs are still pending; P4 high rep2/P5/P6/report remain pending per `p4-remainder.md`.

## Priority issues (high → low)

| Pri | Issue | Affects finding/result | Direction / inflation | Fix |
|---|---|---|---|---|
| **P0-1** | Pack-builder id mismatch drops gold bodies: builders map history index to unpadded `s{i}`, store keys are zero-padded `s000...`; `_render` silently uses `store.get(sid,'')` | S15 B2 gold_fill; S16 P1 factorial; S16 P2 dose | **Large.** Dose0 (gold-first, 0 fillers) scores 31.0 vs gold-only 45/61; paired gold-only wins 15, dose0 wins 1 (net -14). 28/61 questions have a gold history index <100; gold_fill/dose/factorial packs have 30-31 empty bodies vs 0 in method/gold-only packs | Fix id padding/normalization, assert every chosen/gold id in store + non-empty body, rebuild packs, rerun minimal controls |
| **P0-2** | Hard-filler cells have an extra defect: ranked fillers are generated with unpadded ids, random fillers from padded store keys | S16 P1 hard-vs-random; P2 hard10 | **Medium.** Hard packs have 31 gold-empty + 33 filler-empty bodies; random packs have 31 gold-empty + 0 filler-empty. Hard-vs-random deltas (-1 to -3) are confounded by missing filler bodies | Same builder fix; recompute empty gold vs filler counts per cell after rebuild |
| **P0-3** | Negative-control failure ignored: dose0 should reproduce gold-only; it does not | S16 C2/C4 (s16 numbering), audit C1/C2 | **Large.** Total dose drop 0→20 is only 1.5 rows because the starting point is already depressed by ~14 rows. “Flat fade” and “dose≥10 ≈ method” cannot be interpreted | Treat dose0 mismatch as INVALID; fix builder, rerun dose curve |
| **P0-4** | Token band missed in P1 factorial | S16 position claim | **Medium.** Factorial CUR mean tokens_in 11,656 vs A72 method 14,489 (~20% short), outside ±5% plan target. Chrono-reorder arm is token-matched and null, so position conclusion survives only via that arm | Mark factorial cells token-invalid; rely on chrono-reorder arm or rerun token-matched |
| **P0-5** | FREE-COT length target missed | S16 mechanism C5/C6; audit C3 | **Medium.** FREE-COT tokens_out 45.9 vs TEMP 159.9 on union61. Brief CoT does not explain TEMP, but length-matched CoT rival remains untested | Either length-match FREE-COT (~150 tok_out) or downgrade wording to “brief CoT” |
| **P1-6** | Fresh_v2 exposure is extensive | F2/C3 confirmation | **Medium.** S16 P0 counts 66 fresh-touching sessions; P3 confirm adds more fresh_v2 SCRATCH/FREE cells. Leak-clean ≠ untouched/single-use | Stop calling fresh_v2 pristine; new headline needs fresh_v3 or a single frozen held-out decision |
| **P1-7** | S16 Phase 4 reasoning exists as runs but no scored check | Audit C4 | **Medium, upward.** R4-low rep2 recomputes stronger: CUR off rep2 30/61, R4-low rep2 39/61 (+9 paired, 11W/2L); means off 31.0 vs low 38.0 (+7). High rep2 still pending per `p4-remainder.md` | Score P4 explicitly (off/low/high × reps + fresh confirm + overlap) before upgrading C4 |
| **P1-8** | Abs probe is pooled, reused, and fragile | TEMP/SCRATCH safety | **Small n, verdict-sensitive.** Pool = 11 safe `_abs` across union61 + fresh S/M A72 with reused reps/settings; ids not printed in md. SCRATCH unsafe by Δ+2.0 CI [0.5,4.0]; TEMP ok by rule with CI [0.0,4.0]. Full 23-qid pool deferred | Run full abs pool on dedicated packs; cluster by qid; print ids in check appendix if safe-set rules allow |
| **P1-9** | Phase A “explained” is post-hoc composition arithmetic | F2 | **Medium.** V1 is S-only/NEM/s13; V2 pooled includes ERN + M packs. M share explains much of +23, but S-only still differs (v1 NEM +1; v2 NEM S +3; v2 ERN S +6) | Keep official **mixed/side-by-side** wording; do not claim causal explanation |
| **P2-10** | B3 ablation baselines are reused across dates | TEMP mechanism | **Small-medium.** CUR is 1 older rep (35/61, Dec 2) vs TEMP/SCRATCH/WORDS Dec 11 reps; TEMP net +1.5 noise. TR slice is the only clear move | Rerun CUR same-day in mechanism blocks or label date-drift caveat |
| **P2-11** | P0 position audit is observational and offset-fragile | Position rival | **Small-medium.** M wrongs have deeper gold/later offsets, S does not. Char offset uses first content-prefix match in prompts body; harder/longer packs mechanically shift offsets | Treat as hypothesis generation only; causal test is chrono-reorder/factorial after fix |
| **P2-12** | S16 P2 first dose build collapsed, then mixed v1/p2b cells | Dose curve | **Medium.** Executor caught identical dose5/10/20 packs and reran p2b, but dose0/dose2 remain v1 buggy packs in the same curve | Rebuild whole curve with one fixed builder version |
| **P2-13** | Cost-scope table has many 0-token historical families | Cost claims | **Small for accuracy, large for cost tables.** Old logs/prediction token dicts are not summed the same way; tokens=0 means not found, not free | Mark token totals `not found` unless calls.jsonl scalar tokens exist; state scope per number |
| **P3-14** | Stage completeness gaps | S16 deliverable | **Medium for trust, low for numbers.** No `s16-report.md`, no P4 scored check, no P5 seeded-agent check, no P6 anatomy check found after pull; `p4-remainder.md` says high rep2/P5/P6/report continue | Write scored P4/P5/P6 checks or explicitly mark phases not checked |
| **P3-15** | Label/metric drift persists | Provenance | **Small-medium.** Agent bucket mislabel (now corrected by P0 relabel), Q3 mislabel in S14 check, X2 stale metrics file | Generate status/label tables from artifacts; lint metrics-vs-notes counts |

## Inflation summary

- **Gold_fill/dose/factorial absolute scores are depressed by roughly the gold-only gap itself.** Dose0 is 14 rows below gold-only paired (15W/1L for gold-only). Any “gain disappears with fillers” arithmetic using those packs is invalid.
- **Hard-vs-random filler deltas are biased by missing filler bodies** in hard packs (33 filler-empty vs 0 in random packs, recomputed classification).
- **TEMP mechanism effect is overstated if FREE-COT is described as length-matched.** It was ~71% shorter in output tokens than TEMP on union61.
- **Fresh_v2 confirmation strength is overstated if described as untouched.** Exposure count is 66 sessions; the set is leak-clean but repeatedly used.
- **Reasoning low effect may be understated in the original audit.** Rep2 paired +9 and mean +7 vs off strengthens C4-low, but high/fresh confirmation is still pending.

## What S15/S16 did well

- S15 B1 no-context is a clean contamination control for NEM (0/52 non-_abs).
- S15 Phase A and type-mix skew correctly forced side-by-side F2 reporting; closeout now says **mixed**.
- S16 P0 agent relabel, cost-scope, fresh-exposure, and position audits are exactly the kind of zero-call checks that should be gates.
- S16 caught and fixed the collapsed dose packs (`p2b`) — proof that builder checks work when present.
- ERN halt handling was correct: no substitute model, NEM-only continuation labelled.

## Irreducible constraints (separate from fixable bugs)

These cannot be fixed by better prompts alone and must be stated as limits:

1. **ERN is gone.** ERN R4, ERN gold_fill, ERN B1-B3, and any ERN extension cannot be rerun on the free route. Historical ERN numbers are frozen evidence only.
2. **Small n.** Fresh_v2 cells are n=35; union61 n=61; `_abs` n=5 on fresh_v2 and 11 in the pooled probe. Per-type and abstention claims will remain fragile.
3. **Replicates are not new samples.** Same questions/packs/seeds; reps estimate reader stochasticity only.
4. **Judge is an LLM.** V11 is a blind-agent audit (48/50), not human ground truth; the human spot-check remains the limiting factor for judge-perfect claims.
5. **Benchmark construct.** LongMemEval histories are synthetic/templated; session-level gold coverage is not the same as usable evidence; results may not transfer to real support-agent traffic.
6. **Model-route drift.** Multi-day free-model runs can drift even with served-model logging; same-day controls are limited by quota.
7. **Quota/time.** Fixing builders and rerunning controls costs hundreds of calls; some arms (S4, C1, G1/G2, X3-X7, W1) remain deferred unless explicitly prioritized.

## Required next actions

1. Patch pack builders (`s15_build_dev_packs.py`, `s16_build_presentation_packs.py`): padded/normalized ids, assert chosen ⊆ store, assert gold bodies non-empty.
2. Rebuild gold_fill + dose0/2/10 packs; verify dose0 ≈ gold-only within noise before interpreting dose/position.
3. Rerun minimal controls only: gold_fill CUR/TEMP and dose0/2/10 CUR (NEM), 2 reps.
4. Score S16 P4 reasoning explicitly using existing rep2 runs + pending high rep2/fresh cells.
5. Finish full 23-qid abs pool before recommending SCRATCH/TEMP broadly.
6. Use a new confirmation set for any new headline; treat fresh_v2 as exposed.

## Bottom line changed?

Yes. The S15/S16 story is weaker than its checks state:

- C1/C2 ceilings from filler/dose packs are **invalid pending rebuild**.
- Position null survives only through the chrono-reorder arm.
- TEMP mechanism is narrowed to “listing > brief CoT,” with abstention risk unresolved.
- Reasoning-low looks stronger after rep2, but still needs a scored P4 check.
- The next critical step is builder hygiene + negative controls, not more arms.
