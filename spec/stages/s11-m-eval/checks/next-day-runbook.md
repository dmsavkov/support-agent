# Next UTC day runbook (after 00:00 UTC / 03:00 MSK)

Budget resets; `budget_day.json` will roll to the new day.

1. `git checkout cursor/s11-m-eval-plan-exec-1e5b` && clean tree
2. `export LME_ALLOW_PAID=0` and load `.env`
3. Confirm A74 fake: `results/lme/A74__m_union61/20261122_023747` mode=fake success
4. Real: `python -m lme.runner --arch A74__m_union61 --mode real`
5. Commit real run; append pin to `checks/accuracy-table-m-union61.json`; rebuild cards if needed
6. S6 order: A61-pre / A59-pre `m_debug8` real (fakes ready) → compare to A72 on same 8 ids → Tier B A50/A78/A76 smoke3→debug8→union61 if leftover
7. Stop before any union61 that would leave reserve &lt;150
8. Freeze `m-eval-report.md`; launch `audit-trajectory` close
