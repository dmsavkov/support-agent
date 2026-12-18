# Ledger supplement — scored runs after the frozen 910-run ledger

*Added after the independent front-door review (F3-2 blocker): `spec/stages/s14-closeout/findings-ledger.json` is a frozen 2026-12-17 snapshot (910 runs: VALID 390 / LEGACY_REAL 88 / INVALID_ACCURACY 49 / EXCLUDED 383). The load-bearing #41/#43 runs below post-date it (and G3 agent runs never entered it). This supplement extends the provenance chain: numbers → ledger (pre-2026-12-18) + this supplement (post-freeze) → raw `results/lme/**/predictions.jsonl`. A full ledger regeneration remains future work; validity classes below follow the ledger's own rules (`scripts/s14_build_ledger.py`): mode=real → VALID; no manifest/mode → LEGACY_REAL.*

| Run family (timestamp dir) | Date | n | Correct | Mode | Class |
|---|---|---:|---:|---|---|
| `S14-NEM-CURpfixgf__union61_A72_gold_fill__rep1/2` | 2026-12-18 00:12/00:20 | 61 | 40 / 42 | real | VALID |
| `S14-NEM-CURpfixd0__union61_dose0_random__rep1/2` | 2026-12-18 00:30/00:39 | 61 | 44 / 44 | real | VALID |
| `S14-NEM-CURpfixd10__union61_dose10_random__rep1/2` | 2026-12-18 00:48/01:01 | 61 | 40 / 41 | real | VALID |
| `S14-NEM-CURr4high__union61_A75_r4high__rep2` | 2026-12-18 10:29 | 61 | 39 | real | VALID |
| `S14-NEM-FREECOTLONGp3long__union61_A72__rep1/2` | 2026-12-18 10:53/11:35 | 61 | 35 / 33 | real | VALID |
| `S14-NEM-CURabs12__s16_abs_remain12__rep1/2` | 2026-12-18 12:00/12:01 | 12 | 12 / 12 | real | VALID |
| `S14-NEM-TEMPabs12__s16_abs_remain12__rep1` (partial, quota stop) | 2026-12-18 12:02 | 9 | 7 | real | VALID (partial n) |
| `S14-G3-NEM__union61_g3_full30__rep1` + `..._tail__rep1` | 2026-12-05 | 24+6=30 | 9 combined | (no manifest) | LEGACY_REAL |

Counts recomputed from each run's `predictions.jsonl` (`correct` field, 0 LLM calls); G3 combined 9/30 matches `numbers.json` agents cell (head/tail split verified by reviewer). Effective totals if merged: 910 + 14 = **924 runs** (VALID 390+12=402, LEGACY_REAL 88+1=89, INVALID 49, EXCLUDED 383) — quoted only as "910 frozen + 14 supplement" until a regeneration is committed. Method inventory (396 scored runs) likewise predates #41/#43; its rows for these families are exactly this table.

**Stale-snapshot fixes in the same pass:** `claims/M-validity.md` ledger line corrected 798→910 (VALID 321→390, EXCLUDED 340→383, numbered 406→475); `evidence-inventory.md` (embedded 798 totals, generated from the old snapshot) removed from the front-door pack and superseded by method inventory + this supplement.
