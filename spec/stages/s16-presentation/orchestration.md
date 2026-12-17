# orchestration — s16-presentation (post-hoc addendum)

**Stage path:** `spec/stages/s16-presentation/`. This file was added after execution to fill the missing sub-agent/audit implementation. It does not rewrite `brief.md`/`plan.md`; it records the gates that should have applied and their retroactive results. Generic agent text remains in `.cursor/agents/`; stage-specific triggers/inventories belong here.

## 1. Agent graph that should have applied

```text
Executor (one Cursor agent)
  ├─ P0 zero-call audits (position, agent relabel, cost scope, fresh exposure)
  │     └─ [audit-base on P0 scripts/outputs]
  ├─ P1 presentation packs (NEW builder) -> audit-base BEFORE scored runs
  │     ├─ G0 rendered-pack gate (ids/store/non-empty gold bodies)
  │     └─ G1 token band + chrono-reorder control
  ├─ P2 dose packs (NEW builder mode) -> G0 + dose0≈gold-only negative control
  ├─ P3 FREE-COT/confirm/abs -> G1 length target; G5 fresh-exposure budget
  └─ P4/P5/P6 -> audit-experiment-results before any claim; trajectory at close
```

## 2. Minimal gates (retroactive)

Canonical checklist: `audit/minimal-audit-gates.md`. Runnable G0: `python audit/recompute/minimal_gates.py`.

| Gate | Trigger in S16 | Retroactive result |
|---|---|---|
| G0 rendered pack | P1 factorial + P2 dose builders | **FAIL** — pres_*/dose0 packs have 31 empty bodies each; A72 chrono reorder PASS (0 empty) |
| G1 negative controls | dose0≈gold-only; ±5% token band; FREE-COT length ≈ TEMP | **FAIL** — dose0 31.0 vs gold-only 45; factorial tokens ~20% short; FREE-COT 45.9 vs TEMP 159.9 tok_out |
| G2 provenance | all scored cells | PASS for checked NEM runs (served model/prompt/pack recorded) |
| G3 artifact consistency | P0 relabel/cost/fresh checks | PASS; these P0 audits are the model for future phases |
| G4 label validity | agent buckets, Q3-style titles | FAIL for original harness bucket; P0 relabel corrects it |
| G5 fresh exposure | P3 confirm on fresh_v2 | NOTE/FAIL for pristine-confirmation wording — 66 fresh sessions already counted in P0 |
| G6 cost scope | all phase tables | PASS only when scope (usable/attempts/429/tokens) is stated |

## 3. Citation rules after this addendum

- **P1 chrono-reorder of real A72 packs:** citable null position effect (CUR -3.0, TEMP +1.0).
- **P1 factorial gold-position cells:** not citable as clean position evidence until rebuilt.
- **P2 dose curve:** not citable as distraction fade or structure-leak dose evidence until dose0 reproduces gold-only after builder fix.
- **P3:** citable as brief-CoT vs listing directionally; length-matched CoT and full abs pool remain open.
- **P0 audits:** citable as descriptive audits (agent relabel, cost scope, fresh exposure, position audit), not causal proof.

## 4. Handoff requirement for any rerun

Executor must attach: builder diff, `minimal_gates.py` output, rendered samples (first/edge/random qids), token-band table, negative-control deltas, and fresh-exposure count. A fresh `audit-base` reviews raw packs before reader spend; `audit-experiment-results` reviews claims after scoring.
