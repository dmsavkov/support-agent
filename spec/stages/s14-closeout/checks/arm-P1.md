# Arm card P1: bigger pack on M (ERN, CUR)

- **Finding:** F1 packing headroom on M (gold does not fit; S2 ERN oracle-at-k M +7/+8; S3 length does not hurt).
- **Set (dev / selected only):** `union61` M rows (same 61 as R2/A75 method). **Never fresh_v2** — selection only.
- **Reader / prompt:** ERN, CUR, reasoning off.
- **Packs (0-call builds):** start from method A75-M pack; expand by descending retrieval rank until memory chars ≈ **2×** and **4×** the method pack’s per-qid `len(memory_text)` (char proxy, same 4 chars/token as noise). Within ERN usable input (~918k). Modes: `pack2x`, `pack4x`.
- **Baseline:** ERN CUR method A75 on the same union61 qids (`S14-ERN-CUR__union61_A75__rep1`).
- **Metrics:** accuracy; **gold-in-pack rate** (ALL / PARTIAL / ABSENT); tokens_in per question (median/mean); paired net vs method CUR; floor(n)=0.082·n; operational noise ≤5/61.
- **Rule:** beats CUR above noise on dev → eligible for C1 gate; else stop. Confirmed label impossible on selected (A6) — directional at best.
- **Estimate:** 2 arms × 61 × 1.8 ≈ **220** calls.
- **Status:** scheduled Day 8 (last soft day) after TEMP+R4 NEM M cells and ERN TEMP rep2.
