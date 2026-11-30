# leak guard report: fresh_v2

fresh_v2 (70 qids; 35 S + 35 M) checked by `lme.leak_guard.assert_disjoint` against: pool120, hard30, mini, val40, union61, heldout110, fresh_v1. Exact overlaps: 0 for every set. `_abs` twin overlaps: 0 for every set.

| ban set | size | exact overlap | twin overlap |
|---|---:|---:|---:|
| pool120 | 120 | 0 | 0 |
| hard30 | 30 | 0 | 0 |
| mini | 29 | 0 | 0 |
| val40 | 40 | 0 | 0 |
| union61 | 61 | 0 | 0 |
| heldout110 | 110 | 0 | 0 |
| fresh_v1 | 40 | 0 | 0 |

Candidates passing the guard: 175 (`_abs`: 5). The brief asked for 12 or more `_abs`; only 5 exist (fix_plan SC-1).
Twin pairs inside fresh_v2: 0 (each included `_abs` question's base id was dropped from the pool).
Type mix: {'knowledge-update': 11, 'multi-session': 17, 'single-session-assistant': 8, 'single-session-preference': 4, 'single-session-user': 11, 'temporal-reasoning': 19}
Held-out ids are never printed; the held-out overlap count is 0.
