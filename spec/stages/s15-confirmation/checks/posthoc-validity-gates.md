# Post-hoc validity gates — S15 (retroactive, 0 calls)

Applied after the fact from `audit/minimal-audit-gates.md`. This does not edit S15 scores; it marks which scores may be cited.

| Gate | Result | Evidence |
|---|---|---|
| G0 Rendered pack | **FAIL for gold_fill** | `audit/recompute/minimal_gates.py`: S15 gold_fill 305 sessions, 30 empty bodies; S14 method/gold-only 0 empty |
| G1 Negative control | **FAIL for B2 ceiling** | Gold_fill packs lose gold bodies for history indices <100 (28/61 questions via `audit/recompute/check_s16_packbug.py` logic on gold_fill predictions); B2 absolute scores cannot be cited as perfect-retrieval ceiling |
| G2 Provenance | PASS for B1/B3 runs checked | Manifests/calls present for s15 runs; reader NEM only after ERN halt |
| G3 Artifact consistency | PASS for B1; mixed elsewhere | B1 predictions complete; X2 stale-metrics issue is S14, not S15 |
| G4 Label validity | PASS for B1/B3 labels | B1 verdict scoped to NEM; B3 ablation labels match packs |
| G5 Fresh exposure | NOTE | B arms are dev union61; Phase A is 0-call reuse |
| G6 Cost scope | PASS with scope stated | B1 61 calls; B2/B3 per-check real_calls in reports |

## Citation rule after this gate

- **B1 contamination:** citable for NEM on union61 (non-_abs 0/52).
- **B3 TEMP ablation:** citable directionally on union61 A72 (packs from S14 method, not the buggy builder).
- **B2 gold_fill ceiling:** **do not cite** as perfect-retrieval evidence until packs are rebuilt with padded store ids and rerun.

Required fix: patch `scripts/s15_build_dev_packs.py` id mapping to zero-padded store keys, assert non-empty gold bodies, rebuild gold_fill, rerun CUR/TEMP minimal cells.
