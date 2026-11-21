# support-agent


Current stage: **s10** (error analysis of saved main-track runs). Use `uv sync --extra dev` / `uv run` (not pip/venv).
LongMemEval harness.

- **Domain contract:** `context/v2/` (`spec-v3.html`, `METHODS-v0.2.md`); method cards `context/v3/method-cards.md`; v1 kept in `context/v1/`
- **Process / stages:** `spec/` (`PROJECT.md`, `ARCHITECTURE.md`, `EXPERIMENTS.md`, `.cursor/rules/spec.mdc`)
- **Current:** `spec/stages/s10-error-analysis/` (`brief.md`, `plan.md`, `orchestration.md`, `fix_plan.md`)
- **Recent closed:** `s09-new-runs` (hard-set screen), `s08-minor-issues-and-run`, `s02-debug-gate-s`, `s01-debug-gate-oracle`
- **Audits:** `.cursor/agents/audit-*.md` (init submodule: `git submodule update --init .cursor`) → `spec/stages/<stage>/audits/`

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
.venv/bin/pytest
.venv/bin/python -m lme.runner --arch A02 --mode fake          # plumbing, 0 calls
.venv/bin/python -m lme.runner --arch A02 --mode real          # real calls, budget-guarded
.venv/bin/python -m lme.runner --arch A72 --mode proxy         # EVREC screen, 0 calls
.venv/bin/python -m lme.runner --arch A44 --mode real --qid 3d86fd0a   # 1-question canary
.venv/bin/python scripts/check_gate.py --group G9 --canary     # gate checks on pinned runs
.venv/bin/python -m analysis.report --group gate_s02            # HTML report + plots
.venv/bin/python -m analysis.plot_lint --report <id>           # plot rules incl. text overlap
.venv/bin/python -m analysis.leaderboard
.venv/bin/python -m analysis.dashboard.server
.venv/bin/python scripts/build_story.py
```

The oracle/S files belong in `data/` and are not committed. Run folders under `results/lme/` are committed. Audit reports live under `spec/stages/<stage>/audits/`. `OPENROUTER_API_KEY` comes from the environment.

Budget: real calls per UTC day are counted in `results/lme/_budget/budget_day.json`. Above 750/day a run refuses to start unless `results/lme/_budget/approvals.json` holds today's cap (added only after a human approval line in the stage `fix_plan.md`); 950/day is never exceeded. Caps live in the `budget:` block of `configs/base.yaml`.