# orchestration — s13-reader-robustness

**Stage path:** `spec/stages/s13-reader-robustness/`. Agent-drafted. No plan steps here (see `plan.md`), no brief content (see `brief.md`), no agent file text (see `.cursor/agents/`).

## 1. Conclusion
- **Executor:** one Cursor coding agent. Writes `plan.md` / `fix_plan.md`, implements new prompts + replay extensions (SCRATCH-SOFT, E2, D2, H1, S4), runs 0-call work, gates, scored phases, audits, `reader-robustness-report.md`.
- **Audits:**
  1. **mechanics** after first real smoke3 of each phase / new code path (planted-bug for E2/D2/H1/S4);
  2. **validity** after each scored phase (`audit-experiment-results`) — selection overlap, judge leniency on long answers, `_abs` regressions, PARTIAL/ABSENT as reader gains, run noise; **blind every winner gain** (no arm names); flag answers >~3× gold;
  3. **trajectory** at close (`audit-trajectory`), or earlier on alarm.
- **Loop:** fresh auditor every round, **cap 3**. BLOCKING/MAJOR must be CONFIRMED-and-fixed or REFUTED before the next step.
- **Hard constraints:** see brief; reserve **100**; plan ≤900/day; held-out 110 never read; Phase D only after chat approval; `LME_ALLOW_PAID=0` otherwise; no master push/merge.

## 2. Agent graph
```
S0   prompts + s13 replay + tests + plants + approvals     0 req
      ─► prep gate
S1   0-call: selection-corrected s12 pool120; freeze fresh40   0 req
Day A (≈510–550, need ≥610 free with reserve 100)
S2   smoke3 new paths (CUR-RERUN, SCRATCH-SOFT, REASON if needed)  ~40
      ─► [mechanics]
S3   debug8 every Phase A arm                                  ~90
S4   Phase A val40 scored (6 arms)                             ~430
      ─► winner by frozen rule; [validity + blind gains]
Day B (≈600–700)
S5   Phase B1–B4 on M packs (CUR, winner, A75/A82, E2, D2)    ~600–700
      ─► [validity]
Day C+
S6   Phase C queue on fresh40 (H1→S4→R5→R6; optional…)        by budget
      ─► M confirm only if clearly positive; [validity if scored]
S7   Phase D stronger-reader — ONLY with chat approval         est first
S8   reader-robustness-report.md ─► [trajectory close]
```
- **Before each phase:** read `budget_day.json` + `approvals.json`. If remaining < phase + 100, stop cleanly, write status note + resume command, timer after 03:00 MSK reset, ask human for nudge.
- **On resume:** confirm ledger reset; re-run prep gate (tests, fake smoke); continue from status note; never re-run finished scored arms.
- **After each day:** short status to human (phase, spend, headlines, risks, next).
- **Alarms** (early trajectory): paid without approval; held-out hit; day cap breach; spend >1.5× step estimate; retrieve/rebuild on scored replay; eval/exec of model code; blind disagree >20%; Phase D without chat OK.

## 3. Audit loop
Same shape as s12: executor saves auditor text verbatim under `audits/` with sha256 line; processes into `fix_plan.md`; cap 3 rounds.

## 4. Planted-bug (mechanics + validity)
Plants for: wrong pack counted as reader win; retrieve on replay; E2/D2/H1 touching non-saved data; S4 eval of model code; selection-overlap labelled as clean confirmation; Phase D without approval flag.

## 5. Subagents
- **audit-base** — mechanics; inventory: brief A*, plan, smoke folders, pins, budget, held-out list, new code paths.
- **audit-experiment-results** — validity per scored phase; inventory: summaries, flips, blind table, gold pack, length ratios, ledger.
- **blind-rater** — generalPurpose; winner-gain sample only (qid, gold, answer); no arm ids.
- **audit-trajectory** — close.

## 6. Handoff template
```
Agent: <name>
Stage: spec/stages/s13-reader-robustness/
Inventory: orchestration.md#…
Decision it feeds: <one line>
Snapshot: commit <sha>; runs <ids>; budget <day:count>
Round: rN of 3
Prerequisites done: <paths>
```

## 7. Mechanics / budget
- Calls via harness + `results/lme/_budget/budget_day.json`, tag `s13`.
- Reader Nemotron VL free; judge Ultra free. No Gemma. No silent paid.
- **Estimate formula:** ≈1.8 × n × arms (reader+judge), plus smoke/debug. Do **not** use ceil(n/8) alone (s12 lesson).
- Approvals: write `{date: 1000}` only after fix_plan approval line.

| Phase | Plan est | Cap | Reserve need |
|---|---:|---:|---:|
| S0–S1 | 0 | 0 | — |
| Day A (S2–S4) | ~510 | 650 | 100 → need ≥610 free |
| Day B | ~650 | 800 | 100 |
| Day C | by queue | ≤900 | 100 |
| Phase D | est in chat | — | approval |

## 8. Multi-day status note shape
When stopping for quota: file `checks/status-note.md` with done / next / exact resume command / budget snapshot / timer id.
