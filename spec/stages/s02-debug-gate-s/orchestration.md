# orchestration — s02-debug-gate-s

## Conclusion
One main executor runs the groups in order. The budget (950 calls/day) makes parallel runs useless. Subagents only audit. They are read-only and get a fresh context. An audit **blocks** the next group until its report is saved and processed.

Groups, arch IDs, parents, order and expected values: [`brief.md#groups`](brief.md#groups) and [`brief.md#expected-values-stop-triggers`](brief.md#expected-values-stop-triggers). Do not copy them here.

## Agent graph
```
for group in G1..G9 (brief.md#groups):
  1. canary      executor   1 question (3d86fd0a) per arch, real; save writer.jsonl
  2. invariants  script     scripts/check_gate.py --group Gx --canary   (hard fail)
  3. full run    executor   debug8 on S for every arch in the group
  4. invariants  script     scripts/check_gate.py --group Gx            (hard fail)
  5. audit       audit-experiment-results   once per group  (BLOCKING)
  6. trajectory  audit-trajectory           once per group  (CONTINUE / ADJUST / STEP BACK)
  7. verdicts    executor   CONFIRMED / REFUTED per issue in fix_plan.md
  8. log         executor   EXPERIMENTS.md rows for this group only
after G9: final audit-experiment-results across all groups, then close
```

Rules:
- The next group starts only when `audits/<date>-audit-experiment-results-<Gx>.md` exists and every blocking issue in it has a verdict in `fix_plan.md`.
- A failed invariant stops the group. Fix, record in `fix_plan.md`, rerun only the failing archs.
- STEP BACK from `audit-trajectory` stops the stage and goes to the human.
- The human is called only on: a REFUTED blocking issue, a stop trigger from the brief, a SPEC-CHANGE, or STEP BACK.
- Gate 0 (fake run of all 46, 0 real calls, `check_gate.py --fake`) runs once before G1.

## Invariants (`scripts/check_gate.py`, HANDOFF T32)
Per arch, on the pinned run. Output: `results/lme/_gate/<group>-<UTC stamp>.json` plus a text table on stdout. Exit ≠ 0 on any failure.
1. `status == success`, manifest present, `setting == s` (A02: `oracle`).
2. Every row: `reader_model` and `judge_model` equal `configs/base.yaml`; `fallback_used` false.
3. Answer vector (answer + judge label, 8 questions) ≠ parent's (from `parent:` in the arch YAML), unless the arch is `placeholder`.
4. For F-RETRIEVE: `retrieved_item_ids` non-empty on ≥ 7/8; `retrieval_empty` flag never set.
5. Abstain rate on non-`_abs` items < 100%.
6. Writer archs: `writer_items > 0` per question; `writer_parse_fail / writer_calls ≤ 0.1`; `finish_reason == "length"` count = 0.
7. `real_calls` within 0.5×–1.5× of `estimated_calls` on a cold cache; `cache_hits.write == 0` on the first run after a cache version bump.
8. Query archs: non-null query plan on ≥ 6/8.
9. Manifest lists `proxies` for archs that use a stand-in.

## Run selection (no ambiguity)
- The pin file `results/lme/gate_s02.json` maps arch → run id. The executor writes it after step 4. All tools and agents read only pinned runs.
- Until the pin exists (T34), "latest real run" means: the newest folder under `results/lme/<arch>/` whose `manifest.json` has `mode == "real"`, `status == "success"`, `setting == "s"` (A02: oracle), and `git_sha` equal to the stage's current fix commit. Ignore folders without a manifest (e.g. `A42/20261028_223049`).

## Subagents

### audit-experiment-results
- **Trigger:** once per group, after step 4 passes. Once more after G9 across all groups (scope: all). Not per arch, not per run.
- **Decision it feeds:** "may the executor log this group and start the next one?"
- **Inventory:**
  - Stage files: `spec/stages/s02-debug-gate-s/brief.md` (read first), `plan.md`, `fix_plan.md` (read last), this file.
  - Project: `spec/PROJECT.md`, `spec/ARCHITECTURE.md`, `spec/EXPERIMENTS.md` (read last).
  - Decision: `context/v1/DECISION-001-dataset-settings.md`.
  - Theory: `context/v1/spec.html` (ladder, predictions per arch), `context/v1/METHODS.md` (method cards, rules R1–R6).
  - Known issues: `context/v1/HANDOFF-technical-issues-stage2.md` (T01–T37; check which are claimed fixed and whether the data agrees).
  - Configs: `configs/base.yaml`; `configs/archs/<arch>.yaml` for each arch in the group and each parent.
  - Set: `sets/debug8.json`. Data: `data/longmemeval_s_cleaned.json`, `data/longmemeval_oracle.json` (gitignored; sha256 in manifests).
  - Runs: pin file `results/lme/gate_s02.json`; per run folder `results/lme/<arch>/<run_id>/`:
    - `manifest.json`: `status, mode, setting, git_sha, data_sha256, cache_key_prefix, estimated_calls, real_calls, reader_model, judge_model, prompt_versions, judge_prompt, proxies, cache_hits`;
    - `metrics.json`: `n, n_scored, n_correct, accuracy, n_abstained, n_errors, recall_mean_non_abs, by_ability, writer_*`;
    - `predictions.jsonl`: `question_id, question_type, gold, answer, reader_raw, judge_label, judge_raw, judge_model, reader_model, abstained, confidence, retrieved_item_ids, retrieved_session_ids, recall_at_k, error`;
    - `writer.jsonl` and `items/<qid>.jsonl` (added by T04); `query.jsonl` (T09);
    - `prompts.md`, `config.yaml` (resolved config).
  - Invariant output: `results/lme/_gate/<group>-*.json`.
  - Cache: `cache/llm/s/v2/{write,query}/` (count files; cache hits in manifests).
  - Budget: `cache/budget_day.json`.
  - Derived: `analysis/leaderboard.csv`, `analysis/story/index.html` (read last, never as evidence).
- **Check against:**
  - Expected values for the group: `brief.md#expected-values-stop-triggers`.
  - The parent of each arch (`parent:` in YAML) and closed book A04: answer vectors and retrieved ids.
  - BM25 bar: ≥1 evidence in top 5 for 97.2%, all evidence for 83% (brief, field guide).
  - Doubtful gold: `370a8ff4` (inconsistent), `0a995998` (ambiguous); judge lenient on ≈2 items. Do not count misses on those two as method evidence.
  - PROXY list: dense = `_hash_embed` (`lme/retrieve.py:21`), rerank = `overlap_rerank` (`lme/retrieve.py:124`), graph/PPR = token overlap without walk (`lme/pipeline.py:66-78`). Any of these reported unlabelled is blocking.
  - Known failure signatures from the HANDOFF: empty `retrieved_item_ids` (T01–T03), `s000..s004` retrieved (T05), RRF confidence ≈ 0.0328 (T11), all G-SC confidences 1.0 (T12), `real_calls=0` with judged rows (T16).
- **Rules / overrides:** read raw artifacts before any summary. Reconcile counts (rows = n, calls vs estimate). Try to falsify "the component ran". Small n blocks ranking claims but not validity claims.
- **Connections:** final message → executor saves verbatim to `audits/<YYYY-MM-DD>-audit-experiment-results-<Gx>.md` → executor writes CONFIRMED / REFUTED in `fix_plan.md` → REFUTED blocking → human.
- **Why:** last time 14 archs equalled closed book and 9 equalled A07, and all were logged as results. A fresh reader of raw files catches this; the executor did not.

### audit-trajectory
- **Trigger:** once per group, after the experiment audit is processed. Also at once when a stop trigger fires, or when one day's budget is spent with the group unfinished.
- **Decision it feeds:** "continue with the next group as planned, adjust, or step back?"
- **Inventory:**
  - All the run folders of the stage so far (pinned and superseded), ordered by time; `results/lme/_gate/*.json`.
  - `cache/budget_day.json`; `real_calls`, `estimated_calls`, `cache_hits` from manifests; remaining groups' estimates from `brief.md#groups`.
  - `cache/llm/s/v2/` file counts by role.
  - `git log` since the plan freeze commit (`plan.md`).
  - `fix_plan.md` (read last, as facts about deviations).
  - Known issues: `context/v1/HANDOFF-technical-issues-stage2.md`.
- **Check against:** group estimates in the brief; the 950/day cap; reruns per arch (more than 2 reruns of one arch = signal); open T-IDs that the next group depends on (e.g. G7–G9 need T01–T04, T30).
- **Rules / overrides:** CONTINUE is a valid answer. If you recommend a change, give 2–3 alternatives with cost in calls.
- **Connections:** final message → executor saves to `audits/<YYYY-MM-DD>-audit-trajectory-<Gx>.md` → executor follows or records why not in `fix_plan.md`.
- **Why:** 46 archs over 4+ budget days. The executor does not notice waste, cache replay or a broken family while it is busy running.

## Handoff template
```
Agent: audit-experiment-results | audit-trajectory
Stage: spec/stages/s02-debug-gate-s/
Inventory: orchestration.md#audit-experiment-results | orchestration.md#audit-trajectory
Group: G<n> (brief.md#groups) | all
Decision it feeds: <one line>
Snapshot: commit <sha>; pin file results/lme/gate_s02.json; invariant output <path>
```
Give pointers only. Do not paste conclusions or summaries.

## Mechanics (how Cursor subagents really work)
Source: `context/v1/cursor-cloud-subagents-specdrift.md` §2.
- A subagent starts clean. It sees only the handoff message. So the handoff must name the stage path and the inventory section.
- `readonly: true` means no edits. The auditor returns the full report as its final message. The executor saves it **verbatim** to `audits/`. The executor makes no edits to the report. It adds a line `sha256: <hash of the message>` at the top.
- Agent files must be flat: `.cursor/agents/audit-base.md`, `.cursor/agents/audit-experiment-results.md`, `.cursor/agents/audit-trajectory.md`. Move them out of `.cursor/agents/audit/`.
- Extensions say "Follow `.cursor/agents/audit-base.md`" with the repo-root path, not `./audit-base.md`.
- Drop `.cursor/agents/goal-reviewer.mdc`. It is in rule format (`.mdc`, `alwaysApply`) and duplicates `audit-base`.
- Model: `model: inherit` by default. If the plan allows a model choice (Max Mode), pin a different model for `audit-experiment-results`. On legacy request-based plans without Max Mode, subagents run on Composer regardless of `model` (specdrift doc §2, "Legacy-plan quirk"). Then record "auditor model = Composer" in each saved report.
- Several Task calls in one message run in parallel. Here this is not used: one audit per group.
- Before the first use: run a planted-bug test. Give `audit-experiment-results` the current (unfixed) G7 runs, e.g. A15 `20261028_225415`. It must report empty facts as BLOCKING, with evidence. If not, fix the agent prompt first.

## Audits folder
`spec/stages/s02-debug-gate-s/audits/`. Names: `<YYYY-MM-DD>-<agent>-<Gx>.md`, final audit `<YYYY-MM-DD>-audit-experiment-results-all.md`, planted test `<YYYY-MM-DD>-planted-bug-test.md`.
