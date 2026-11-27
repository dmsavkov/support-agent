# s13 status note - 2026-11-27 (UTC), after Phase B

## Done
- Phase A (val40, 6 arms) and Phase B (B1-B4) finished. Summaries, READY markers, and EXPERIMENTS rows are committed.
- Audit r1 (Phase A) and audit r2 (Phase B) saved under `audits/`; audit findings recorded in `fix_plan.md`.
- Blind rater: 73/74 agreement with the judge (`s5-blind-agreement.json`). The one disagreement is a89d7624 on TEMP A75.
- Zero-call checks (`scripts/s13_b_extras.py` -> `s5-b-extras.json`): E2 vs TEMP 2/9 (net -7, p=0.065); reader noise on the M packs (A75: 4 flips, net 2; A82: 1 flip, net 1).

## Budget
- Ledger 2026-11-27: 771 of 900 plan cap (1000 hard, 100 reserve). 129 left today.
- Phase C1 (CUR-RERUN + TEMP on fresh40, plus smoke3 and debug8 gates) needs about 182 requests, so it cannot run today.

## Next: Phase C1 on 2026-11-28 (after 00:00 UTC reset)
- `checks/dayC-run.sh`: smoke3 and debug8 for both arms, then fresh40 scored (CUR-RERUN, TEMP), then summary `s6-c1`.
- Projected spend: about 182 on 2026-11-28 (the ledger resets to 0 at 00:00 UTC, so 771 does not carry over). Check the ledger day and count before the run.
- Not in C1: H1, S4, R5, R6. These are not implemented; each needs code, planted-bug tests, and a mechanics audit before any scored run. Phase D needs explicit approval.

## Open risks
- PN-B0: no selection-clean M board. All M results are robustness only.
- The counter undercounts failed requests (timeouts, empty bodies, 429/5xx, length retries). Dashboard reconciliation is still open.
- Reader noise on M is about the size of the TEMP effect on A82. B2 uses fresh CUR-RERUN baselines for this reason.
- D2 as implemented fails on deep-gold (1/12): extractor under-recall (5/12 NONE). The cause is not isolated (per-session extractor inputs were not saved).
- Judge leniency on preference items (off-by-one rule; one blind disagreement).
- s12 PR #29 conflicts with master; merge order is for a human.
