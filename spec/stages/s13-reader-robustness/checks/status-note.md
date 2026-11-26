# status-note - s13 (updated 2026-11-26 ~04:30 UTC / 07:30 MSK)

## Done
- Phase A (val40, S packs): TEMP top by the frozen rule (+4, 4/0, p=0.125; clean +3/0) -> Promising only. Audits: mechanics r1-r3, validity r1; blind rater 12/12 (+ negative controls, 2 lenient-rater disagreements, none on wins).
- B1 (A72-M, fresh CUR-RERUN vs TEMP): ALL-gold 22/34 -> 25/34 (+3, 6/3, p=0.51); all-n +2 (7/5); OVER-ABS 4 -> 0; temporal-reasoning +3; selection-clean n=0 (PN-B0). Direction matches Phase A but it is inside reader noise: an identical-prompt rerun differs from the saved A72-M answers on 11/61 rows with 5 label flips.
- E2/D2 implemented (`lme/s13_methods.py`), smoke done (3 qids each, SC5 prompt), audit r3 findings fixed, hashes re-frozen, SC3-SC6 recorded.
- Day count 2026-11-26: **827** (cap 900). Nothing more fits today.

## Next (Day B, after the UTC reset 2026-11-27 00:00 = 03:00 MSK)
1. `git pull`/checkout branch `cursor/s13-reader-robustness-plan-exec-6f28`; confirm `results/lme/_budget/budget_day.json` rolled to 0 and `approvals.json` has `2026-11-27: 1000`.
2. Prep gate: `python3 -m pytest tests/test_s13_*.py -q` (must pass; tests write to tmp only).
3. Run `bash spec/stages/s13-reader-robustness/checks/dayB-run.sh` in tmux (debug8 for E2/D2, B2 on A75/A82 with fresh CUR-RERUN, B3 E2 on A75, B4 D2 on 12 deep-gold qids). Est ~780 counted calls; the script aborts if the ledger has not reset. Check the OpenRouter dashboard after B2.
4. Then: validity audit + blind rater on B2-B4, EXPERIMENTS rows, Day-B status to the user. Phase C (fresh40: H1, S4, R5, R6) is Day C; Phase D needs chat approval.

## Open risks
- PN-B0: no selection-clean M board; B-phase is robustness only.
- Counter undercounts failed requests; dashboard reconciliation still open.
- Reader noise on M is about the size of the TEMP effect; B2 uses fresh CUR-RERUN baselines for that reason.
- s12 PR #29 conflicts with master; merge order TBD (human).
