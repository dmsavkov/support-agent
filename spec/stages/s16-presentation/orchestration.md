# orchestration — s16-presentation (post-hoc addendum)

**Stage path:** `spec/stages/s16-presentation/`. Gates that should have applied, retroactive results, and post-fix status after slim controls.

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

## 2. Minimal gates

Canonical checklist: `audit/minimal-audit-gates.md`. Runnable G0: `python audit/recompute/minimal_gates.py`.

| Gate | Trigger in S16 | Result |
|---|---|---|
| G0 rendered pack | P1 factorial + P2 dose builders | **FAIL** on pre-fix packs (31 empty); **PASS** on rebuilt packs (empty=0) + A72 chrono |
| G1 negative controls | dose0≈gold-only; ±5% token band; FREE-COT length ≈ TEMP | **PASS** fixed dose0 (Δ=−1 vs gold); FAIL pre-fix dose0; FAIL FREE-COT length; FAIL old factorial token band |
| G2 provenance | all scored cells | PASS for checked NEM runs |
| G3 artifact consistency | P0 relabel/cost/fresh checks | PASS |
| G4 label validity | agent buckets | FAIL original harness bucket; P0 relabel corrects |
| G5 fresh exposure | P3 confirm on fresh_v2 | NOTE — exposed (66+), not pristine |
| G6 cost scope | all phase tables | PASS when scope stated |

## 3. Citation rules

- **P1 chrono-reorder of real A72 packs:** citable null position effect.
- **P1 factorial gold-position cells:** not citable until readers re-run on rebuilt packs.
- **P2 fixed slim controls:** citable (`p2-controls-fixed.md`). Pre-fix full curve absolute scores stay INVALID.
- **P3:** brief-CoT vs listing only; length-matched CoT and full abs pool open.
- **P4:** off/low only; C7 not finalized.
- **P5:** not_checked.
- **P6:** hypotheses + type distribution citable; no judge primary-cause labels.
- **P0 audits:** descriptive, not causal proof.

## 4. Stage close

Report: `s16-report.md`. Do not merge until human review. Prefer no silent `paper-core.md` edits.
