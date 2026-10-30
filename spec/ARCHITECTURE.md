# support-agent — Architecture Invariants

- **Scope:** LongMemEval harness. Last executed stage: `spec/stages/s02-debug-gate-s/` (G1–G6 debug8; G7–G9 canaries only). Next drafted stage: `spec/stages/s04-advanced/` (not started). Direction: `spec/PROJECT.md`. Domain (current): `context/v2/spec-v3.html` and `context/v2/METHODS-v0.2.md`. v1 remains `context/v1/spec.html`, `context/v1/METHODS.md`. Decision: `context/v1/DECISION-001-dataset-settings.md`. Issues: `context/v1/HANDOFF-technical-issues-stage2.md`. Process: `.cursor/rules/spec.mdc`.
- **Entrypoint:** `main.py`
- **Python:** 3.12 on the cloud VM is accepted. Preferred local pin remains `.python-version` (`3.13.5`).
- **Secrets:** `OPENROUTER_API_KEY` from the environment. Never commit `.env`.
- **Config:** `configs/base.yaml` plus `configs/archs/<id>.yaml`. Separate blocks: `reader`, `writer`, `query`, `judge`. One new architecture is a new YAML file. Unknown keys fail.
- **Runs:** `results/lme/<arch>/<YYYYMMDD_HHMMSS>/` with `config.yaml`, `manifest.json`, `metrics.json`, `predictions.jsonl`, `prompts.md`. Writer arches also `writer.jsonl` and `items/<qid>.jsonl`. Query arches also `query.jsonl`. Never overwrite a timestamp. Commit run folders. Do not commit `data/` or `cache/`. No auditor prose inside run folders.
- **Pins:** `results/lme/gate_s02.json` maps arch → timestamp folder name (`results/lme/<arch>/<timestamp>/`). Tools and the story page read pins, not “newest folder” alone. [test: scripts/check_gate.py]
- **Order:** LongMemEval question sets are not shuffled. The set file is the order.
- **Models:** reader `nvidia/nemotron-3.5-super-vl:free`; judge `poolside/laguna-s-2.1:free`; writer from `writer.model` (not reader). No silent paid fallback on 429. Transport/billing fallback only, flagged; flagged rows fail the gate. [test: tests/test_invariants.py]
- **Setting:** every run records `data.setting` ∈ {oracle, s, m}. Cache path and cache key include setting. Reader/judge are not disk-cached. Write/query cache only under `cache/llm/<setting>/v2/` and only for valid (non-empty, non-truncated, parseable write) outputs. [test: tests/test_invariants.py]
- **Attribution:** non-placeholder arch answer vector must differ from its `parent:` (and writers must not equal closed book A04). Empty retrieval must not fall back to first-k sessions. Stand-ins listed in `manifest.proxies`. [test: scripts/check_gate.py]
- **Audits:** flat `.cursor/agents/audit-base.md`, `audit-experiment-results.md`, `audit-trajectory.md` (submodule; the old `agents/audit/` folder is not in this tree). Reports: `spec/stages/<stage>/audits/<YYYY-MM-DD>-<agent>-<group>.md` saved verbatim by the executor with sha256. Never hardcode project paths into agent prompts.
- **Do not apply** `.cursor/rules/experimentation-rules.mdc` or `.cursor/rules/tech-stack.mdc` over this harness.
