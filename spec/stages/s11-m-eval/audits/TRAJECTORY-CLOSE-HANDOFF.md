# Trajectory close handoff (draft — fill run ids after Day-3 reals)

Paste into a fresh `audit-trajectory` Task when A74 + S6 reals are pinned and `m-eval-report.md` is frozen.

```
Agent: audit-trajectory
Stage path: spec/stages/s11-m-eval/
Inventory: orchestration.md#audit-trajectory--close-close
Decision: close the stage; what should the reader-replay spec and any later M run take from this?

Read (and only):
- spec/stages/s11-m-eval/{brief,plan,orchestration,method-cards,m-eval-report}.md
- spec/stages/s11-m-eval/fix_plan.md (deviations last)
- spec/stages/s11-m-eval/audits/*.md (all prior audits)
- spec/stages/s11-m-eval/checks/{accuracy-table-m-union61,budget-by-manifest,m-failure-inventory,s-vs-m-a72-hard30-categories,a72-m-debug8-baseline,next-day-budget-plan}.json
- results/lme/_budget/budget_day.json + approvals.json
- project-intelligence/EXPERIMENTS.md (s11 rows only if present)
- git log for this stage branch since plan freeze

Do NOT read executor chat notes. 0 API calls. Verdict: CONTINUE / ADJUST / STEP BACK.
```

**Executor checklist before launch**
1. [x] A74 real `m_union61` pinned in accuracy-table
2. [x] A61-pre / A59-pre `m_debug8` reals done; scale decision recorded (beat A72 5/8?)
3. [x] Tier B status (A50/A78/A76 all union61 real) noted (ran / deferred + why)
4. [x] `m-eval-report.md` answers Vision 1–4 with A74/S6 rows filled
5. [x] Clean git tree after push; SHA filled at launch
