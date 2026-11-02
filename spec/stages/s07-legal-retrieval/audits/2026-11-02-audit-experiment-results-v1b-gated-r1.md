# audit-experiment-results audit - s07-legal-retrieval - 2026-11-02

sha256: c781486511dc2f8b6e63aea771afba3549a2aa3e11a3007767a508031d1ef98f

Snapshot: commit `c8aaa3ad38166a4e53102415f7dbeb8cbb49a395` (HEAD matches handoff); gated checks `v1b-gated-{plan,status,smoke4-en-real,debug16-en-real,val80-en-real,val80-ru-real}`; runs E4 `en/val80/20261102_011214`, `ru/val80/20261102_015742`; F2 `en/val80/20261102_015342`, `ru/val80/20261102_020108`; debug16 EN `C2 20261102_002137`, `E3 20261102_003404`, `E4 20261102_003840`, `F2 20261102_004659`, `H1 20261102_004840`; D6-short baselines `en/val80/20261101_161949`, `ru/val80/20261101_161955`, `en/debug16/20261101_161802`; budget `results/legal/_budget/v1b_gated_calls.json` `{"calls":419,"cap":500}` sha256 `99b2586cd06c5fc639aeb804ee45f88393f1bc5cffa59939c59bd6ec81f13d63`; day `results/lme/_budget/budget_day.json` `{"day":"2026-11-02","count":419}` sha256 `78fdbf2498b42d04311f033ead9f2da7379afaae810392246dbe7bcf332ebab8`. Key metrics sha256: E4-EN `260b68b51552db1c…5b72cd`, E4-RU `c85a5c237d7c9472…b6d3bad`, F2-EN `4264c958526fe717…05dcab7f`, F2-RU `250834a4b4b9f651…c86c2` (predictions: E4-EN `3846bce5…650075`, E4-RU `a87fd98b…0feea491`, F2-EN `69f96d6c…8cf60e5`, F2-RU `2e42152e…c86c2`). Auditor model: inherit / Composer (cloud Task). Round r1 of 3 (gated scoring).

Purpose: Can these results be trusted as evidence for the stage's goal? | Decision it feeds: are gated v1b val80 conclusions trustworthy enough to pick confirm200 top 1–2 (E4 vs F2), and was the stage-cap stop before confirm justified?

Handoff note: executor claims (E4/F2 deltas, promotions, budget, no confirm200) were treated as claims, not evidence, and rechecked from raw `metrics.json` / `predictions.jsonl` / budgets / `v1b_score.py`.

## Verdict
**TRUSTWORTHY WITH CAVEATS** — Yes for the narrow decision: E4 and F2 are the only val80-scored LLM retrieval arms; E4’s EN lift is real and large enough to justify confirm200 once headroom exists; stopping before confirm at 419/500 (81 left) is justified; F2 is a reasonable second confirm slot mainly for RU complementarity, not as a clear EN winner.

n per arm: smoke4 EN real 4/4/0 parse-infra for all five; debug16 EN 16/16/0 all five; val80 EN E4+F2 80/80/0; val80 RU E4+F2 40/40 with 1 short-doc flagged (D6 headline excludes it; v1b headline does not — see #1). Headline deltas (recomputed from predictions): E4 EN **+6.80 pp** (93.31 vs D6 86.51), bootstrap 95% CI **(+1.93, +12.25)** does not cross 0; F2 EN **+1.02**, CI **(−1.81, +4.02)** crosses 0; E4 RU fair excl-short **−1.47**, CI crosses 0; F2 RU fair excl-short **+4.95**, CI crosses 0. PROXY: none in these real gated runs (FakeLLM was an earlier separate gate; live cache model `nvidia/nemotron-3.5-super-vl:free`, judge Ultra). Confidence high on EN E4 and the cap-stop; medium on F2 as a “winner” and on reported RU deltas.

Blocking, in order of impact:
1. None.

Explicit confirm200 answers (once stage headroom exists):
- **E4-hyde: YES** — justified confirm200 candidate (#1).
- **F2-iter: YES, as #2 only** — justified second candidate for EN/RU tradeoff coverage; not justified as a sole EN winner.
- **Stage-cap stop before confirm: YES** — justified (81 < ~200 calls needed for one confirm200 method under A17 / no waiver).

## Issues

### #1 RU val80 headline mixes denominators with D6-short baseline - MAJOR
**What's wrong.** D6-short RU val80 headline uses `summarize(..., drop_short=True)` → `all.n=39`, recall@64 **91.2474**. Gated v1b scores RU as the mean of **all 40** prediction rows (`v1b_score.py` averages every row; `summarize(rows)` is called without `drop_short=True`), so E4 reports **90.031** and F2 **94.410**, then subtracts the excl-short baseline. Reported deltas (−1.22 / +3.16) are therefore not like-for-like.

**Evidence.**
- D6 RU metrics: `summary.all.n=39`, `unfiltered_n=40`, `unfiltered_recall_at_64=91.4662`; short qid `legalbench-rag-8fae7d75-c219-47de-a075-8892dcedff40`.
- E4/F2 RU metrics: `summary_rows_n=40`, `summary.all.n=40`, flags still show `excluded_short: 1`.
- Independent recompute: E4 mean excl-short **89.7756**, all **90.0312**; F2 excl-short **96.1970**, all **94.4101**.
- Fair paired means vs D6 excl-short: E4 **−1.47**, F2 **+4.95** (both CIs cross 0 at n=39).
- Code: `legal/run.py` uses `drop_short=True` for RU; `legal/v1b_score.py` line ~356 `summarize(rows)` and lines 557–559 mean over all rows; baseline loader reads D6 `summary.all.recall_at_64` (excl-short).

**Why it matters for the goal.** Brief intent requires honest EN/RU comparison; A8 says flagged short RU docs reported separately. Wrong deltas distort the EN/RU tradeoff story used to pick confirm winners. Severity is MAJOR (not BLOCKING) because corrected numbers keep the same qualitative ranking (E4 slightly worse on RU, F2 better).

**How it arises.** v1b gated scorer reimplemented the headline mean without the RU `drop_short` path used by the v1a runner, while still loading the drop-short D6 baseline.

**Confidence.** High.

**How to verify or refute.** 
`python -c` mean of `k.64.recall` over RU preds with/without `short_doc`; compare to `metrics.recall_at_64` and D6 `summary.all`. If v1b headline equals the excl-short mean and baseline matches that denominator, refute.

**Fix direction.** For RU, compute headline with `drop_short=True` (and keep `unfiltered_*` beside it); ensure delta uses the same denominator as D6.

### #2 debug16 “class_fix” promotion does not compare to baseline - MAJOR
**What's wrong.** Promotion uses `class_fix = (count of rows whose FC ∈ method.target_fc) < max(1, n//4)`. That is “few current target-FC labels,” not “fixed named FCs vs D6-short.” E3-decomp was promoted at **−2.00 pp** via this heuristic despite making one `ok→FC4` regression and not clearing target FCs relative to baseline.

**Evidence.**
- `legal/v1b_score.py` `promote()` / class_fix block (~562–566, 495–504); `RECALL_LOSS_MAX=5`.
- E3 debug16: recall 73.028 vs baseline 75.0315; target_fc `FC5,FC2`; bad count **2** < threshold **4** → `class_fix True` → promoted.
- Paired rows: `maud:0304` FC5→FC5 recall↑; `…caeffe19…` **ok→FC4** recall 1.0→0.501.
- C2 promoted because `75.03154293 > 75.0315` (Δ≈**4.3e-5**); all 16 item recalls identical to D6 at k=64.

**Why it matters for the goal.** A11/ladder say promote on beat-baseline or real named-FC fix. A broken gate can burn budget on non-lifts. For *this* decision it is not BLOCKING: C2/E3 val80 were skipped under the stage cap, and E4/F2 both beat baseline on raw recall at debug16. Severity stays MAJOR because the written promotion list (“all five”) overstates method quality.

**How it arises.** Absolute target-FC count used as a proxy for improvement; float inequality used as “beat.”

**Confidence.** High.

**How to verify or refute.** Recompute class transitions vs D6 for E3; if E3 reduces target-FC count vs D6 by a pre-registered amount, refute the “broken” claim (the code would still be mis-described).

**Fix direction.** Define class_fix as paired reduction in target-FC (or named FC→ok) vs baseline; require ε margin for “beat baseline”; do not promote C2-scale float noise.

### #3 F2 EN val80 lift is small, sparse, and CI crosses 0 - MAJOR
**What's wrong.** F2 EN +1.02 pp comes from **7/80** movers (5 up, 2 down), SE≈1.50; bootstrap 95% CI **(−1.81, +4.02)** includes 0. MAUD mean actually falls (57.85→56.70); the gain is mostly CUAD. Treating F2 as an EN “winner” peer to E4 overclaims the evidence.

**Evidence.** Paired recompute vs D6 EN val80; mover list includes `maud:1113 −42.6`, `maud:0445 −58.6`, CUAD `…493ff049… +69.9`, `…5d916ebb… +35.1`. Metrics match claim 87.537 vs 86.5124.

**Why it matters for the goal.** Decision is confirm200 top 1–2. F2 remains plausible as **#2** because RU point estimate favors it and EN is not a clear loss, but EN alone does not justify confirm. Severity MAJOR for “F2 wins EN”; does not block listing F2 as second candidate with caveats.

**How it arises.** Small paired effects on a high-ceiling set (see #4) without uncertainty in the status table.

**Confidence.** High on CI; medium on whether confirm200 would stabilize the sign.

**How to verify or refute.** Rerun the paired bootstrap; if a pre-registered confirm200 CI for F2−D6 excludes 0, the EN caveat softens.

**Fix direction.** Report paired CI / mover counts in the status table; keep F2 as RU-oriented #2, not co-equal EN leader.

### #4 Eval set is near ceiling; only ~17/80 EN items discriminate D6/E4/F2 - MAJOR
**What's wrong.** On EN val80, D6-short already has R@64=1 on **63/80** items (R=0 on 5). Only **17** items show any disagreement among D6/E4/F2. PrivacyQA and ContractNLI sit at/near 100/95 for all three. Most of E4’s +6.8 is MAUD (57.85→80.97) on a handful of queries.

**Evidence.** Per-item matrix over the three arms; per-sub means above; largest E4 gains `maud:1035 +100`, `maud:1446 +96`, `maud:0967 +93`; losses `maud:1113 −56`, `maud:0026 −50`.

**Why it matters for the goal.** Brief wants methods that fix failure classes, not leaderboard noise. Ceiling shrinks effective n; catalogue §8 flags <~20% discriminating items. Here ~21% — borderline. E4’s MAUD story still looks real (multiple large FC5/FC2/FC4→ok moves), so not BLOCKING for picking E4.

**How it arises.** Strong D6-short stack + k=64 on mini val80.

**Confidence.** High on counts; medium on whether confirm200 (n=200) will stay saturated.

**How to verify or refute.** Count items with R<1 under D6 on confirm200; if >> half remain imperfect, the ceiling caveat shrinks.

**Fix direction.** Lead with MAUD/CUAD and FC transitions; avoid over-reading overall pp on EN.

### #5 val80 check JSON keeps only the last method (E4 missing) - MAJOR
**What's wrong.** `checks/v1b-gated-val80-en-real.json` and `…-ru-real.json` each contain **only `F2-iter`**. E4 val80 results exist on disk and in `v1b-gated-status.md`, but the machine-readable phase checks do not list E4. `run_gate` writes a fresh `methods` dict per invocation, so separate per-method CLI runs overwrite prior methods.

**Evidence.** 
`jq 'keys'` → EN/RU methods `["F2-iter"]` only; stage_calls 339 / 419 still imply E4’s 80+40 were billed (`179+80+80=339`, `339+40+40=419`). Folders `results/legal/v1b/E4-hyde/{en,ru}/val80/...` present with matching recalls. Commit `eca6c87` message references both EN arms before later overwrite.

**Why it matters for the goal.** Orchestration inventory points auditors/later agents at check JSON; missing E4 would look like “only F2 ran.” Raw metrics save the decision, so MAJOR not BLOCKING.

**How it arises.** One check path per phase/lang/mode; no merge-across-invocations.

**Confidence.** High.

**How to verify or refute.** If a regenerated check contains both E4 and F2 payloads with the same folders/recalls, the archival gap is fixed.

**Fix direction.** Merge methods into the check file by method id, or write `v1b-gated-val80-*-{method}.json`, or always pass both methods in one process.

### #6 `predictions.jsonl` labels every row `arm: D6-short` and per-row `llm_calls: 0` - MINOR
**What's wrong.** Retrieval method preds set `row["arm"] = STACK` (`D6-short`) and do not record per-query LLM call counts (always 0), while metrics `method` is E4/F2. Easy to misread as “ablation identical to parent.”

**Evidence.** All E4/F2 val80 preds: `arm=D6-short`, `llm_calls=0`; yet paired k64 dicts differ from D6 on every item (`identical_k64=0`) and recalls move. Cache under `cache/llm/legal/query/` holds HyDE/decomp-like texts from `nemotron-3.5-super-vl:free`, `finish_reason=stop`, 0 empties / 0 truncations in 388 query files sampled exhaustively for empty/length.

**Why it matters for the goal.** Reproducibility / auditability (catalogue §3 false alarm risk). Not BLOCKING because metrics.method + paired diffs prove the factor changed.

**How it arises.** Scorer reuses stack name for `arm`; call accounting only in GateState / stage budget.

**Confidence.** High.

**How to verify or refute.** Diff recalls vs D6; if identical, the method truly no-op’d (then escalate to BLOCKING).

**Fix direction.** Set `arm`/`method` to E4/F2; attach `call_meta` or per-qid call counts from `_chat`.

### #7 Multi-method phase `payload.llm_calls` is cumulative GateState, not per method - MINOR
**What's wrong.** debug16 payloads show C2 64, E3 80, E4 96, F2 112 — monotonic cumulatives inside one `run_gate` process (`"llm_calls": state.calls`), not per-method bills. Status table’s method call column (96/20/etc.) is a separate reconstruction and should not be naively read from those payload fields.

**Evidence.** `v1b_score.py` assignment at payload build; debug16 `state.calls=130` after all retrieval methods; H1 uses `summary.real_calls` (2) correctly. Val80 single-method runs happen to show correct 80/40 because each process started fresh.

**Why it matters for the goal.** A14 wants new vs cached calls per report. Misread cumulatives distort cost attribution. Stage total 419 is still consistent with budget files.

**Confidence.** High.

**How to verify or refute.** Diff `state.calls` after each method vs payload.llm_calls in a multi-method debug16 check.

**Fix direction.** Store `llm_calls_method` (delta) and `llm_calls_stage` separately; log cache hits.

### #8 No per-run resolved config/manifest in v1b run folders - MINOR
**What's wrong.** Each gated run folder has only `metrics.json` + `predictions.jsonl` (no `config.yaml` / `manifest.json` / prompt pin). Resolved model is recoverable from cache entries and code defaults, not from the run artifact.

**Evidence.** `ls` on E4/F2/H1 folders; ARCHITECTURE expects richer run metadata on the main track.

**Why it matters for the goal.** Catalogue §18 reproducibility. Prior s07 audits already noted this pattern.

**Confidence.** High.

**Fix direction.** Write method id, model, prompt_version, stack arm, split hash, mode, and call/cache stats into each run folder.

### #9 H1 reading check is only at debug16; val80 skipped; answers often NOT_FOUND - NOTE
**What's wrong.** H1 debug16 judge yes-rate **75%** (12/16 True), guards OK, batched Ultra@8. Reading cache includes multiple `NOT_FOUND` completions. H1 val80 not run (budget). Brief A16 / done-test want debug16 then val80.

**Evidence.** H1 metrics `judge_yes_rate=75`, `guard_errors=[]`, `real_calls=2` (two batches of 8); preds all `real:true` with labels; read cache samples.

**Why it matters for the goal.** Stage completeness, not the E4/F2 confirm pick. NOTE for this decision.

**Fix direction.** Run H1 val80 when headroom/day budget allows; keep NOT_FOUND as allowed behavior but report rate.

## What I could not check
- **Live provider non-determinism / second seed.** No re-call (read-only, no API). Risk: F2 EN sign flips; mitigate with confirm200 + CI.
- **Full prompt text ↔ cache key binding for every qid.** Cache stores outputs + `prompt_version`, not full prompts in the sampled files. Risk: wrong prompt reuse; mitigate by logging prompt hash per call_meta.
- **Human agreement for H1 judge.** s06 Ultra@8 assumed validated per AP5; not re-audited here.
- **Whether confirm200 would need >200 calls for F2** (follow-ups). Plan/status assume ≥200; F2 debug16 payload cumulatives suggest iterative extras possible. If F2 confirm costs ≫200, headroom math changes — verify from `call_meta` before scheduling.
- **Executor “LLM token pools” exact 129,815 attribution.** Not needed for the confirm decision; call counters reconciled instead.

## Ambiguities and questions
1. **Is F2 a confirm winner or an exploratory second?** EN CI crosses 0; RU favors F2 but n=39 and CI crosses 0. Reading A: confirm both E4+#2 F2 for language coverage. Reading B: confirm E4 only until F2 shows a CI-clear lift. **Human/executor should choose**; this audit allows both under caveats, with E4 mandatory.
2. **Stage cap 500 vs brief default 300.** D11/AP5 in `fix_plan.md` authorize 500 for gated scoring. Reading A: A14 satisfied via fix_plan approval. Reading B: brief expected-values line still says stop >300. **Treat 500 as governing for this ladder**; update brief/OPEN if humans want the text matched.
3. **Skip C2/E3/H1 val80 permanently?** Given #2, skipping C2/E3 looks correct. H1 val80 remains a done-test gap, separate from confirm retrieval winners.

## Outside the inventory
- Older v1b smoke4 timestamp folders (FakeLLM / earlier real) under each method — superseded by `20261102_00*` real runs; not harmful.
- Pre-existing v1a `confirm200` folders under D6-short/B5/etc. — out of scope; no `results/legal/v1b/**/confirm200` (good: A17 not violated).
- `checks/v1b-gated-smoke4-en-fake.json` — prerequisite FakeLLM gate; consistent with handoff, not re-scored here.
- Query cache file count **388** vs status “384” — minor drift after RU; no empty/truncated issue found.

## What I checked and found clean
- Snapshot commit matches handoff; budgets 419/500 and day 419 agree across stage file, day file, and val80-ru `stage_calls`.
- smoke4 real: 0 parse / 0 infra in check state; all five methods present.
- debug16 EN: 16 preds each; promotions list all five; E4 +10.89 and F2 +3.23 vs D6 recomputed exactly.
- val80 EN/RU id sets match frozen `splits/val80.json`; RU = EN CUAD+ContractNLI id parity.
- E4 EN metrics recall equals independent mean of prediction `k.64.recall` (diff ~1e-14); sample items `maud:1035`, `maud:1113`, `privacy_qa:0003` agree with D6 contrasts.
- Executor headline EN numbers for E4/F2 match raw metrics; RU point estimates match raw (but see #1 for delta fairness).
- No confirm200 v1b run (A17 respected); headroom 81 < 200 → stop justified.
- Query/read/judge caches: model pins as planned; finish_reason all `stop` in scanned sets; no empty texts.
- One-factor stack: methods run on declared `stack: D6-short`; paired diffs show retrieval changes beyond label noise for E4/F2.
- H1 guards/invariants ok on debug16; judge batch size 8 recorded.

---

**TRUSTWORTHY WITH CAVEATS** — E4 yes for confirm200; F2 yes as #2 with caveats; stage-cap stop yes. 
Blocking: None. 
Report path (executor to save verbatim): `spec/stages/s07-legal-retrieval/audits/2026-11-02-audit-experiment-results-v1b-gated-r1.md`
