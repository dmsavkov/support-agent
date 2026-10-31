sha256: 2b2ecb073a89b901a6424444576754a4aec0e862a8f3746028533762475e2fe7

# audit-experiment-results audit - s05-robustness - 2026-10-31

Snapshot: commit `7c027b3d98b0dd39a18da45e2f46d911aef8070a` (branch `cursor/s05-robustness-trial-f28d`, dirty tree with other variant work present); runs FakeLLM `results/lme/A72B__d12_smoke3/20261031_123448`, EVREC `…/20261031_123449`, canary `results/lme/A72__d12_smoke3/20261031_125316`; key artifacts `data/bench/d12_smoke3.json` sha256 `628ec32b1e6604dc893f9a81da0120c584aa57c0e0f19fcbcb05225acb43add0`, `checks/d12-paraphrases.json` sha256 `8f98b17d95e8795c6621e319ad09761a9e88f9f48c47abd4967b1ce523959aee`, `checks/evrec/d12_smoke3.json` sha256 `a2890b96b758d5d9ed5159615d30abe10bf48d58fba0c95db226759df31dcccd`, `checks/evrec/clean_smoke3.json` sha256 `46d4370d61a701ddcbee800f2fbd3037ff5ec221e6ff1dc06e3f3885ff324e25`, `checks/mutation-diff-smoke3.html` mtime 2026-10-31T12:36Z. Auditor model: inherit (fresh Task; identity Auto/Composer as presented).

Purpose: Can these results be trusted as evidence that variant `d12_smoke3` is valid for the stage goal? | Decision it feeds: is `d12_smoke3` valid enough to enter the bench?

## Verdict
**NOT TRUSTWORTHY** - one of three smoke3 paraphrases changes who said what and drops the constraints that uniquely identify the gold answer, so the variant does not meet A9 / Vision label-validity and must not enter the bench as-is.

Pipeline mechanics mostly hold: IDs match clean smoke3 (3/3 kept), sessions and answers are byte-unchanged vs clean, primary paraphrases were applied, regenerate-in-memory matches the bench file, FakeLLM and EVREC both report n=3 with 0 real calls, EVREC recomputes to 1.0 on all three items (same as clean; delta 0), OpenRouter was not used for paraphrase authoring, and the A72 canary on `3d86fd0a` is sane (2 real calls, judge yes). Those numbers do not rescue a broken paraphrase: EVREC only checks that gold sessions are retrieved under the new question text, and sessions were never mutated. PROXY components: EVREC uses `proxy-reader` / `proxy-judge` with `source_tag=EVREC` and `accuracy=null` (correctly not an accuracy claim); FakeLLM uses fake models. Headline EVREC delta vs clean: **0.0 on n=3** (both arms 3/3); uncertainty is irrelevant next to the label failure.

Blocking, in order of impact:
1. `70b3e69b` paraphrase flips speaker and drops answer-identifying constraints (#1)
2. (None further at BLOCKING; remaining issues are MAJOR/MINOR under that fix.)

## Issues

### #1 `70b3e69b` paraphrase changes meaning and admits other answers - BLOCKING
**What's wrong.** The applied primary paraphrase for `70b3e69b` is not the same question as clean. Clean asks for the example **the assistant gave** of a **Spanish-Catalan singer-songwriter who supports unity between Catalonia and Spain**. The d12 question asks which Catalan musician **the user** brought up, and drops the unity/stance constraint. In the gold session the user never names Manolo García; the assistant does. The same gold session also names other Catalan musicians (e.g. Marina Rossell), so the weakened question no longer uniquely selects the gold string `Manolo García`. A9 requires paraphrases with the same meaning and answer and no new valid answer; Vision’s contrast pair is exactly this class of failure.

**Evidence.**
- Clean vs d12 question (`data/bench/clean_smoke3.json` / `data/bench/d12_smoke3.json`):
  - Clean: `…Can you remind me of the example you gave of a Spanish-Catalan singer-songwriter who supports unity between Catalonia and Spain?`
  - D12: `From our earlier talk on Catalonia's politics and the arts, which Catalan musician did I bring up?`
- Gold session `answer_ultrachat_334948` turn 5 (assistant): `for example, the spanish-catalan singer/songwriter manolo garcía has spoken publicly about his support for unity between catalonia and spain.`
- User turns in that session: no `manolo` / `garcía`.
- Same session turn 11 (assistant) also names `Marina Rossell` as singer/songwriter exploring Catalan identity/politics.
- `checks/d12-paraphrases.json` item `70b3e69b.original` is already wrong vs clean (`…literature and arts… who was the Catalan musician I mentioned?`), so all three listed paraphrases were authored against a corrupted “original”; all three flip you→I relative to the real clean question.
- Change log and HTML still mark the item kept / `label ok`: `data/bench/d12_smoke3.log.json` reason `paraphrased`; `mutation-diff-smoke3.html` d12 row for `70b3e69b` verdict `label ok`.
- `apply_paraphrases` only rejects empty/identical text or `contains_answer` (`lme/mutate.py`); it cannot catch speaker flips or underspecification. `contains_answer('Manolo García', primary)` is False.

**Why it matters for the goal.** The decision is whether the variant is valid enough to enter the bench. Brief Intent / A9 / Vision: labels must stay true; a paraphrase that changes meaning (or creates a second valid answer) measures the wrong thing. Severity is BLOCKING for this decision (raised from “one bad item on n=3” because 1/3 of the smoke set is poisoned and the bug is in the shared paraphrase source that also feeds debug8).

**How it arises.** Paraphrases were written from a falsified `original` field that already attributed the musician to the user, then `scripts/build_robustness_bench.py` selected `primary` index 0 into `apply_paraphrases`. Offline acceptance (`scripts/check_variant_acceptance.py`) does not semantically check A9 for D12 (`A9` recorded as “counts logged…”). Executor self-review marked the side-by-side as `label ok`.

**Confidence.** High. Refuted only if clean’s gold dialogue actually has the user naming Manolo García, or if the stage redefines “same meaning” to allow speaker/constraint loss (it does not).

**How to verify or refute.** Diff clean vs d12 questions for `70b3e69b`; grep the gold session for `manolo` by role; list other musician names in that session; re-read A9. Wrong if user turns contain the gold name and no other Catalan musician appears under the paraphrased wording.

**Fix direction.** Fix the rule/source: rewrite `checks/d12-paraphrases.json` for `70b3e69b` against the real clean question (keep assistant attribution and the unity/stance constraint; no answer hints); regenerate d12; re-run acceptance, FakeLLM, EVREC, canary; require self-review to fail speaker/constraint drift. Do not hand-patch the bench row alone.

### #2 Offline acceptance and self-review miss D12 semantics - MAJOR
**What's wrong.** The checks that should gate A9 for paraphrases do not test same-meaning / no-hint / not-near-copy. The HTML self-review for d12 asserts `label ok` on the broken item. So a false “acceptance offline” / “self-review passed” story can accompany an invalid variant.

**Evidence.** `scripts/check_variant_acceptance.py` loops d12 rows only for harness parseability; `acceptance-offline.json` sets `"A9": "counts logged; distractor base-batch prompt match on smoke3"` with `"failures": []`. `mutation-diff-smoke3.html` lines for d12 `70b3e69b` show changed Q but `class="ok">label ok`.

**Why it matters for the goal.** Must-have 2 / A9 / A16: label validity and self-review are how broken mutations are supposed to be caught before bench entry. Severity MAJOR (not BLOCKING by itself): the variant is already blocked by #1; this explains why #1 shipped.

**How it arises.** Acceptance automation never implemented paraphrase semantic checks; self-review compared surface Q/A presence and session counts, not dialogue attribution.

**Confidence.** High.

**How to verify or refute.** Read `check_variant_acceptance.py` for any paraphrase meaning check; open the d12 section of the HTML. Wrong if a check exists that would have failed `70b3e69b` and was not run.

**Fix direction.** Add automated guards (speaker you/I vs `question_type`, require distinctive answer constraints to survive, near-copy ratio thresholds) and treat self-review failures as regenerate triggers.

### #3 D12 “10 paraphrases for Dmitry” sample not present - MAJOR
**What's wrong.** A16 / done test / orchestration require an HTML (or equivalent) sample of **10** D12 paraphrases for human review. The only mutation diff page shows the three smoke3 **primary** applications, not ≥10 paraphrase candidates.

**Evidence.** Brief done test item 6: “D12 sample of 10 ready for Dmitry.” Orchestration executor self-review: “D12: 10 paraphrases.” `checks/mutation-diff-smoke3.html` `<h2>d12</h2>` has exactly three rows (`3d86fd0a`, `70b3e69b`, `a89d7624`). `d12-paraphrases.json` has 24 strings, but they are not presented as the review sample.

**Why it matters for the goal.** Human review is part of the validity path for executor-written paraphrases (plan step: “Dmitry reviews 10”). Missing the sample weakens the done test for this variant. Severity MAJOR for A16 completeness; not BLOCKING alone because #1 already fails validity on content.

**How it arises.** Diff page builder sampled mutated smoke3 rows (primaries), not the paraphrase catalogue.

**Confidence.** High for “10 not shown”; medium on whether a separate unlisted artifact exists (none found under `checks/`).

**How to verify or refute.** `rg -n 'd12|paraphrase' spec/stages/s05-robustness/checks/`; count d12 table rows in the HTML. Wrong if another file lists ≥10 paraphrases with verdicts for Dmitry.

**Fix direction.** Emit a D12-specific review page (or section) with ≥10 paraphrases side-by-side against **real** clean questions, including non-primary candidates.

### #4 No A59 canary for d12 (write-cache claim unshown) - MAJOR
**What's wrong.** Brief A12 / plan: canary is A72 and A59 where write cache is the claim. D12 only changes question text; session bodies are identical to clean, so content-keyed write cache hits are exactly the claim. Only A72 (and an A72 fake sibling) exist for d12; `checks/canaries.json` has `A72__d12_smoke3` but no `A59__d12_*`.

**Evidence.** `ls results/lme/A59__*d12*` → none. `canaries.json` A59 entry is only `noise_smoke3`. Session bodies: deep equality clean vs d12 for all three items (verified). Cache path hashes messages/model/prompt_version/setting without variant/path (`lme/llm.py` `_cache_path`) — so hits are expected but not demonstrated on d12.

**Why it matters for the goal.** A11/A13 for this variant are incomplete for the cache half of “valid + runnable.” Decision text focuses on validity; severity kept MAJOR (not BLOCKING) because labels are the Vision’s first question and #1 already blocks entry—but A59 should land before claiming the variant fully finished.

**How it arises.** Canary sweep covered A72 per mutation; A59 only recorded for noise so far (`fix_plan` SC7: “A59 in progress”).

**Confidence.** High that the run is absent; medium that the stage currently treats A59 as still required for d12 (brief/plan say yes when write cache is the claim).

**How to verify or refute.** Search `results/lme` and `canaries.json` for A59+d12. Wrong if an A59 d12 run exists elsewhere with hit-rate reported.

**Fix direction.** After paraphrase fix, run A59 canary (or replay from clean cache) and record write hit rate on unchanged sessions.

### #5 Mild meaning drift on non-smoke paraphrases in the shared catalogue - NOTE
**What's wrong.** Across ≥10 paraphrases read from `d12-paraphrases.json` (all 24 reviewed for hints/near-copies), no gold answer string is embedded and none exceed ~0.85 SequenceMatcher near-copy vs real clean. Residual risks for later debug8: `26bdc477` primary is close (`ratio≈0.78`) and p[1] shifts “how many trips” → “how often”; `6456829e` p[2] keeps high token overlap (`tok_j≈0.71`). Smoke3 primaries `3d86fd0a` / `a89d7624` are fine for meaning; `3d86fd0a` only adds a mild “first met” presupposition.

**Evidence.** Automated pass over all 24 paraphrases vs real clean questions from `longmemeval_s_cleaned.json` / smoke benches; answer-in-text checks false for all; speaker-flip flags only on `70b3e69b` (see #1).

**Why it matters for the goal.** Catalogue quality affects debug8 when that split enters; not required to block smoke3 beyond #1.

**How it arises.** Hand-written variety without a near-copy / meaning checklist.

**Confidence.** Medium (heuristic thresholds).

**How to verify or refute.** Re-run ratio/jaccard scripts; human-read the cited items.

**Fix direction.** When regenerating paraphrases for #1, also tighten the debug8 set against the same checklist.

### #6 EVREC / FakeLLM / canary numbers are internally consistent but do not validate paraphrase meaning - NOTE
**What's wrong.** Nothing wrong with the arithmetic; the risk is over-reading EVREC 1.0 as “D12 is fine.”

**Evidence.** Independent reconcile: for EVREC run `20261031_123449`, each of 3 predictions has gold `answer_session_ids` inside `retrieved_session_ids` and `recall_at_k=1.0`; `metrics.evidence_recall == n_correct/n == 1.0`. Clean EVREC `A72B__clean_smoke3/20261031_123441_b` likewise 3/3. FakeLLM `20261031_123448`: 3/3, `real_calls=0`. Canary `20261031_125316`: n=1 (`3d86fd0a` only), `real_calls=2` (read+judge), `judge_raw=yes`, answer coffee-shop. Canary never touched the broken `70b3e69b` item.

**Why it matters for the goal.** Expected values for paraphrase EVREC are “near clean”; delta 0 is expected when only the question string changes and BM25 still hits. Validity is A9, not EVREC.

**Confidence.** High.

**How to verify or refute.** Recompute hits from `predictions.jsonl` as above.

**Fix direction.** Keep EVREC as a retrieval sanity check; never treat it as paraphrase QA.

## What I could not check
- **Live browser rendering** of `mutation-diff-smoke3.html` / stability matrix UI — read HTML/markdown sources instead; risk: CSS-hidden content (low).
- **A59 write-cache hit rate on d12** — no run artifact; risk: unexpected batch-prompt miss if some writer path embeds the question (mitigate with #4).
- **Human gold labels for all 24 paraphrases** — auditor judgement + heuristics only; residual risk of subtler drifts beyond #1/#5.
- **Full R1 leak re-scan of reader prompts** — sessions equal to clean, so mutation adds no new gold-field surface; still did not re-diff every method prompt (low residual for this mutation).
- **Costly re-score with a second judge** — not needed for canary n=1; N/A for EVREC proxy.

## Ambiguities and questions
1. **Does “enter the bench” require A59 for d12 before the variant is considered finished, or only label validity?** Reading A: labels only → fix #1 then re-audit; reading B: A12/A13 full canary pair → also need #4. Executor/human should decide; I treated #4 as MAJOR not BLOCKING.
2. **Is the Dmitry “10 paraphrases” sample allowed to be the JSON file itself?** Reading A (orchestration/HTML language): needs a review page with verdicts → #3 stands. Reading B: raw JSON suffices → #3 drops to NOTE. Prefer A given A16’s HTML wording.

## Outside the inventory
- `results/lme/A72B__d12_debug8/` and `data/bench/d12_debug8.json` — same paraphrase source; #1 will poison debug8 until the JSON is fixed.
- Sibling run dirs `A72B__d12_smoke3/20261031_123448` (FakeLLM) and `A72__d12_smoke3/20261031_125315` (fake canary) — expected ladder, fine.
- `checks/stability-matrix.md` row `d12_smoke3` EVREC 1.000 drop +0.000 — matches recomputation; must not be read as accuracy.
- `checks/d12_debug8.log.json` — parallel log; not in smoke3 handoff but shares the rule.
- Working tree is dirty with many other s05 artifacts; this audit scoped to d12_smoke3 but did not assume those other variants are valid.

## What I checked and found clean
- Brief goal/intent/A9/A12/A16 and orchestration per-variant inventory present (audit can proceed).
- A1: recorded original hashes == after == live `sha256` of the four dataset files.
- A2/A3 for d12_smoke3: in-memory `apply_paraphrases(clean_smoke3, primary, seed=42)` deep-equals `data/bench/d12_smoke3.json`; log sha256 matches file; no hand-edit surface beyond the paraphrase map.
- A5: set IDs `sets/d12_smoke3.json` == `sets/smoke3.json` == bench IDs; 0 dropped.
- A6 (non-deletion): answers identical; gold answer content still present in evidence sessions for all three.
- Sessions / dates / public ids / `answer_session_ids` unchanged vs clean (question text only).
- Primary index used for all three smoke3 items; build script maps `paraphrases[primary]`.
- OpenRouter: expectations `openrouter: 0`; paraphrase file executor-written; FakeLLM/EVREC real_calls 0; canary models are free nemotron/laguna routes, not a paraphrase-generation call.
- FakeLLM end-to-end 3/3, 0 real calls.
- EVREC vs clean like-for-like (A72B proxy BM25), n=3/3 both, evidence_recall 1.0, accuracy null, source_tag EVREC.
- Independent EVREC recompute on all three smoke3 items: gold session in retrieved list, mean hit 1.0.
- Canary A72 real: 2 calls (read+judge), correct on `3d86fd0a`, ≤40 calls.
- Cache key construction content-based (messages/model/prompt_version/setting); no variant/path in `_cache_path`.
- ≥10 paraphrases read: no answer-string leaks; no near-copies above the ~0.85 ratio bar outside the meaning failure on `70b3e69b`.
- `3d86fd0a` and `a89d7624` primaries: same ask, same answer, evidence intact.

---

Verdict: **NOT TRUSTWORTHY**  
Blocking: **#1 `70b3e69b` paraphrase meaning / answer uniqueness failure**  
Report path: return-only (read-only auditor); executor should save as `spec/stages/s05-robustness/audits/2026-10-31-audit-experiment-results-d12_smoke3-r1.md` with `sha256:`
