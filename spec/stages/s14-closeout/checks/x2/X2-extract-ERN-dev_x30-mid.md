# X2 ERN extract — mid (quota_stopped)

- Run: `results/lme/S14-X2-NOTES-ERN__dev_x30__rep1/20261204_000553`
- **Notes complete: 10/30** then `quota_stopped` / `mid_arm_budget_check`.
- Cause: mid-arm check used **stale start-of-arm `est_left`** while parallel G3 raised soft-day `spent` (544+420>900). Also a prior ~26m hung HTTP → kill+resume.
- Logged recall across completed qids: **15/16** (high, like X1).
- **Fix:** mid-arm check now recomputes `remain_est` from unfinished qids (`scripts/s14_extract_run.py`).
- Next: chunk resume `artifacts/dev_x30_x2_chunk2.json` (11 qids, est≈220) then compose TEMP when extract far enough.

## chunk2 progress (~02:40Z)

- Notes now **13/30**; chunk2 still running under remain_est mid-arm fix.
- Soft remaining ~253; ERN 429 rate still limits throughput (~1 qid / 5–6 min).
