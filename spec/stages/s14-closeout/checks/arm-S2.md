# Arm card S2: oracle at the same k (saturation)

- **Finding / paper section:** F1 (is retrieval saturated), 2b/2c.
- **Sets / packs:** `fresh_v2` oracle packs `S14-PACK-{A72-S,A72-M,A75-M}__fresh_v2_*-oracle` (all gold sessions plus distractors up to the method's k and token budget; 0-call packs). Method rows are the R1 CUR runs on the matching method packs (reused, not re-bought).
- **`--set-name` values (pinned):** `fresh_v2_s_A72_oracle`, `fresh_v2_m_A72_oracle`, `fresh_v2_m_A75_oracle`; `--set-status clean`; CUR prompt, reasoning off, judge Ultra free, `_abs`-only rule.
- **Readers:** ERN first (Day 1), NEM next (Day 2; Tier 1 needs both). Replicate 1 only.
- **Rule (methods.md S2, plan.md section 6 tightened):** per (set, k, type) cell, oracle minus method (paired on ALL-gold rows of the method pack, so retrieval failures are not charged to the reader) with exact 90% upper bound <= `0.082*n` AND the retrieval ceiling reported -> saturated; ceiling <= floor -> "ceiling-limited"; oracle - method > floor with p < 0.10 -> not saturated.
- **Gate note:** same code path as R1 (only the pack differs), so no new smoke3/debug8; the pack build was reproduced byte-identically in Phase 0.
- **Estimate:** about 64 requests per 35-row arm (65 measured for NEM R1, 62-69 for ERN).
- **STD-ACC / STD-COST:** as R1.
