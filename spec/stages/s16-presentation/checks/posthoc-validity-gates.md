# Post-hoc validity gates — S16 (retroactive, 0 calls)

Applied after the fact from `audit/minimal-audit-gates.md`. Updated after packbug fix (#40) and slim fixed-pack controls.

| Gate | Result | Evidence |
|---|---|---|
| G0 Rendered pack | **PASS on rebuilt packs**; FAIL on pre-fix factorial/dose runs | Rebuild empty=0 (`packbug-sid-padding.md`). Old dose0/pres_* had 31 empty bodies. A72 chrono reorder always 0 empty. |
| G1 Negative control | **PASS for fixed dose0**; FAIL for pre-fix curve + FREE-COT length | Fixed dose0 CUR 44.0 vs gold-only 45 (Δ=−1, within noise). Pre-fix dose0 was 31.0. FREE-COT still brief (45.9 vs TEMP 159.9 tok_out). P1 factorial token band still ~20% short on old cells. |
| G2 Provenance | PASS for chrono-reorder arm | Same A72 sessions reordered; tokens match method |
| G3 Artifact consistency | PASS for relabel/cost/fresh P0 checks | P0 files recompute from raw steps/logs |
| G4 Label validity | FAIL for original harness buckets | P0 relabel: G0/G3 `evidence_not_opened` includes opened-gold failures |
| G5 Fresh exposure | NOTE | 66 fresh-touching sessions counted in P0; fresh_v2 confirm cells add exposure — **exposed, not pristine** |
| G6 Cost scope | PASS with scope stated | P0 cost-scope table; do not mix usable/attempts/429 |

## Citation rule after this gate

- **P1 chrono-reorder (method packs):** citable as null position effect for CUR/TEMP on union61 A72.
- **P1 factorial gold-position cells:** not citable as clean position evidence (buggy packs + token band); rebuilt packs exist but factorial readers not re-run.
- **P2 dose — fixed cells only:** citable from `p2-controls-fixed.md` (dose0≈gold; gold_fill / dose10 vs gold). Pre-fix full curve (`p2-dose.md`) stays INVALID for absolute ceilings.
- **P3 FREE-COT:** citable only as **brief-CoT** test, not length-matched CoT. SCRATCH abs warning stands on pooled-11 probe.
- **P0 relabel/cost/fresh/position descriptive audits:** citable as audits; position association is observational only.
- **P4:** off/low scored; C7 not finalized until high×2 + fresh.
- **P5:** not_checked this stage.
