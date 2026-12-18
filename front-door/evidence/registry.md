# Registry — analyses, results, insights, and cleanup state

Single index over what we have concluded, what is outdated/wrong, what is incomplete, and what to do next. Machine-readable companion files:

- `registry-insights.csv` (34 insight/claim rows)
- `registry-artifacts.csv` (36 artifact rows)

Status vocabulary: `current`, `current_with_caveat`, `superseded`, `invalidated`, `outdated_needs_rerun`, `incomplete_not_run`, `historical_only`, `irreducible_limit` (in CSVs, finer statuses are used).

## Cite these now (with caveats)

| ID | Item | Safe wording |
|---|---|---|
| F1 | S reading bottleneck | Most S CUR failures occur with ALL gold in pack; M is mixed |
| F2 | TEMP vs CUR | **Mixed/side-by-side**: fresh_v1 +1 noise; fresh_v2 +23; pooled secondary |
| F3 | Stronger reader | ERN helps mainly M; historical only (ERN gone) |
| F4 | Extraction cost | X1/X2 read-time lose to TEMP at ~540 extract calls; write-time unproven |
| C4-low/high | Reasoning low/high (NEM) | After #43: off 31.0, low 38.0, high 39.5 (reps 40,39) on union61 A75; official `p4-reasoning.md`; fresh confirm still pending, keep exploratory |
| M1/M2 | Harness/noise | Ledger filtering + ±3/35 operational noise are necessary before citing any number |

## Do not cite until fixed/rerun

| Item | Why | Fix |
|---|---|---|
| S15 B2 / S16 P2 pre-fix absolute scores | Old packs dropped gold bodies (unpadded ids); fixed slim dose0/gold_fill/dose10 scored (#41) | Cite fixed slim only; full curve still needs fixed rerun |
| S16 P1 factorial absolute scores | Same builder bug + ~20% token shortfall | Rerun full factorial on fixed packs if needed; chrono-reorder arm citable as null |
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
| P1 | Fresh reasoning confirmation | Dev P4 done incl. high rep2 (#43); fresh_v2 CUR reasoning still pending | fresh extra |
| P1 | Full 23-qid abs pool | Wrap-up partial: CUR remain12 clean, TEMP remain stopped (429); SCRATCH/FREE remain12 not run | set-dependent |
| P1 | Length-matched FREE-COT | Done (#43): FREECOTLONG 34.0 @159.6 tok_out ≈ TEMP length, does not recover listing gain | done |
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
2. P4 reasoning scored incl. high rep2 (`p4-reasoning.md`, #43); fresh confirmation only if budget allows (P1).
3. Finish abs pool if safety claims needed (P1). Length-matched FREE-COT done (#43, null for length rival).
4. Findings ledger + results inventory regenerated in cleanup; regenerate again after S16 closes (P2). Repo-report addendum added (`analysis/repo-report-addendum.md`).
5. Human judge spot-check if judge validity becomes load-bearing (P1/P2).
