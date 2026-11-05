# orchestration — s08 stage 1

One executor. **One** read-only sub-agent at the end. No mid-stage audit, no planted-bug loop, no second round unless that single review returns BLOCKING.

Goal and done test: [`brief.md`](brief.md). Steps: [`plan.md`](plan.md).

## Agent graph
```
A   executor   Part A fixes + tests (0 calls)
B   executor   pytest + FakeLLM smokes (0 calls)
C   executor   commit pool120, then A72 pool + two val40 noise runs
close  audit-base once (readonly) → executor files the report → STOP → human
```

The auditor does not call the API and does not edit files. The executor saves the reply verbatim to `audits/<YYYY-MM-DD>-audit-base-stage1.md` with a `sha256:` line of the body and does not change the wording. Each issue becomes CONFIRMED or REFUTED in `fix_plan.md`. A BLOCKING issue stops the stage for the human. Otherwise the done test is the human’s.

## What the closing audit checks
- Part A tests exist and the suite was run.
- No result folder from before this stage was deleted or rewritten.
- s06 reclass file: class counts sum to n on each listed run.
- Real-mode refusal on a dirty tree (test or a refused dry attempt).
- Pool file: 120 ids, seed 42, none of the 110 held-out ids, committed before the run manifest’s commit.
- Part C manifests: A72, fastembed, `batch_judge=8`, `batch_read=0`, Ultra judge, VL reader, `git_dirty=false`.
- Call sum within the day cap; noise runs did not silently replay the reader cache.
- Legal tables have the four k’s, equal-token recall, and routing top-1/top-3 for the twins.
- No method other than A72 was started.

## Alarms (executor, no extra auditor)
Stop and write `fix_plan` if a real call happens outside Part C, if a held-out id appears in the pool, or if the day counter would pass 750.
