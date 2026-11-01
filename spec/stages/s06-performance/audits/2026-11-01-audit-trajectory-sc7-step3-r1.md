sha256: 39da7beb846ce83208984abb0f82c551a88d4746a5d981f37dbe084ab9442714

# audit-trajectory audit - s06-performance - 2026-11-01

Snapshot: commit `ad42e18f58fcb2145b217353ab7869d4188bc31d` (HEAD; post A30 + six-complete summary; A30 run commit `d6a20e3`); runs A72/`20261101_163235`, A47/`20261101_163701`, A62/`20261101_164100`, A64/`20261101_164715`, A63/`20261101_165218`, A30/`20261101_165832`; key artifacts `checks/val40-six-progress.json` (sha256 `82a60d0a…8000`), `checks/val40-six-summary.json` (`500f1051…567e`), `results/lme/_budget/budget_day.json` (`d8254255…de88`, mtime 2026-11-01T17:05:23Z, `{"day":"2026-11-01","count":528}`), `checks/validation/ultra/summary.json` (`473132f9…7316`, `chosen_size: 8`); auditor model `inherit` (fresh read-only subagent).
Purpose: Given everything executed so far in this stage, should the executor continue as is, adjust, or step back? | Decision it feeds: do these six runs support a comparison, or must we stop before logging them as results?

## Verdict
**CONTINUE** — the six val40 arms are a like-for-like set under the frozen SC7 protocol and support being logged as comparison results (**TRUSTWORTHY WITH CAVEATS**: tag A30 as `dense=hash256` PROXY; do not over-rank A63 without noting its parse/infra rate).

All inventory hard checks hold: only the planned six arms ran; every manifest has `batch_read=0` and `batch_judge=8` matching Ultra `chosen_size`; real_calls sum to 310 against the 500 cap (exactly the SC7 batch-8 estimate); accuracy recomputed from `predictions.jsonl` `judge_label` matches metrics and `val40-six-summary.json` on every arm; A15/A16/A13/A59/A61 have no `20261101*` run folders. The caveats affect how results are labelled and interpreted, not whether the comparison is valid to record. Re-check this trajectory after an EXPERIMENTS.md row is written for these six, or before any further real val40 / seventh arm / batch.read change.

Blocking, in order of impact:
None.

## Issues

### #1 A30 val40 ran with dense=hash256 PROXY - MAJOR
**What's wrong.** A30/`20261101_165832` `manifest.proxies` is `["dense=hash256"]` with `dense_backend=hash256`, while A72/A47/A62/A64/A63 all used `dense=fastembed` and `proxies=[]`. A30 also spent 40 query calls (decomposition) on top of 40 reads and 5 judge calls. Logging A30’s 0.725 next to the fastembed arms without a PROXY tag would overclaim a retrieval-comparable ranking.
**Evidence.** `results/lme/A30/20261101_165832/manifest.json`: `proxies=["dense=hash256"]`, `real_calls_by_role={"write":0,"query":40,"read":40,"judge":5}`, `real_calls=85`. Contrast A72 manifest: `proxies=[]`, `dense_backend` fastembed, `real_calls_by_role={"write":0,"query":0,"read":40,"judge":5}`. `configs/archs/A30.yaml` does not set `dense_backend`; `lme/pipeline.py` defaults missing dense to `hash256` and labels `dense=hash256`. ARCHITECTURE: PROXY stand-ins must be listed and EVREC/ORACLE-style stand-ins must not be treated as ordinary accuracy peers.
**Why it matters for the goal.** Decision severity: MAJOR (not BLOCKING) because SC7 explicitly kept A30 for the query-decomposition lever and estimated 85 calls; the comparison of the planned six still holds if A30 is labelled PROXY. It would become BLOCKING only if a winner table ranked A30 against fastembed arms without the tag.
**How it arises.** Early A00–A46 arches inherit the hash256 default; s04 method-card arches set `dense_backend: fastembed`.
**Confidence.** High (manifest + code default). Wrong if A30’s run config somehow used fastembed despite the manifest (it does not).
**How to verify or refute.** `jq '{proxies,dense_backend,dense_model_id,real_calls_by_role}' results/lme/A30/20261101_165832/manifest.json` and the same for A72. If A30 shows fastembed and empty proxies, this issue is wrong.
**Fix direction.** When logging results / EXPERIMENTS.md: mark A30 as PROXY (`dense=hash256`); treat the primary like-for-like band as A72/A47/A62/A64/A63; keep A30 as the decomposition appendix on the same questions and judge.

### #2 A63 has elevated reader parse_fallback / infra_error - MAJOR
**What's wrong.** A63 finished `status=success` at accuracy 0.625 (25/40), but 11/40 predictions have `parse_fallback=true` and failure_class counts are `infra_error:5`, `abstention_error:6`, `evidence_present_wrong:5`, with 17 abstentions. That is far above the peer arms (A62 has 1 parse_fallback; others 0). The low score is a real outcome on this run, but it is a noisy method/infra signal, not a clean “enumerate-count loses by X points” claim.
**Evidence.** `results/lme/A63/20261101_165218/metrics.json`: `n_correct=25`, `accuracy=0.625`, `n_parse_fallback=11`, `n_abstained=17`, `n_errors=0`. Spot-check: qid `06878be2` has `parse_fallback=true`, `failure_class=infra_error`, answer abstention text, while `judge_raw` still contains the ID-mapped line `06878be2 no` matching `judge_label=False`. ABS batch raw on A63 still contains all eight last-batch qids (same 135-char raw pattern as A72/A30).
**Why it matters for the goal.** MAJOR for interpretation: do not crown/eliminate A63 from this single noisy val40 without noting parse/infra. Not BLOCKING for “may we log the six”: labels remain ID-mapped, n=40 complete, batch_judge=8, same item set.
**How it arises.** Reader/aggregate path (`answer: G-AGG` on A63) producing `EVIDENCE: none` / abstention-shaped outputs that the harness flags as parse_fallback/infra, while the batched Ultra judge still grades by item id.
**Confidence.** High that the rates are real; medium on root cause (did not re-run or read harness parse code end-to-end).
**How to verify or refute.** `jq -s '[.[]|select(.parse_fallback==true)]|length' results/lme/A63/20261101_165218/predictions.jsonl` → 11. Compare to A72 → 0. If re-reading shows parse_fallback is only a benign flag that does not affect scoring pathways already reflected in `judge_label`, severity can drop to NOTE; the rate gap vs peers remains.
**Fix direction.** Log A63 with a quality footnote; optional later single-seed re-run only if a decision needs A63 ranked tightly against 0.725–0.75 peers (costs ~45 calls; not required to accept this six-set).

### #3 UTC day soft band overshot while val40 cap held - MINOR
**What's wrong.** SC7/AP5 soft free band for the continuation was ~300–500 calls. `budget_day.json` is `count=528` for `2026-11-01`. The val40-six session itself stayed at spent=310 ≤ 500, and the progress `day_after` chain (218→263→…→528) reconciles as 218+310=528.
**Evidence.** `results/lme/_budget/budget_day.json`: `{"day":"2026-11-01","count":528}`. `checks/val40-six-progress.json`: `spent=310`, `cap=500`, final log `DONE six spent=310`. fix_plan SC7 estimate table sum for batch 8 = 310.
**Why it matters for the goal.** Does not invalidate the six-run comparison (val40 cap is the one named in the inventory). It does mean further real calls today should be treated as past the soft band unless the human/fix_plan extends it.
**How it arises.** Pre-val40 day spend was already 218 before A72 started; finishing the planned six pushed the day file over 500.
**Confidence.** High.
**How to verify or refute.** Confirm `budget_day.json` and that no post-A30 real run exists (`find results/lme -maxdepth 2 -type d -name '20261101_17*'`) — only A30’s folder at 165832 in the 16–17h window of interest.
**Fix direction.** Do not start more real arms today without a fix_plan budget note; logging these six does not require a new spend.

### #4 All six manifests recorded git_dirty=true - MINOR
**What's wrong.** Each run’s `manifest.git_dirty` is true, with `git_sha` advancing per arm commit as runs were committed mid-sweep. Reproducibility of the exact tree at each run is weaker than a clean sha.
**Evidence.** A72 manifest `git_sha=d232f73…` dirty; A30 `git_sha=d6a20e3…` dirty; HEAD now `ad42e18`.
**Why it matters for the goal.** Hygiene only; configs in each run folder still pin `batch` and models.
**How it arises.** Committing each arm’s results while the working tree still had uncommitted checks/progress files.
**Confidence.** High.
**How to verify or refute.** `jq '.git_dirty,.git_sha' results/lme/A72/20261101_163235/manifest.json`.
**Fix direction.** Optional: note dirty in the EXPERIMENTS row; no re-run needed.

### #5 Inherited Ultra size-8 D7 shuffle caveat - NOTE
**What's wrong.** Ultra validation kept `chosen_size=8` with note that size 8 and 4 both failed the named-qid shuffle rule (SC7 D7 / AV5). Val40 correctly used that chosen size; this audit does not re-litigate step 1.
**Evidence.** `checks/validation/ultra/summary.json`: `"chosen_size": 8`, `"chosen_note": "size 8 and 4 both failed named-qid shuffle; keep 8 (78/80=0.975 vs Laguna) as SC7 D7 caveat"`. All six manifests `batch_judge=8`.
**Why it matters for the goal.** Readers of the val40 table should know judge batching sits on a caveat-accepted size, already cleared by step-1 audit.
**How it arises.** SC7 pass rules + D7 decision before val40.
**Confidence.** High.
**How to verify or refute.** `jq '.chosen_size,.chosen_note' spec/stages/s06-performance/checks/validation/ultra/summary.json`.
**Fix direction.** None for step 3; cite D7 when publishing the table.

## What I could not check
- Live OpenRouter logs / whether any HTTP retry double-counted beyond `manifest.http_calls` (no transport logs in inventory; manifests show `http_calls==real_calls` on every arm). Risk: low residual undercount/overcount; check would need cache or gateway logs.
- Semantic correctness of individual answers vs gold (spot-checked structure and labels, not full 240 judgments). Risk: ordinary judge noise on n=40; not a protocol break.
- Whether A63 `parse_fallback` is set in reader parse code vs another path (inferred from fields). Risk: mis-attributed mechanism; rates and ID-mapped labels still verified.
- Full `plan.md` freeze diff vs every SC7 deviation historically (SC7 section states it wins over plan.md; plan.md last touched at `7d92b1c`). Risk: low for this val40-only scope.

## Ambiguities and questions
- **How to present A30 in the comparison table.** Reading A: six-arm table with PROXY footnote on A30 (supports SC7 arm list as written). Reading B: five-arm primary table + A30 appendix (cleaner retrieval comparison). Either is compatible with CONTINUE; executor should pick when writing EXPERIMENTS.md. This audit recommends A with an explicit PROXY column/tag.
- **A63 elimination.** Reading A: 0.625 is a real underperformance on this val40. Reading B: infra/parse rate means “unknown / degraded run.” Logging both the accuracy and the parse_fallback count resolves the ambiguity without a re-run.

## Outside the inventory
- `checks/val40-six-progress.json` and `checks/val40-six-summary.json` are named in the handoff snapshot (progress also implied by orchestration “six run folders”); both match raw manifests when recomputed.
- `results/lme/_budget/session_cap.json` and `approvals.json` exist beside `budget_day.json`; not needed for the six-cap check; `approvals.json` was not relied on (day 528 < harness soft 750).
- `checks/validation/vl/summary.json` exists from step 1 but is out of scope for this val40 judge (Ultra chosen size drives batch_judge).
- No seventh `20261101_16*` run folder under any other arch; only the six listed arms.

## What I checked and found clean
- Arm set exactly A72, A47, A62, A64, A63, A30 in the SC7 cheap-first order; progress log matches.
- No `20261101*` directories under A15, A16, A13, A59, A61.
- Every run: `status=success`, `set=sets/val40.json`, `setting=s`, `mode=real`, `n_questions=40`, `batch_judge=8`, `batch_read=0`, `read_item_cache=false`, judge `nvidia/nemotron-3-ultra-550b-a55b:free`, reader VL free, `fallback_used=false` at manifest and (spot) prediction level.
- `configs/base.yaml` still `batch.read=0`, `batch.judge=8`.
- Question ids: identical 40-set equal to `sets/val40.json`, same order, no duplicates on every arm.
- Judge provenance on all 240 rows: `judge_mode=batched`, `judge_batch_size=8`, positions 0–7 each appear 5 times per arm; last-batch raw contains all eight ABS ids on sampled arms.
- Accuracy recompute: A72 31/40=0.775, A47 30/40=0.75, A62 29/40=0.725, A64 30/40=0.75, A63 25/40=0.625, A30 29/40=0.725 — matches metrics and summary.
- real_calls: 45+45+45+45+45+85=310; roles match estimate (5×⌈40/8⌉ judge calls); under cap 500; headroom rule before A30 (225+85=310≤500) satisfied.
- Answer vectors are not identical across arms (e.g. A72 vs A63 same_answers 24/40), so runs are not a cloned/stale replay of one arm.
- plan.md not edited during the val40 commits; SC7 execution followed the frozen arm list and cap in fix_plan.
