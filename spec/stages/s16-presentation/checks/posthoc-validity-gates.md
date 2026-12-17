# Post-hoc validity gates — S16 (retroactive, 0 calls)

Applied after the fact from `audit/minimal-audit-gates.md`. This does not edit S16 scores; it marks which scores may be cited.

| Gate | Result | Evidence |
|---|---|---|
| G0 Rendered pack | **FAIL for factorial/dose packs** | `python audit/recompute/minimal_gates.py`: dose0 31 empty bodies, pres_first/last 31 empty each; A72 chrono reorder 0 empty PASS |
| G1 Negative control | **FAIL** | Dose0 CUR 31.0 vs gold-only 45/61; P1 factorial token band ~20% short (11,656 vs A72 14,489); FREE-COT length 45.9 vs TEMP 159.9 tok_out |
| G2 Provenance | PASS for chrono-reorder arm | Same A72 sessions reordered; tokens match method |
| G3 Artifact consistency | PASS for relabel/cost/fresh P0 checks | P0 files recompute from raw steps/logs |
| G4 Label validity | FAIL for original harness buckets | P0 relabel: G0/G3 `evidence_not_opened` includes opened-gold failures |
| G5 Fresh exposure | NOTE | 66 fresh-touching sessions counted in P0; fresh_v2 confirm cells add exposure |
| G6 Cost scope | PASS with scope stated | P0 cost-scope table; do not mix usable/attempts/429 |

## Citation rule after this gate

- **P1 chrono-reorder (method packs):** citable as null position effect for CUR/TEMP on union61 A72.
- **P1 factorial gold-position cells:** not citable as clean position/dose evidence until rebuilt (buggy packs, token band missed).
- **P2 dose curve:** not citable as distraction fade or structure-leak dose evidence until dose0 reproduces gold-only after builder fix.
- **P3 FREE-COT:** citable only as brief-CoT test, not length-matched CoT. SCRATCH abs warning stands on pooled-11 probe.
- **P0 relabel/cost/fresh/position descriptive audits:** citable as audits; position association is observational only.

Required fix: patch `scripts/s16_build_presentation_packs.py` id mapping to zero-padded store keys, assert non-empty gold bodies, rebuild factorial/dose packs, rerun minimal controls before restating C1/C2/C3/C4 conclusions.
