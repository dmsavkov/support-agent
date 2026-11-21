# fix_plan — s11-m-eval

Deviations from `plan.md` (recorded before acting) and audit issue verdicts (CONFIRMED / REFUTED + evidence).
Where this file and `plan.md` disagree, this file wins.

## Open items
| ID | date | what | why / evidence | status |
|---|---|---|---|---|
| OP-MDATA | 2026-11-21 | M source download + sha verify | sha `9d79e552…` match; recorded in `checks/data-sha.txt` | done |
| OP-PREP | 2026-11-21 | S0 prep gate (sets, benches, lock, dense, caps, EVREC, pre unit tests, plants) | complete enough for S1; planted+EVREC+fake smokes done | done |
| OP-EVREC61 | 2026-11-21 | EVREC@P on m_union61 | P=50 any=0.967 all=0.934 PASS stop rule | done |

## Deviations
| ID | date | what | why / evidence | status |
|---|---|---|---|---|
| D1 | 2026-11-21 | Renamed stage folder `s11-m-expensive` → `s11-m-eval` | Brief OPEN-1 / headers; landing commit used wrong slug | done |
| D2 | 2026-11-21 | Reconstructed `m-eval-cost-inventory.md` from orchestration §7 | Cited file missing from `e19a163`; no new invented counts | done |
| D3 | 2026-11-21 | Raise `daily_cap` 950 → 1000 | Brief A7; ARCHITECTURE update deferred to Log/Close | done |
| D4 | 2026-11-21 | Stream M benches via `ijson` (added dep) | Full `json.load` of 2.7GB M OOMs; script streams needed 61 ids | done |
| D5 | 2026-11-21 | A18-pre harness estimate_calls debug8=552 vs inventory ~401 | Same formula as native CRUD; pad/batch assumptions differ — use ledger after smoke1 | done (noted) |

## Approvals
| ID | date | what | why / evidence | status |
|---|---|---|---|---|
| AP1 | 2026-11-21 | Soft-cap exceed allowed for UTC 2026-11-21 and 2026-11-22 (and 2026-11-23 if spill) up to hard 1000 | Brief A7 / Day-1~765 + Day-2~728 plan; prior day already 107 s10 calls; entries written in `approvals.json` | done |

## Audit verdicts
(none yet)

## SPEC-CHANGE
| ID | date | what | why / evidence | status |
|---|---|---|---|---|
| SC1 | 2026-11-21 | Canonical folder `s11-m-eval/` | matches brief OPEN-1 | accepted (plan default) |
| SC2 | 2026-11-21 | Reconstruct cost inventory from orchestration | missing file | accepted (plan default) |
| SC3 | 2026-11-21 | `daily_cap` 1000 for s11 | brief A7 | accepted (plan default); ARCHITECTURE at close |
| SC4 | 2026-11-21 | Position-based `lock_clean_ids` for M dups | A6 | accepted (plan default) |
| SC5 | 2026-11-21 | Skip A22-pre unless trivial hook | brief OPEN-5 | accepted (plan default) |
| SC6 | 2026-11-21 | Defer A77 on Day 2 | brief OPEN-4 | accepted (plan default) |
| SC7 | 2026-11-21 | Second rater = Cursor subagent (0 OR) | brief OPEN-7 | accepted (plan default) |

## Progress notes
| time (MSK) | note |
|---|---|
| 2026-11-21 19:20 | Plan drafted; folder renamed; M download started; timer nudge armed (25 min). |
| 2026-11-21 19:40 | M sha ok; lock_clean_ids position-based; 34 dense_backend; daily_cap 1000; approvals written; sets+benches double-build identical; pre hook + YAMLs; EVREC debug8 1.0; union61 EVREC running. |
| 2026-11-21 20:05 | Fake M smoke3 A72+A82 success; planted/ fixtures; PR #26 opened. Waiting EVREC@union61 then S1 real. |
| 2026-11-21 20:15 | EVREC@50 PASS (any 0.967, all 0.934). Starting S1 real smoke3 A72+A82. |
| 2026-11-21 20:20 | A72 real m_smoke3 2/3 (6 calls); contexts+raw saved. Committing before A82. |
| 2026-11-21 20:25 | A82 real m_smoke3 2/3 (6 calls). S1 smoke3 complete; launching mechanics planted-bug audit. |
