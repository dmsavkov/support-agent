# TEMP vs CUR — pooled (0 calls, qid-clustered bootstrap)

**F2 claim** (`methods.md`): *prompt fixes do not survive confirmation.*

**Method:** one TEMP−CUR pair per (reader, pack, qid), **r1 only**. Pool **fresh_v1 + fresh_v2**.
90% CI = percentile bootstrap that **resamples qids** (B=20 000, seed 20261207) and, for each drawn qid,
keeps **all reader×pack rows** of that qid together. This replaces the old n=140 **row-level** Jeffreys CI
(which treated NEM/ERN and M72/M75 rows as independent).

## Per-cell deltas (TEMP − CUR)

| cell | set | reader | pack | CUR→TEMP | W/L | net | p | floor |
|------|-----|--------|------|---------:|----:|----:|--:|------:|
| fv1_NEM | fresh_v1 | NEM | mixed40 | 30→31 / 40 | 3/2 | **+1** | 1.000 | 3.28 |
| fv2_NEM_S72 | fresh_v2 | NEM | S_A72 | 21→24 / 35 | 4/1 | **+3** | 0.375 | 2.87 |
| fv2_NEM_M72 | fresh_v2 | NEM | M_A72 | 15→19 / 35 | 5/1 | **+4** | 0.219 | 2.87 |
| fv2_NEM_M75 | fresh_v2 | NEM | M_A75 | 15→19 / 35 | 5/1 | **+4** | 0.219 | 2.87 |
| fv2_ERN_S72 | fresh_v2 | ERN | S_A72 | 23→29 / 35 | 8/2 | **+6** | 0.109 | 2.87 |
| fv2_ERN_M72 | fresh_v2 | ERN | M_A72 | 20→24 / 35 | 5/1 | **+4** | 0.219 | 2.87 |
| fv2_ERN_M75 | fresh_v2 | ERN | M_A75 | 21→23 / 35 | 3/1 | **+2** | 0.625 | 2.87 |

## Pooled (qid-clustered bootstrap)

| pool | n_qids | n_rows | W/L | net | p (row sign) | **90% CI net (qid-boot)** |
|------|-------:|-------:|----:|----:|-------------:|--------------------------:|
| fresh_v1 NEM (contaminated) | 40 | 40 | 3/2 | **+1** | 1.0000 | **[-3, +5]** |
| fresh_v2 only (all packs×readers) | 70 | 210 | 30/7 | **+23** | 0.0002 | **[+13, +33]** |
| fresh_v2 S+M75 both readers | 70 | 140 | 20/5 | **+15** | 0.0041 | **[+7, +23]** |
| **fresh_v1 + fresh_v2 (primary)** | 110 | 250 | 33/9 | **+24** | 0.0003 | **[+14, +35]** |

**Primary pool:** n_qids=**110**, n_rows=250, net **+24**, 90% CI **[+14, +35]** (qid bootstrap).
Old row-level n=140 CI [+7.0, +23.2] is **retired** (independence violated across readers/packs sharing qids).

**Label:** F2 **refuted on fresh_v2** (and on the v1+v2 qid-boot pool if CI excludes 0). fresh_v1 alone remains noise. Per-cell ±3 swings still apply; the clustered pool is the confirmation unit.

JSON: `TEMP-vs-CUR-pooled.json`.
