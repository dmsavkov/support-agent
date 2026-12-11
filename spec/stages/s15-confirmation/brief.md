# brief — s15 confirmation checks (after s14 closeout)

**Human-owned intent.** Agents write `plan.md` and execute. Do not merge. Do not silently edit s14 `closeout-report.md` labels.

## Intent

s14 is closed. Four cheap checks can still change how F1 and F2 are stated, or rule out a reviewer objection. Run them, report results, and **propose** label changes only.

## Hard constraints

- Never touch the held-out 110.
- Models: NEM and ERN only. If ERN unavailable, halt its arms and report; no substitute.
- Every arm logs tokens (in/out/reasoning), calls, latency, retries. Silent retry without reasoning = fail loudly.
- Noise: ≤3/35 or ≤5/61 = noise. **2 replicates** per arm unless noted; report both + mean.
- Selection only on **dev**. Fresh sets = confirmation only.
- Reuse harness, packs, judge, report scripts. **Do not change CUR or TEMP prompts.**
- New branch + PR; **do not merge.**

## Phases

- **A** (0 calls): why TEMP−CUR +1 on fresh_v1 vs +23 on fresh_v2?
- **B1**: no-context baseline on union61 (contamination).
- **B2**: gold + random fillers (real F1 ceiling).
- **B3**: TEMP ablation (scratchpad vs wording) on union61 A72.
- **C**: fresh_v3 only if A says “not explained”.

## Report

One `s15-report.md`, conclusion first. Propose F-label diffs; do not apply them to closeout-report.md.
