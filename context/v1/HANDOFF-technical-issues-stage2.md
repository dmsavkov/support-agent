# HANDOFF — technical issues in the LongMemEval harness (debug8 / S gate)

Audience: Cursor coding agent. Scope: code, configs, data, results, metrics, cache, artifacts, gold labels. Process redesign (subagents, orchestration) is out of scope here.

Snapshot reviewed: repo copy of 2026-10-29, results `results/lme/A01..A46` (latest real runs at git `761e3c2` / `992cc7e`). No code was fixed since the sanity report. Only folders were reorganised.

Rules for you while you work:
- Make no OpenRouter calls until section 6 says so.
- Do not run anything that reads `cache/llm/**/write` until T03 is done.
- Prove each fix with the acceptance check. Do not claim "done" because a file exists.

---

## 0. Conclusion first

The gate result on debug8/S is **not valid**. Three defects decide most of the table:

1. The writer path is broken (T01–T04). 14 archs give **byte-identical answers to closed book A04** (1/8, the abstention item only).
2. Many ablations do **nothing** (T06–T10). Their outputs equal the parent's outputs.
3. Score-based abstention can never pass its threshold (T11). A41 abstains 8/8.

The ledger rows in `spec/EXPERIMENTS.md` record these bugs as results (T25).

### Summary table

| ID | Title | Severity | Confidence | Status |
|---|---|---|---|---|
| T01 | Writer inherits reader model and `max_tokens=600` | blocker | confirmed | open |
| T02 | Writer parse failures dropped silently | blocker | confirmed | open |
| T03 | Write/query cache stores failed or truncated outputs forever | blocker | confirmed | open |
| T04 | Writer raw outputs not saved | blocker | confirmed | open |
| T05 | Silent positional fallback when retrieval selects nothing | major | confirmed | open |
| T06 | A09 config identical to A07 | major | confirmed | open |
| T07 | A36 `recite: true` is already the default | major | confirmed | open |
| T08 | A24 C-TREE is plain dense top-k (= A06) | major | confirmed | open |
| T09 | A28 D-TIME has no effect on retrieval (= A07) | major | confirmed (effect), likely (cause) | open |
| T10 | A14 fact keys have no effect (= A11) | major | confirmed | open |
| T11 | A41 RRF confidence can never reach 0.05 | blocker | confirmed | open |
| T12 | G-SC samples share `seed=0`, so self-consistency is degenerate | major | likely | open |
| T13 | Stand-ins unlabelled: hash embedding, overlap rerank, graph without walk | major | confirmed | open |
| T14 | Hash "dense" embedding hurts hybrid retrieval | major | confirmed | open |
| T15 | Reader abstains even with all evidence in context | major | confirmed | open |
| T16 | `real_calls=0` runs with live-looking reader/judge output | major | unknown | open |
| T17 | Call estimator is wrong by up to 3.3× | major | confirmed | open |
| T18 | Paid fallback on 429 can change the model silently | major | confirmed | open |
| T19 | Cache key lacks prompt version and finish reason | major | confirmed | open |
| T20 | Errors excluded from the accuracy denominator | major | confirmed | open |
| T21 | Recall metric trivially 1.0 for F-FULL and 0.0 for F-NONE | minor | confirmed | open |
| T22 | A02 judge mismatch (paid vs free) and no setting field | minor | confirmed | open |
| T23 | Leaderboard mixes fake, failed and real rows | minor | confirmed | open |
| T24 | Orphan run folder A42/20261028_223049 | minor | confirmed | open |
| T25 | EXPERIMENTS.md rows log bugs as results; audits/ empty | major | confirmed | open |
| T26 | Gold labels: 370a8ff4 inconsistent, 0a995998 ambiguous | major | confirmed | open |
| T27 | debug8 saturated; 1/8 differences are noise | minor | confirmed | open |
| T28 | Raw `answer_*` session ids stored in predictions | minor | confirmed | open |
| T29 | `context_session_ids` field is the full history, not reader context | oddity | confirmed | open |
| T30 | CRUD and reflect see only the first 40 items | major | confirmed | open |
| T31 | Gold session ids passed into the writer entry point | minor | confirmed (pass), unknown (use) | open |
| T32 | No invariant tests; 2 tests skipped | blocker | confirmed | open |
| T33 | A03/A45 setting changed from catalogue without sign-off | minor | confirmed | open |
| T34 | Duplicate real runs per arch; "latest" chosen by timestamp only | minor | confirmed | open |
| T35 | A44 answers the abstention item from "irrelevant" notes | oddity | confirmed | open |
| T36 | Preference question a89d7624 lost by every k=5 hybrid/dense arch | oddity | confirmed | open |
| T37 | Folder leftovers (`project-intelligence/v1`, `.cursor/.cursor`) | minor | confirmed | open |

### Recommended fix order

| Group | Issues | Why this order |
|---|---|---|
| G1 Tests first | T32 | Write the failing invariants before you fix code. |
| G2 LLM / cache | T19, T03, T18, T16, T17 | A bad cache replays every writer bug. Fix the cache before the writer. |
| G3 Writer path | T01, T02, T04, T30, T31 | Main blocker. Depends on G2. |
| G4 Retrieval / ablations | T05, T06, T07, T08, T09, T10, T13, T14 | Each ablation must change something. |
| G5 Abstention / answer | T11, T12, T15, T35 | Depends on G4 scores. |
| G6 Metrics / artifacts | T20, T21, T22, T23, T28, T29, T34 | Make the numbers honest. |
| G7 Data / gold | T26, T27, T36 | Flag, do not edit silently. |
| G8 Housekeeping | T24, T25, T33, T37 | Last. Correct the ledger only after the rerun. |

---

## 1. Writer path

### T01 — Writer inherits reader model and `max_tokens=600`
- Severity: blocker. Confidence: confirmed.
- Affected: all writer archs: A13, A14, A15, A16, A18, A19, A20, A21, A22, A23, A26, A42, A43, A44, A45, A46.
- Evidence:
  - `lme/runner.py:124` passes `write_model=cfg["reader"]["model"]`.
  - `lme/runner.py:125` passes `max_tokens=int(cfg["reader"]["max_tokens"])`.
  - `configs/base.yaml:19` sets `max_tokens: 600`. No `writer:` block exists in `base.yaml`.
  - `lme/pipeline.py:151-158` forwards the same `max_tokens` to `build_items_for_arch`.
  - `lme/pipeline.py:173` caps query planning at `min(max_tokens, 200)`.
  - Results: A15, A16, A18–A23, A26, A43, A46 have `retrieved_item_ids == []` on all 8 questions, recall 0.0, abstain 8/8, accuracy 0.125.
- Why it matters: batch extraction asks for JSON facts over 5 sessions (`batch_n: 5`). 600 tokens cuts the JSON mid-object. The parser returns `None` (T02). The store stays empty. The reader sees no memory and abstains.
- Reproduce without API: write a unit test. Feed `batch_extract_facts` a fake LLM that returns a JSON string cut at 600 tokens. Assert that the function raises or reports a failure. Today it returns `[]`.
- Fix:
  - Add to `configs/base.yaml`: `writer: {model: <id>, max_tokens: 4000, fallbacks: []}`.
  - Add `writer` to the config schema in `lme/config.py`. Reject unknown keys as now.
  - In `runner.py:124-125` pass `cfg["writer"]["model"]` and `cfg["writer"]["max_tokens"]`.
  - Give query planning its own `query.max_tokens` (about 400). Do not derive it from the reader.
  - Record `writer_model` and `writer_max_tokens` in `manifest.json`.
- Acceptance: `pytest tests/test_invariants.py::test_writer_uses_writer_config` passes. The test builds a config with reader 600 and writer 4000 and asserts the fake LLM receives 4000 on `role="write"`.
- Depends on: T03 (else the old truncated outputs replay from cache).

### T02 — Writer parse failures dropped silently
- Severity: blocker. Confidence: confirmed.
- Affected: same as T01.
- Evidence: `lme/write.py:62`, `:92`, `:135`, `:171`, `:233` all do `data = _parse_json(result.text) or {}`. `_parse_json` returns `None` on error (`write.py:23-34`). Lines `:95`, `:99`, `:178`, `:184`, `:193`, `:206`, `:242` `continue` past bad entries. Metrics show `n_errors=0` for every writer run.
- Why it matters: a broken writer looks like "the method finds nothing". The run reports success. The ledger then reads it as a weak method (T25).
- Reproduce: unit test with FakeLLM returning `"not json"` on `role="write"`. Assert a counted failure. Today: empty list, no error.
- Fix:
  - Add a `WriteStats` object: `calls`, `parse_ok`, `parse_fail`, `items_out`, `truncated`.
  - Increment `parse_fail` when `_parse_json` returns `None`. Keep `result.text` for T04.
  - Write the stats into `metrics.json` as `writer_parse_fail` and `writer_items`.
  - In `runner.py`, set `status="writer_failed"` when `parse_fail / calls > 0.1` or `items_out == 0`.
- Acceptance: `test_writer_parse_failure_fails_run` passes. A real run with zero items cannot get `status=success`.
- Depends on: T04 (same storage).

### T03 — Write/query cache stores failed or truncated outputs forever
- Severity: blocker. Confidence: confirmed.
- Affected: all writer archs, all query archs (A27, A28, A26, A42–A46), compact.
- Evidence:
  - `lme/llm.py:155` caches `role in {"write","query"}`.
  - `lme/llm.py:166-169` writes any `result.text` to disk, including empty or cut text.
  - Results show the replay: A13 `20261028_224412` has `real_calls=8` vs `estimated_calls=104`. A15–A23 latest runs have `real_calls=16` vs estimate 104–112 (16 = 8 reader + 8 judge, so 0 writer calls).
  - `lme/runner.py:93-97` shrinks the budget "room" when `cache/llm/<setting>/write` exists. So a warm bad cache also hides cost.
- Why it matters: any fix to T01/T02 has no effect while the cache returns the old cut JSON. The rerun will show the same 0.125.
- Reproduce: no API. Count files: `find cache/llm/s/write -name '*.json' | wc -l`. Count entries with text that `_parse_json` fails on: write a 10-line script.
- Fix:
  - Cache only when the call is valid: `finish_reason != "length"`, text non-empty, and for `write` `_parse_json(text) is not None`.
  - Store `finish_reason`, `prompt_version`, `max_tokens`, `created_at` in the cache file.
  - Move the cache root to `cache/llm/<setting>/v2/` so the old entries are never read. Do not delete the old folder; keep it as evidence.
- Acceptance: `test_cache_rejects_truncated` passes (FakeLLM returns `finish_reason="length"`; assert no file written). The script `scripts/cache_audit.py` reports 0 unparseable entries in `v2`.
- Depends on: T19.

### T04 — Writer raw outputs not saved
- Severity: blocker. Confidence: confirmed.
- Affected: all writer archs.
- Evidence: prediction keys are `ability, abstained, answer, confidence, context_session_ids, error, evidence_cited, evidence_ids, gold, judge_label, judge_model, judge_raw, parse_fallback, question, question_date, question_id, question_type, reader_model, reader_raw, recall_at_k, retrieved_item_ids, retrieved_session_ids, setting`. No writer field.
- Why it matters: truncation cannot be proved or refuted from a run folder. Every audit stops at "likely".
- Fix: write `writer.jsonl` per run. One line per writer call: `qid, role, method, model_used, max_tokens, finish_reason, text, parse_ok, n_items, cached`. Also save the final item store per question: `items/<qid>.jsonl`.
- Acceptance: after a fake run, `writer.jsonl` exists for each writer arch and `jq -s 'length'` equals the writer call count in `metrics.json`.
- Depends on: none.

### T30 — CRUD and reflect see only the first 40 items
- Severity: major. Confidence: confirmed.
- Affected: A18, A19, A43, A44 (B-CRUD); A21 (reflect).
- Evidence: `lme/write.py:349-353` passes `all_facts[:40]` to the CRUD step. `lme/write.py:223` reflect uses `sample = items[:40]`.
- Why it matters: S has 38–62 sessions. Facts from later sessions are never compared. UPDATE/DELETE cannot fire on late facts. Knowledge-update questions depend on late facts.
- Fix: retrieve the top 20 existing facts per new fact by BM25 over the store and pass those. Or chunk the store and run CRUD per chunk. Record the chosen strategy in `METHODS.md` as a SPEC-CHANGE line in `fix_plan.md`.
- Acceptance: unit test with 100 fake facts asserts that fact #90 can be the UPDATE target.
- Depends on: T01, T02.

### T31 — Gold session ids passed into the writer entry point
- Severity: minor. Confidence: pass confirmed, use unknown.
- Evidence: `lme/pipeline.py:154` passes `gold.context_session_ids` to `build_items_for_arch` (`write.py:264`). `lme/units.py:23,50,112` use it only as `original` id label [likely].
- Why it matters: rule R1 says methods never see gold. A label leak is harmless only if no prompt or score uses it.
- Fix: map ids in the runner after retrieval, not in the writer. Remove the parameter from `build_items_for_arch`.
- Acceptance: `test_writer_has_no_gold_access`: call the pipeline with a `GoldInstance` whose ids are random. Assert the reader messages are byte-identical.

---

## 2. Retrieval and ablations

Identical answer vectors (answer text + judge label on all 8) in the latest real runs:

| Group | Archs |
|---|---|
| = closed book A04 | A13, A15, A16, A18, A19, A20, A21, A22, A23, A26, A41, A43, A46 |
| = A06 | A24, A40 |
| = A07 | A08, A09, A27, A28, A35, A36, A38, A39 |
| other pairs | A10 = A17, A11 = A14, A25 = A32 |

Identical retrieval (`retrieved_item_ids` equal on all 8): A07 = A09, A28, A35, A36, A38, A39, A40; A06 = A24; A11 = A14.

### T05 — Silent positional fallback when retrieval selects nothing
- Severity: major. Confidence: confirmed.
- Affected: A13 now; any arch whose retriever returns ids not in `by_id`.
- Evidence: `lme/pipeline.py:201-203`: `if not selected and index.items: selected = index.items[:k]`, scores 0.0. A13 latest run retrieves `s000, s001, s002, ...` (the first 5 items) on question 3d86fd0a.
- Why it matters: the run looks like retrieval but it is "take the oldest k". No flag in the output.
- Fix: remove the fallback. Return an empty context and set `row["retrieval_empty"]=True`. Count it in metrics.
- Acceptance: `test_no_positional_fallback`: empty ranked list gives empty context and the flag.

### T06 — A09 config identical to A07
- Severity: major. Confidence: confirmed.
- Evidence: `configs/archs/A09.yaml` methods = A07 methods (`C-HYBRID, E-RRF, k: 5, pool: 50`). Its prediction says "k=5 is the debug default; sweep later".
- Fix: either mark A09 `status: placeholder` and skip it in the gate, or set its sweep value (e.g. `k: 10`). Do not count it as a result.
- Acceptance: invariant `test_ablation_differs_from_parent` (T32) passes for all archs not marked `placeholder`.

### T07 — A36 `recite: true` is already the default
- Severity: major. Confidence: confirmed.
- Evidence: `lme/prompts.py:225` acts only on `recite is False`. A36 sets `recite: true`. Retrieval and reader_raw equal A07.
- Fix: A36 is the ablation, so set `recite: false`.
- Acceptance: the A36 reader prompt (fake run, `prompts.md`) differs from A07.

### T08 — A24 C-TREE is plain dense top-k (= A06)
- Severity: major. Confidence: confirmed.
- Evidence: `lme/pipeline.py:184-186`: C-TREE calls `retrieve(..., store="C-DENSE", rank="E-TOPK")`. A24 uses `write: B-STOREALL`, so no summaries exist. Retrieval and answers equal A06.
- Fix: implement the RAPTOR-style tree (cluster sessions, summarise with the writer, index leaves + summaries). Or relabel A24 `placeholder`. Do not report it as a tree.
- Acceptance: A24 fake run produces items with `meta.level >= 1`.
- Depends on: T01–T03 (it needs the writer).

### T09 — A28 D-TIME has no effect (= A07)
- Severity: major. Confidence: effect confirmed, cause likely.
- Evidence: A28 retrieval equals A07 on all 8. `lme/query.py:55-66` sets `date_range` only when the JSON parses. `lme/retrieve.py:176` filters only when `any(plan.date_range)`. The query output is capped at 200 tokens (`pipeline.py:173`) and cached (T03).
- Why it matters (likely): the time plan fails to parse or returns nulls. The filter never runs.
- Fix: log the query plan per question (`query.jsonl`). Count `date_range` non-null. Fail the run if D-TIME archs have 0 non-null plans on temporal questions.
- Acceptance: fake run of A28 with a FakeLLM time plan changes `retrieved_item_ids` on 370a8ff4.

### T10 — A14 fact keys have no effect (= A11)
- Severity: major. Confidence: confirmed.
- Evidence: A14 retrieval equals A11. `lme/write.py:378` handles `A-FACTKEY`. With empty extraction (T01/T02) the keys fall back to plain rounds.
- Fix: comes from T01–T03. Add the "items_out == 0" fail rule (T02).
- Acceptance: after the fix, at least 50% of A14 item keys differ from A11 keys (fake run assertion on key text).

### T13 — Stand-ins unlabelled
- Severity: major. Confidence: confirmed.
- Evidence:
  - `lme/retrieve.py:21` `_hash_embed` (hashed bag of words, 256 dims) is the only "dense" model.
  - `lme/retrieve.py:124` `overlap_rerank` is token overlap, not a cross-encoder (A08, A42–A45 "E-RERANK").
  - `lme/pipeline.py:66-78` `_graph_retrieve` is token overlap plus `0.1 * entity overlap` for "PPR". No graph walk.
- Why it matters: rows named "dense", "rerank", "graph/PPR" test something else.
- Fix: add `proxies:` to `manifest.json`, e.g. `["dense=hash256","rerank=overlap","graph=no-walk"]`. The story page and the leaderboard show it. Plan real implementations as a separate stage.
- Acceptance: `test_manifest_lists_proxies` passes for A06, A08, A22.

### T14 — Hash "dense" hurts hybrid retrieval
- Severity: major. Confidence: confirmed.
- Evidence: A05 BM25 = 6/8; A07 hybrid RRF = 5/8; A06 hash-dense = 4/8. On a89d7624 BM25 recall is 1.0. A06/A07 recall is 0.0 and both abstain.
- Fix: until a real embedder exists, mark C-DENSE / C-HYBRID results as proxy (T13). Option: a local small embedder (e.g. `bge-small` on CPU). That is a new dependency; ask the human first.
- Acceptance: on debug8 offline, compute recall@5 for BM25 vs hash vs hybrid with a script. No API is needed. Report the table in the run notes.

---

## 3. Abstention and answering

### T11 — A41 RRF confidence can never reach 0.05
- Severity: blocker. Confidence: confirmed.
- Evidence: `lme/pipeline.py:226-230` sets `confidence = max(scores)`. RRF with k=60 and 2 lists gives at most `2/61 = 0.0328`. Results show confidence `0.03227`, `0.03279`. `configs/archs/A41.yaml:20` threshold is `0.05`. A41 abstains 8/8 although recall is 0.79.
- Fix: normalise the score before the threshold: `conf = top / (2/(60+1))` for RRF. Or use the rank-1 margin `(s1 - s2)/s1`. Then choose the threshold on a dev split, not on debug8.
- Acceptance: `test_rrf_confidence_in_unit_range`: max normalised RRF equals 1.0. A41 fake run abstains on fewer than 8 questions.

### T12 — G-SC samples share `seed=0`
- Severity: major. Confidence: likely.
- Evidence: `lme/llm.py:220` always sends `seed: 0`. `lme/runner.py:134-141` draws 3 samples at `temperature=0.7`. A40 confidence is 1.0 on all rows (3 of 3 votes agree every time).
- Why it matters: if the provider honours the seed, the 3 samples are identical. Self-consistency costs 3× and adds nothing.
- Fix: pass `seed = base_seed + sample_index`. Store all 3 samples in the row (`samples: [...]`).
- Acceptance: unit test asserts 3 distinct seeds are sent for G-SC.

### T15 — Reader abstains with all evidence in context
- Severity: major. Confidence: confirmed.
- Evidence: rows with `abstained=true` and `recall_at_k=1.0` (non-abstention questions): A01 2, A03 1, A05 1, A12 3, A33 1, A34 1, A37 1, A41 5 (and more, one each, in most retrieval archs). A01 (full S history) abstains on 370a8ff4 and 0a995998. A12 (turn unit) has recall 1.0 on all 8 and scores 3/8.
- Why it matters: these are reading failures, not retrieval failures. Some are tied to gold problems (T26).
- Fix: add the error split to metrics: `retrieval_fail` (recall < 1 and wrong), `reading_fail` (recall = 1 and wrong or abstained). Show it per arch.
- Acceptance: `metrics.json` has both counts. Their sum plus `n_correct` equals `n_scored`.

### T35 — A44 answers the abstention item from "irrelevant" notes
- Severity: oddity. Confidence: confirmed.
- Evidence: A44 is the only writer arch that gets f4f1d8a4_abs wrong. Its context is 10 facts from `s054` only, all noted "irrelevant" by Chain-of-Note.
- Fix: none on its own. Recheck after T01–T03.

---

## 4. LLM client, cache, budget

### T16 — `real_calls=0` runs with live-looking output
- Severity: major. Confidence: unknown.
- Evidence: A14 `20261028_223117`, A15 `223135`, A16 `222952` and `223141`, A18 `224536`, A19 `224542`, A20 `222959` and `223146`, A21 `223015` and `223156`, A22 `223023` and `223201`, A23 `223030` and `223206`, A26 `223211`: `mode=real`, `status=success`, `real_calls=0`, 8 judged rows. `lme/llm.py:155` says reader/judge are not cached. `lme/runner.py:260` reads `llm.budget.real_calls`.
- Why it matters: either reader/judge were replayed from somewhere, or the counter is wrong. If the counter is wrong, the daily cap (`budget_day.json`) is wrong too.
- Verify: `git log -p 761e3c2 -- lme/llm.py lme/runner.py`. Check whether reader/judge caching existed at that commit. Compare `reader_raw` across the runs of one arch.
- Fix: count real calls at the HTTP layer (`_create`), not in `Budget`. Write `cache_hits` per role to the manifest.
- Acceptance: `test_real_calls_counts_http_requests` passes with a mock client.

### T17 — Call estimator wrong by up to 3.3×
- Severity: major. Confidence: confirmed.
- Evidence: A43 `20261029_001532` used 400 real calls (`max_calls` hit) vs `estimated_calls=120`. Status `validation_failed`. A13 `20261028_223509` used 80 of 104 and failed. Total real calls in all manifests: 1433.
- Fix: compute the estimate from the actual writer plan: `ceil(n_sessions/batch_n) * n_questions` plus CRUD calls per new fact. Run a fake pass that counts `role="write"` calls and use that count.
- Acceptance: for each writer arch the fake-run write count is within ±10% of the estimate.

### T18 — Paid fallback on 429 can change the model silently
- Severity: major. Confidence: confirmed.
- Evidence: `lme/llm.py:237-239` `_fallbackable` includes `"429"`. `plan.md:23-24` allows `:free` → paid. Today all rows show the free ids (reader `nvidia/nemotron-3.5-super-vl:free`, judge `poolside/laguna-s-2.1:free`) except A02 (T22).
- Fix: remove `"429"` from `_fallbackable`. A per-minute 429 waits (already in `_call`). If a fallback is allowed, set `row["fallback_used"]=True` and fail the gate when any row differs from the configured model.
- Acceptance: `test_429_does_not_fallback` with a mock that raises 429 three times, then succeeds.

### T19 — Cache key lacks prompt version and finish reason
- Severity: major. Confidence: confirmed.
- Evidence: `lme/llm.py:134` hashes `model, role, messages, max_tokens, temperature`. The setting is in the folder path (`runner.py:88`), not in the key. No prompt version, no code version.
- Why it matters: a prompt text change changes the hash, but a parser or post-processing change does not. Old outputs replay under new code.
- Fix: add `prompt_version` and `cache_schema: 2` to the hashed blob. Keep the setting in the path and also in the blob.
- Acceptance: `test_cache_key_changes_with_prompt_version`.

---

## 5. Metrics and artifacts

### T20 — Errors excluded from accuracy
- Severity: major. Confidence: confirmed.
- Evidence: `lme/metrics.py:14` keeps rows with `error is None`. `:33` divides by `len(scored)`. Today `n_errors=0` everywhere, so no number changed yet.
- Fix: report `accuracy_all = n_correct / n` as the headline. Keep `accuracy_scored` as secondary.
- Acceptance: `test_errors_count_as_wrong`.

### T21 — Recall trivially 1.0 for F-FULL and 0.0 for F-NONE
- Severity: minor. Confidence: confirmed.
- Evidence: A01, A03 (F-FULL) recall 1.0 on every question. A04 (closed book) recall 0.0.
- Fix: set `recall_at_k = None` when the context is F-FULL, F-ORACLE or F-NONE. Exclude it from `recall_mean_non_abs`.
- Acceptance: A01 fake run has `recall_mean_non_abs = null`.

### T22 — A02 judge mismatch and no setting field
- Severity: minor. Confidence: confirmed.
- Evidence: A02 latest real `20261028_165357` has `judge_model=poolside/laguna-s-2.1` (paid) in every row and no `setting` in the manifest. The free rejudge (`rejudge_free.json`) gives 0.75. The earlier run `165105` gives 0.625 with the same reader.
- Fix: rerun A02 on oracle with the current runner, 16 calls. Or write `setting: oracle` into a corrected manifest copy and make the story page read `rejudge_free.json` explicitly.
- Acceptance: every latest real manifest has a `setting` key and the judge id equals `configs/base.yaml`.

### T23 — Leaderboard mixes fake, failed and real rows
- Severity: minor. Confidence: confirmed.
- Evidence: `analysis/leaderboard.csv` has 118 rows. It includes fake rows (accuracy 1.0) and `validation_failed` rows. `scripts/build_story.py:66` filters correctly; `analysis/leaderboard.py:37-45` does not.
- Fix: add a `latest_real` column, or write `leaderboard_latest.csv` with one row per arch (latest `mode=real, status=success`).
- Acceptance: `leaderboard_latest.csv` has 46 rows and no `fake` mode.

### T28 — Raw `answer_*` session ids stored in predictions
- Severity: minor. Confidence: confirmed.
- Evidence: A14 row 3d86fd0a `retrieved_session_ids = ["answer_19c24c11", ...]`. The reader sees remapped ids (`s008`), so this is not a leak into the model.
- Why it matters: any future method that reads past predictions (self-improvement loop) sees the answer marker.
- Fix: store remapped ids in predictions. Keep the original ids only in a separate `gold_map.json`.
- Acceptance: `grep -c answer_ results/lme/*/<new>/predictions.jsonl` is 0 outside gold fields.

### T29 — `context_session_ids` is the full history
- Severity: oddity. Confidence: confirmed.
- Evidence: the field is identical (about 48 ids) for every arch, including A04 closed book.
- Fix: rename it to `history_session_ids`. Add `reader_context_ids` with what the reader saw.

### T34 — Duplicate real runs; "latest" by timestamp only
- Severity: minor. Confidence: confirmed.
- Evidence: A14–A23 and A26 have 2–3 real success runs each. A43 has a failed run between two successes. Tools pick the newest folder.
- Fix: add `supersedes: <run_id>` and `reason` to the manifest. Tools must use an explicit pin file `results/lme/gate_s02.json` (arch → run id).
- Acceptance: the story page reads only pinned runs.

### T32 — No invariant tests
- Severity: blocker. Confidence: confirmed.
- Evidence: `tests/` has 14 tests (`test_core.py` 9, `test_runner.py` 4, `test_dashboard.py` 1). Result: 12 passed, 2 skipped (they need `data/`). `spec/ARCHITECTURE.md:11` has the only `[test: ...]` marker and it points at the whole `tests/` folder.
- Fix: add `tests/test_invariants.py` plus `scripts/check_gate.py` that reads pinned runs and fails on:
  1. answer vector equal to the parent arch (unless `placeholder`);
  2. `retrieved_item_ids` empty on more than 1 question for an F-RETRIEVE arch;
  3. abstain rate = 100%;
  4. writer `parse_fail > 10%` or `items == 0`;
  5. used model ≠ configured model on any row;
  6. writer `cache_hits > 0` on the first run after a cache version bump;
  7. `retrieval_empty` flag set (T05).
- Make the 2 skipped tests run on a small committed fixture (3 questions, 5 sessions each).
- Acceptance: `python scripts/check_gate.py` exits non-zero on the current results. It must name A13–A23, A26, A41, A43, A46 (and the identical ablations). This is the planted-bug test.

---

## 6. Data and gold

### T26 — Gold labels: 370a8ff4 inconsistent, 0a995998 ambiguous
- Severity: major. Confidence: confirmed.
- Evidence: field guide (`/workspace/lme-guide/`). 370a8ff4 (temporal): the session dates give about 11.6 weeks; gold says 15. 0a995998 (multi-session): the history supports 3 or 2; gold says 3. A02 oracle gets both wrong. A01 abstains on both.
- Fix: do not edit the gold. Add `sets/label_notes.json` with `{qid: {issue, evidence}}`. Report debug8 accuracy both with and without these 2 qids.
- Acceptance: the story page shows both numbers.

### T27 — debug8 saturated
- Severity: minor. Confidence: confirmed.
- Evidence: the ceiling is 6/8 (A02 free rejudge, A01). The judge is lenient on 2 more items (field guide). One question = 0.125.
- Fix: no ranking on debug8. Use it only for invariants (T32).

### T36 — Preference question lost by k=5 hybrid/dense
- Severity: oddity. Confidence: confirmed.
- Evidence: a89d7624 (single-session-preference): recall 0.0 and abstain in A06, A07 and most k=5 session-unit hybrid archs on S. BM25 (A05) gets it right. A08 (rerank) also has recall 0.0 on it.
- Fix: none alone. Note it in T14 analysis.

---

## 7. Housekeeping

### T24 — Orphan run folder
- Evidence: `results/lme/A42/20261028_223049/` contains only `config.yaml`.
- Fix: the runner must write `manifest.json` with `status: crashed` in a `finally:` block. Move the orphan to `results/_orphans/`.
- Acceptance: every run dir has a manifest (`find results/lme -mindepth 2 -maxdepth 2 -type d ! -exec test -e {}/manifest.json \; -print` prints nothing).

### T25 — EXPERIMENTS.md rows log bugs as results; audits/ empty
- Evidence: `spec/EXPERIMENTS.md` row `stage2-S-debug8` says "fact writers ~0.125 … Promising / mixed". Conclusion line says "weak extractors collapse". `spec/stages/s02-debug-gate-s/audits/` is empty. `spec.mdc:49` requires an audit before a row.
- Fix: append a correction row `stage2-S-debug8-INVALID` that references the old ID and cites T01–T11. Do not delete old rows (the file is append-only).

### T33 — A03/A45 setting changed without sign-off
- Evidence: `fix_plan.md:14-17` "accepted for this stage". A03 catalogue = oracle; A45 catalogue = M.
- Fix: leave as is but mark both rows `spec_change_pending` until the human confirms.

### T37 — Folder leftovers
- Evidence: empty `project-intelligence/v1/`, nested `.cursor/.cursor/`.
- Fix: delete both after the human confirms.

---

## 8. Unknowns to check (no API needed)

| # | Question | How to check |
|---|---|---|
| U1 | Does Cursor discover agents in `.cursor/agents/audit/` (subfolder)? Does `goal-reviewer.mdc` load as an agent? | Open Cursor, type `/audit-` and see the list. If missing, move files flat to `.cursor/agents/*.md`. |
| U2 | Does his plan force subagents onto Composer (legacy request plan without Max Mode)? | Check the Cursor plan page. See `context/v1/cursor-cloud-subagents-specdrift.md:50`. |
| U3 | Does the free Nemotron honour `reasoning: {enabled: False}` (`llm.py:221`)? | After T04, read `finish_reason` and `usage.reasoning_tokens` in `writer.jsonl` from one canary call. |
| U4 | How does CRUD behave past 40 facts (T30)? | Unit test with 100 fake facts. |
| U5 | Is `original_ids` used in any prompt or score (T31)? | `rg original_ids lme/` and follow each use. |
| U6 | Why do 14 real runs show `real_calls=0` (T16)? | `git log -p` on `llm.py`/`runner.py` around `761e3c2`. |
| U7 | Why does D-TIME not change retrieval (T09)? | Read cached query outputs for A28 under `cache/llm/s/query/`. |

---

## 9. Do not do

- Do not add new methods or architectures.
- Do not start `val40`, `confirm150`, `full500` or M.
- Do not reuse `cache/llm/s/write` or `cache/llm/s/query` outputs made before T03. Bump the cache version.
- Do not run any real API call before `pytest` and `scripts/check_gate.py --fake` pass.
- Do not edit gold answers or `sets/*.json`. Add notes beside them (T26).
- Do not delete old run folders or old ledger rows. Supersede them.
- Do not change the judge prompt or the judge model.
- Do not raise `max_calls` to make a run pass. Fix the estimate (T17).
- Do not call a placeholder ablation a result.

---

## 10. Rerun checklist — debug8 / S gate

1. `uv run --with pytest python -m pytest -q`: all pass, 0 skipped.
2. Bump the cache to `v2` (T03). Confirm `cache/llm/s/v2/` is empty.
3. Fake run A01–A46 (`mode=fake`). Expect 0 real calls. Expect `writer.jsonl` for every writer arch.
4. `python scripts/check_gate.py --fake`: exits 0 (placeholder archs are skipped).
5. Canary: 1 question (3d86fd0a), real, one arch per family: A15 (extract), A18 (CRUD), A13 (summary), A22 (graph), A41 (score abstain), A40 (G-SC). Read `writer.jsonl` by hand. Confirm `finish_reason=stop`, items > 0.
6. Real debug8 run of the affected archs (list below). Use the order: retrieval/ablation fixes, then abstention, then writers, then expensive writers (A18, A19, A43, A44).
7. Pin the runs in `results/lme/gate_s02.json`.
8. `python scripts/check_gate.py`: exits 0.
9. Rebuild `leaderboard_latest.csv` and the story page from pinned runs.
10. Append the correction row and the new row to `EXPERIMENTS.md`.

## 11. Budget estimate for the rerun

Source: `estimated_calls` in the latest manifests. The writer estimates are low (A43 needed 400 vs 120; T17). So use 2× for writers until the T17 estimator is fixed.

| Family | Archs | Manifest estimate | Planning figure |
|---|---|---|---|
| Writers | A13, A14, A15, A16, A18, A19, A20, A21, A22, A23, A26, A42, A43, A44, A45, A46 | 1,728 | about 2,500–3,500 (B-CRUD archs A18/A19/A43/A44 can reach 400 each) |
| Retrieval / ablation / abstention | A09, A24, A28, A36, A40, A41, A12 | 136 | about 140 |
| A02 oracle rerun (T22) | A02 | 16 | 16 |
| Canary (step 5) | 6 archs × 1 question | — | about 40–80 |
| **Total** | | **about 1,880** | **about 2,700–3,700** |

At about 950 calls per UTC day this is 3–4 days. Do the non-writer families on day 1. Run the cheap writers next, and the B-CRUD writers last. A full rerun of all 46 archs is 2,256 by the manifest estimate. Do not do it; the non-affected archs only change with T13/T14, which are labels, not reruns.
