# support-agent

## Setup

```bash
uv sync
```

## Run

```bash
uv run python main.py
```

## Layout

- `context/` — working notes / scratch context (gitignored contents)
- `results/` — run outputs (gitignored contents)
- `analysis/` — analysis code and notebooks
- `analysis/reports/` — generated reports (gitignored contents)
- `project-intelligence/` — architecture invariants and experiment log
- `.cursor/` — shared Cursor rules (git submodule)
