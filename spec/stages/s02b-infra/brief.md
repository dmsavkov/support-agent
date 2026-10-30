# INFRA-SPEC — tracking, statistics, analysis, reports

Status: accepted 2026-10-30. Owner: Dmitry. Executor: Cursor agent.
Repo: `support-agent` (LongMemEval-S harness, A01–A46). Snapshot inspected: `support-agent2.zip`, manifest `git_sha 992cc7e…`.

## 0. Conclusion

- Infra = **tracking + statistics + analysis + report generation**. Nothing else.
- Build on the existing run folders `results/lme/<arch>/<run_id>/`. Do not replace them. Add: a registry index, token/call accounting, a stats module, plots, one report CLI.
- One command, offline, deterministic, zero API calls: `make report RUN=<id>` / `--compare A B` / `--group G`.
- Output: one self-contained HTML guide per report. Error taxonomy section is written by the Cursor agent at report time.
- Judge: one-time audit before the loop (`prompt-judge-audit.md`). Freeze afterwards.
- No MLflow / W&B. Revisit at >200 runs or if live dashboards become necessary.

## 1. Goal and scope

| In scope | Out of scope |
|---|---|
| Run registry, config/split/prompt hashing | Method implementation (A01–A46) |
| Token + call accounting per question per stage | Loop logic, loop change log (loop spec owns it) |
| Statistics: CI, paired tests, MDE | Dataset building, mutations, LoCoMo slice (robustness spec) |
| Per-type / per-dimension breakdown | Orchestration, scheduling, budget planning |
| Pareto plots, tables, HTML report | Any new LLM call |
| Error taxonomy section (Cursor agent task) | Live dashboards, servers |

Objective served: accuracy at fixed token/call budget (Pareto), cap 950 req/day (`budget.daily_cap`), reader `nvidia/nemotron-3.5-super-vl:free`, judge `poolside/laguna-s-2.1:free`.

## 2. What exists today (repo audit)

| Item | Exists | Where | Gap |
|---|---|---|---|
| Run folder per run | yes | `results/lme/<arch>/<YYYYMMDD_HHMMSS>/` with `config.yaml, manifest.json, metrics.json, predictions.jsonl, prompts.md` (`lme/runner.py::execute`) | no central index |
| Manifest provenance | partial | `manifest.json`: `git_sha, data_sha256, data_version, cache_key_prefix, reader_model(_configured), judge_model(_configured), prompt_versions, judge_prompt, created_at, estimated_calls, real_calls` | no `config_hash`, no `split_sha256` (only path in `set`), no dirty-tree flag, no `cache_hits` (proposed in s02 orchestration), no `supersedes` |
| Per-question rows | yes | `predictions.jsonl`: `question_id, ability, question_type, question, gold, answer, reader_raw, judge_label, judge_raw, abstained, confidence, evidence_ids, retrieved_session_ids, retrieved_item_ids, recall_at_k, error…` | no tokens, no calls, no per-stage data, no latency |
| Metrics | partial | `lme/metrics.py::summarize` (accuracy, `by_ability`, `recall_mean_non_abs`) | no CI, no by `question_type`, no tokens |
| Token accounting | **no** | `lme/llm.py` ignores `response.usage` | must add |
| Call accounting | partial | `Budget.real_calls` per run; `cache/budget_day.json` (`lme/budget_day.py`) | not per question, not per stage |
| Prompt cache | partial | `OpenRouterLLM._cache_path`: sha256 of `{model, role, messages, max_tokens, temperature}` → `cache/llm/<setting>/<role>/<hash>.json`; **write/query roles only** (reader/judge deliberately uncached) | no replay mode for read/judge; no usage stored |
| Leaderboard | yes | `analysis/leaderboard.py` → `analysis/leaderboard.csv` | flat, no stats |
| HTML pages | yes | `scripts/build_story.py` → `analysis/story/index.html` (offline); `analysis/dashboard/{index.html,server.py}` | no CI, no Pareto, no cards per question with evidence diff |
| Rejudge tooling | yes (one-off) | `scripts/rejudge_a02.py` (API calls) | not reusable; not used by this spec |
| Judge prompt | yes | `lme/judge_prompts.py`, verbatim LongMemEval `get_anscheck_prompt`, `JUDGE_PROMPT_V = lme-official@9e0b455…` | audit only (see prompt file) |
| Pin file | **no** (proposed) | `results/lme/gate_s02.json` in `proposed-s02/…/orchestration.md` | adopt as the input of `--group` |
| Checkpoint/resume | **no** | runner writes `predictions.jsonl` only at the end; `BudgetExhausted` → row error + `break`, status `validation_failed` | discarded here (see §3); note the risk |
| Audits dir convention | yes | `spec/stages/<stage>/audits/<YYYY-MM-DD>-<agent>.md`, `sha256:` line on top | reuse |
| Makefile | no | — | add |
| Tests | yes | `tests/test_core.py, test_runner.py, test_dashboard.py` | add stats/report tests |
| Tracking convention | yes | `.cursor/specific/experiment_tracking.mdc` (local artifact "lakehouse", no MLflow) | this spec conforms |

## 3. Option inventory (all 19)

| # | Option | Verdict | Reason |
|---|---|---|---|
| 1 | Judge calibration / audit | **Cursor task, one-time** | Free judge ≠ GPT-4o used to validate the official prompt. Audit via `prompt-judge-audit.md`, zero API calls, before the loop. Freeze after. |
| 2 | Statistics (bootstrap 95% CI, McNemar / paired bootstrap vs baseline, MDE per split) | **Chosen** | val40: MDE ≈ 8 pt paired at typical discordance; smaller gaps are noise. Stops false wins. |
| 3 | Per-type and per-dimension breakdown | **Chosen** | Averages hide where methods help. Types = 6 LME `question_type` + `_abs`; dimensions = mutation / dataset later. |
| 4 | Variance control (reruns for noise floor) | **Probably not** | Costs calls. Maybe later: one rerun of the baseline on val40 to measure reader noise. |
| 5 | Failure taxonomy | **Cursor task, at report time** | Agent reads run outputs, clusters errors. No extra API pipeline. Feeds experience memory. |
| 6 | Per-question diff viewer | Discarded (folded) | Per-question cards in the report with A vs B columns. |
| 7 | Regression tracking | Discarded (folded) | Fixed/broken list in `--compare` report. |
| 8 | Token & call accounting per question per stage | **Chosen** | It is the objective. Does not exist today. |
| 9 | Pareto plots (acc vs tokens, acc vs calls, frontier) | **Chosen** | Primary result view. |
| 10 | Run registry + config hashing | **Chosen (extend existing)** | Manifests exist; add `config_hash`, `split_sha256`, `dirty`, index file. |
| 11 | Replay cache keyed by prompt hash | **Chosen (extend existing)** | Cache exists for write/query. Add opt-in replay for read/judge (re-scoring, analysis); default stays live for gate runs. Store `usage`. |
| 12 | One-command reproduction | **Chosen** | `make report …` regenerates any table/figure. |
| 13 | Call budget scheduler | Discarded | Rule instead: stop at a group boundary. `budget_day.py::ensure_room` already guards. |
| 14 | Checkpoint / resume | Discarded (does not exist) | Not infra-of-analysis. Risk: an exhausted day loses partial rows' context only via `break`; rows are still written. Revisit in runner spec if partial runs become frequent. |
| 15 | Figure/table generation from registry | **Chosen** | Part of the report generator. |
| 16 | Loop change log | Discarded here | Belongs to loop spec. Report reads `loop/changelog.jsonl` if present. |
| 17 | Local reader fallback (Ollama/vLLM) | Discarded | Breaks fixed-reader claim; Kaggle orchestration painful. |
| 18 | MLflow / W&B | Discarded | Pros (honest): free UI, run comparison, artifact store, param search views, mature API. Cons here: a server/account to maintain, duplicates manifests, no custom paired stats or per-question cards. ~50 runs → JSONL is enough. Revisit at >200 runs or need for live dashboards. |
| 19 | Distributed execution | Discarded | Bottleneck is the API cap, not compute. |

## 4. Architecture

### 4.1 Layout (new = ★)

```
lme/llm.py                 extend: capture response.usage; per-call log; replay flag
lme/runner.py              extend: write calls.jsonl; new manifest fields
lme/metrics.py             extend: by question_type, token/call sums
analysis/registry.py     ★ build index from results/lme/*/*/manifest.json
analysis/stats.py        ★ bootstrap CI, paired bootstrap, McNemar exact, MDE
analysis/pareto.py       ★ frontier + SVG plots (matplotlib, Agg, fixed rcParams)
analysis/report.py       ★ CLI: HTML generator
analysis/templates/      ★ report.html.j2 (or f-string template)
analysis/reports/<report_id>/index.html   ★ output (+ data.json, taxonomy.md)
results/lme/registry.jsonl               ★ one row per run (derived, rebuildable)
results/lme/gate_<stage>.json            ★ pin files (arch → run_id)
Makefile                                 ★
tests/test_stats.py, tests/test_report.py ★
```

Rule: run folders are the source of truth. `registry.jsonl` is a derived index; delete and rebuild any time.

### 4.2 Registry row (`results/lme/registry.jsonl`, one per run)

| Field | Type | Source |
|---|---|---|
| run_id | str `<arch>/<timestamp>` | folder |
| arch, mode, status, setting, set | str | manifest |
| split_sha256 ★ | str | sha256 of `sets/<split>.json` |
| data_sha256, data_version | str | manifest |
| config_hash ★ | str | sha256 of canonical JSON of resolved config, minus volatile keys (`prediction`, paths) |
| git_sha, git_dirty ★ | str, bool | runner |
| reader_model, judge_model (+ `_configured`) | str | manifest |
| prompt_versions, judge_prompt | dict, str | manifest |
| created_at | ISO UTC | manifest |
| n, n_scored, n_correct, accuracy | num | metrics |
| acc_ci95 ★ | [lo, hi] | stats |
| calls_total, calls_real, cache_hits ★ | int | calls.jsonl |
| tokens_in, tokens_out ★ (mean per q + total) | int/float | calls.jsonl |
| supersedes, reason ★ | str | manifest (optional) |

### 4.3 Per-question rows

Keep `predictions.jsonl` as is. Add fields per row ★: `calls{stage:int}`, `tokens_in{stage:int}`, `tokens_out{stage:int}`, `cache_hit{stage:int}`. Stages: `write, query, retrieve, read, judge, verify`. Report metrics exclude `judge` from the cost objective (judge is measurement, not system cost) but show it.

### 4.4 Call log (`calls.jsonl` per run ★)

One line per LLM call: `question_id, stage(role), model, prompt_sha256, tokens_in, tokens_out, cached(bool), latency_ms, fallback_used(bool)`. Tokens = provider `usage` (`prompt_tokens`, `completion_tokens`); cached calls replay the stored usage and are flagged.

### 4.5 Cache

- Keep existing key: sha256 of `{model, role, messages, max_tokens, temperature}`. Store `usage` with `text, model`.
- Add `replay: true` mode (env `LME_REPLAY=1`): read/judge also served from cache; miss → hard error, not a call. Used by re-scoring and the loop's bookkeeping. Gate runs keep live read/judge (current policy in `llm.py` comment).

### 4.6 Stats (`analysis/stats.py`)

| Function | Spec |
|---|---|
| `bootstrap_ci(x, B=10000, seed=0)` | percentile 95% CI of mean over questions |
| `paired_bootstrap(a, b, B=10000, seed=0)` | CI and two-sided p of Δacc on aligned `question_id` |
| `mcnemar_exact(a, b)` | exact binomial on discordant pairs (b01, b10) |
| `mde(n, discordance, alpha=.05, power=.8)` | paired MDE per split; report value next to each Δ |
| Alignment | inner join on `question_id`; report dropped ids; errors (`error != null`) counted wrong and flagged |

Fixed seeds. numpy only. Baseline arch set in `configs/base.yaml: report.baseline` ★.

### 4.7 CLI

```
make registry                       # rebuild results/lme/registry.jsonl
make report RUN=A43/20261029_005326 # single run
make report COMPARE="A02/… A43/…"   # paired comparison, fixed/broken
make report GROUP=gate_s02          # all pinned runs of a pin file, vs baseline
make test
```
Backed by `python -m analysis.report {--run ID | --compare A B | --group G} [--out DIR]`. No network import path: `analysis/*` must not import `lme.llm`.

## 5. Report format (`analysis/reports/<report_id>/index.html`)

Self-contained HTML (inline CSS + inline SVG, no CDN). Same style as the prior method guide. Sections in order:

| # | Section | Content |
|---|---|---|
| 1 | TL;DR verdict | 3–5 lines: winner, Δ vs baseline with CI, significant or not (MDE), cost Δ |
| 2 | Provenance | run_ids, config_hash, git_sha(+dirty), split_sha256, models, judge_prompt version |
| 3 | Accuracy table | rows = arch, cols = overall + each question_type + abstention; cell `acc [lo,hi]`; Δ vs baseline + paired p (McNemar) + MDE |
| 4 | Pareto | acc vs tokens/q, acc vs calls/q; frontier highlighted; judge cost excluded |
| 5 | Cost table | per stage calls/tokens mean per q, cache hit rate |
| 6 | Fixed / broken | `--compare`/`--group`: question ids fixed and broken vs baseline, with type |
| 7 | Worked / didn't | method → arch → Δ, CI, verdict (helps / no effect / hurts / inconclusive) |
| 8 | Per-question cards | question, type, gold, model answer (per arch), judge verdict + raw, retrieved session ids vs gold `evidence_ids` (hit/miss marked), recall@k, tokens/calls, abstained, confidence |
| 9 | Error taxonomy | written by Cursor agent (below); file `taxonomy.md` embedded |
| 10 | Label issues | ids with suspected gold errors (from judge audit / taxonomy) |

### 5.1 Error taxonomy — Cursor agent instructions

Run after `make report`. Input: `data.json` of the report + run folders. No API calls.

1. Take **all** failures (`judge_label == false` or `error != null`) of the runs in scope.
2. Tag each with exactly one primary class, using evidence from the row:

| Class | Rule |
|---|---|
| retrieval miss | gold `evidence_ids` ∩ `retrieved_session_ids` = ∅ (or partial for multi-session) |
| assembly drop | evidence retrieved but not in final context (`retrieved_item_ids` / `prompts.md` lacks it) |
| reader error | evidence in context, answer wrong |
| abstention error | abstained on answerable, or answered `_abs` question |
| judge error | agent grade ≠ judge label (per official rubric) |
| label problem | gold answer wrong/ambiguous |
| infra error | `error` field set, parse fallback |

3. Cite evidence per tag (field values or a ≤20-word quote).
4. Cluster within classes into trap patterns (e.g. "latest value ignored", "count off by one session", "date arithmetic").
5. Output: counts per class × arch and × question_type; 3 examples per cluster; one proposed fix per cluster (prompt rule / routing rule / retrieval change).
6. Tag every proposal with `source_split`. Proposals from val40 only may feed experience memory/tuning. confirm150 and full500 failures are reported, never turned into proposals.
7. Save `analysis/reports/<report_id>/taxonomy.md`, top line `sha256: <hash>`; regenerate HTML to embed it.

## 6. Invariants / acceptance tests

| ID | Invariant | Test |
|---|---|---|
| I1 | Report regenerates byte-identically from registry + run folders | run twice, diff (fixed seeds, sorted keys, no timestamps in body except provenance from manifests; SVG `svg.hashsalt` set) |
| I2 | Zero API calls in report path | test asserts `analysis.*` does not import `openai`/`lme.llm`; run with network blocked |
| I3 | Σ per-question tokens = Σ `calls.jsonl` tokens = provider usage | unit test on fixture run |
| I4 | Σ real calls in `calls.jsonl` = `manifest.real_calls` | unit test |
| I5 | Stats correct on known cases | McNemar exact vs hand values (e.g. b01=0,b10=6 → p=0.03125); bootstrap CI of all-1 = [1,1]; paired Δ of identical arrays = 0, p=1 |
| I6 | Registry rebuild is idempotent | rebuild → same file hash |
| I7 | Accuracy in report = `metrics.json.accuracy` | test per fixture run |
| I8 | Runs with differing `judge_prompt`, `judge_model`, or `split_sha256` are never compared | generator refuses with error |
| I9 | Fake runs (`mode=fake`) never in tables | filter + test |
| I10 | Replay miss is an error, not a call | unit test with empty cache |

## 7. Decision log

| Date | Decision | Alternatives | Reason |
|---|---|---|---|
| 2026-10-30 | Infra limited to tracking+stats+analysis+report | broad MLOps | Bottleneck is evidence quality, not tooling |
| 2026-10-30 | File-based registry (derived JSONL over run folders) | MLflow, W&B | ~50 runs; no server; custom paired stats; revisit >200 runs / live dashboards |
| 2026-10-30 | Bootstrap CI + McNemar exact + paired bootstrap + MDE | t-tests, raw deltas | Binary per-question outcomes, small n (val40) |
| 2026-10-30 | Token/call accounting per question per stage from provider usage | estimates (`estimate_calls`) | Cost is the objective; estimates are not measurements |
| 2026-10-30 | Replay cache extended to read/judge as opt-in only | always cache | Gate runs must stay live (existing policy) |
| 2026-10-30 | Single self-contained HTML guide | dashboard server, notebooks | Portable, diffable, matches preferred format |
| 2026-10-30 | Failure taxonomy by Cursor agent at report time | LLM-tagging API pipeline | Zero calls; human-grade reading |
| 2026-10-30 | Judge: one-time audit, freeze before loop | ongoing calibration, keep as is unchecked | Measurement fix, not system tuning; avoids mid-loop drift |
| 2026-10-30 | Skip variance reruns (for now) | rerun subset | Calls; maybe one baseline rerun later |
| 2026-10-30 | Diff viewer, regression tracking folded into report | separate tools | Same data, fewer tools |
| 2026-10-30 | No scheduler, no checkpoint/resume, no local reader, no distribution | build them | Cap-bound; fixed-reader claim; not analysis infra |
| 2026-10-30 | Pin files `results/lme/gate_<stage>.json` drive `--group` | latest-run heuristics | Adopted from proposed s02 orchestration; explicit run selection |

## 8. Out of scope

Method work, loop logic and its change log, dataset/mutation building, LoCoMo/LongMemEval-M ingestion, runner checkpointing, budget scheduling, local models, live dashboards, any API call from analysis code.
