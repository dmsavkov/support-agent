# Phase A — fresh_v1 vs fresh_v2 (0 calls)

**Verdict:** the gap is explained by set composition or setup.

fresh_v1 is S-only (n=40, one reader); the +23 pool is dominated by M packs and/or second reader. v2 M-pack rows net=14 of total net=23 (share=0.61); v2 S-only both readers net=9. Fairer S-only compare: v1 NEM net=1, v2 NEM S net=3, v2 ERN S net=6.

## Set composition

| set | n | `_abs` | type mix |
|-----|--:|------:|----------|
| fresh_v1 | 40 | 4 | {'knowledge-update': 6, 'multi-session': 10, 'single-session-assistant': 5, 'single-session-preference': 3, 'single-session-user': 6, 'temporal-reasoning': 10} |
| fresh_v2 | 70 | 5 | {'knowledge-update': 11, 'multi-session': 17, 'single-session-assistant': 8, 'single-session-preference': 4, 'single-session-user': 11, 'temporal-reasoning': 19} |
| fresh_v2 S | 35 | 2 | {'knowledge-update': 6, 'multi-session': 8, 'single-session-assistant': 4, 'single-session-preference': 2, 'single-session-user': 5, 'temporal-reasoning': 10} |
| fresh_v2 M | 35 | 3 | {'knowledge-update': 5, 'multi-session': 9, 'single-session-assistant': 4, 'single-session-preference': 2, 'single-session-user': 6, 'temporal-reasoning': 9} |

## Setup differences

- fresh_v1: S-only, n=40; A72-S packs; s13 reader replay (LEGACY_REAL); CUR=S13-CUR-RERUN, TEMP=S13-TEMP; reasoning off.
- fresh_v2: S+M, n=70 (35+35); packs S A72 + M A72 + M A75; s14 replay; NEM+ERN; TEMP=TEMPp6hl1; reasoning off for these cells.
- Judge: both use Ultra free + abs_only on scored paths (s13 replays apply abs rule; s14 likewise).
- Prompt family: CUR=INSTR_DIRECT_V1, TEMP=INSTR_TEMPORAL_NOABS_V1 (same strings across s13/s14).

## TEMP−CUR nets (existing r1 runs)

| cell | W/L | net | p |
|------|----:|----:|--:|
| fv1_NEM | 3/2 | **+1** | 1.000 |
| fv2_NEM_S72 | 4/1 | **+3** | 0.375 |
| fv2_NEM_M72 | 5/1 | **+4** | 0.219 |
| fv2_NEM_M75 | 5/1 | **+4** | 0.219 |
| fv2_ERN_S72 | 8/2 | **+6** | 0.109 |
| fv2_ERN_M72 | 5/1 | **+4** | 0.219 |
| fv2_ERN_M75 | 3/1 | **+2** | 0.625 |

### Pools

- fresh_v1 NEM: net **+1**
- fresh_v2 S only (NEM+ERN): net **+9** (n_rows=70)
- fresh_v2 M packs (NEM+ERN × M72+M75): net **+14**
- fresh_v2 all cells: net **+23** (M share of net = 0.6086956521739131)

## Per-type TEMP−CUR net

### fresh_v1 (NEM)

| type | n | CUR→TEMP | W/L | net |
|------|--:|---------:|----:|----:|
| knowledge-update | 6 | 5→5 | 0/0 | +0 |
| multi-session | 10 | 9→7 | 0/2 | -2 |
| single-session-assistant | 5 | 5→5 | 0/0 | +0 |
| single-session-preference | 3 | 1→1 | 0/0 | +0 |
| single-session-user | 6 | 4→6 | 2/0 | +2 |
| temporal-reasoning | 10 | 6→7 | 1/0 | +1 |

### fresh_v2 (sum over all reader×pack cells)

| type | n_rows | W/L | net |
|------|-------:|----:|----:|
| knowledge-update | 32 | 2/0 | +2 |
| multi-session | 52 | 9/4 | +5 |
| single-session-assistant | 24 | 0/1 | -1 |
| single-session-preference | 12 | 3/1 | +2 |
| single-session-user | 34 | 2/0 | +2 |
| temporal-reasoning | 56 | 14/1 | +13 |

MS+TR share of v2 net: **0.782608695652174**.

## Gold coverage (A72 packs) / context size proxy

- fresh_v1 A72 gold_pack_status: **{'ALL': 35, 'PARTIAL': 5}**
- fresh_v2 CUR median tokens_in: S={'median_tokens_in_across_cells': [14933, 14389], 'mean_of_medians': 14661}; M={'median_tokens_in_across_cells': [15086, 28075, 14371, 26928], 'mean_of_medians': 21115}; v1={'median_tokens_in_across_cells': [14352], 'mean_of_medians': 14352}
- Question date range: not recovered in this checkout (bench files absent); not needed for the composition verdict.

JSON: `phase-a-v1-vs-v2.json`.
