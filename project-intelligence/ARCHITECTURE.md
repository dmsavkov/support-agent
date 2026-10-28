# support-agent — Architecture Invariants

- **Scope:** LongMemEval harness. Live contract: `project-intelligence/stage2/STAGE.md`. Frozen stage 1: `project-intelligence/stage1/`. Spec: `context/v1/spec.html`. Dataset decision: `project-intelligence/stage2/DECISION-001-dataset-settings.md`.
- **Entrypoint:** `main.py`
- **Python:** 3.12 on the cloud VM is accepted. Preferred local pin remains `.python-version` (`3.13.5`).
- **Secrets:** `OPENROUTER_API_KEY` from the environment. Never commit `.env`.
- **Config:** `configs/base.yaml` plus a delta in `configs/archs/<id>.yaml`. One new architecture is a new YAML file.
- **Runs:** `results/lme/<arch>/<YYYYMMDD_HHMMSS>/` with `config.yaml`, `manifest.json`, `metrics.json`, `predictions.jsonl`, `prompts.md`, and, after a real run, `analyst.md`. Never overwrite a timestamp. These folders are committed. `data/` and `cache/` are not.
- **Order:** LongMemEval question sets are not shuffled. The set file is the order.
- **Judge:** `poolside/laguna-s-2.1:free`, a different model from the reader. Ids come from `configs/base.yaml`. The paid id of the same model is the transport fallback. Stage-1 run folders keep the paid id they were created with.
- **Setting:** every run records `data.setting` ∈ {oracle, s, m}. The cache key and the LLM write/query cache are partitioned by setting. Reader/judge calls are not disk-cached.
- **Subagents:** prompts live in the `.cursor` submodule (`agents/run-analyst.md`, `agents/drift-planner.md`), commit `d86c468`. `run-analyst` after every real run; the report is `analyst.md` inside that run folder. `drift-planner` at the end of a phase and after every fourth real run; the report is `results/planner/<timestamp>.md` and names the runs it reviewed. The executor commits their reports unchanged.
- **Do not apply** `.cursor/rules/experimentation-rules.mdc` or `.cursor/rules/tech-stack.mdc` over this harness. No shuffle on load; set order is the set file. Python 3.12 on cloud is accepted. Reader/judge ids come from `configs/base.yaml` only.
