# support-agent — Architecture Invariants

- **Scope:** LongMemEval harness. Live stage: `spec/stages/s02-debug-gate-s/` (closing). Domain contract: `context/v1/spec.html`. Dataset decision: `context/v1/DECISION-001-dataset-settings.md`. Process rule: `.cursor/rules/spec.mdc`.
- **Entrypoint:** `main.py`
- **Python:** 3.12 on the cloud VM is accepted. Preferred local pin remains `.python-version` (`3.13.5`).
- **Secrets:** `OPENROUTER_API_KEY` from the environment. Never commit `.env`.
- **Config:** `configs/base.yaml` plus a delta in `configs/archs/<id>.yaml`. One new architecture is a new YAML file.
- **Runs:** `results/lme/<arch>/<YYYYMMDD_HHMMSS>/` with `config.yaml`, `manifest.json`, `metrics.json`, `predictions.jsonl`, `prompts.md`. Never overwrite a timestamp. These folders are committed. `data/` and `cache/` are not. Do not store auditor prose inside run folders.
- **Order:** LongMemEval question sets are not shuffled. The set file is the order.
- **Judge:** `poolside/laguna-s-2.1:free`, a different model from the reader. Ids come from `configs/base.yaml`. The paid id of the same model is the transport fallback. Stage-1 run folders keep the paid id they were created with.
- **Setting:** every run records `data.setting` ∈ {oracle, s, m}. The cache key and the LLM write/query cache are partitioned by setting. Reader/judge calls are not disk-cached. [test: tests/]
- **Audits:** prompts live in `.cursor/agents/audit/` (`audit-base`, `audit-experiment-results`, `audit-trajectory`). Reports land in `spec/stages/<stage>/audits/<YYYY-MM-DD>-<agent>.md`. Inventory and triggers live in that stage's `orchestration.md`. Never hardcode project paths into the agent prompts.
- **Do not apply** `.cursor/rules/experimentation-rules.mdc` or `.cursor/rules/tech-stack.mdc` over this harness. No shuffle on load; set order is the set file. Python 3.12 on cloud is accepted. Reader/judge ids come from `configs/base.yaml` only.
