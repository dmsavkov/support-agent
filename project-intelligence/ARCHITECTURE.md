# support-agent — Architecture Invariants

- **Scope:** (fill in)
- **Entrypoint:** `main.py`
- **Python:** 3.13.5 via `uv` / `.python-version`
- **Secrets:** `.env` (see `.env.example`); never commit secrets
- **Working dirs:** `context/`, `results/`, `analysis/reports/` hold local artifacts (contents gitignored)
