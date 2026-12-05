# Phase 6 freeze (Day 6 re-estimate, UTC 2026-12-05)

Soft day mid: usable ~429 / remaining ~465. Day 7 (2026-12-06) reserved for Phase 6 only (~900 soft).

## Tier 2 cut line (this closeout)

| Item | Status | Reason |
|------|--------|--------|
| X1 | **run** | extract recall high; TEMP notes **19/30** vs method TEMP **23/30** (**−4**) — fails X1 pass rule (need ≥ TEMP−2) |
| X2 | **run** | extract 30/30 recall **40/43**; TEMP notes **20/30** vs method **23/30** (**−3**); **+1** vs X1 notes — still fails ≥ TEMP−2 |
| X5 | **not run — budget / runner** | batching not wired beyond X5 level-1 (= current per-session extract); Day 7 reserved |
| X6 | **not run — budget / runner** | no dedicated variant in `s14_extract_run` yet; Day 7 reserved |
| Q screen | **run** | Q3 passed to reader; Q1/Q7 no |
| Q3 reader | **run** | ERN net 0 vs CUR; NEM +2 diagnostic |
| G0 | **run** | NEM **7/30** (evidence_not_opened dominant) |
| G3 | **run** | NEM **9/30** (+2 vs G0); extra tools barely used |
| R4-low | **run** (NEM) | A75 +5; A72 +2 diagnostic |
| S4 screen | **not run — no chunked reindex runner** | V6 already mandatory (`truncation-audit.md`); 0-call screen blocked on missing path |

**Dmitry note:** Tier 2 bottom cuts are X5, X6, S4 screen (missing runners / Day-7 reserve). No further Tier 2 burns required before Phase 6.

## Phase 6 arm list (frozen for 2026-12-06)

1. **NEM R1 replicate 2** on `fresh_v2` CUR (Phase 1 left NEM without rep2; needed before any label above directional on NEM).
2. **HL1 headline rerun ×2** on `fresh_v2` with the Phase-1 winning reader setting (TEMP beat E2; CUR/ERN cores as registered in plan §7 / arm cards) — exact pack list from Phase-1 ledger at run time.
3. **Final R4 setting once** on `fresh_v2` if R3/R4-dev pre-registered a low setting (NEM R4-low is the candidate from Day 3–4; confirm against `checks/r4/` before fire).
4. **Report** — SC-5 closeout writeup; no new Tier 2 arms.

Open question (unchanged): `arm-S3.md` F-link F1/F3 vs F2.

## Soft-day policy rest of Day 6

**Superseded:** unused daily soft is lost at 03:00 MSK; Phase 6 still gets tomorrow's 900. Day-6 burn spent leftover on gold-only oracle (NEM+ERN), Q4/Q5 screens, NEM R4-high, and X1/X2 loss labels — stopped with **~120** soft remaining (≥50). See `checks/days1-6-ledger.md`. Do **not** start X5/X6 or S4 — Phase 6 quota has priority on Day 7.
