# plan — s03-report-infra

Intended approach. Not frozen. Execution starts only after Dmitry confirms this plan. The freeze commit is written here at that moment. After freeze, deviations go to `fix_plan.md`.

## Freeze
- Status: draft (prep). Waiting for confirmation.
- Start commit: —
- Do not implement `lme/` or `analysis/` report code in the prep commit.

## What this stage ships
One offline command turns finished run folders into one self-contained HTML file. Verdicts come from the rules in `brief.md`. The look is frozen after one approval. No API calls. No Makefile. Screenshots via Cursor's browser.

Sources of truth: `brief.md` (goal, schemas, visual rules, invariants), this file (order of work), `orchestration.md` (the auditor).

## Auditor
Use `.cursor/agents/audit/audit-base.md` with the handoff in `orchestration.md`. The inventory section is the context: comprehension order, failure catalogue, paths. Do not add `.cursor/agents/audit/audit-report-quality.md` unless the planted-bug test (step 5b) misses one of the three planted bugs. That file would be a commit in the `.cursor` submodule, not in this repo.

## Corrections already made in the prep pass
Checked against the tree at `e37ddb5`, then revised for the follow-up decisions below. Details live in `brief.md` and `orchestration.md`.

1. Cache directory is `cache/llm/<setting>/v2/<role>/<hash>.json`. The key includes `cache_schema`, `setting`, and `prompt_version`.
2. `manifest.cache_hits` and `manifest.proxies` already exist. Still add `config_hash`, `split_sha256`, `git_dirty`, `usage_captured`, optional `replay_of` and `supersedes`.
3. `mode` gains `replay` only. `PROXY` is a tag: `setting=oracle` or non-empty `proxies`. A02 stays `mode=real`.
4. No `verify` stage. Stages are `write`, `query`, `read`, `judge`. Compaction is already `role=query`.
5. `retrieved_session_ids` today equals `reader_context_ids`. Add `ranked_session_ids` (pool before the k cut) or `assembly_drop` cannot be computed. Old rows without that field do not get `assembly_drop`.
6. `results/lme/gate_s02.json` maps arch → timestamp. It currently pins A01–A33. `--group gate_s02` reads that file. Missing archs are omitted. No `baseline` key in that file.
7. Default baseline: add `report.baseline: A07` to `configs/base.yaml`, and add `report` to `BASE_KEYS` and `NESTED` in `lme/config.py`. Override with `--baseline A01` (headline) or `analysis/groups/<name>.yaml`.
8. s02 folders have no provider usage. Report uses an offline estimate from `prompts.md`, tagged `ESTIMATED`. Measured usage when `usage_captured`. No smoke3 / gate re-run in this stage. `CHEAPER` and the "winner" frontier use measured tokens only.
9. Label notes already exist at `sets/label_notes.json` (`370a8ff4`, `0a995998`). Report shows accuracy with and without them.
10. Generated HTML under `analysis/reports/<id>/` is gitignored. Tests use temp dirs.
11. Agents are `.cursor/agents/audit/audit-base.md` and siblings. `spec/ARCHITECTURE.md` was corrected. Leave the s02 orchestration path wording alone.
12. No Makefile. No Playwright on the default path. Screenshots: Cursor browser → `screens/`.

## Order of work
### 1. Accounting (I3, I4, I10) + two cheap harness fixes
- `lme/llm.py`: read `response.usage` in `_call`. Put `tokens_in`, `tokens_out`, `latency_ms` on `LLMResult`. Store `usage` in new cache JSON. A hit without `usage` returns null tokens.
- `LME_REPLAY=1`: cache read and judge too. Miss raises `ReplayMiss` (new) and does not touch the network. Default gate behavior stays live read/judge, write/query cached.
- `lme/config.py`: allow a `report` block (`BASE_KEYS`, `NESTED`) and set `report.baseline: A07` in `configs/base.yaml`.
- `lme/runner.py`: after each `llm.chat`, append `calls.jsonl` with `question_id` and `role`. Do not try to recover `question_id` from `CallRecord` (it has none).
- **Judge temperature:** hardcode `temperature=0` on the judge `llm.chat` call only. Leave reader/writer/query alone. One line. Not a judge audit.
- Manifest additions listed above. `split_sha256` hashes `manifest.set` (the id list), not the history file.
- `ranked_session_ids`: sessions of the ranked pool before the k cut, remapped the same way as `reader_context_ids`. Persist from `lme/pipeline.py` (the `ranked` list is in `run_pipeline` today and is not returned).
- `failure_class(row)` in `lme/metrics.py`. Report code calls it. It does not emit `assembly_drop` without `ranked_session_ids`.
- Offline estimator (report-side, not runner): tokenize `prompts.md` reader text with pinned `tiktoken` `cl100k_base`; tag `ESTIMATED`. Add `tiktoken` as a dependency. Fixtures carry synthetic measured usage for I3/I4.
- Tests on fixtures and `FakeLLM`. **No OpenRouter. No smoke3.**

### 2. Stats (I5, I14)
- `analysis/stats.py`. numpy only. Functions named in the brief. Holm when a group has more than 2 comparisons; the verdict uses the adjusted p.
- Exclude-list helper that drops ids from `sets/label_notes.json` and recomputes accuracy / paired stats.
- `tests/test_stats.py` with the known cases in invariant I5 and a label-notes case.

### 3. Design, fixtures only, then stop for approval
- Add `matplotlib` to `pyproject.toml`. SVG: `svg.hashsalt='fixed'`, `savefig(..., metadata={'Date': None})`.
- `analysis/plot_style.py`, `analysis/plots.py`, `analysis/plot_lint.py`, `analysis/report_assets/{report.css,template.html,toggle.js,CHANGELOG.md}`.
- `tests/fixtures/runs/`: small synthetic runs with known labels, measured usage, one fake, one oracle, one proxy, one real-shaped S run, and the two label-note ids. Not copies of the big s02 folders.
- Render 2–3 look variants. Open them in Cursor's browser at 1366×768 and 1920×1080, light and dark. Save screenshots under `screens/`. Self-check §6.
- **Stop.** Dmitry picks. Record the approval commit and asset hashes in `fix_plan.md`. That is I13. Do not restyle after that without a new approval.

### 4. Wire (I1, I2, I6, I7, I8, I9, I11, I13, I15)
- `analysis/registry.py` → `python -m analysis.registry` writes `results/lme/registry.jsonl`. Rebuild is idempotent.
- `analysis/report.py` CLI as in the brief. HTML is rendered only from `data.json`.
- `--baseline` and optional `analysis/groups/<name>.yaml` (`pin`, `baseline`). Default A07. Headline example: `--group gate_s02 --baseline A01` or a `headline` group file.
- `python -m analysis.plot_lint --report <id>` for §6 rules 1–14. Page rules 15–22: auditor + executor in Cursor's browser.
- Group report uses the current pin as-is (partial). Cost cells: measured / `ESTIMATED` / not measured. Accuracy must match `metrics.json` on the all-ids column.
- Compare refuses mismatched `judge_prompt`, `judge_model`, `split_sha256`, or `setting` (I8).
- No Makefile. No Playwright unless a later audit round shows the Cursor-browser shots are too flaky; then add `scripts/shoot_report.py` as an optional tool and log it in `fix_plan.md`.

### 5. Self-check, planted bugs, audit
- `pytest`; three reports (single, compare, group); one extra group report with `--baseline A01`; open HTML in Cursor's browser; save the named screenshots; look at every shot.
- Planted-bug branch, then `audit-base`. Then the 4-round loop in the orchestration.
- Design fixes after freeze wait for Dmitry.

## Out of scope
Method changes. Re-running s02. smoke3 or any real API run for token backfill. Full judge audit (beyond the one-line `temperature=0`). LLM error clustering. MLflow. A live server. Checkpoint or resume. Makefile. Playwright as a hard dependency. Any network call from `analysis/` or from tests.

## Done
The done test in `brief.md`. This plan is finished only when that test passes and `fix_plan.md` has no open items.
