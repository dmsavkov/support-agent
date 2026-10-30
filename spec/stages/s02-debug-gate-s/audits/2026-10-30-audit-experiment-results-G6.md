sha256: b174d77d5de7c3efbe2d222a0a54e21f3d9a6a36ecc8a51c61a44ee71e9f0ced
auditor model = Composer (Task inherit)
source: G6 audit-experiment-results (bc-43a01475-5ac6-528b-b223-f48cc4ccef57)

# audit-experiment-results audit - s02-debug-gate-s - 2026-10-30

Snapshot: commit `a2f6e3682113c06dde3c3071dd49a64d7babc2aa` (branch `cursor/s02-validity-g59-3637`); pins A38=`20261030_120641`, A39=`20261030_120742`, A40=`20261030_120835`, A41=`20261030_120937`, parent A07=`20261029_160637`; invariant `results/lme/_gate/G6-20261030_132448.json` (`ok:true`). Key artifact sha256: gate_s02.json `0b209a3d…`, G6-132448 `dab08544…`, A38 preds `2b42d0e2…`, A39 preds `288b7c1a…`, A40 preds `837176a2…`, A41 preds `cf450790…`, A07 preds `9f049e1c…`. Run git_sha at execution: G6=`c2f3b6d5…`, A07=`2a9eec35…`. Auditor model = Composer (inherit). Handoff gave pointers only; executor conclusions in `fix_plan.md` were read last and not treated as evidence.

Purpose: Can these results be trusted as evidence for the stage's goal (valid, attributable debug8/S results)? | Decision it feeds: may the executor log G6 (answer/abstain A38–A41) and continue to G7?

## Verdict
**TRUSTWORTHY WITH CAVEATS** — yes, G6 may be logged and the executor may continue to G7, provided the ledger records the null-effect / Reading B caveats and does not treat identical answer vectors as method wins.

All four pinned arms are complete (8/8 in, 8/8 out, 0 excluded), use pinned reader/judge and `setting=s`, match `sets/debug8.json`, pass `scripts/check_gate.py` for G6 (`ok:true`, issues=[]), and show the G6 components under test in raw artifacts: A38 CoT instruction in `prompts.md` (8/8), A39 verbal `CONFIDENCE` in `reader_raw` with values spanning {0.0, 0.9, 1.0}, A40 `samples` length 3 with non-identical samples on 4/8 questions and `real_calls=32`, A41 normalised retrieval confidence ≈0.94–1.0 (T11 live; not the old ≈0.0328). Headline accuracy is 5/8 on every arm including parent (delta 0; no ranking claim). PROXY `dense=hash256` is labelled. Caveats below are about strength of attribution for A38/A41 threshold path and ledger wording — not about inventing green gates.

Blocking, in order of impact:
None.

## Issues

### #1 A38 CoT: prompts differ, but reader_raw is byte-identical to A07 on 8/8 - MAJOR
**What's wrong.** A38 is configured `answer: G-COT`. Saved `prompts.md` differs from parent A07 on exactly eight instruction lines (`First think step by step…` vs `Reply in this format:`). But every `answer`, `reader_raw`, retrieval vector, and `judge_label` matches A07; per-qid field diffs are empty except `judge_raw` casing on `370a8ff4` (`No` vs `no`). So the harness sent CoT, and the visible model output is a G-DIRECT clone. Gate Reading B treats prompt inequality as attribution for G-COT; that is enough for invariants, not enough to claim CoT changed reading behaviour on debug8.
**Evidence.** 
```bash
# prompts: 8 differing lines, all the CoT instruction
# reader_raw_eq=8/8 ans_eq=8/8 (computed over pinned preds)
```
A38 instr (qid `3d86fd0a`): `First think step by step about the relevant records and dates. Then reply in this format:` 
A07 instr: `Reply in this format:` 
A38 `reader_raw` for `3d86fd0a`: `ANSWER: Coffee Shop (City)\nEVIDENCE: s008` — identical to A07. Metrics both `n_correct=5`, `n_abstained=3`. Gate comment in `scripts/check_gate.py:123-148` documents “answers may be a null effect on debug8 (… A38 CoT …)” when `prompts_differ`.
**Why it matters for the goal.** Stage intent is attribution (“component under test really ran and changed something”). Must-have #1 is invariants green (satisfied). Logging “CoT helps TR” or any accuracy delta would violate intent; logging “CoT prompt wired; null answer effect on debug8” does not. Severity is MAJOR (not BLOCKING) because the decision is validity logging under Reading B, not choosing a winner — this severity was moved down by the decision line.
**How it arises.** `instructions_for` swaps in `INSTR_COT_V1` (`lme/prompts.py:200-201`); reader still emits only ANSWER/EVIDENCE at `temperature=0`, so outputs collide with parent.
**Confidence.** High for identity of outputs; medium on whether a hidden reasoning channel existed (not stored in `reader_raw`).
**How to verify or refute.** 
```bash
python3 -c "
import json
from pathlib import Path
a38=[json.loads(l) for l in Path('results/lme/A38/20261030_120641/predictions.jsonl')]
a07=[json.loads(l) for l in Path('results/lme/A07/20261029_160637/predictions.jsonl')]
p={r['question_id']:r for r in a07}
print(sum(r['reader_raw']==p[r['question_id']]['reader_raw'] for r in a38))
"
```
If this prints anything other than 8, this finding is wrong. Diff `prompts.md` for the eight instruction lines; if those are absent, attribution fails and this becomes BLOCKING.
**Fix direction.** Log null-effect caveat. Optional later: store reasoning traces if the provider returns them; do not rerun for ranking.

### #2 A41 score abstain: confidence live (T11 fixed), threshold never fires - MAJOR (ledger) / NOTE (validity)
**What's wrong.** A41 confidences are populated and span multiple values in ≈0.940–1.0 (not RRF raw ≈0.0328). With `abstain_threshold: 0.05`, score-based abstain never triggers; abstain pattern is identical to A07 (reader-said abstain on the same 3 qids). Answers and `reader_raw` match A07; only `confidence` (and one `judge_raw`) differ. Gate allows this via `score_conf_live` (`check_gate.py:142-148`). Validity of “G-SCORE confidence path ran” holds; validity of “threshold abstain changes coverage on debug8” does not.
**Evidence.** A41 confidences: `[0.984…, 1.0, 1.0, 1.0, 0.940…, 0.946…, 0.992…, 0.992…]`. A07 confidences: all `None`. `n_abstained=3` both. `_normalize_rrf_confidence` in `lme/pipeline.py:130-138`; unit test `test_rrf_confidence_in_unit_range`. Config `abstain_threshold: 0.05`.
**Why it matters for the goal.** G6 stop triggers (constant confidence / abstain 8/8) do not fire. Claiming “retrieval-score abstain improves risk-coverage” from these rows would be a method finding from a path that did not fire — brief forbids that class of error.
**How it arises.** T11 normalisation maps top RRF ≈2/61 → 1.0, so thr=0.05 is far below observed scores on hybrid retrieval that already returns evidence.
**Confidence.** High.
**How to verify or refute.** Recompute `min(confidence)`; if any row has `confidence < 0.05` and still non-abstain without reader abstain text, refute. If any confidence is still ≈0.03, T11 is not fixed → BLOCKING.
**Fix direction.** Log “score conf live; thr never fires on debug8”. Keep thr for later calibration sets; do not invent a debug8 coverage win.

### #3 A39 `evidence_cited` swallows the CONFIDENCE line - MINOR
**What's wrong.** Verbal confidence is correctly parsed into `confidence`, but `evidence_cited` for answered rows includes the trailing confidence line, e.g. `s008\nCONFIDENCE: 1` vs parent `s008`.
**Evidence.** Diff A39 vs A07 `evidence_cited` on `3d86fd0a`, `70b3e69b`, `6456829e`, `26bdc477`, `0a995998`.
**Why it matters for the goal.** Does not change answers, abstain, or gate. Contaminates any analysis that trusts `evidence_cited` as session ids only.
**How it arises.** Reader format puts CONFIDENCE after EVIDENCE; cite parser likely takes the remainder of the EVIDENCE field/block.
**Confidence.** High.
**How to verify or refute.** Inspect `parse_reader` / cite extraction; if evidence ids are split on first line only already in newer code but these artifacts still show bleed, the bug is in the pinned run’s parser version (`git_sha c2f3b6d5`).
**Fix direction.** Strip `CONFIDENCE:` lines before cite parse; no rerun required for G6 log.

### #4 A40 `samples` omit seed/temperature - MINOR
**What's wrong.** T12 intent is distinct seeds per sample. Live data shows `samples` n=3 on all 8 qids, diversity on 4/8 (`3d86fd0a`, `6456829e`, `26bdc477`, `0a995998`), confidence equals recomputed majority share, `real_calls=32=24 read+8 judge`. Sample dicts only store `{answer, raw, model}` — no `seed`. Code path uses `seed=base_seed + sample_index` (`lme/runner.py:197`).
**Evidence.** A40 predictions samples; conf recompute match 8/8; questions with identical samples 4/8 (stop trigger is “samples not all identical”, not “every qid diverse”).
**Why it matters for the goal.** Does not block attribution; weakens artifact-only proof of seeds without reading code/tests.
**Confidence.** High that SC ran; medium that provider honoured seeds (diversity suggests non-degeneracy).
**How to verify or refute.** Unit `test_g_sc_uses_distinct_seeds` (weak: FakeLLM manual calls). Stronger: re-read `runner.py` loop; if `seed=0` constant again, BLOCKING.
**Fix direction.** Persist `seed`/`temperature` on each sample object on next SC runs.

### #5 Brief “All: answer vector ≠ parent” vs gate Reading B - NOTE (ambiguity recorded as issue)
**What's wrong.** Brief expected-values table says for All groups: stop if answer vector equals parent. A38/A39/A41 equal parent on answers. Gate Reading B and G6-specific stops (constant confidence / abstain 8/8) explicitly allow prompt/score null effects. Executor should treat stage rule as brief+gate as already noted for G5, and state the null in the ledger.
**Evidence.** `brief.md` Expected values All row; `check_gate.py` `attributable_null`; failed pre-Reading-B artifact `G6-20261030_132343.json` listed A38/A39/A41 identical to parent; preferred `G6-20261030_132448.json` is clean after Reading B.
**Why it matters for the goal.** Without an explicit ledger note, a later reader of EXPERIMENTS.md alone may think G6 “beats” or “matches” A07 as a method result.
**Confidence.** High.
**How to verify or refute.** N/A — process ambiguity; human/executor decides wording.
**Fix direction.** Log rows with notes: “answers≡A07; CoT/verbal prompt live / score conf live; no accuracy claim.”

## What I could not check
- Contents of `data/longmemeval_s_cleaned.json` (gitignored). Risk low: all manifests share `data_sha256=d6f21ea9…` and `data_version=cleaned-2025-09`.
- Whether the provider returned a separate reasoning channel for CoT that was dropped before `reader_raw`. Risk: overstated “model ignored CoT”; would not change answer-identity fact.
- Provider-side honouring of `seed` on A40 (not in artifacts). Mitigated by sample diversity.
- Human agreement with the free judge (known lenient ≈±2/8). Risk accepted by brief; same judge on all compared arms.
- I invoked `python3 scripts/check_gate.py --group G6` during the audit; it reconfirmed `ok:true` and wrote an extra file `results/lme/_gate/G6-20261030_132756.json`. Prefer the pinned handoff artifact `G6-20261030_132448.json`; the new file is auditor side-effect, not evidence of a new run.

## Ambiguities and questions
1. **Does “changed something” require output change, or is a live prompt/confidence field enough?** Reading A (strict brief All row): A38/A39/A41 fail → NOT TRUSTWORTHY for log. Reading B (gate + G6 stops + prior G5 A35 precedent): prompt/confidence attribution suffices for validity → TRUSTWORTHY WITH CAVEATS. This audit follows Reading B for the decision line; the executor/human should keep that explicit when logging.
2. **A41 thr=0.05 on normalised scores:** intentional “never abstain via score on healthy retrieval” canary, or should debug8 use a higher thr to exercise the branch? Does not block G7; decide before any risk-coverage claim.

## Outside the inventory
- Superseded G6 folders (do **not** use): `20261028_*` under A38–A41; canaries `20261030_1137*`; older `20261029_1527*` / `1545*`. Pin file correctly points at `1206*`.
- Failed invariant `G6-20261030_132343.json` (`ok:false`, A38/A39/A41≡A07) — superseded by Reading B output `…132448.json`.
- Auditor-written `G6-20261030_132756.json` (see above).
- Empty `writer.jsonl` on all G6 runs — expected (read-only answer arches).

## What I checked and found clean
- Pin file maps A38–A41 and A07 as handoff stated; no `20261028_*` pin.
- Row counts: 8 predictions each; qids match `sets/debug8.json` order; `n_errors=0`, `n_parse_fallback=0`, no empty answers.
- Models pinned on every row; `fallback_used=false`; `setting=s`; judge_prompt `lme-official@9e0b455f…`.
- `real_calls` within 0.5×–1.5× estimate (exactly 1.0×); A40 32 calls matches n=3 samples.
- Retrieval not first-k `s000..s004`; remapped ids; `retrieval_empty=false`; recall_mean_non_abs=0.786.
- Abstain rate 3/8 (in 1–6); non-`_abs` abstain 2/7 (<100%); confidence non-constant on A39/A40/A41.
- A40 samples field present n=3; not all identical; majority confidence recomputes exactly.
- A41 confidence in ~0.94–1.0 (T11); A07 confidence null (contrast).
- Not equal closed-book A04 (3/8 answer matches only — the shared abstain-ish / hard items).
- Metrics recompute matches `n_correct=5` for all arms.
- PROXY labelled; no unlabelled stub for G6 answer methods.
- Cache hits all 0 on these runs (cold read/judge as expected).
- Failure-mode catalogue: no empty/truncated scored answers; no dropped denominator; no judge drift across G6 arms; no train/test leakage signal on n=8; stale Oct-28 folders present but not pinned; metric–goal OK for validity (not ranking).
- Error-analysis open codes (≈24 row reads across arches): (a) A38 visible CoT absent — #1; (b) wrong count on ambiguous gold `0a995998` (gold 3, answers 1/`1 item`) all arms; (c) temporal `370a8ff4` abstain all arms; (d) A39 overconfident wrong on `0a995998` (conf 0.9); (e) A39 cite bleed — #3. (b)(c) are known gold/noise, not stop triggers alone.

---

TRUSTWORTHY WITH CAVEATS — log G6 and continue to G7 with null-effect / Reading B notes; no accuracy claims from A38/A39/A41≡A07. 
Blocking: None. 
Report path: returned in final message (executor saves verbatim to `spec/stages/s02-debug-gate-s/audits/2026-10-30-audit-experiment-results-G6.md`).
