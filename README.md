# support-agent

LongMemEval harness.

- **Domain contract:** `context/v1/` (`spec.html`, `METHODS.md`, `DECISION-001-dataset-settings.md`, `HANDOFF-technical-issues-stage2.md`)
- **Process / stages:** `spec/` (`PROJECT.md`, `.cursor/rules/spec.mdc`)
- **Live stage:** `spec/stages/s02-debug-gate-s/` (S debug gate — validity repair + attributable reruns)
- **Frozen:** `spec/stages/s01-debug-gate-oracle/`
- **Audits:** `.cursor/agents/audit-*.md` → `spec/stages/<stage>/audits/`

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
.venv/bin/pytest
.venv/bin/python -m lme.runner --arch A02 --mode fake
.venv/bin/python -m lme.runner --arch A02 --mode real
.venv/bin/python -m analysis.leaderboard
.venv/bin/python -m analysis.dashboard.server
.venv/bin/python scripts/build_story.py
```

The oracle/S files belong in `data/` and are not committed. Run folders under `results/lme/` are committed. Audit reports live under `spec/stages/<stage>/audits/`. `OPENROUTER_API_KEY` comes from the environment.
