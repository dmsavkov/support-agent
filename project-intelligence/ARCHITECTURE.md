# support-agent — Architecture Invariants

- **Scope:** LongMemEval harness. Current contract: `project-intelligence/v1/STAGE2.md`. Stage 1 record: `project-intelligence/v1/STAGE.md`. Spec: `context/v1/spec.html`. Dataset decision: `project-intelligence/v1/DECISION-001-dataset-settings.md`.
- **Entrypoint:** `main.py`
- **Python:** 3.12 on the cloud VM is accepted. Preferred local pin remains `.python-version` (`3.13.5`).
- **Secrets:** `OPENROUTER_API_KEY` from the environment. Never commit `.env`.
- **Config:** `configs/base.yaml` plus a delta in `configs/archs/<id>.yaml`. One new architecture is a new YAML file.
- **Runs:** `results/lme/<arch>/<YYYYMMDD_HHMMSS>/` with `config.yaml`, `manifest.json`, `metrics.json`, `predictions.jsonl`, `prompts.md`. Never overwrite a timestamp. These folders are committed. `data/` and `cache/` are not.
- **Order:** LongMemEval question sets are not shuffled. The set file is the order.
- **Judge:** a different model from the reader. Ids come from `configs/base.yaml`.
- **Subagents:** prompts live in the `.cursor` submodule (`agents/run-analyst.md`, `agents/drift-planner.md`). Reports live in this repo at `analysis/reports/`, indexed by `analysis/reports/INDEX.md`. `run-analyst` after every real run. `drift-planner` at the end of a phase and after every fourth real run. The executor commits their reports unchanged.
- **Do not apply** `.cursor/rules/experimentation-rules.mdc` or `.cursor/rules/tech-stack.mdc` over this harness. No shuffle on load; set order is the set file. Python 3.12 on cloud is accepted. Reader/judge ids come from `configs/base.yaml` only.
