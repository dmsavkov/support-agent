# TEMP vs CUR — pooled (0 calls)

**F2 claim** (`methods.md`): *prompt fixes do not survive confirmation.*

Primary pools use **one pair per (reader, pack, qid)**: CUR r1 vs TEMP r1. **S A72 + M A75 only** (M A72 shares the same 35 M qids as M A75 — listed as descriptive, not in the primary pool). 90% CI on net = Jeffreys Dirichlet posterior percentiles (same family as `joint_net_upper`).

| pool | n | W/L | net | p | 90% CI net | floor(n) |
|------|--:|----:|----:|--:|------------|---------:|
| fresh_v1 NEM (contaminated) | 40 | 3/2 | **+1** | 1.00 | [−2.9, +4.8] | 3.28 |
| fresh_v2 NEM (S+M75) | 70 | 9/2 | **+7** | 0.065 | [+1.7, +12.4] | 5.74 |
| fresh_v2 ERN (S+M75) | 70 | 11/3 | **+8** | 0.057 | [+2.0, +14.0] | 5.74 |
| **fresh_v2 both readers** | **140** | **20/5** | **+15** | **0.004** | **[+7.0, +23.2]** | 11.48 |
| fresh_v1 + fresh_v2 both | 180 | 23/7 | **+16** | 0.005 | [+7.1, +24.9] | 14.76 |

**Label:** F2 **refuted on fresh_v2** (TEMP > CUR, both readers; pooled CI excludes 0). fresh_v1 alone is noise (+1); it does not overturn the clean confirmation.

Descriptive M72 (same qids as M75): NEM TEMP vs CUR r1 net +4; ERN +4.

JSON: `TEMP-vs-CUR-pooled.json`.
