sha256: d63212830e7e5fd8e13145d260fbdfa63da7b87edae22d81b9636a9f56758caf

# audit-experiment-results audit - s05-robustness - 2026-10-31

Snapshot: commit `87ffb01e67f6abfafb27064750c790b298d31b46` (branch `cursor/s05-robustness-trial-f28d`, dirty working tree); scope variant `d12_smoke3` on smoke3 (debug8 paraphrase catalogue supporting); round r2 of 4. Runs: FakeLLM `results/lme/A72B__d12_smoke3/20261031_132804` (n=3, mode=fake, data_sha `6601dbdb…`); EVREC `results/lme/A72B__d12_smoke3/20261031_132805` (n=3, mode=proxy, `source_tag=EVREC`); post-fix real canary `results/lme/A72__d12_smoke3/20261031_134540` (n=1, mode=real); prior Laguna canary `…/20261031_125316` (pre-fix data_sha `628ec32b…`, not treated as post-fix). Key artifacts: `data/bench/d12_smoke3.json` sha256 `6601dbdb24a40151b88f369e99788221355e304b311611062f40255611016137` (mtime 2026-10-31T13:27:37Z); `checks/d12-paraphrases.json` sha256 `84249bb840af70225e7cf9f4e5e6c8884c8ca0551ff7c7e83eef9ae950d620ba`; `checks/evrec/d12_smoke3.json` → evidence_recall 1.0; `checks/d12-paraphrase-review.html` (10 rows, post-fix); `checks/mutation-diff-smoke3.html` (mtime 12:36Z, **pre-fix** d12 rows). Auditor model: **inherit**.

Purpose: Can these results be trusted as evidence for the stage goal (valid labelled variant)? | Decision it feeds: is variant `d12_smoke3` valid enough to enter the bench?

Handoff note: the executor asserted that r1 BLOCKING #1 was fixed and that a Gemma re-canary might still be in flight. Those claims were treated as pointers only and re-checked from raw artifacts.

## Verdict
**TRUSTWORTHY WITH CAVEATS** - the smoke3 D12 bench itself now keeps labels (including the rewritten `70b3e69b`), sessions/answers match clean, and post-fix FakeLLM + EVREC are consistent at 1.0, but A16/process artifacts and the write-cache canary story are still incomplete.

Independently re-read all three smoke3 items. Only the question string changes vs `clean_smoke3`; answers, `answer_session_ids`, dates, and haystack sessions are byte-identical. The r1 BLOCKING speaker/constraint failure on `70b3e69b` is gone from the live bench and from `d12-paraphrases.json` (originals now match clean; all three candidates keep assistant attribution + Spanish-Catalan singer-songwriter + Catalonia–Spain unity; gold `Manolo García` remains uniquely selected vs Marina Rossell / other names in the gold session). Recomputed EVREC on `20261031_132805`: 3/3 gold sessions in `reader_context_ids`, `recall_at_k=1.0` each, mean 1.0 — same as clean smoke3 (delta **0.0 on n=3**). PROXY: EVREC uses `proxy-reader`/`proxy-judge` with `source_tag=EVREC` and `accuracy=null` (not an accuracy claim). FakeLLM `132804`: n=3 in / 3 out / 0 excluded, `real_calls=0`. A post-fix real A72 canary does exist (`134540`, rewritten Q, 2 HTTP calls, judge yes) but used judge fallback `gemma-4-26b-a4b-it:free`, and `canaries.json` still points at the Laguna pre-fix run. Open MAJORs below are about stale self-review HTML, missing A59 cache demo, registry drift, and stale debug8 EVREC — not a return of the label poison.

Blocking, in order of impact:
None.

## Issues

### #1 `mutation-diff-smoke3.html` still shows the broken d12 `70b3e69b` text as label-ok - MAJOR
**What's wrong.** The stage’s smoke3 HTML self-review for D12 was not regenerated after the paraphrase rewrite. It still displays the r1-invalid mutated question and marks it `label ok`, while the live bench and the newer review page show the fixed text. A16’s “HTML diff original vs mutated” artifact therefore does not describe the variant that would enter the bench.

**Evidence.**
- Live bench Q (`data/bench/d12_smoke3.json`, mtime 13:27Z): `Looking back at our Catalonia politics and music discussion, what Spanish-Catalan singer-songwriter example did you give of someone who supports unity between Catalonia and Spain?`
- `checks/mutation-diff-smoke3.html` d12 row for `70b3e69b` (mtime 12:36Z): mutated Q = `From our earlier talk on Catalonia's politics and the arts, which Catalan musician did I bring up?` with `<td class="ok">label ok</td>`.
- `checks/d12-paraphrase-review.html` (mtime 13:26Z) has the rewritten candidates and does **not** contain the old broken string.

**Why it matters for the goal.** Must-have 8 / A16: self-review + HTML diff are how Dmitry and later agents confirm label validity. Shipping a page that still certifies the poisoned wording undermines the validity story even though the JSON bench is fixed. Severity MAJOR (not BLOCKING): raw bench labels look valid; the review artifact is wrong. Severity held at MAJOR for the “enter the bench” decision because Vision’s first question is label truth in the data, which holds — but A16 is unmet for the post-fix snapshot.

**How it arises.** Paraphrase JSON + bench were regenerated; the older combined mutation-diff builder output was left in place.

**Confidence.** High.

**How to verify or refute.** `rg -n 'Catalan musician did I bring up|Looking back at our Catalonia' spec/stages/s05-robustness/checks/mutation-diff-smoke3.html data/bench/d12_smoke3.json`. Refuted if the HTML mutated cell matches the current bench Q.

**Fix direction.** Regenerate `mutation-diff-smoke3.html` (and any other self-review that embeds d12 primaries) from the current bench; keep `d12-paraphrase-review.html` as the ≥10 catalogue sample.

### #2 Offline acceptance still does not semantically check D12 A9 - MAJOR
**What's wrong.** The automated acceptance path still does not test paraphrase same-meaning / no-new-valid-answer / not-near-copy. That is the same process hole that let r1’s BLOCKING item ship with `failures: []`.

**Evidence.** `checks/acceptance-offline.json` records `"A9": "counts logged; distractor base-batch prompt match on smoke3"` and `"failures": []`. `scripts/check_variant_acceptance.py` has no speaker/constraint/near-copy paraphrase checks (`paraphrase`/`speaker`/`near-copy`/`same meaning` absent as semantic gates). `apply_paraphrases` in `lme/mutate.py` only rejects empty/identical text or `contains_answer`.

**Why it matters for the goal.** Must-have 2 / A9: label validity is supposed to be proved by checks, not only by a one-off auditor. Severity MAJOR: content currently looks fixed under manual audit, but the gate that failed once is still open.

**How it arises.** D12 acceptance never grew semantic rules; executor-written paraphrases rely on human/auditor review.

**Confidence.** High.

**How to verify or refute.** Read `check_variant_acceptance.py` for D12-specific meaning checks; re-introduce a deliberate speaker-flip fixture and see whether acceptance fails. Refuted if a check now fails that case.

**Fix direction.** Add automated guards (preserve 2nd-person assistant attribution when clean has it; require distinctive constraints to survive; near-copy ratio threshold; answer-string ban already present) and fail the variant when they fire.

### #3 No A59 d12 canary — write-cache hit on frozen sessions undemonstrated - MAJOR
**What's wrong.** D12 only changes question text; session bodies equal clean, so content-keyed write-cache hits are exactly the cache claim. There is still no `A59__d12_*` run. A72 canaries do not exercise the writer cache.

**Evidence.** `list(Path('results/lme').glob('A59*d12*'))` → `[]`. `checks/canaries.json` A59 entry is only `noise_smoke3`. Session deep-equality clean vs d12 verified for all three smoke3 ids. Cache key blob in `lme/llm.py` `_cache_path` is `{setting, prompt_version, model, role, messages, max_tokens, temperature}` — no dataset name/path — so hits are expected but not shown on this variant.

**Why it matters for the goal.** A11/A12/A13: hit rates reported and canary where write cache is the point. Decision text is validity-first, so this stays MAJOR (not BLOCKING for label entry), but the variant is not fully “FakeLLM → EVREC → canary” complete on the cache axis.

**How it arises.** Canary sweep covered A72 per mutation; A59 only recorded for noise so far.

**Confidence.** High that the run is absent.

**How to verify or refute.** Search `results/lme` / `canaries.json` for A59+d12. Refuted if an A59 d12 run exists with write hit rate on unchanged sessions.

**Fix direction.** Run A59 on `d12_smoke3` (or replay against clean-populated cache) and record per-role hits; expect high write hits on frozen evidence sessions.

### #4 Post-fix A72 canary exists, but registry/policy story is messy - MAJOR
**What's wrong.** Contrary to the handoff’s “may still be in flight” pointer, a real post-fix canary finished at `20261031_134540` on the rewritten bench. However: (a) `checks/canaries.json` and `models-used.json` still advertise the pre-fix Laguna run `125316`; (b) `done-test-snapshot.json` (13:46Z) still lists `A72__d12_smoke3 (re-canary after paraphrase fix)` under `canaries_missing`; (c) the new canary has `fallback_used=true` — configured judge `google/gemma-4-31b-it:free`, used judge `google/gemma-4-26b-a4b-it:free`. Intermediate dirs `132806`/`133417`/`134539` are FakeLLM (`fake-reader`/`fake-judge`, answer `"fake"`), not real canaries.

**Evidence.**
- `134540` manifest: `mode=real`, `data_sha256=6601dbdb…` (matches current bench), Q = rewritten Sophia paraphrase, `real_calls=2`, `accuracy=1.0`, `fallback_used=true`, reader primary Nemotron OK, judge call `fallback_used=true` on 26b.
- `canaries.json` entry for `A72__d12_smoke3` → `20261031_125316`, `judge_model: poolside/laguna-s-2.1:free`, pre-fix `data_sha 628ec32b…`.
- Architecture/base policy: judge primary Gemma 31B; 26B is listed fallback; flagged fallback fails the s02 gate pattern.

**Why it matters for the goal.** A13 needs one sane real canary on the variant under current judge policy. The underlying run is mostly sane (correct coffee-shop answer, 2 calls, post-fix data), but inventories still point at Laguna and the primary judge did not serve — so “canary done under SC8 Gemma” is not cleanly evidenced. Severity MAJOR (handoff explicitly said missing post-fix canary → MAJOR; here the run exists but is under-registered and fallback-flagged). Not BLOCKING for label validity.

**How it arises.** Re-canary completed after check snapshots were written; OpenRouter served the configured Gemma fallback; registries not refreshed.

**Confidence.** High on facts; medium on whether stage policy treats judge-fallback canaries as acceptable “sane” (configured fallback vs gate-fail flag).

**How to verify or refute.** Diff `canaries.json` vs `134540/manifest.json`; inspect `calls.jsonl` models and `fallback_used`. Refuted if registries already cite `134540` with primary 31B and `fallback_used=false`.

**Fix direction.** Update `canaries.json` / models / done-test to `134540`; if primary-judge success is required, re-run until `gemma-4-31b-it:free` serves (or document approved fallback for free-tier 429/empty).

### #5 Supporting `d12_debug8` EVREC is stale relative to the rewritten catalogue - MAJOR
**What's wrong.** Debug8 bench was regenerated with the fixed `70b3e69b` question, but the recorded EVREC run still embeds the old broken question and a pre-rewrite `data_sha`. The stability matrix still cites `d12_debug8` EVREC 0.875.

**Evidence.**
- Current `data/bench/d12_debug8.json` sha256 `f98cb83f…`; Q for `70b3e69b` starts with `Looking back at our Catalonia…`
- `results/lme/A72B__d12_debug8/20261031_123501` `data_sha256=9108b123…` (≠ current); prediction question: `From our earlier talk on Catalonia's politics and the arts, which Catalan musician did I bring up?`
- `checks/stability-matrix.md`: `| d12_debug8 | … | 0.875 | +0.000 |`

**Why it matters for the goal.** Supporting scope for this audit, but the matrix presents debug8 as a current variant score. Stale eval on the poisoned wording is exactly the failure mode catalogue’s “stale or wrong cache/results.” For the smoke3 entry decision this is MAJOR on any claim that uses debug8 numbers; smoke3 EVREC itself was re-run post-fix and matches (`6601dbdb…`).

**How it arises.** Smoke3 FakeLLM/EVREC re-run after rewrite; debug8 EVREC left from 12:35Z.

**Confidence.** High.

**How to verify or refute.** Compare prediction `question` / `data_sha256` to current `d12_debug8.json`. Refuted if a newer EVREC dir matches current sha and rewritten Q.

**Fix direction.** Re-run proxy EVREC on regenerated `d12_debug8` and refresh the matrix cell.

### #6 Residual mild paraphrase drifts in the shared catalogue - NOTE
**What's wrong.** After sampling all 24 catalogue strings plus the 10-row review HTML: no gold answer strings embedded; no SequenceMatcher ratio ≥0.92 vs clean; smoke3 primaries preserve meaning. Mild residuals remain for later debug8 use: `3d86fd0a` adds a “first met” presupposition; `a89d7624` candidate `[2]` shifts to generic “someone heading to Denver”; `26bdc477` primaries are relatively close (`ratio≈0.78`); `0a995998` `[1]` inserts “still”. None of these recreate r1’s speaker/constraint failure.

**Evidence.** Ratio/jaccard scan over `checks/d12-paraphrases.json` vs `clean_debug8` questions; answer-boundary search false for all; `70b3e69b` markers `you` + `unity` + `Spanish-Catalan` + `singer-songwriter` present on all three candidates; gold session has assistant-only `Manolo García`, with Marina Rossell described as “nuanced,” not unity-support.

**Why it matters for the goal.** Catalogue quality for debug8 ladder; not enough to block smoke3 entry given current primaries.

**Confidence.** Medium (heuristic thresholds + auditor reading).

**How to verify or refute.** Re-run similarity scripts; human-read cited candidates against gold sessions.

**Fix direction.** Tighten those candidates when regenerating for debug8 claims.

### #7 EVREC/FakeLLM arithmetic is sound but does not prove A9 - NOTE
**What's wrong.** Nothing wrong with the numbers; risk is over-reading EVREC 1.0 / FakeLLM pass as paraphrase validation.

**Evidence.** Independent reconcile on `132805`: each item’s gold id ∈ `reader_context_ids`; `metrics.evidence_recall=1.0`; clean smoke3 also 1.0 → delta 0. FakeLLM `132804` n=3, `real_calls=0`. Canary n=1 on `3d86fd0a` only (never real-calls the previously broken `70b3e69b`). `a89d7624` gold preference prose is not an exact substring of the evidence session on **either** clean or d12 (LongMemEval-style summary label); D12 did not introduce that.

**Why it matters for the goal.** Expected for question-only mutation when BM25 still hits; validity remains A9.

**Confidence.** High.

**Fix direction.** Keep EVREC as retrieval sanity; rely on paraphrase review + regenerated HTML for meaning.

## What I could not check
- **Byte-identical regenerate (A2) live:** did not re-execute the generator (read-only). Risk: low — log `sha256` equals bench file sha, and primary texts match bench questions; residual risk if generator inputs diverge from committed paraphrases JSON.
- **Live browser rendering** of HTML review pages — sources read as text; risk of CSS-hidden content is low.
- **A59 write hit rate on d12** — no artifact (#3).
- **Whether OpenRouter would serve Gemma 31B on retry** — only the fallback outcome in `134540` is observed.
- **Human gold labels for every non-primary paraphrase** — auditor judgement + heuristics only.

## Ambiguities and questions
1. **Judge-fallback canary acceptability.** Reading A: configured Gemma 26B fallback + correct label ⇒ A13 satisfied. Reading B: Architecture “flagged fallback fails the gate” ⇒ canary not fully sane under SC8 primary. Implies MAJOR #4 stays open under B, closable under A. Executor/human should decide.
2. **Does “enter the bench” require A59 for D12?** Brief A12 says A59 where write cache is the point; D12’s frozen sessions make that point sharp. If human scopes canaries to A72-only for question-only mutations, #3 drops to NOTE.

## Outside the inventory
- Incomplete twin run dirs `A72__d12_smoke3/20261031_132807` and `…/133418` (config/items only, no manifest) — aborted FakeLLM/real twins; do not use.
- Multiple post-fix FakeLLM n=1 dirs (`132806`, `133417`, `134539`) that look like canary attempts but are `mode=fake` — easy to misread as real Gemma canaries from folder timestamps alone.
- `results/lme/A72B__d12_debug8/20261031_123501` stale EVREC (#5), not listed as current in the handoff’s smoke3 focus but cited by the stability matrix.

## What I checked and found clean
- A1: original dataset hashes before/after equal; rehash of current files matches.
- A5: smoke3 ids `3d86fd0a`, `70b3e69b`, `a89d7624` unchanged; 3 kept / 0 dropped; reasons logged.
- Sessions/answers/dates/`answer_session_ids` identical clean↔d12 for all 3 smoke3 items (and all 8 debug8 items).
- `d12-paraphrases.json` `original` fields match clean questions for all 8 ids; smoke3 bench questions equal catalogue primaries.
- r1 BLOCKING `70b3e69b` speaker/constraint issue absent from live smoke3/debug8 bench questions.
- ≥10 paraphrases sampled (review HTML 10 + full 24-catalogue pass): no answer-string leaks; not near-copies at ≥0.92 ratio.
- A4/A13 FakeLLM: post-fix `132804` n=3, 0 real calls, status success.
- EVREC vs clean smoke3: both 1.0, delta 0; independent recompute agrees; PROXY labelled via `source_tag=EVREC`.
- A10 surface for this mutation: no new gold fields; sessions unchanged (R1 not re-litigated beyond that).
- A11 key construction: content/model/prompt_version/setting — not dataset path (demo hit rate still missing → #3).
- Catalogue #1 empty/truncated scored outputs: not applicable to proxy EVREC gold-echo; canary reader answer complete.
- Catalogue #5 denominator: n_in=n_out=3 for FakeLLM/EVREC.
- Catalogue #17 for smoke3 EVREC: data_sha matches current bench (unlike debug8).
