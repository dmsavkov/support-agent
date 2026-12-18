# s16 report — presentation, mechanism, failure anatomy (NEM only)

**Conclusion.** On NEM, **order/position is not a lever** (C3 not supported; chrono-reorder null). After fixing the pack-builder empty-gold bug, **dose0 recovers gold-only** (gate PASS) and **modest filler still does not restore a gold-only ceiling** (fixed dose10 ≈ gold_fill ≪ gold-only) — C2 direction holds on fixed cells; C4 gradual-fade remains **not supported** on the (invalid absolute) pre-fix curve and is **not re-tested** on a full fixed curve. **Neither brief nor length-matched FREE-COT explains TEMP** (C6 not supported; FREECOTLONG tok_out 159.6 ≈ TEMP 159.9, mean 34.0 vs CUR 35 / TEMP 36.5). **Reasoning-high is real on union61** (high 39.5 vs off 31.0, Δ+8.5); C7 still **not paper-final** without fresh_v2 confirm. **Agents: C8 not_checked** (G0-seeded skipped). **Residual errors are mostly MS+TR**; C9 supported via typed next tests. Abs remain12 CUR clean; TEMP/SCRATCH/FREECOT remain12 stopped by OpenRouter 429.

Held-out 110 never read. No edits to `closeout-report.md`, s15 reports, or silent rewrites of `docs/audit/paper-core.md`.

## Claim proposals (do not apply here)

| ID | Entering s16 | s16 proposal | Basis |
|----|--------------|--------------|-------|
| C1 | Supported directionally | **Keep / narrow** — reading+packing, not recall; position rival weakened | P1 null; fixed dose/gold_fill still below gold-only |
| C2 | Supported | **Reinforce on fixed cells** — dose10/gold_fill land near method, not gold-only 45 | `p2-controls-fixed.md` |
| C3 | Open | **Weaken / not supported** | P1; chrono-reorder null |
| C4 | Open | **Not supported** on pre-fix curve; full fixed curve deferred | `p2-dose.md` INVALID abs; fixed 0→10 Δ=−3.5 within noise |
| C5 | Supported | **Keep / strengthen** — listing still beats length-matched CoT | P3 + `p3-freecot-long.md` |
| C6 | Open | **Not supported** (brief **and** length-matched) | FREECOT 32.5; FREECOTLONG 34.0 ≈ CUR |
| C7 | Open | **Supported on union61**; paper-final needs fresh confirm | high 39.5 vs off 31.0 (`p4-reasoning.md`) |
| C8 | Open | **not_checked** this stage; do not claim “mainly navigation” | `p5-agents.md`; P0 relabel mixed |
| C9 | Open | **Supported** (hypotheses path) | `p6-anatomy.md` |

## Phase results (short)

| Phase | Verdict | Note |
|-------|---------|------|
| P0 | Done | Relabel, cost-scope, fresh exposure (66 sessions), position audit |
| P1 | C3 **not supported** | Factorial abs INVALID (packbug); chrono-reorder citable null |
| P2 | C4 **not supported**; C2 **reinforced** (pre-fix) | Abs INVALID until fix; **fixed slim controls gate PASS** |
| P3 | C6 **not supported** (brief + length-matched) | FREECOTLONG mean 34.0, tok_out 159.6; abs remain12 CUR done, TEMP partial (429) |
| P4 | C7 **supported on union61**; not paper-final | off 31 / low 38 / high **39.5** (reps 40, 39); fresh confirm deferred |
| P5 | **not_checked** | G0-seeded skipped by design |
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

## Wrap-up burn (2026-12-18, PR #43)

| Item | Result |
|------|--------|
| P4 high rep2 | **39/61** (with rep1 → mean 39.5) |
| FREECOTLONG ×2 | **35, 33** mean 34.0; tok_out **159.6** (TEMP 159.9) — length gate PASS; C6 still not supported |
| Abs remain12 CUR ×2 | **12/12 + 12/12** correct |
| Abs remain12 TEMP | Partial **9/12** then **HTTP 429** free-route exhausted; SCRATCH/FREECOT remain12 not started |

Spent ~1006 usable (approval/hard cap 2000). Provider stop, not local soft cap.

## Wording caveats (from `audit/s15-s16-review.md`)

- Brief FREECOT and length-matched FREECOTLONG are **separate** arms; cite both.
- fresh_v2 = **leak-clean but exposed** (66+ sessions); not pristine.
- F2 / type-mix stays **mixed / side-by-side**.
- Abs: CUR now covers 23 safe `_abs`; TEMP/SCRATCH/FREECOT remain12 incomplete after 429.

## Irreducible limits (unchanged)

ERN gone; small n; replicate non-independence; LLM judge; synthetic benchmark construct; model-route drift; quota.

## Deferred (next stage backlog)

1. fresh_v2 M confirm for C7 paper-final  
2. Finish abs remain12 TEMP/SCRATCH/FREECOT when free route recovers  
3. G0-seeded (optional; skipped)  
4. Full fixed dose curve / factorial / fresh_v3 — still drop for 10-page report  

## Artifacts

`checks/p0-*.md`, `p1-presentation.md`, `p2-dose.md`, `p2-controls-fixed.md`, `p3-*.md`, `p3-freecot-long.md`, `p3-abs-wrapup.md`, `p4-reasoning.md`, `p5-agents.md`, `p6-anatomy.md`, `review-triage.md`, `posthoc-validity-gates.md`, `packbug-sid-padding.md`.
