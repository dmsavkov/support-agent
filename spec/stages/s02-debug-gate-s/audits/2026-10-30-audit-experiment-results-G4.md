sha256: fc02c8e7a44c2a5c150aaa6734c5d51860f8007dcb8454ff3099134c5e865e11
auditor model = Composer (Task inherit)
source: G4 audit-experiment-results (bc-f74a9273-1aeb-58b3-b8b6-ce88e1173d21)

# audit-experiment-results audit - s02-debug-gate-s - 2026-10-30

Snapshot: commit `5a134d9cd58d4d295f9e05d9683284dfe1dabfb5` (workspace HEAD); A28 run `git_sha=7e6b87c9e7f7a14e3591e62166d3a9100bb35feb`; A27/A29/A30/A31/A07 runs `git_sha=2a9eec35cf93caece39196e743e71e5e0f7a5b38`. Pins from `results/lme/gate_s02.json` (sha256 `5f80e592…d01e470`, mtime 2026-10-30 10:17:03Z): A27=`20261029_161337`, A28=`20261030_101258`, A29=`20261029_161609`, A30=`20261029_161720`, A31=`20261029_161830`; parent A07=`20261029_160637`. Gate: `results/lme/_gate/G4-20261030_101721.json` (`ok: true`, issues `[]`, sha256 `cd0aac81…82927b435`). Key A28 artifacts: `predictions.jsonl` sha256 `3e34bdee…f49901b5` (mtime 10:13:50Z), `metrics.json` `97bc5e7f…e0b7522b`, `manifest.json` `962eee22…83b5e2adb`, `query.jsonl` `e2d7f575…`. Scope: **G4 only** (A27–A31). Purpose: Can these results be trusted as evidence for the stage goal (valid, attributable debug8/S runs)? | Decision it feeds: may the executor log G4 (especially A28 after harness fix) and continue?

## Verdict
**TRUSTWORTHY WITH CAVEATS** - Yes: G4 may be logged and the stage may continue; A28 is now attributable as D-TIME (retrieval ≠ A07 on 2/8, non-null ≤28d `date_range` on all 8 including temporal `370a8ff4`), and A27/A29/A30/A31 remain attributable query ablations.

G4 is n=8/8 in and out on every arm, zero scored errors, pinned reader/judge on every row, `setting=s`, PROXY `dense=hash256` labelled in every manifest. Headline accuracies vs parent A07 (5/8, recall_mean_non_abs≈0.786): A27 5/8 / 0.786; A28 5/8 / 0.643; A29 6/8 / 1.0; A30 6/8 / 0.929; A31 6/8 / 1.0. No PROXY stand-in is unlabelled. The prior G4 failure mode (A28 retrieval ≡ A07) is gone on pin `20261030_101258`. Caveats below weaken inspectability (A29 `hyde_texts` absent from this pin’s `query.jsonl`) and interpretation (A28 filter often no-ops on non-temporal top-5; A27 answers still match A07), but they do not undo attribution for the log/continue decision. n=8 forbids ranking claims; that is expected for this stage.

Blocking, in order of impact:
None.

## Issues

### #1 A29 pin still omits `hyde_texts` (query.jsonl ≡ A07) - MAJOR
**What's wrong.** Pinned A29 `query.jsonl` is byte-identical to A07’s (`sha256` prefix `0ff2acc9…`, 1141 bytes). Every row is a single raw question with `date_range: null` and no `hyde_texts` field. You cannot reconstruct what HyDE generated from the saved plan file alone.
**Evidence.** `cmp`/`hash` equality of `results/lme/A29/20261029_161609/query.jsonl` and `results/lme/A07/20261029_160637/query.jsonl`. At A29’s `git_sha` `2a9eec35`, `pipeline.py` dumped only `queries` + `date_range` (confirmed via `git show 2a9eec35:lme/pipeline.py`); `hyde_texts` logging landed later in `dac4e5a`. Meanwhile A29 `manifest.real_calls=24` (vs A07’s 16) and retrieval differs from A07 on **8/8** questions; answer vector differs on `a89d7624` (Denver answer, `judge_label=True`, `recall_at_k=1.0` vs A07 abstention/`False`/`0.0`).
**Why it matters for the goal.** Attribution still holds via call count + retrieval/answer move, so this is not BLOCKING for “log G4”. It is MAJOR because the inventory’s “try to falsify the component ran” check cannot use the plan artifact; a future reader could falsely conclude D-HYDE was a no-op from `query.jsonl` alone. Prior audit called this MINOR; with A28 fixed, this is now the largest remaining G4 evidence gap.
**How it arises.** D-HYDE writes into `QueryPlan.hyde_texts` while leaving `queries=[question]`; older dump omitted `hyde_texts`.
**Confidence.** High on missing field and on attribution via retrieval/calls. Medium that re-running A29 on current code would only add logging (no metric change required).
**How to verify or refute.** `sha256sum results/lme/A29/20261029_161609/query.jsonl results/lme/A07/20261029_160637/query.jsonl`; diff retrieved vectors; confirm `real_calls`. Refute attribution if a cold A29 with logged empty `hyde_texts` still differs in retrieval without another config delta.
**Fix direction.** Optional cheap re-pin of A29 after `hyde_texts` logging (already in tree) if ledger readers need plan-level proof; not required to close G4 validity.

### #2 A28 pin is warm on the query cache (`cache_hits.query=8`) - MINOR
**What's wrong.** A28 `20261030_101258` has `real_calls=16`, `estimated_calls=24`, `cache_hits.query=8` — the eight TIME LLM calls were cache hits from earlier same-day A28 attempts. This is not a cold-cache first run after the harness change.
**Evidence.** `results/lme/A28/20261030_101258/manifest.json`. Intermediate folders `20261030_101131`…`101244` show canary/partial retries on `7e6b87c9` before the full pin. Saved `query.jsonl` still has non-null ≤28d windows on all 8 (e.g. `370a8ff4` `["2023-09-17","2023-10-15"]`).
**Why it matters for the goal.** Prior G4 audit treated warm A28 as MAJOR because retrieval still matched A07. Here the post-cache path (clamp in `query.py` + always-apply filter in `retrieve.py`) clearly executed: retrieval ≠ A07 on 2/8, and `370a8ff4` is empty with `retrieval_empty=true`. Cold-cache call accounting is weakly violated in spirit (invariant 7’s “cold cache” wording); effect on attribution is small → MINOR for this decision (was MAJOR when combined with identical retrieval).
**How it arises.** Query disk cache keys LLM text; clamp/filter run after `llm.chat` returns, including on cache hit.
**Confidence.** High.
**How to verify or refute.** Inspect `cache_hits` in the pin manifest; confirm date ranges are clamped 28d even with hits. Refute the “filter ran” claim if retrieval equals A07 on all 8 on this pin (it does not).
**Fix direction.** Accept this pin for attribution; optionally note “warm query cache” in the EXPERIMENTS row. A further cold re-pin is optional hygiene, not a gate blocker.

### #3 A27 answer(+label) vector still equals A07 - NOTE
**What's wrong.** All 8 A27 `(answer, judge_label)` pairs match A07 exactly; `reader_raw` matches on all 8 as well. Brief “All / answer vector ≠ parent” is literally unmet.
**Evidence.** Pairwise compare `results/lme/A27/20261029_161337/predictions.jsonl` vs A07 pin. Retrieval item lists differ on **7/8** (only `3d86fd0a` identical). `query.jsonl` shows two-query rewrite plans on 8/8 (rewrite equals raw only on `3d86fd0a`). `real_calls=24`. `prompts.md` for `370a8ff4` differs (A07 context mentions `s036`; A27 mentions `s005`). Gate treats non-`D-RAW` query ablations as OK when retrieval moves (`scripts/check_gate.py` `is_retrieval_ablation`).
**Why it matters for the goal.** Stage intent is attribution, not accuracy. Rewrite clearly ran; identical answers are compatible with overlapping evidence at temperature 0. Logging A27 as “rewrite improves accuracy” would be wrong; logging as “rewrite changes retrieval, answers unchanged on debug8” is honest. Severity NOTE for the log/continue decision (gate already aligned).
**How it arises.** Multi-query RRF shuffle of top-5 with enough shared evidence for the same short answers.
**Confidence.** High.
**How to verify or refute.** Recompute answer_vector and retrieved_vector equality as above.
**Fix direction.** Log with an explicit “answers≡A07; retrieval differs” note; do not treat accuracy delta as method signal.

### #4 A28 D-TIME effect is narrow; temporal item empties - NOTE
**What's wrong.** On the fixed pin, retrieval equals A07 on **6/8**. Differences: `26bdc477` (top-5 moved; answer text `5 trips` vs `Five trips`; recall 0.5 vs 1.0) and `370a8ff4` (0 retrieved, `retrieval_empty=true`, abstain). Mean recall drops vs A07 (0.643 vs 0.786). Prediction “time filter helps TR” is not supported on this item.
**Evidence.** Predictions + `query.jsonl` date ranges. Haystack dates for `370a8ff4` have **0** sessions in `[2023-09-17, 2023-10-15]` (S resampled dates end ~2023-04 for that question). For `26bdc477`, A07 sessions `s021/s006/s032/s007` fall outside the 28d window ending `2023-06-06`, while A28 keeps in-window sessions (`s040` 2023-05-30, `s038` 2023-05-19, …). Gate `G4-20261030_101721.json` ok with ≤1 D-TIME empty allowed.
**Why it matters for the goal.** Brief G4 expected values are met (non-null plans ≥6/8; retrieval differs ≥1; date_range on temporal). Attribution is real. The method finding is “≤28d filter can exclude all S evidence on TR under resampled dates,” not “helps TR accuracy.” Severity NOTE so the ledger does not overclaim.
**How it arises.** Always-on ≤28d clamp + always-apply filter (fixes for silent no-op / wide window).
**Confidence.** High.
**How to verify or refute.** Count identical retrieval vs A07; check `370a8ff4` haystack dates vs plan window.
**Fix direction.** Log A28 as attributable D-TIME with the empty-window observation; do not claim TR lift on debug8.

### #5 `answer_*` ids remain in `history_session_ids` / `evidence_ids` - NOTE
**What's wrong.** Every G4 prediction row stores original `answer_*` session ids in `history_session_ids` and gold `evidence_ids` (T28). Reader prompts and `retrieved_*` / `reader_context_ids` use remapped `sXXX` only; `answer_` count in `prompts.md` is 0.
**Evidence.** Field scan on A27/A28 first rows; `prompts.md` grep.
**Why it matters for the goal.** Not reader leakage; artifact hygiene vs T28. Pre-existing across groups; does not change G4 attribution. NOTE.
**Confidence.** High.
**How to verify or refute.** Grep `answer_` in `prompts.md` vs prediction fields.
**Fix direction.** Remap stored metadata ids when T28 is closed; no G4 rerun needed for this audit.

## What I could not check
- **Human–judge agreement** on preference wins (`a89d7624` for A29/A30/A31). No labels on hand. Risk: ±2/8 judge noise already in the brief; does not affect attribution.
- **Raw query-cache bodies** for HyDE text under `cache/llm/s/v2/query/` (42 files; no obvious “hyde”/“hypothetical” string in a shallow sample). Risk: cannot quote HyDE prose for A29; attribution still supported by retrieval/calls.
- **Canary writer.jsonl per arch** step from the agent graph (not required to judge pinned full runs). Risk: low for G4 full-run trust.
- **Independent re-score** with a second judge. Risk: accuracy noise only.

## Ambiguities and questions
1. **Brief “answer vector ≠ parent” vs gate exemption for query ablations.** Reading A: answers must differ or the arch fails. Reading B (gate + stage intent): retrieval change is enough for D-* query archs. This audit follows B for the log decision; if the human wants A, A27 would need a rerun or an explicit waiver. Executor/human.
2. **Must A28 be cold-cache to “count”?** Reading A: invariant 7 requires cold. Reading B: attribution evidence is the filter effect, which is visible under warm query cache. This audit follows B with #2 as MINOR. Executor/human if EXPERIMENTS needs a cold footnote.
3. **A29 re-pin for `hyde_texts`?** Optional; not required to mark G4 trustworthy-with-caveats.

## Outside the inventory
- Many superseded A28 folders (`20261029_161427`, `162405`, `162541`, `20261030_101131`…`101244`) — useful archaeology for T09 fix; pin correctly points at `101258`.
- Prior audit `audits/2026-10-29-audit-experiment-results-G4.md` (NOT TRUSTWORTHY on old A28 pin `20261029_162541`) — superseded for A28; still useful for A27/A29–A31 continuity.
- Gate files `G4-20261029_202515.json` (A28 identical retrieval) and `G4-20261030_101704.json` (`retrieval_empty` before ≤1 allowance) — show the fix path.
- Accidental extra gate write during this audit’s verification: `results/lme/_gate/G4-20261030_102027.json` (also `ok: true`, 0 issues). Ignore for pin evidence; prefer inventory’s `G4-20261030_101721.json`.

## What I checked and found clean
- Count reconcile: 8 debug8 ids → 8 prediction rows → `metrics.n`/`n_scored`=8, `n_errors`=0 on all G4 + A07.
- Models: every row `nvidia/nemotron-3.5-super-vl:free` / `poolside/laguna-s-2.1:free`; `fallback_used` false; matches `configs/base.yaml`.
- Setting `s`, mode `real`, status `success`, shared `data_sha256` `d6f21ea9…`.
- PROXY labelled `dense=hash256` on A27–A31 and A07 (hybrid).
- Query plans non-null (have `queries`) on 8/8 for all G4 archs; A28 temporal `date_range` non-null.
- Retrieval ≠ A07 on ≥1 q for every G4 arch (A27 7/8, A28 2/8, A29 8/8, A30 7/8, A31 8/8).
- A28 empty retrieval does **not** fall back to first-k (`reader_context_ids=[]`, `retrieval_empty=true`) — T05 path OK on this pin.
- `s000`…`s004` appear mixed in rankings (also on A07), not as a lone positional first-5 block.
- No empty answers; no `finish_reason`/length truncation signals in these reader outputs.
- Resolved run `config.yaml` methods match arch YAML (`D-REWRITE`/`D-TIME`/`D-HYDE`/`D-DECOMP`/`D-MULTI`).
- Gate `G4-20261030_101721.json` green; pin file lists the audited A28 id.
- Catalogue items 2 (config leakage), 5 (denominator drop), 6 (judge drift), 10 (reader-facing answer_ leak), 12 (metric vs attribution goal), 17 (id-set drift) — no G4 blockers found.

---
Verdict line: TRUSTWORTHY WITH CAVEATS — may log G4 (including A28) and continue 
Blocking: None 
Report path: `spec/stages/s02-debug-gate-s/audits/2026-10-30-audit-experiment-results-G4.md`
