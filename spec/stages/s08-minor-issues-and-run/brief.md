# brief — s08 stage 1 (fix gate, trusted baseline)

Human-owned. Agents propose later edits in `fix_plan.md` as `SPEC-CHANGE`.
Intent source: [`stage1-spec.md`](stage1-spec.md) on master `a0f0c53`.
`.cursor/rules/spec.mdc` is **not in the repo** (not on master, not in history). This brief follows the stage layout used by s06/s07 and the notes in `spec-mdc-patch.md`. Paths and CLI are plan territory.

## Conclusion
Make the harness honest, then run **one** clean A72 baseline. No other method is re-run. Legal work is re-scoring and leak-free twins, not new LLM arms.

## Goal
Reproducible runs, no silent dead strategies, legal tables without a title hint, and a fresh A72 pool the next stage can cut hard sets from.

## Prerequisites
Fixes in plan Part A land and their tests pass before any Part C call. Frozen pool file is committed before the first real call.

## Decisions this brief depends on
- Data: LongMemEval cleaned setting `s`. Sets: `sets/full500.json` (500), `sets/confirm150.json` (150), `sets/val40.json` (40). Held-out = confirm150 minus val40 = **110 ids**. Eligible pool = full500 minus confirm150 = **350 ids**.
- Models (current harness, `configs/base.yaml`): reader/writer VL free; judge Ultra free; paid Ultra fallback. `batch.judge` default 0; scoring pin `--batch-judge 8`. `batch.read` 0.
- Budget: soft 750 / hard 950 real calls per UTC day. This stage’s only real calls are Part C (~135 + ~90).
- Baseline: A72 (fastembed hybrid). Prior val40 `results/lme/A72/20261101_163235` is history, not rewritten.
- Already closed, do not reopen: judge-shuffle flips, answerer batching, same-family judge, v1b scorer bugs, A11 4000-char cut, oracle path.

## Scope
| In | Out |
|---|---|
| Code fixes + tests (0 calls) | Any method run except A72 in Part C |
| Recompute s06 tables from saved predictions | Deleting or rewriting old runs |
| Legal twins + re-score saved retrievals | Re-running legal LLM arms (E4, H1, …) |
| 0-call evidence-recall screens (twin, k) | Building hard20 / legal hard set |
| A72 on a new 120-id pool + two val40 noise runs | Touching the 110 held-out ids |

## What good looks like
- A run with no `dense_backend` does not silently use hash256.
- Failure-class counts plus correct rows equal n.
- A real run refuses a dirty git tree; the manifest records the commit.
- Each previously dead strategy changes a prompt or an output under FakeLLM.
- Legal tables show hint and no-hint side by side at k = 1, 4, 16, 64 and at equal tokens.
- Part C report states calls spent, cold vs cached, and how many val40 questions flip across identical runs.

## Done test
1. Part A checks exist and `pytest` passes.
2. Recomputed s06 failure classes sum to n.
3. Legal twin tables exist (routing top-1 and top-3; recall at the four k’s and equal tokens).
4. Embedding-twin and k-sweep evidence-recall tables exist (0 calls).
5. Pool120 and two val40 noise runs are saved; flip count is reported.
6. One end-of-stage audit is saved. `fix_plan.md` has no open blocking rows.
