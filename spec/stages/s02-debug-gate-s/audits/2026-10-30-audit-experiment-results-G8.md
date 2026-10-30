sha256: 9c4072229dc63afbe018118766233c75e68bc25ef07d3ef7b1570743e23e6f80
auditor model = Composer (Task inherit)
source: G8 post-fix canary audit-experiment-results (bc-47e2b093-431f-5273-907c-ff0a70e8036d)

# audit-experiment-results audit - s02-debug-gate-s - 2026-10-30

Snapshot: commit `53fc0432a606dde3911628fc1d5c99decca6027d` (B-CRUD per-session; A18/A19 manifests); workspace HEAD `d8b3c06e1818d153cdf039d9078edf5ba51d7cf9`; G8 not in `results/lme/gate_s02.json`; invariant `results/lme/_gate/G8-20261030_161831.json` (sha256 `e4db68ebb2f0fc1e…`); runs A18=`20261030_160736`, A19=`20261030_161253`, A21=`20261030_154406`, A22=`20261030_154419`, A23=`20261030_154425`, A26=`20261030_154433`. Auditor model = Composer (Task inherit). Prior `audits/2026-10-30-audit-experiment-results-G8.md` disregarded as untrustworthy (truncated canaries).

Purpose: Can these results be trusted as evidence for the stage's goal? | Decision it feeds: accept G8 1-qid canary smoke after per-session B-CRUD fix (no debug8 full / no pin / no EXPERIMENTS Keep yet)?

## Verdict
**TRUSTWORTHY WITH CAVEATS** - for the narrow canary-smoke decision, yes: post-fix A18/A19 show `writer_truncated=0` and `finish_reason=length=0`, per-session CRUD ran, and the prior store-clobber failure mode is gone; do not treat n=1 accuracy/attribution as method evidence.

The harness change under test is visible in the raw artifacts. Pre-fix A18=`154126` had `writer_truncated=1` / `finish_reason=length`; mid-fix A18=`160004` cleared truncation but left `writer_items=1` (chunked consolidate clobber); post-fix A18=`160736` has 53 real `crud` calls, `writer_items=61`, `writer_truncated=0`. Non-CRUD G8 canaries (A21/A22/A23/A26) remain on git `714df8a` with empty stores nowhere, truncation 0, and labelled proxies — acceptable for this decision because they do not exercise B-CRUD. Gate `ok=false` is only n=1 abstain/parent noise, matching the runbook. Remaining caveats are A18/A19 dense miss + abstain on the canary qid, A21 reflect still parse-failing into A15 identity, and one stop-with-broken-JSON CRUD row that check_gate does not count as truncation.

Blocking, in order of impact:
None.

## Issues

### #1 A18/A19 canary still abstains with recall 0 despite Sophia fact written - MAJOR
**What's wrong.** On qid `3d86fd0a` ("Where did I meet Sophia?"), A18 and A19 abstain with `recall_at_k=0.0` and answers identical to the closed-book abstain string. The write path did extract and CRUD-ADD the gold fact, so the failure is retrieval/reading over the post-CRUD dense store, not empty/truncated writes.
**Evidence.** A18 `writer.jsonl` CRUD call index 8 includes `{"op":"ADD",...,"text":"User met Sophia at a coffee shop in the city; she is into indie music and coffee."}` with `parse_ok=true`. Metrics: `writer_items=61`, `writer_truncated=0`. Prediction: `retrieved_item_ids=['s025#f0','s002#f0',…]`, `reader_raw` abstains with `EVIDENCE: none`, `judge_raw='no'`. Parent A15 canary answers correctly with recall 1.0 over 575 extract facts. Manifest `proxies: ["dense=hash256"]`, store `C-DENSE`.
**Why it matters for the goal.** Brief G8 expected values include attribution and non-empty facts; facts are non-empty and CRUD ran, but end-to-end “CRUD helps” is not shown on this qid. Severity stays MAJOR (not BLOCKING) because the decision is canary smoke of the truncation/clobber fix, and the handoff treats n=1 abstain/parent gate noise as expected.
**How it arises.** Per-session CRUD shrinks the store (575 → 61). Hash-embedding dense top-k then returns unrelated `#f0` facts; the reader never sees Sophia.
**Confidence.** High on the miss and that the fact was written; medium on whether debug8 would still miss (need n=8).
**How to verify or refute.** `jq -r 'select(.method=="crud")|.text' results/lme/A18/20261030_160736/writer.jsonl | rg -n Sophia`; compare `predictions.jsonl` recall. Refute if a full-store dump shows Sophia absent from the final 61 items.
**Fix direction.** No harness re-fix required for smoke acceptance. Before pin/debug8 claims, watch dense+CRUD recall; do not log A18/A19 canary accuracy as method success.

### #2 A21 reflect still fails to parse → answer+retrieval identical to parent A15 - MAJOR
**What's wrong.** A21’s component under test (`reflect: true`) produced one reflect call with `parse_ok=false`; the store stays parent-like extract facts; prediction matches A15 exactly on this qid. Gate correctly flags `A21: answer+retrieval identical to parent A15`.
**Evidence.** `results/lme/A21/20261030_154406/writer.jsonl`: `method=reflect`, `finish_reason=stop`, text starts `{"notes": [{"text": Verbatim transcripts…` (unquoted string → JSON error at column 21). Metrics: `writer_parse_fail=1`, `writer_truncated=0`, `writer_items=575`. Predictions: A21 answer `'at a coffee shop in the city'`, retrieval `['s002#f7','s008#f3','s039#f1',…]` identical to A15=`20261030_134246`. git_sha `714df8a` (pre B-CRUD commit; reflect path unchanged by 53fc043).
**Why it matters for the goal.** Attribution for A21 is not established. For “accept G8 canary smoke after B-CRUD fix” this is pre-existing debt (not a regression from the fix); it blocks pinning/logging A21, not accepting the CRUD harness smoke.
**How it arises.** Writer returned malformed JSON; `reflect_items` returns the input store unchanged when notes are not a list.
**Confidence.** High.
**How to verify or refute.** Diff A21 vs A15 `retrieved_item_ids` and `answer`; re-parse the reflect text. Refute if a newer A21 run shows `parse_ok=true` and retrieval ≠ A15.
**Fix direction.** Harden reflect parse / prompt before any G8 pin; optional re-canary A21 only.

### #3 One CRUD row is truncated JSON with finish_reason=stop - MINOR
**What's wrong.** A18 (and cached into A19) has 1/72 writer rows with invalid JSON, `n_items=0`, `parse_ok=false`, but `finish_reason=stop` — so `writer_truncated` stays 0 and check_gate’s length check does not fire. Parse-fail rate 1/72 ≈ 1.4% < brief’s 10% stop.
**Evidence.** Fail row text length 2077, `json.loads` → `Expecting ',' delimiter… char 2077`, brace balance +1; metrics `writer_parse_fail=1`, `writer_truncated=0`; all other writer rows `finish_reason=stop`.
**Why it matters for the goal.** Brief’s hard stop is `finish_reason=length=0`, which holds. Silent incomplete JSON under `stop` is a residual blind spot in the truncation invariant.
**How it arises.** Model stopped mid-object without `length`, or provider marked stop despite cut text; fallback path appends raw extracts for that session.
**Confidence.** High that the row is broken JSON; medium on root cause.
**How to verify or refute.** Extract the `parse_ok=false` crud row; confirm `finish_reason`. Refute if a looser parser accepts it as complete ops.
**Fix direction.** Optionally treat non-parseable write outputs as soft failures in gate even when finish_reason≠length; not required to accept this smoke.

### #4 A19 CRUD LLM outputs are a full cache replay of A18 - NOTE
**What's wrong.** All 53 A19 CRUD response texts are byte-identical to A18’s (52/53 `cached=true`); validity cannot show an LLM-side difference because `CRUD_V1` is shared and validity is applied only when applying DELETE/UPDATE in Python. On this canary, every parsed op is `ADD` (566 ADDs, 0 DELETE/UPDATE), so validity post-processing never fires either. Gate’s `A19: answer vector identical to parent A18` is expected n=1 noise here.
**Evidence.** MD5 of all 53 CRUD texts match in order; A19 manifest `cache_hits.write=71`, `real_calls=3`; op counter on A18 CRUD = `{ADD: 566}` only; A19 `order: chrono` vs A18 `relevance` changes retrieval order only.
**Why it matters for the goal.** Does not undermine the B-CRUD per-session smoke; undermines using this canary to claim A19≠A18 attribution.
**How it arises.** Content-hash write cache (no arch in digest) + identical prompts + validity-only-on-DELETE/UPDATE.
**Confidence.** High.
**How to verify or refute.** Diff writer CRUD hashes; inspect op types. Refute if A19 store metas show `valid_to` on this run.
**Fix direction.** Judge A19 on debug8 where updates/deletes happen; no canary rerun required for smoke.

### #5 A19 retrieval is heavily s000…s007-prefixed - NOTE
**What's wrong.** A19 `retrieved_session_ids` are `s000…s007,s025,s033` with all `#f0` items — looks T05-adjacent (positional first-k), though not exactly `s000…s004` only.
**Evidence.** `predictions.jsonl` as above; A18’s list is different (`s025` first) under relevance ordering.
**Why it matters for the goal.** Inventory lists empty/`s000..s004` as a known failure signature. On n=1 with hash-dense+chrono this may be ranking degeneracy, not a confirmed positional fallback.
**How it arises.** Suspected: chrono presentation + weak hash scores → stable early session ids.
**Confidence.** Low–medium that it is true T05 fallback.
**How to verify or refute.** Trace retrieve path for C-DENSE on this run; confirm scores. Refute if scores are non-uniform and evidence sessions rank above filler.
**Fix direction.** Re-check on debug8; do not block canary smoke.

## What I could not check
- Full final memory store dump (only `items/<qid>.jsonl` metadata + retrieved ids) — cannot prove Sophia’s final `item_id` without re-running; risk: fact deleted later (unlikely given ADD-only ops).
- debug8 / variance / paired tests — out of scope for 1-qid canary; ranking claims remain unchecked.
- Human agreement with judge — single binary labels only; low risk for smoke.
- A21–A26 re-run on `53fc043` — not present; residual risk only if some shared write helper regressed (no evidence in A18/A19).
- Prior untrustworthy G8 audit contents — intentionally unread for verdicts.

## Ambiguities and questions
1. **Scope of “accept smoke”:** (A) accept only that B-CRUD truncation/clobber is fixed on A18/A19, or (B) accept the whole G8 canary set as green for the G7–G9 canary loop. This report assumes (B) with A21 reflect carried as known MAJOR debt (no pin). Executor/human should confirm.
2. **A18≡A04 abstain string on n=1:** brief stop trigger “= A04 answer vector” is aimed at debug8; check_gate compares to pinned/latest A04 n=8 so it does not fire on n=1. Reading: do not treat canary abstain as that stop trigger.

## Outside the inventory
- Older A18/A19 canaries documenting the fix ladder: `154126` (trunc=1), `160004`/`160542` (trunc=0, items=1), `160736`/`161253` (trunc=0, items=61).
- Prior audit `audits/2026-10-30-audit-experiment-results-G8.md` (labelled NOT TRUSTWORTHY in handoff) — not used as evidence.
- A22/A23/A26 `writer.jsonl` byte-identical (shared batch_extract cache); expected for B-EXTRACT arms; retrieval/answers still differ across graph/PPR/table.

## What I checked and found clean
- Catalogue #1 truncation: all six pointed canaries `writer_truncated=0` and zero `finish_reason=length` rows in `writer.jsonl`.
- Per-session B-CRUD live on A18: 53 uncached `crud` + 19 cached `batch_extract` (vs old 1 consolidate call).
- Store clobber gone: items 61 vs mid-fix 1.
- Counts: n_questions=1, predictions=1, qid=`3d86fd0a`, n_errors=0 each arm; in=out.
- Models pinned reader/judge; `setting=s`; `fallback_used=false`; writer `max_tokens=8000`.
- Writer parse_fail rates ≤ brief 10% bar; stores non-empty (`61` or `575`).
- Proxies labelled: A18/A19/A21 `dense=hash256`; A22/A23 `graph=no-walk`; A26 `[]`.
- A22≠A23 retrieval (PPR changes list); A26 `query.jsonl` has non-null `date_range`.
- Gate JSON issues match expected n=1 abstain/parent/A21≡A15; **no** truncation lines.
- G8 absent from pin file (as claimed).
- No EXPERIMENTS Keep claimed in this decision scope.

Extension verdict extras: n per arm = 1 in / 1 out / 0 excluded for all six; no headline accuracy delta (canary smoke, not a bakeoff); PROXY components present and labelled as above.

---

TRUSTWORTHY WITH CAVEATS — accept G8 1-qid canary smoke after B-CRUD per-session fix; do not pin, do not debug8 full, do not EXPERIMENTS Keep yet.

Blocking: None.

Report path: `spec/stages/s02-debug-gate-s/audits/2026-10-30-audit-experiment-results-G8.md`
