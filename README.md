# support-agent

LongMemEval harness. Stage 1 runs architecture A02 on eight oracle questions. The contract is `project-intelligence/v1/STAGE.md`.

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
.venv/bin/pytest
.venv/bin/python -m lme.runner --arch A02 --mode fake
.venv/bin/python -m lme.runner --arch A02 --mode real
.venv/bin/python -m analysis.leaderboard
.venv/bin/python -m analysis.dashboard.server
```

The oracle file belongs in `data/` and is not committed. Run folders under `results/lme/` are committed. `OPENROUTER_API_KEY` comes from the environment.
