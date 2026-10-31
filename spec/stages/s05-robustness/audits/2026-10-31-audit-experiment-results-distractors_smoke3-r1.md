sha256: f2a86548f046ae4e2dc6b757fb494ddf4bad5cc2c72732870bb68a1f8834b5f3

# audit-experiment-results audit - s05-robustness - 2026-10-31

Snapshot: run artifacts record commit `7c027b3d98b0dd39a18da45e2f46d911aef8070a` (`manifest.git_sha`, both FakeLLM/EVREC and A72 canary); auditor start HEAD was that same sha on branch `cursor/s05-robustness-trial-f28d`; by report time HEAD had advanced to `612cefa2735207b9527c9fa218271f5366e76f4b` (parallel commits on the branch). Key artifacts: `data/bench/distractors_smoke3.json` sha256 `bab5b07bbb02721649d31a8675a1e83165f0c7799502ab756aa3bfe176e78a58` (mtime 2026-10-31T12:33:20Z); `data/bench/clean_smoke3.json` `c17cd1a4d55c934ffa8ad73c2995bd0bf667f52b7707b36c4621bfee40d7850d`; `data/bench/distractors_smoke3.log.json` / `checks/distractors_smoke3.log.json` identical `d91fb2bcbf6e92a6360243ac3f865e08383ae12d8f3f62fe32cd47f1012dfcab`; `checks/evrec/distractors_smoke3.json` `904d3f0e89e12ca9e23bf123173a2fc6cc1bf25a782c682ce92b9b348175ce11`; `checks/mutation-diff-smoke3.html` `91a51acc49d0f0769749197383e186922271fcb461c2dddb5430acfffb7d799e`; `checks/acceptance-offline.json` `3745e9393a3e162ebbbbc378f18b4e4c206ee1ef5ec73237c44237f0f96ea8fd`; `sets/distractors_smoke3.json` `1de7769d1e9996f50a379f6fb2572177a046c5b8dc0754825ab4ed8b3ef8d4ba` (= `sets/smoke3.json`). Runs: FakeLLM `results/lme/A72B__distractors_smoke3/20261031_123444`; EVREC proxy `…/20261031_123444_b`; A72 canary `results/lme/A72__distractors_smoke3/20261031_124023` (precursor fake `…/20261031_124022`). Model: inherit (no concrete model id exposed in this run’s `run-info`; independence = fresh context).

Purpose: Can these results be trusted as evidence for the stage's goal? | Decision it feeds: is distractors_smoke3 valid enough to enter the bench?

Handoff note: prerequisites (“acceptance offline; FakeLLM+EVREC under A72B__distractors_smoke3; A72 canary 20261031_124023; …”) were treated as claims to falsify, not as evidence. Scope is variant `distractors_smoke3` on smoke3 only.

## Verdict
**TRUSTWORTHY WITH CAVEATS** - distractors_smoke3 is label-valid for bench entry on smoke3: 3/3 kept, filters hold, frozen evidence and survivor public ids untouched, base-batch write prompts byte-identical to clean, regenerate byte-identical, FakeLLM+EVREC vs clean are 1.0/1.0 (Δ 0), A72 canary sane at 2 real calls.

n per arm: **distractors_smoke3 3 in / 3 out / 0 excluded**; clean_smoke3 comparison n=3; canary n=1 (`3d86fd0a`) of 3 by design. Headline free signal: clean EVREC `evidence_recall=1.0` → distractors `1.0` (Δ 0.0); independent recomputation of EVREC for all 3 items also mean 1.0. Components: FakeLLM (`mode=fake`, `real_calls=0`) and EVREC (`mode=proxy`, `source_tag=EVREC`, `real_calls=0`) are PROXY; A72 canary is real (`proxies=[]`, 2 HTTP calls: read+judge). Confidence high on labels/filters/prompts/EVREC/A1–A9 for this variant (full re-read of all 3 items + in-memory regen + independent BM25 EVREC); medium on A11/A12 write-cache empirics because no A59 real canary exists for this variant yet.

Blocking, in order of impact:
None.

## Issues

### #1 Missing A59 real canary for distractors (write-cache claim unproven on a writer) - MAJOR
**What's wrong.** Brief A12 / decision log / plan require a real canary on A72 and, where the write cache is the point, on A59. Distractors are exactly the mutation that freezes survivor sessions and adds a new session with `write_index >= WRITE_INDEX_SUFFIX` so base-batch prompts stay cacheable. `checks/canaries.json` lists A72__distractors_smoke3 (`20261031_124023`, 2 real calls) but no A59 distractors real run. `results/lme/A59__distractors_smoke3/20261031_130600` is `mode=fake` only (`real_calls=0`, `cache_hits.write=0`). `fix_plan.md` still has an open item for “A59 clean→distractors canary re-run after judge switch.”
**Evidence.** `checks/canaries.json` entries; `results/lme/A59__distractors_smoke3/20261031_130600/manifest.json` (`mode: fake`); `fix_plan.md` open line about A59 distractors canary; brief A12.
**Why it matters for the goal.** Label validity for bench entry still holds (offline base-batch prompt equality is strong A11 evidence). But the decision “variant enters the bench” is weakened on the write-cache half of the distractors claim: hit rate on a real writer was not demonstrated for this variant. Severity is MAJOR not BLOCKING because the handoff decision is validity-to-enter-bench, A13’s “one canary” is satisfied by A72, and survivor prompt equality vs clean was rechecked here.
**How it arises.** Judge free-route churn (fix_plan D4/SC8) blocked A59 real progress; distractors A59 left as fake-only.
**Confidence.** High that no A59 real distractors canary exists in the inventory paths. Low that a run exists elsewhere under another name (searched `results/lme/A59__distractors*`).
**How to verify or refute.** `ls results/lme/A59__distractors_smoke3/*/manifest.json` and `jq '{mode,real_calls,cache_hits,question_ids}'` each; refute if any `mode=real` with write-role accounting and reported hit rate on frozen sessions.
**Fix direction.** After judge pin is stable, one A59 real canary on `3d86fd0a` (or replay if a good clean A59 cache exists), report write hits vs new calls for the clean prefix vs the inserted session.

### #2 HTML self-review is shallow for distractors (counts, not inserted content) - MINOR
**What's wrong.** A16 asks for a per-item self-review with label / no-new-valid-answer / change-realistic verdicts. `checks/mutation-diff-smoke3.html` distractors section marks all three `label ok` but only shows Q/A and `sessions=N→N+1`, not the inserted session text or filter rationale. That is enough for smoke session-count sanity, not enough for a human to see that the insert is unrelated.
**Evidence.** HTML distractors table rows for `3d86fd0a`, `70b3e69b`, `a89d7624` — verdict `ok` / `label ok`, mutated column is answer-identical with sessions 56/49/50.
**Why it matters for the goal.** Does not change label validity (this audit re-read every insert). Weakens the human-facing A16 artifact Dmitry is supposed to skim.
**How it arises.** Shared smoke3 HTML generator emits a compact Q/A/count diff for all mutations.
**Confidence.** High.
**How to verify or refute.** Open the distractors `<h2>` section; refute if inserted session snippets and filter notes are present in a newer HTML.
**Fix direction.** Include insert `source_qid` / type / date and a short snippet in the HTML for distractors.

### #3 Smoke3 EVREC is at ceiling on both arms (no discrimination) - NOTE
**What's wrong.** clean_smoke3 and distractors_smoke3 both have EVREC 1.0 (n=3). One distractor (`dist-5d3d2817-4ae45145-0` on `70b3e69b`) enters the top-5 BM25 context without displacing gold. This cannot support a robustness-effect claim; brief already rejects debug8 for such claims, and smoke3 is smaller.
**Evidence.** `checks/evrec/distractors_smoke3.json` (`evidence_recall: 1.0`); clean proxy metrics `evidence_recall: 1.0`; independent recomputation mean 1.0 both arms; saved prediction for `70b3e69b` retrieved list includes the dist session at rank 3.
**Why it matters for the goal.** Fine for a validity gate; dangerous if anyone cites “distractors don’t hurt” from smoke3.
**How it arises.** n=3, easy single-session items, k=5.
**Confidence.** High.
**How to verify or refute.** Recompute EVREC on `distractors_debug8` / larger splits before any drop claim.
**Fix direction.** Keep smoke3 as acceptance-only; use larger splits for effect size.

### #4 On-disk session arrays append distractors out of chronological order - NOTE
**What's wrong.** Each insert is appended at the end of the parallel arrays while its `haystack_dates` value is a mid-timeline gap date, so the raw JSON is not date-sorted (one inversion at the last adjacent pair per item). The harness sorts by date in `to_pair` / `lock_clean_ids`, and after load the insert sits between surrounding sessions (verified).
**Evidence.** Raw indices: insert at last index with earlier date than previous row for all 3 items; after `to_pair`, e.g. `3d86fd0a` gold at i=8, dist at i=33 of 55.
**Why it matters for the goal.** Not a label bug; can confuse hand inspection of the JSON.
**How it arises.** `apply_distractors` appends then relies on loader sort; public/write indexes stay stable for survivors.
**Confidence.** High.
**How to verify or refute.** Diff raw adjacent dates vs `to_pair` order.
**Fix direction.** Optional: write rows already date-sorted while preserving `write_indexes` / public ids (must not break A2 golden sha without regen).

## What I could not check
- **Live A59 write-cache hit rate on distractors under the new judge.** No real A59 distractors run; residual risk that batching/consolidation still rewrites something offline prompt equality doesn’t catch. Needs the A59 canary.
- **Concrete auditor model id beyond “inherit”.** `run-info.originalModelName` was null; recorded as inherit per stage mechanics.
- **Whether parallel HEAD commits after `7c027b3` changed mutate behavior for other variants.** In-memory regen of distractors_smoke3 with current tree still matched disk byte-for-byte; did not re-audit other variants.
- **Dense/hash256 path.** A72B yaml sets `dense_backend: hash256` but store is `C-BM25`; unused for these EVREC runs. Not exercised.
- **Full A10 R1 surface scan of all methods.** Spot-checked that EVREC/canary paths use `PublicInstance` (no gold fields in writer); relied on existing `test_no_leaks` mention in acceptance-offline rather than re-running the suite (would be a write-ish test run). Risk low for this mutation.

## Ambiguities and questions
- **Does “enter the bench” require the A59 write-cache canary for distractors, or is A72 + offline prompt equality enough?** Reading A: A13 one-canary + offline A11 ⇒ enter now (this verdict). Reading B: A12 “A72 and A59 where write cache is the point” ⇒ hold distractors until A59 real canary. Executor/human should pick; fix_plan currently treats A59 as still open.
- **A6 literal “gold answer string still present in evidence” for preference item `a89d7624`.** Strict `contains_answer` is False on both clean and distractors (preference gold is a long descriptive rubric, not a session substring). Reading A: A6 applies to string-answer types; preference is exempt by dataset nature. Reading B: A6 fails on preference. Same on clean ⇒ not a distractors regression. Human should confirm A6 wording for preference.

## Outside the inventory
- `results/lme/A59__distractors_smoke3/` (fake-only) — matters for #1.
- `results/lme/A72__distractors_smoke3/20261031_124022` (fake precursor to the real canary) — expected harness pattern; not a second real spend.
- `data/bench/distractors_debug8.json` + EVREC row in stability matrix (0.875, Δ 0) — out of scope; consistent with smoke3 ceiling story.
- `results/lme/A59__clean_smoke3/20261031_125711` (`status: validation_failed`, 13 real calls, judge path broken) — explains why distractors A59 canary is delayed; not a distractors label issue.
- Branch HEAD moved to `612cefa` during the audit; distractors run manifests still pin `7c027b3`.

## What I checked and found clean
- A1: original dataset hashes in `original-hashes.json` / `original-hashes-after.json` match live files for S/oracle/M/LoCoMo.
- A2: `apply_distractors(clean_smoke3, seed=42, n_insert=1, candidate_pool=full S)` regenerates disk JSON byte-identical (`bab5b07b…`); log inserts match.
- A3/A5: change log has rule ops only; ids = smoke3 ids; 0 dropped; n_in=3=n_kept.
- A4: FakeLLM run 3/3, `real_calls=0`, `n_errors=0`; harness `to_pair` parses all rows.
- A6 (non-preference): gold strings still in evidence sessions; answers/questions unchanged vs clean; preference same failure mode as clean.
- A8 distractors: all non-`dist-*` sessions match clean on content, date, and public id; evidence sessions frozen.
- A9 filters: each insert from other `question_type`; `_near_overlap` / `contains_answer` clean vs gold; no Sophia/coffee, Manolo/Catalan, Denver/Killers keywords in inserts; n_insert=1 as expected.
- Timestamps: gap dates between ordered neighbours; after load, inserts are not inside single gold-session “between min/max” for these non-temporal items; survivors’ dates unchanged.
- Frozen base-batch prompts: first batch and all non-extra windows match clean for all 3 qids (`render_batch_prompt` equality).
- A11 key construction: LLM cache blob is setting+prompt_version+model+role+messages+max_tokens+temperature (no dataset path/name); distractors keep `setting: s` in runs.
- A13 free path: FakeLLM + EVREC vs clean present; stability matrix row distractors_smoke3 1.000 Δ +0.000.
- A14 smoke3 ids: `["3d86fd0a","70b3e69b","a89d7624"]` match sets file.
- A16 HTML exists with all 3 distractors items and per-item verdicts (depth caveat in #2).
- EVREC recomputed independently via FakeLLM `build_items_for_arch` + BM25 `retrieve` + `recall()` for all 3 distractors and all 3 clean: mean 1.0; retrieved lists match saved proxy predictions.
- A72 canary: qid `3d86fd0a`, answer judged correct, recall 1.0, retrieved gold first, 2 real calls (read+judge), write 0, under 40-call stop; dist session present in history but not in top-5 context.
- Empty/error outputs: none in FakeLLM/EVREC/canary predictions for this variant.
- Denominator: metric n=3 matches inputs; canary explicitly n=1 subset.
- Catalogue items 2–3,5–6,10–11,16–17: no config leakage between compared arms beyond intended history_path/variant; ablation N/A; no silent drops; same judge on the one real canary; no train/test leakage mechanism in rule insert; cache not shared incorrectly across arms in these PROXY runs; parsing N/A for EVREC proxy; data version/ids match clean survivors.

---

Verdict: **TRUSTWORTHY WITH CAVEATS**

Blocking:
None.

Report path: return-only (executor saves as `spec/stages/s05-robustness/audits/2026-10-31-audit-experiment-results-distractors_smoke3-r1.md`)
