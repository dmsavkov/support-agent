# Arm card P1: bigger pack on M (ERN, CUR)

- **Finding:** F1 packing headroom on M (gold does not fit; S2 ERN oracle-at-k M +7/+8; S3 length does not hurt).
- **Set (dev / selected only):** `union61` M rows (same 61 as R2/A75 method). **Never fresh_v2** — selection only.
- **Reader / prompt:** ERN, CUR, reasoning off.
- **Packs (0-call builds, ready):** method A75-M prefix + ranked fill to ≈**2×** / **4×** method chars. History `data/bench/m_union61.json`. Modes: `pack2x`, `pack4x`.
  - Method: ALL **47** / PARTIAL 8 / ABSENT 6
  - `…/union61-pack2x/20261206_195308`: ALL **52** / P 5 / A 4; ratio 2.00–2.16
  - `…/union61-pack4x/20261206_195331`: ALL **58** / P 2 / A 1; ratio 4.00–4.16
- **Baseline:** ERN CUR method A75 on the same union61 qids (`S14-ERN-CUR__union61_A75__rep1`, 37/61).
- **Metrics:** accuracy; **gold-in-pack rate**; tokens_in per question; paired net vs method CUR; floor 5.0; operational noise ≤5/61.
- **Rule:** beats CUR above noise on dev → eligible for C1 gate; else stop. Selected-set → directional at best (A6).
- **Estimate:** 2 × 61 × 1.8 ≈ **220** calls (~56k / ~112k tokens/q expected from 2×/4× × ~28k method).
- **Status:** **done** Day 8. pack2× **38/61** (net +1), pack4× **37/61** (net 0) vs CUR 37 — both ≤5/61 noise. Report: `checks/p1/P1-ERN-bigger-pack.md`. C1 not unlocked.
