sha256: 530c9b898d07bc866c25a3a5120b7c34c87fcd0d9018a7136abe76709a1690da
# audit-experiment-results audit - s04-advanced - 2026-10-30

Snapshot: commit HEAD `705bc385d4eb9e48232dfee97603f8f1d116a046` on `cursor/s04-phase1-d1-evrec-823a` (after `36818914` EVREC table commit; proxy run manifests record `git_sha=dc5849ef…`, `git_dirty=true`); runs `A05/20261030_211838`, `A06/20261030_211843`, `A07/20261030_211847`, `A08/20261030_211852`, `A47/20261030_211856`, `A72/20261030_211900`, `A48/20261030_211903`, `A49/20261030_211923`, `A50/20261030_211926`, `A51/20261030_211930`, `A22/20261030_211953`; key artifacts `results/lme/_evrec/table.md` + per-arch `results/lme/_evrec/A*.json`, matching `predictions.jsonl` / `metrics.json` / `manifest.json` under those run dirs. Auditor model: inherit (this run). Handoff conclusions disregarded; inventory + brief + raw artifacts first.

Purpose: Can these phase-1 results be trusted as evidence for the D1 + P-PROXY stop (fidelity, leaks, proxy sanity) before human review? | Decision it feeds: before the D1 + proxy human review (phase 1 end)

## Verdict
**TRUSTWORTHY WITH CAVEATS** — the EVREC screen numbers are recomputable from complete proxy outputs, stand-in labels and A72-as-new-baseline are honest, and R1 looks held on the method path; several MAJOR gaps (manifest package/model versions, report claim-gate for EVREC, BM25≠bm25s, metrics still named `accuracy`, premature EXPERIMENTS row) must be fixed before treating phase 1 as closed or scaling.

n per arm: debug8 **in=8 / out=8 / excluded=0** for every compared arch above; headline deltas are EVREC hit-rate only (not accuracy), e.g. A47 **1.000** vs A06 **0.500** (+0.50), A72 **0.875** vs A07 **0.750** (+0.125), A48–A51 **0.875**, A22 **0.375** EVREC-degraded; n=8 so uncertainty dominates any ranking claim (binomial SE ≈ √(p(1−p)/8) ≈ 0.12–0.18). PROXY stand-in components: labelled on A06/A07/A08 (`dense=hash256`, A08 also `rerank=overlap`); **none** on A47/A72/A48–A51/A22. Mode-level PROXY: all phase-1 scores are **EVREC / EVREC-degraded** (0 real API calls).

Blocking, in order of impact:
None.

## Issues

### #1 Package and model ids not logged in manifests (A4) - MAJOR
**What's wrong.** Acceptance A4 and plan task 1.1 require package/model versions pinned and logged in the manifest. Proxy manifests only store backend name strings (`dense_backend`, `rerank_backend`). There is no `fastembed` / `bm25s` / `spacy` / `networkx` version, no `BAAI/bge-small-en-v1.5` or MiniLM model id field, and `pyproject.toml` pins ranges (`fastembed>=0.4`, `bm25s>=0.2`) not exact versions.
**Evidence.** `results/lme/A47/20261030_211856/manifest.json` keys end at `dense_backend: "fastembed"`, `rerank_backend: "overlap"` with no package/version map. Same pattern on A72/A48–A51. `lme/runner.py` manifest builder (~560–598) writes those two fields only. Model ids exist in code (`lme/emb.py` `DENSE_MODEL = "BAAI/bge-small-en-v1.5"`, `CrossEncoderReranker.model_id = "Xenova/ms-marco-MiniLM-L-6-v2"`) but are not copied into the run artifact. `cache/` is gitignored, so this audit tree has no on-disk emb/model cache to cross-check.
**Why it matters for the goal.** Vision/A4: “real as named” with packages logged so a later agent can reproduce vectors. Without versions, the human review cannot pin what ran.
**How it arises.** Manifest schema was extended for backends/tags but not for dependency/model provenance.
**Confidence.** High.
**How to verify or refute.** `jq 'keys' results/lme/A47/20261030_211856/manifest.json` — if `package_versions` / `dense_model_id` appear with concrete pins, refute. Else confirm.
**Fix direction.** On every real/proxy run, write resolved versions (`importlib.metadata.version`) plus `embedder.model_id` / `reranker.model_id` into `manifest.json`; pin exact versions in `pyproject.toml` for the stage.

### #2 Report claim gate still admits `mode=proxy` / EVREC rows - MAJOR
**What's wrong.** A2: EVREC must never appear in a claim/accuracy table. `analysis/report.py::_claim_ok` only excludes `mode=="fake"` and oracle *setting*; it does **not** check `mode=="proxy"` or `source_tag` in `{EVREC, EVREC-degraded}`. Plan’s `tests/test_tags.py` is absent. The phase-1 `table.md` is correctly labelled, but the HTML report builder would treat these runs as claimable accuracy if pointed at these folders.
**Evidence.** ```80:86:analysis/report.py
def _claim_ok(manifest: dict) -> bool:
 """Eligible for sections 1–8. Fake and oracle-setting are not."""
 if manifest.get("mode") == "fake":
 return False
 if _is_oracle_proxy(manifest):
 return False
 return True
```
`rg 'source_tag|mode.*proxy' analysis/report.py` → no matches. Glob `tests/test_tags*` → 0 files. Orchestration planted-bug #2 (“EVREC row in accuracy table → BLOCKING”) is still unchecked (`fix_plan.md` open item).
**Why it matters for the goal.** Intent: “technically passing but still wrong if an EVREC number appears as a claim.” Latent harness hole before human stop.
**How it arises.** Claim filter predates P-PROXY; EVREC tags were added to runner/metrics but not wired into `_claim_ok`.
**Confidence.** High that the hole exists; medium that it has not yet produced a bad HTML table for these runs (no s04 report HTML in inventory).
**How to verify or refute.** Point `build_report` at `A47/20261030_211856` and inspect `claim_ok` / accuracy table. If `claim_ok` is false for `source_tag=EVREC`, refute. Else confirm.
**Fix direction.** `_claim_ok`: reject `mode=="proxy"` and any `source_tag` starting with `EVREC`/`ORACLE`; add `test_tags.py`; run planted-bug test.

### #3 Hybrid still uses in-repo BM25 while claiming bm25s - MAJOR
**What's wrong.** METHODS-v0.2 C-HYBRID / A72 prediction text say `bm25s + bge-small`. Sparse retrieval is still the hand-rolled Okapi in `lme/retrieve.py::ItemIndex.bm25`. `bm25s` is a dependency but unused on the retrieve path. Documented in `fix_plan.md` Deviations, but the run prediction still says “bm25s”.
**Evidence.** `rg 'bm25s' lme/retrieve.py` → only the module docstring mention of BM25 generally; implementation is local Okapi (`k1=1.2`, `b=0.75`). A72 saved config prediction: “Real hybrid (bm25s + bge-small, RRF k=60)…”. `fix_plan.md` line: “BM25 path still uses the in-repo Okapi scorer… not the `bm25s` package”.
**Why it matters for the goal.** Must-have #3 / A4: D1 real replacements match METHODS cards. Dense/rerank are fastembed; the sparse half of “real hybrid” is not the named package. Human review would over-approve card fidelity if this stays quiet.
**How it arises.** Dense/rerank landed; BM25 swap deferred.
**Confidence.** High.
**How to verify or refute.** `rg -n 'import bm25s|bm25s\\.' lme/` — if retrieve path imports and uses bm25s, refute. Else confirm.
**Fix direction.** Either implement bm25s per the card before calling A72 “METHODS-complete”, or change prediction/table notes to “in-repo Okapi + fastembed” and keep the deviation explicit in every EVREC row.

### #4 `metrics.json` still exposes EVREC as `accuracy` - MAJOR
**What's wrong.** Proxy runs write both `accuracy` and `evidence_recall` with the same value. The EVREC table is careful; raw metrics are not. Easy to cite “accuracy 1.0” from A47 when it is evidence-in-context only (A11/A2).
**Evidence.** `results/lme/A47/…/metrics.json`: `"accuracy": 1.0`, `"evidence_recall": 1.0`, `"source_tag": "EVREC"`. Same dual fields on A72/A48–A51/A22. `table.md` footer: “EVREC = evidence recall at context (not accuracy).”
**Why it matters for the goal.** Brief contrast pair: “Proxy hit rate in the accuracy column” is exactly the bad outcome.
**How it arises.** Shared scorer path reuses accuracy fields; EVREC was added as an extra key without suppressing accuracy for proxy mode.
**Confidence.** High.
**How to verify or refute.** For proxy mode, check whether `accuracy` is null/absent when `source_tag` is EVREC*. If yes, refute. Else confirm.
**Fix direction.** In proxy mode set `accuracy`/`accuracy_*` to null (or omit) and keep only `evidence_recall`; lint EXPERIMENTS/report against `accuracy` when `source_tag` is EVREC.

### #5 EXPERIMENTS ledger row written before audit TRUSTWORTHY - MAJOR
**What's wrong.** Orchestration: EXPERIMENTS rows only after TRUSTWORTHY. `spec/EXPERIMENTS.md` already has `s04-phase1-evrec-screen` (“phase-1 audit pending”), committed in `cac5205b` before this audit.
**Evidence.** EXPERIMENTS row dated 2026-10-31 citing `results/lme/_evrec/table.md`. Git log: that commit sits between EVREC screen commit `36818914` and HEAD.
**Why it matters for the goal.** Ledger is supposed to be audited evidence; a pre-audit row trains readers to treat the screen as logged.
**How it arises.** Executor logged the screen early.
**Confidence.** High (process); numbers themselves still match.
**How to verify or refute.** If orchestration was amended to allow “Screen only / pending audit” rows, refute. Else confirm and mark/correct the row after verdict.
**Fix direction.** Correction row or hold the existing row as non-claim pending this audit’s CONFIRMED/REFUTED cycle; do not add Keep/Winner language.

### #6 A22 EVREC is FakeLLM-first-session ranking, not a fair graph-walk screen - MAJOR (comparison only)
**What's wrong.** A22 is correctly tagged `EVREC-degraded`, but under FakeLLM `B-EXTRACT` the store is `"Fake fact for sNNN."` with no entities. Graph overlap scores collapse; ranked sessions are history order `s000…s009`. EVREC 0.375 is not evidence about the walk. Table note helps; still easy to misread as “graph hurts.”
**Evidence.** `items/3d86fd0a.store.jsonl`: `{"value": "Fake fact for s000.", ...}`. Predictions: `retrieved_session_ids` = first 10 history sessions; `retrieved_item_ids` = `s000#f0`…`s009#f0`. `manifest.source_tag = "EVREC-degraded"`. `fix_plan.md`: “A22 EVREC-degraded under FakeLLM extracts — … not comparable.” Unit test `test_graph_walk_adds_neighbour` only covers synthetic entities, not this debug8 proxy run.
**Why it matters for the goal.** Phase-1 scope includes A22 graph_walk. Degraded tag is right; using 0.375 in any ranking vs A72 would be unfair (failure mode #13).
**How it arises.** Proxy without write-cache replay → FakeLLM extracts → empty entities → zero-score stable sort by id.
**Confidence.** High.
**How to verify or refute.** Replay A22 proxy with real extract cache or spacy `entity_source`; if ranked ids leave chronological prefix and EVREC moves, the degraded caveat is confirmed as the cause.
**Fix direction.** Keep A22 out of phase-1 ranking; require replay/real extracts before any graph EVREC comparison; optionally force `EVREC-degraded` rows into a separate table section.

### #7 `mean_recall_at_k` in `_evrec/*.json` averages ABS zeros - MINOR
**What's wrong.** `_evrec` `mean_recall_at_k` is the mean of all 8 `recall_at_k` values including ABS (often 0). `metrics.recall_mean_non_abs` excludes ABS. Example: A22 JSON 0.25 vs metrics 0.2857…; A48 JSON 0.75 vs metrics ~0.857. Table does not define which mean.
**Evidence.** A47 recalls seven 1.0 + ABS 0.0 → JSON 0.875; metrics `recall_mean_non_abs: 1.0`. A22: two hits / eight → 0.25.
**Why it matters for the goal.** Secondary metric can look worse than the non-ABS story without a footnote.
**Confidence.** High.
**How to verify or refute.** Recompute both means from `predictions.jsonl`; if JSON matches non-ABS, refute.
**Fix direction.** Document “all-n including ABS” or switch the table to `recall_mean_non_abs`.

### #8 Manifest `dense_backend`/`rerank_backend` defaults on arches that do not use them - MINOR
**What's wrong.** Runner defaults missing keys to `hash256` / `overlap`. A22 (C-GRAPH) and A05 (BM25) show `dense_backend: "hash256"` even when dense is unused; A47/A72 show `rerank_backend: "overlap"` without running E-RERANK. Proxies list is empty (correct), but the fields look like stand-ins.
**Evidence.** A22 manifest: `proxies: []`, `dense_backend: "hash256"`. A47: `rerank_backend: "overlap"` with `rank: E-TOPK`.
**Why it matters for the goal.** A4 stand-in hygiene is about `proxies`, which is clean; noisy fields still confuse review.
**Confidence.** High.
**How to verify or refute.** Log backends only when the corresponding store/rank is active.
**Fix direction.** Conditional manifest fields (or `null` when unused).

### #9 Leak AST scan omits `pipeline.py` - NOTE
**What's wrong.** `tests/test_no_leaks.py` scans retrieve/emb/write/query/units, not `pipeline.py`. Pipeline does `del gold` and has no gold-field attribute reads; risk is residual coverage, not a found leak.
**Evidence.** SCAN list in `tests/test_no_leaks.py`; `rg 'answer_session_ids|question_type|has_answer' lme/pipeline.py` → no matches; `del gold # T31` at `run_pipeline`.
**Why it matters for the goal.** A1 must stay true as graph/routing code grows in pipeline.
**Confidence.** High that current pipeline is clean; medium that the test gap matters later.
**How to verify or refute.** Add `pipeline.py` (and `runner` method-path helpers if any) to the AST scan; expect still green.
**Fix direction.** Extend SCAN; keep gold reads only in runner metrics / data loaders.

## What I could not check
- **Live emb/model cache contents** — `cache/` gitignored; empty in this workspace. Risk: cannot hash-verify fastembed vectors for these runs. Mitigate by logging model id + package versions (#1) and optionally emb-cache hit counts.
- **Rendered s04 report HTML** — not in inventory. Risk: claim-gate hole (#2) may already have been exercised elsewhere. Check by building the report.
- **Planted-bug auditor test** — deferred in `fix_plan.md`. Risk: auditor false negatives. Run before trusting later rounds.
- **Pytest re-execution** — ask/readonly; handoff claims 64 passed. Risk: low if tree matches the green commit.
- **A5 oracle/closed-book on the real debug8 set** — covered by unit fixture in `test_proxy_mode.py`, not re-run here as a full debug8 oracle arch.

## Ambiguities and questions
1. **Is Okapi-BM25 + fastembed enough for Dmitry to approve “D1 hybrid real”?** Reading A: card requires bm25s → treat #3 as must-fix before phase 2. Reading B: documented deviation acceptable for this stop if dense/rerank are real → MAJOR only. **Who decides:** human at the D1 stop.
2. **May EXPERIMENTS carry “Screen only / audit pending” rows?** If yes, #5 is NOTE. If orchestration is strict, #5 stays MAJOR. **Who decides:** executor + human via `fix_plan.md`.

## Outside the inventory
- Extra older run folders under the same arches (e.g. A47 `20261030_211640`/`211728` fake; earlier proxy attempts). Audited the `_evrec/*.json` `dir` pointers only; extras look like prior fake/proxy iterations, not conflicting headline numbers.
- `spec/EXPERIMENTS.md` s04 row (process; see #5).
- Many unrelated `results/lme/A*` trees from s02 (git status); out of phase-1 scope.

## What I checked and found clean
- **R1 / gold isolation:** pipeline `del gold`; method modules in AST leak test have no gold fields; EVREC hit uses `gold.answer_session_ids` only in `lme/runner.py` proxy metrics path (X2).
- **Stand-in labels (`proxies_for`):** A47/A72/A48–A51/A22 → `proxies: []`; A06/A07 → `dense=hash256`; A08 → `dense=hash256` + `rerank=overlap`. Matches configs (`dense_backend: fastembed`, A48 `rerank_backend: crossencoder`, A22 `graph_walk: true`).
- **EVREC not presented as accuracy in the screen table:** `table.md` column is EVREC; footer forbids accuracy-column use.
- **A72 is a new baseline, not a rename of A07:** separate `configs/archs/A72.yaml`, `parent: A07`, A07 still default hash256 hybrid; `configs/base.yaml` `report.baseline: A72`; SPEC-CHANGE 2 approved in `fix_plan.md`.
- **A51 / A22 tagged EVREC-degraded:** manifests + every prediction `source_tag`; runner degrades on `compact` / non-`B-STOREALL` write (A51 compact, A22 `B-EXTRACT`).
- **Numbers match predictions:** for A47/A72/A48/A51/A22, `evidence_recall` = mean(`judge_label`) over 8/8 rows; `_evrec/*.json` `evrec` matches; e.g. A48 recalls `[1,1,0,1,1,1,0,1]` → mean_recall 0.75 and 7/8 EVREC hits.
- **0 real API calls:** all audited manifests `real_calls: 0`, `http_calls: 0`, role counters zero.
- **Denomination:** n_questions=8, 8 prediction lines, `n_errors: 0` on sampled metrics; no silent drops.
- **A47 vs A06 discrimination:** real dense EVREC 1.0 vs hash256 0.5 on the same split — backends are not identical/ablation-stuck.
- **ABS behaviour check (error-analysis sample):** A47 correctly abstains when abs evidence is out of context; A72/A49/A50/A51 pull `answer_f5b33470_abs` into context → abstention_error — explains 1.0 vs 0.875 without implying hybrid is “worse” on non-ABS (non-ABS perfect on those arms).

---

**Verdict:** TRUSTWORTHY WITH CAVEATS 
**Blocking:** None. 
**Report path (for executor to save verbatim):** `spec/stages/s04-advanced/audits/2026-10-30-audit-experiment-results-r1.md`
