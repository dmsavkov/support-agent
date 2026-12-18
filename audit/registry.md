# Registry — analyses, results, insights, and cleanup state

Single index over what we have concluded, what is outdated/wrong, what is incomplete, and what to do next. Machine-readable companion files:

- `registry-insights.csv` (34 insight/claim rows)
- `registry-artifacts.csv` (32 artifact rows)

Status vocabulary: `current`, `current_with_caveat`, `superseded`, `invalidated`, `outdated_needs_rerun`, `incomplete_not_run`, `historical_only`, `irreducible_limit` (in CSVs, finer statuses are used).

## Cite these now (with caveats)

| ID | Item | Safe wording |
|---|---|---|
| F1 | S reading bottleneck | Most S CUR failures occur with ALL gold in pack; M is mixed |
| F2 | TEMP vs CUR | **Mixed/side-by-side**: fresh_v1 +1 noise; fresh_v2 +23; pooled secondary |
| F3 | Stronger reader | ERN helps mainly M; historical only (ERN gone) |
| F4 | Extraction cost | X1/X2 read-time lose to TEMP at ~540 extract calls; write-time unproven |
| C4-low | Reasoning low (NEM) | Rep2 recompute strengthens: mean off 31.0 vs low 38.0 on union61 A75; scored in `audit/p4-rescore.md`, official S16 P4 check still pending |
| M1/M2 | Harness/noise | Ledger filtering + ±3/35 operational noise are necessary before citing any number |

## Do not cite until fixed/rerun

| Item | Why | Fix |
|---|---|---|
| S15 B2 gold_fill ceiling | Old packs dropped gold bodies (unpadded ids); builder fixed + packs rebuilt on master c3f84a05 | Rerun CUR/TEMP minimal cells on rebuilt packs before citing |
| S16 P1 factorial absolute scores | Same builder bug + ~20% token shortfall | Rerun after fix; chrono-reorder arm may be cited as null |
| S16 P2 dose curve | Dose0 does not reproduce gold-only (31.0 vs 45) | Rerun dose0/2/10 after fix |
| A59/A61 accuracy, D-TIME accuracy, fake/proxy `real_calls=0` scores | Invalid/excluded by ledger rules | Keep cost only; never rank accuracy |
| Old S12/S13 REASON runs as reasoning evidence | Reasoning tokens not logged/verified | Use only S14 R3/R4 verified runs |

## Outdated / superseded

- F2 headline “refuted on fresh_v2” → official closeout now **mixed**, pooled secondary.
- Row-level TEMP CI → retired; use qid-clustered bootstrap.
- Attached `paper-core.md` C1-C9 numbering → S16 `docs/audit/paper-core.md` renumbers claims; always state numbering system.
- `analysis/results_inventory/*` and findings-ledger totals → regenerated in cleanup (910 runs); regenerate again after new runs before citing totals.
- `analysis/repo-report.md` → pre-S15/S16 exhaustive report; keep for S14 inventory, use this registry + addenda for current state.

## Incomplete — should be analyzed or explicitly closed

| Priority | Gap | Cheapest next step | Est. calls |
|---|---|---|---:|
| P0 | Builder fix + slim gold_fill/dose rerun | Done on master (#40 fix/rebuild, #41 slim scored); full curve/factorial still pending | slim done; full curve extra |
| P1 | Score S16 P4 reasoning from existing rep2 runs; high rep2 pending | Done in `p4-reasoning.md` (partial); run high rep2 + fresh confirm if budget allows | high/fresh extra |
| P1 | Full 23-qid abs pool | Dedicated S/M A72 packs for CUR/TEMP/SCRATCH/FREE | set-dependent |
| P1 | Length-matched FREE-COT | Target TEMP-like output tokens without listing | ~250 |
| P1 | Human judge spot-check | Complete Dmitry sheet / prevalence sample | 0 LLM if human |
| P2 | S4 chunked dense/reranker screen | Retrieval-only recall first | 0 retrieval; reader only if gain |
| P2 | P5 forced-open agent + P6 anatomy | Score existing plans or mark not checked | ~54 + judge-label calls |

## Proposed cleanup structure (do not rewrite history)

```text
registry-insights.csv      # claims/findings with status + next action (this file's data)
registry-artifacts.csv     # every major analysis artifact with status
registry.md                # human index: cite / caveat / do-not-cite / rerun queue
00-summary.md              # audit verdicts (entry point)
post-s16-addendum.md       # S16 revision log
s15-s16-review.md          # prioritized missed-bug review
minimal-audit-gates.md     # G0-G6 gates
evidence-inventory.md      # generated objective inventory (regenerate, don't hand-edit)
recompute/                 # scripts + outputs; regenerate CSV/JSON from raw runs
```

Rules:

1. **Never edit frozen stage reports to fix status.** Add registry/addendum rows pointing to superseding artifacts.
2. **Generated inventories are regenerated, not hand-patched.** Findings ledger → results inventory → repo-report addendum.
3. **Claim IDs are stable by system.** Prefix conflicts: `F*` (S14), `C*` (user paper-core), `S16-C*` (S16 docs).
4. **Every cited number needs:** run id, pack/prompt/reasoning, judge rule/mode, set status, validity class.
5. **Invalidated items stay visible** with `do-not-cite` status; do not delete history.

## Irreducible constraints (not cleanup tasks)

- ERN free route gone; ERN claims are historical.
- Small n (35/61), thin `_abs`/preference/assistant cells, replicate non-independence.
- LLM judge without completed human spot-check.
- LongMemEval synthetic construct; session-level gold ≠ usable evidence.
- Free-model route drift and daily quota.

## Immediate cleanup queue

1. Builder fix + slim rerun landed on master (`c3f84a05` fix/rebuild, `#41` slim scored); full dose/factorial rerun only if needed (P0).
2. P4 reasoning scored partial (`p4-reasoning.md`); decide high rep2 + fresh budget (P1).
3. Finish abs pool + length-matched FREE-COT only if mechanism/safety claims are needed (P1).
4. Findings ledger + results inventory regenerated in cleanup; regenerate again after S16 closes (P2). Repo-report addendum added (`analysis/repo-report-addendum.md`).
5. Human judge spot-check if judge validity becomes load-bearing (P1/P2).
