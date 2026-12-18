# s16 report — presentation, mechanism, failure anatomy (NEM only)

**Conclusion.** On NEM, **order/position is not a lever** (C3 not supported; chrono-reorder null). After fixing the pack-builder empty-gold bug, **dose0 recovers gold-only** (gate PASS) and **modest filler still does not restore a gold-only ceiling** (fixed dose10 ≈ gold_fill ≪ gold-only) — C2 direction holds on fixed cells; C4 gradual-fade remains **not supported** on the (invalid absolute) pre-fix curve and is **not re-tested** on a full fixed curve. **Brief FREE-COT does not explain TEMP** (C6 not supported); length-matched CoT stays open. **Reasoning-low looks real** on union61 (+7 vs off) but C7 is **not finalized** without high×2 + fresh. **Agents: C8 not_checked** (no G0-seeded); P0 relabel already shows mixed nav + post-open reading failure. **Residual errors are mostly MS+TR**; C9 supported via typed next tests.

Held-out 110 never read. No edits to `closeout-report.md`, s15 reports, or silent rewrites of `docs/audit/paper-core.md`.

## Claim proposals (do not apply here)

| ID | Entering s16 | s16 proposal | Basis |
|----|--------------|--------------|-------|
| C1 | Supported directionally | **Keep / narrow** — reading+packing, not recall; position rival weakened | P1 null; fixed dose/gold_fill still below gold-only |
| C2 | Supported | **Reinforce on fixed cells** — dose10/gold_fill land near method, not gold-only 45 | `p2-controls-fixed.md` |
| C3 | Open | **Weaken / not supported** | P1; chrono-reorder null |
| C4 | Open | **Not supported** on pre-fix curve; full fixed curve deferred | `p2-dose.md` INVALID abs; fixed 0→10 Δ=−3.5 within noise |
| C5 | Supported | **Keep directional** (listing ≥ brief CoT); threshold miss on union61; confirm mixed | P3; wording: brief CoT only |
| C6 | Open | **Not supported** | FREE ≈ CUR; length target missed |
| C7 | Open | **Open / partial** — low−off +7 CI excludes 0; high/fresh deferred | `p4-reasoning.md` |
| C8 | Open | **not_checked** this stage; do not claim “mainly navigation” | `p5-agents.md`; P0 relabel mixed |
| C9 | Open | **Supported** (hypotheses path) | `p6-anatomy.md` |

## Phase results (short)

| Phase | Verdict | Note |
|-------|---------|------|
| P0 | Done | Relabel, cost-scope, fresh exposure (66 sessions), position audit |
| P1 | C3 **not supported** | Factorial abs INVALID (packbug); chrono-reorder citable null |
| P2 | C4 **not supported**; C2 **reinforced** (pre-fix) | Abs INVALID until fix; **fixed slim controls gate PASS** |
| P3 | C6 **not supported**; C5 not reinforced on union61 | FREE-COT = **brief** CoT; SCRATCH abs **unsafe** on n=11 |
| P4 | C7 **not finalized** | off 31 / low 38; high rep2 + fresh deferred |
| P5 | **not_checked** | No G0-seeded; budget |
| P6 | C9 **supported** | MS+TR 20/29 residuals; 5 hypotheses |

## Fixed-pack controls (post-#40)

| Cell | mean correct /61 |
|------|-----------------:|
| gold-only A75 | 45 |
| dose0 FIXED | 44.0 |
| gold_fill FIXED | 41.0 |
| dose10 FIXED | 40.5 |
| dose0 buggy (old) | 31.0 |

dose0 − gold = **−1** (within noise ≤5) → negative control **PASS**. Cite fixed cells only; do not revive pre-fix absolute dose ceilings.

## Wording caveats (from `audit/s15-s16-review.md`)

- FREE-COT results = **brief CoT**, not length-matched.
- fresh_v2 = **leak-clean but exposed** (66+ sessions); not pristine.
- F2 / type-mix stays **mixed / side-by-side** (no causal “explained by M share”).
- SCRATCH listing carries abs **unsafe** caveat until full 23-qid pool.

## Irreducible limits (unchanged)

ERN gone; small n; replicate non-independence; LLM judge; synthetic benchmark construct; model-route drift; quota.

## Deferred (next stage backlog)

1. G0-seeded ×2 → C8  
2. P4 high×2 + fresh M → C7  
3. Length-matched FREE-COT → length rival  
4. Full fixed dose curve (2/5/20 + hard)  
5. Full abs pool (23)  
6. fresh_v3 for any new headline  

## Artifacts

`checks/p0-*.md`, `p1-presentation.md`, `p2-dose.md`, `p2-controls-fixed.md`, `p3-*.md`, `p4-reasoning.md`, `p5-agents.md`, `p6-anatomy.md`, `review-triage.md`, `posthoc-validity-gates.md`, `packbug-sid-padding.md`.
