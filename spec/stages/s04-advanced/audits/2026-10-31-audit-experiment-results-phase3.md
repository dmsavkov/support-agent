# audit-experiment-results audit - s04-advanced - 2026-10-31

Snapshot: branch `cursor/s04-doc-paths-823a` @ `1cd0431d916b5b4a48b80b5161e03eb11b9a04de` (HEAD ref; Ask mode blocked `git rev-parse`). Claimable free real runs: `A61/20261030_231906` (manifest `git_sha` `2f8f353b…`, `real_calls=54`, `acc=0.75`), `A59/20261031_005434` (`c464bdaa…`, `real_calls=88`, write HTTP=`72`, `acc=0.75`), baseline `A72/20261030_230800` (`c714303f…`, `real_calls=16`, `acc=0.75`). Canaries: `A59/20261031_000400` `writer_failed`; `A59/20261031_005140` success. Key artifacts: those run dirs’ `metrics.json`, `manifest.json`, `config.yaml`, `predictions.jsonl`, `calls.jsonl`, `writer.jsonl`; `results/lme/_budget/budget_day.json` day=`2026-10-31` count=`137`; approvals hard session cap `200`. Handoff framing (claimable / trunc-fix narrative) noted and disregarded as evidence.

Purpose: Can these phase-3 free-only real debug8 results be trusted as evidence for the stage goal (real D3 ladder + C-TREE, with audited debug8 for proxy top configs)? | Decision it feeds: may these results be logged in EXPERIMENTS.md and used to choose next configs?

## Verdict
**TRUSTWORTHY WITH CAVEATS** — the headline free-only accuracies and call counts recompute from complete n=8 runs with no PROXY and no paid fallback, but they are **not** trustworthy evidence that METHODS-v0.2 D3-b10 or C-TREE v0.2 were measured, nor that either beats A72.

**n per arm:** A61/A59/A72 claimable real — in 8 / out 8 / excluded 0 (`n_errors=0`, `n_scored=8`). Headline delta vs A72: **0.00** on accuracy (all 0.75 = 6/8); binomial SE at p=0.75, n=8 ≈ 15 pts — effect is pure noise. **PROXY:** none on claimable real runs (`manifest.proxies=[]`, `fallback_used=false`, reader/writer/judge all `:free`). A59 FakeLLM `20261030_225623` / proxy `20261031_030621` are `EVREC-degraded` and must stay out of accuracy ranking (handoff correctly excluded them).

What holds: free-only real screens completed; judges/models match across arms; denominators are clean; trunc-split lets A59 finish instead of `writer_failed`. What does not: A61 is L1 session-summary tree only (`layers`/`fanout` never read); A59 write HTTP ≈9/Q vs ladder ≈5; A59 card pieces B-CONSOL / B-FACTSFIRST are absent; item matrix ties A72 on the same two failures. Confidence high on numbers and free-only hygiene; high on C-TREE incompleteness; medium on exact A7 interpretation of “write calls” (HTTP vs writer_calls including cache).

Blocking, in order of impact:
1. A61 is not C-TREE v0.2 (2-layer / fanout unused) (#1)
2. None further for a **Screen only** EXPERIMENTS row that discloses #1–#3. (If the decision were “A61 tested the tree method” or “A59 passes A7 / advance b3”, #1 and #2 become hard stops.)

## Issues

### #1 A61 “C-TREE” is L1 summaries only — layers/fanout are dead config - BLOCKING
**What's wrong.** Plan/METHODS require C-TREE v0.2: layer-1 session summaries + layer-2 period summaries (`fanout=8`, top-down retrieve). A61 config sets `tree: true`, `layers: 2`, `fanout: 8`, but `lme/` never reads `layers` or `fanout`. `build_tree_items` only writes session leaves + `sNNN#sum` nodes. Store for `3d86fd0a` is 55 raw sessions + 55 `#sum` items; no period nodes. Retrieval for `C-TREE` is plain dense TOPK, not hierarchical. This is the flat-tree stand-in pattern under a real method name (A4 / Vision “real as named”).

**Evidence.**
- `configs/archs/A61.yaml` and run `config.yaml`: `layers: 2`, `fanout: 8`.
- `lme/write.py` `build_tree_items` docstring: “session leaves + batched summary nodes (level>=1)”; returns `leveled + nodes` only.
- Workspace search: no `fanout`/`layers` references under `lme/*.py`.
- `A61/…/items/3d86fd0a.jsonl`: `store_item_ids` = `s000`…`s054` plus `s000#sum`…`s054#sum` only.
- `lme/pipeline.py`: `elif store == "C-TREE": ranked_pool = retrieve(..., store="C-DENSE", rank="E-TOPK", ...)`.
- Write cost ~5/Q (`real_calls_by_role.write=38` / 8) matches L1 ≈50/10, not METHODS ≈50/N + 50/8.

**Why it matters for the goal.** Phase 3 must deliver the 2-layer tree (brief scope; plan 3.3). Logging A61 as C-TREE v0.2 would mislead the D7 reader and Dmitry. Severity BLOCKING for method claims / choosing A61 as the tree arm; for a screen row that says “L1 only”, this becomes the required caveat rather than a reason to omit the row.

**How it arises.** Config keys accepted by the YAML schema but never wired into `build_tree_items` / retrieve.

**Confidence.** High. Refute if period `#p*` items appear in stores or code paths consume `layers`/`fanout`.

**How to verify or refute.** `rg 'fanout|layers' lme/`; count `#sum` vs period ids in `items/*.store.jsonl`; compare write/Q to 50/N+50/8.

**Fix direction.** Implement L2 grouping + top-down retrieve, or relabel A61 as “session-summary tree (L1)” / keep `tree=flat` PROXY until done. Do not treat current A61 as METHODS C-TREE v0.2.

### #2 A59 D3-b10 write cost outside A7 ±30% band - MAJOR
**What's wrong.** Acceptance A7: b10 ≈ 5 write calls/Q within ±30% (3.5–6.5). Expected-values stop if >10. A59 claimable run: `real_calls_by_role.write=72` → **9.0 HTTP writes/Q**; `writer_calls=79` (72 HTTP + 7 cache). Inflated by 19 `finish_reason=length` events that trigger batch splits (still counted as truncations). Trunc-split fixed hard-fail; it did **not** restore the ladder cost.

**Evidence.**
- `A59/20261031_005434/metrics.json`: `writer_truncated=19`, `writer_parse_ok=60`, `writer_parse_fail=19`, `real_calls=88`.
- `manifest.json`: `write: 72`, `cache_hits.write: 7`.
- `writer.jsonl`: 19× `"finish_reason": "length"`, 60× `stop`.
- `calls.jsonl`: 19 lines with `"tokens_out": 8000` (hits `writer.max_tokens`).
- Pre-fix canary `20261031_000400`: `status=writer_failed`, `writer_truncated=3`.
- Post-fix canary `20261031_005140`: `status=success` (warm cache).

**Why it matters.** Vision contrast: “D3-b10: 5 write calls/Q…”. A9 requires per-role cost next to accuracy. Severity MAJOR for screen logging (disclose 9/Q); would be BLOCKING if claiming A7 pass or spending on b3/b1 from this as a healthy b10.

**How it arises.** Ultra:free verbose JSON often exhausts 8000 tokens on N=10; split halves batches → more calls than ⌈sessions/10⌉.

**Confidence.** High on counts; medium whether A7 should use cold-cache-only writes (Q1 had 7 cache hits from canary).

**How to verify or refute.** Sum `stage=write` and `cached=false` in `calls.jsonl` / 8; compare to ceil(n_sessions/10). Refute if cold write/Q ∈ [3.5, 6.5].

**Fix direction.** Smaller default N under ultra, higher `max_tokens`, stricter fact caps, or stop/re-tune when truncated rate is high. Do not open b3/b1 on this screen alone.

### #3 A59 missing METHODS card pieces B-CONSOL and B-FACTSFIRST - MAJOR
**What's wrong.** METHODS §7 maps A59 to `A-FACT, B-EXTRACT, B-BATCH(N), B-CONSOL, B-FACTSFIRST`. Run config is extract+batch+hybrid only. No consol/supersede logic; no facts-first+θ fallback. EXTRACT_V2 subject/attribute fields are not in `lme/write.py`.

**Evidence.**
- `A59` run `config.yaml` / `configs/archs/A59.yaml`: `unit: A-FACT`, `write: B-EXTRACT`, `batch: true`, `batch_n: 10`, `store: C-HYBRID` — no consol/factsfirst flags.
- `rg` over `lme/` and `tests/`: no `B-CONSOL`, `FACTSFIRST`, `EXTRACT_V2`, `superseded`.
- Predictions show fact ids (`s008#f1`) via hybrid over facts — partial A-FACT path, not the full card.

**Why it matters.** Intent: “Fidelity to the METHODS card over coverage.” Technically-passing-but-wrong if a stand-in/incomplete method runs under a real name.

**How it arises.** Ladder coded as batch extract into a fact store; consol/factsfirst deferred or never wired.

**Confidence.** High for absence in this tree; medium whether a silent default elsewhere exists (none found).

**How to verify or refute.** Search for superseded tags in `items/*.store.jsonl`; confirm retrieve path has θ fallback. Refute if those appear in the claimable run.

**Fix direction.** Implement or explicitly narrow the A59 card / prediction text to “B-EXTRACT+B-BATCH only” before any Winner/Dead language.

### #4 Zero accuracy delta vs A72; identical failure items; n=8 - MAJOR
**What's wrong.** A59, A61, and A72 all score 6/8. Same wrong items: `370a8ff4` (TR) and `0a995998` (MS). No discrimination for “D3 beats hybrid.” A11 forbids accuracy claims from debug8. SE ≈ 15 pts.

**Evidence.** Recomputed from each `predictions.jsonl` `judge_label`: six `true`, two `false` on the same qids. Metrics `accuracy: 0.75`, `n_correct: 6`.

**Why it matters.** Decision “choose next configs” must not treat 0.75 as a win for A59/A61. For screen: document no lift.

**Confidence.** High.

**How to verify or refute.** Diff per-qid `judge_label` across the three files.

**Fix direction.** Screen row: “A59=A61=A72=0.75, no claim.” Do not open b3/b1 from accuracy. Optional: fix tree/consol then re-screen.

### #5 Writer length truncations still ~24% of A59 writer calls - MAJOR
**What's wrong.** After the “trunc fix,” 19/79 writer attempts still hit `length`. Recovered by split (run succeeds; store non-empty), but truncated batches discard that call’s parse and re-call halves — cost and possible fact loss on the failed large batch.

**Evidence.** Metrics `writer_truncated=19`; `calls.jsonl` `tokens_out: 8000` ×19; runner comment that only empty store hard-fails (`lme/runner.py` ~526–532); `batch_extract_facts` split loop in `lme/write.py` 178–198.

**Why it matters.** Catalogue #1 / brief G8 spirit. Severity MAJOR (not BLOCKING for screen): outputs exist and are scored; quality/cost of the write path is degraded.

**Confidence.** High.

**Fix direction.** Same as #2; also log recovered-split rate in metrics for audits.

### #6 Baseline A72 reader.max_tokens=600 vs A59/A61=1200 - NOTE
**What's wrong.** Like phase-2 audit: A72 screen used 600; D3 arms used 1200. Item outcomes still matched, so this did not create a false D3 win — but comparison is not fully like-for-like on reader budget.

**Evidence.** Run configs: A72 `reader.max_tokens: 600`; A59/A61 `1200`. Reader `tokens_out` on failures are small (abstain / short wrong), not length-truncated at 600 on these two items in A72.

**Why it matters.** Unfair-comparison catalogue #13. Severity NOTE here because delta is still zero.

**Fix direction.** Note in ledger; re-baseline at 1200 if claiming any future lift.

### #7 Small-n / single-seed / A11 - NOTE
**What's wrong.** One seed (42), n=8, no CI. Appropriate only as Screen. Choosing winners or Dead/Promising from this would be BLOCKING (decision upgrade).

**Evidence.** Configs `seed: 42`; brief A11; EXPERIMENTS phase-2 precedent “Screen only (WITH CAVEATS)”.

### #8 FakeLLM / EVREC-degraded A59 not a ranking screen - NOTE (clean if excluded)
**What's wrong.** Proxy `A59/20261030_225623` and later `20261031_030621` report `source_tag: EVREC-degraded`, `evidence_recall: 0.375`, `assembly_drop: 5`. Handoff correctly says not a ranking screen.

**Evidence.** Those `metrics.json` / `manifest.json` (`mode: proxy`, `real_calls: 0`).

**Why it matters.** Already dispositioned in fix_plan trajectory #2. Keep out of EXPERIMENTS accuracy cells.

## Error-analysis pass (open coding, ~24 item-notes across 3 arms × 8)

| Count | Failure type | Notes |
|---|---|---|
| 3/3 arms | MS undercount on `0a995998` (gold 3 → answer 2) | Boots + blazer present in A59 facts (`s019#f3`, `s011#f0`, also `s030#f5`); third item still missed — same as session hybrid |
| 3/3 | TR `370a8ff4` wrong | A72/A59 abstain (A72 `parse_fallback`/`infra_error`); A61 answers **12** vs gold **15** with evidence cited — calendar arithmetic, not retrieval miss (`recall_at_k=1.0`) |
| 1 | A59 TR abstain despite flu/jog facts in store | e.g. `s018#f0` “easing back into jogging after a two-week flu break” — assembly/reading, not empty store |
| several | Duplicate session/fact slots in A59 `reader_context_ids` | Same evidence session repeated (e.g. `answer_19c24c11` ×4) — wastes k |
| 0 | Paid / fallback contamination on claimables | `fallback_used: false` all scored rows |
| 0 | Empty reader answers / n drop | All 8 judged |

No new catalogue class beyond #1–#5; TR calendar miss and MS undercount are stable across write vs raw hybrid.

## What I could not check
- Exact bootstrap CI / paired test (Ask mode blocked shell Python); SE ≈ √(0.75·0.25/8) ≈ 0.153 stated analytically.
- Full train/test leakage vs LongMemEval corpus (standard LME; no stage fine-tune observed).
- Human–judge agreement (no labels).
- Whether every split-discarded truncated batch lost unique facts permanently (would need per-session fact coverage diffs).
- Live `LME_ALLOW_PAID` env (inferred unset from manifests / no paid model ids).
- Commit content of dirty trees (`git_dirty: true` on all claimables).

Risk remaining: dirty trees and different `git_sha`s across A61/A59/A72 weaken bit-reproducibility (catalogue #18 → MAJOR before external report; OK for internal screen).

## Ambiguities and questions
1. **EXPERIMENTS row scope.** Reading A (recommended): one Screen-only phase-3 row for A61+A59 vs A72 with fidelity caveats. Reading B: withhold EXPERIMENTS until C-TREE L2 and/or A7 band fixed. Executor/human should pick; phase-2 precedent supports A if caveats are explicit.
2. **A7 denominator.** HTTP writes/Q (9) vs cold-only vs including cache. Either way A59 is above 6.5 unless one argues expected ~6 for ~55 sessions and ignores split inflation — still outside ±30% of 5.
3. **Is A61 “close enough” for phase-3 tree?** Config claims 2-layer; code is L1. Auditor reading: not METHODS C-TREE v0.2. Human may accept L1 as interim only if labelled.

## Outside the inventory
- `A59/20261031_030621/` — fresh **proxy** EVREC-degraded (0.375), not claimable; inventory/handoff didn’t name this timestamp.
- Failed/partial A59: `234711` validation_failed, `004032` writer_failed; A61 `231402` 1-qid canary success — expected debris.
- No `A60/` dirs (validity ladder arm not run) — fine for “b10 first.”
- Budget `137/200` matches handoff; soft day approvals include `2026-10-31: 200`.

## What I checked and found clean
1. Claimable manifests: `mode=real`, `:free` reader/writer/judge, `fallback_used=false`, `proxies=[]`, `placeholder=false`.
2. Same `data_sha256` / `split_sha256` / `sets/debug8.json` qid order across A59/A61/A72.
3. Same frozen judge prompt hash `lme-official@9e0b455f…`, judge temp effectively 0 via shared base pattern.
4. Metrics accuracy recomputes: 6/8 from `judge_label` on all three claimables.
5. No silent n drop (`n_errors=0`, 8 prediction lines each).
6. Dense backend logged `fastembed` / `BAAI/bge-small-en-v1.5` on claimables.
7. Trunc-fix behavior matches code: pre-fix canary `writer_failed`; post-fix full run `success` with non-empty stores.
8. A59 FakeLLM EVREC-degraded correctly separable from real accuracy.
9. Reader answers non-empty and task-shaped on all 8×3; no stack traces in `answer`.
10. Budget day file count 137 under approved 200 session hard cap.

---

## EXPERIMENTS.md — may phase-3 get a screen row?

**Yes — one append-only Screen only / no claim row** (same bar as `s04-phase2-free-ultra-screen`), **after** executor saves this audit and records CONFIRMED/REFUTED in `fix_plan.md`.

Required notes in the row (not optional):
- A61/A59/A72 = 0.75 (6/8), free ultra + laguna; cite `A61/20261030_231906`, `A59/20261031_005434`, `A72/20261030_230800`.
- **No ranking / Winner / Dead / “D3 works.”**
- A61 = **L1 session summaries only** (`layers`/`fanout` unused) — **not** C-TREE v0.2.
- A59 write HTTP **≈9/Q** (not ≈5); `writer_truncated=19`; B-CONSOL/B-FACTSFIRST not in this run.
- A59 FakeLLM EVREC-degraded **excluded** from accuracy.
- A11: no accuracy claim from debug8.

Do **not** use these results alone to open b3/b1 or to declare the tree arm done.

---

**Verdict:** TRUSTWORTHY WITH CAVEATS 
**Blocking:** #1 A61 ≠ C-TREE v0.2 (for method claims / tree arm choice) 
**Report path:** *(Ask mode — not written; executor should save verbatim to)* `spec/stages/s04-advanced/audits/2026-10-31-audit-experiment-results-phase3.md`
