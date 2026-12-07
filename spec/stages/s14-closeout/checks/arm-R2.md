# Arm card R2: ERN reader cores on known packs (diagnostic)

- **Finding / paper section:** F3 link to earlier NEM numbers; hard30 oracle tests "failures are capacity" (methods.md R2).
- **Sets / packs (0-call builds, `scripts/s14_pack_builder.py`):** `S14-PACK-A72-M__union61` and `S14-PACK-A75-M__union61` (method packs rebuilt with the same builder; reproduction on 10 saved qids per arch was byte-identical, `checks/pack-reproduction.json`); `S14-PACK-A72-M__hard30-oracle` (oracle-at-k on the A72-M ranking, history `data/bench/m_hard30.json`; 10 of 30 rows cannot match the method token count, ratio 0.96-1.33, same as fresh_v2).
- **`--set-name` (pinned):** `union61_A72`, `union61_A75`, `hard30_oracle_A72`; `--set-status diagnostic` (both sets fed s12-s13 selection, so they never carry a headline label).
- **Arms:** ERN CUR x3 (61 + 61 + 30 rows). NEM CUR on `hard30_oracle_A72` only (the NEM 18/30 in the brief used another judge and prompt, so the comparison needs a same-judge NEM run). NEM union61 numbers are reused from `S13-CUR-RERUN__m_union61` and `..._a75` (same CUR prompt, Ultra judge); a fresh NEM rerun as noise control is deferred (Tier 3, budget).
- **Rule (methods.md R2):** hard30 oracle ERN <= ~22/30 means the failures are data/questions, not the reader. A75 minus A72 gap under ERN larger than under NEM supports "M retrieval not saturated". Labels are diagnostic only; hard30 is never a headline.
- **Estimate:** ~110 + ~110 + ~54 requests (ERN) + ~54 (NEM) = ~330.
- **STD-ACC / STD-COST:** as R1.
