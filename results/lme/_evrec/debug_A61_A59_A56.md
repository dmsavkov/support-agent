# Debug notes — A61 / A59 / A56+A60 (2026-10-31)

## A61 L2 retrieve bug — FIXED (fake/EVREC only; no new real)

**Symptom.** After L2 landed, canary `3d86fd0a` accuracy 0.0 (abstain) and EVREC 0.25; pre-L2 EVREC was 1.0 and canary was correct.

**Cause.** Hard top-down `top_p=2` period gating. On the real canary writer texts, the gold period (`p1`, contains Sophia) ranked **6th** by dense score; top_p kept decoy periods; gold session never entered context. A second bug gated leaves through summary rank inside the period, which also dropped gold under FakeLLM summaries.

**Fix.** Collapsed dense retrieve over leaves + L1 summaries + L2 period nodes (RAPTOR’s stronger variant), with only a mild additive boost from top period scores — periods cannot veto evidence. Unit test: `tests/test_tree_retrieve.py`.

**Verification (0 real calls).**
- Fake `A61/20261031_114235`: canary recall 1.0; ranked gold `answer_19c24c11` first.
- Proxy `A61/20261031_114240`: **EVREC 1.0** (still tagged `EVREC-degraded` because C-TREE writes summaries via FakeLLM; score is trustworthy for leaf-backed recall).

No new real canary/debug8 in this pass.

## A59 canary broke the 12-call gate — noted + estimate patched

**Fact.** Canary `A59/20261031_103547`: `estimate_calls=8`, `real_calls=16` (14 write + 1 read + 1 judge). Writer log: 14 records, **4 truncated** (`finish_reason=length`) → batch splits.

**Why.** `estimate_calls` counted ideal batches only (`ceil(55/10)=6` write). Free VL verbosity truncates batch JSON; runner splits and retries, ~2× write.

**Fix.** `estimate_calls` now pads B-EXTRACT / A-FACT batch write by ×2. Recomputed canary estimate ≈ **14 ≥ 12** → future gate would **SKIP** A59 canary under the user’s &lt;12 rule. Documented here; no new real A59 run.

## A56 / A60 EVREC 0.375 — FakeLLM artefacts, not ranking signal

| arm | tag | EVREC | Why degraded |
|-----|-----|------:|---|
| A56 | EVREC-degraded | 0.375 | `D-STEPBACK` uses FakeLLM query rewrite; fused retrieve drifts. Not a write arm. |
| A59 | EVREC-degraded | 0.375 | `B-EXTRACT` FakeLLM facts; store ≠ real extracts. |
| A60 | EVREC-degraded | 0.375 | Same extract path as A59 (+ validity). |

`cache_hits.write/query=0` on these proxies. **Do not rank memory-writing (or step-back) arms by EVREC** until write/query cache replay exists. Non-degraded peers (A53/A72) stay at 0.875.
