# plan — s03-report-infra

Intended approach. Not frozen. Execution starts only after Dmitry confirms this plan. The freeze commit is written here at that moment. After freeze, deviations go to `fix_plan.md`.

## Freeze
- Status: draft (prep). Waiting for confirmation.
- Start commit: —
- Do not implement `lme/` or `analysis/` report code in the prep commit.

## What this stage ships
One offline command turns finished run folders into one self-contained HTML file. Verdicts come from the rules in `brief.md`. The look is frozen after one approval. No API calls.

Sources of truth: `brief.md` (goal, schemas, visual rules, invariants), this file (order of work), `orchestration.md` (the auditor).

## Auditor
Use `.cursor/agents/audit/audit-base.md` with the handoff in `orchestration.md`. The inventory section is the context: comprehension order, failure catalogue, paths. Do not add `.cursor/agents/audit/audit-report-quality.md` unless the planted-bug test (step 5b) misses one of the three planted bugs. That file would be a commit in the `.cursor` submodule, not in this repo.

## Corrections already made in the prep pass
Checked against the tree at `e37ddb5`. Details are in `brief.md` and `orchestration.md`. The ones that change the build:

1. Cache directory is `cache/llm/<setting>/v2/<role>/<hash>.json`. The key includes `cache_schema`, `setting`, and `prompt_version`.
2. `manifest.cache_hits` and `manifest.proxies` already exist. Still add `config_hash`, `split_sha256`, `git_dirty`, `usage_captured`, optional `replay_of` and `supersedes`.
3. `mode` gains `replay` only. `PROXY` is a tag: `setting=oracle` or non-empty `proxies`. A02 stays `mode=real`.
4. No `verify` stage. Stages are `write`, `query`, `read`, `judge`. Compaction is already `role=query`.
5. `retrieved_session_ids` today equals `reader_context_ids`. Add `ranked_session_ids` (pool before the k cut) or `assembly_drop` cannot be computed. Old rows without that field do not get `assembly_drop`.
6. `results/lme/gate_s02.json` maps arch → timestamp. It currently pins A01–A33. `GROUP=gate_s02` reads that file. Missing archs are omitted.
7. `report.baseline` does not exist. Add `report.baseline: A07` to `configs/base.yaml`, and add `report` to `BASE_KEYS` and `NESTED` in `lme/config.py`. Do not add keys to `gate_s02.json`.
8. s02 run folders have no provider usage. Token fields stay null and the report says "not measured". The cost stop trigger applies only when `usage_captured` is true. This stage does not re-run the gate.
9. Generated HTML under `analysis/reports/<id>/` is gitignored. Tests use temp dirs. `make screens` regenerates shots.
10. Agents are `.cursor/agents/audit/audit-base.md` and siblings. `spec/ARCHITECTURE.md` was wrong (it said a flat `.cursor/agents/`). That line is corrected in this prep. The s02 orchestration still says the flat path; leave that file alone.

## Order of work
### 1. Accounting (I3, I4, I10)
- `lme/llm.py`: read `response.usage` in `_call`. Put `tokens_in`, `tokens_out`, `latency_ms` on `LLMResult`. Store `usage` in new cache JSON. A hit without `usage` returns null tokens.
- `LME_REPLAY=1`: cache read and judge too. Miss raises `ReplayMiss` (new) and does not touch the network. Default gate behavior stays live read/judge, write/query cached.
- `lme/config.py`: allow a `report` block (`BASE_KEYS`, `NESTED`) and set `report.baseline: A07` in `configs/base.yaml`.
- `lme/runner.py`: after each `llm.chat`, append `calls.jsonl` with `question_id` and `role`. Do not try to recover `question_id` from `CallRecord` (it has none).
- Manifest additions listed above. `split_sha256` hashes `manifest.set` (the id list), not the history file (`data_sha256` already hashes that).
- `ranked_session_ids`: sessions of the ranked pool before the k cut, remapped the same way as `reader_context_ids`. Persist from `lme/pipeline.py` (the `ranked` list is in `run_pipeline` today and is not returned).
- `failure_class(row)` in `lme/metrics.py`. Report code calls it. It does not emit `assembly_drop` without `ranked_session_ids`.
- Tests on fixtures and `FakeLLM`. No OpenRouter.

### 2. Stats (I5)
- `analysis/stats.py`. numpy only. Functions named in the brief. Holm when a group has more than 2 comparisons; the verdict uses the adjusted p.
- `tests/test_stats.py` with the known cases in invariant I5.

### 3. Design, fixtures only, then stop for approval
- Add `matplotlib` to `pyproject.toml`. SVG via Agg-free matplotlib: `svg.hashsalt='fixed'`, `savefig(..., metadata={'Date': None})`.
- `analysis/plot_style.py`, `analysis/plots.py`, `analysis/plot_lint.py`, `analysis/report_assets/{report.css,template.html,toggle.js,CHANGELOG.md}`.
- `tests/fixtures/runs/`: small synthetic runs with known labels, usage, one fake, one oracle, one proxy, one real-shaped S run. Not copies of the big s02 folders.
- Render 2–3 look variants. Open them in the browser at 1366×768 and 1920×1080, light and dark. Screenshot. Self-check §6.
- **Stop.** Dmitry picks. Record the approval commit and asset hashes in `fix_plan.md`. That is I13. Do not restyle after that without a new approval.

### 4. Wire (I1, I2, I6, I7, I8, I9, I11, I13)
- `analysis/registry.py` reads run folders. `make registry` writes `results/lme/registry.jsonl`. Rebuild is idempotent.
- `analysis/report.py` CLI as in the brief. HTML is rendered only from `data.json`.
- `Makefile` targets: `registry`, `report`, `screens`, `lint-plots`, `test` (`pytest`).
- `scripts/shoot_report.py`: Playwright, headless, the filenames in the orchestration. Dev extra `playwright`. No CDN in the page.
- Group report uses the current pin as-is (partial). Cost cells for `usage_captured: false` say not measured. Accuracy must match `metrics.json`.
- Compare refuses mismatched `judge_prompt`, `judge_model`, `split_sha256`, or `setting` (I8).

### 5. Self-check, planted bugs, audit
- `make test`, three reports, `make screens`, look at the shots.
- Planted-bug branch, then `audit-base`. Then the 4-round loop in the orchestration.
- Design fixes after freeze wait for Dmitry.

## Out of scope
Method changes. Re-running s02. Judge audit. LLM error clustering. MLflow. A live server. Checkpoint or resume. Any network call from `analysis/` or from tests.

## Done
The done test in `brief.md`. This plan is finished only when that test passes and `fix_plan.md` has no open items.
