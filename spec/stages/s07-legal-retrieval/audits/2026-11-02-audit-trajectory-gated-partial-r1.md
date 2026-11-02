# audit-trajectory audit - s07-legal-retrieval - 2026-11-02

sha256: 8c1c8f54b02c36a27c75635b9f3576de62cc8410e56a5bd9dcdae2b4f1f2393a

Snapshot: commit `51eaf542c33869605fdb7f63c9c627e6934ff1d5` on `cursor/s07-v1b-gated-scoring-237c`; gated stage budget `results/legal/_budget/v1b_gated_calls.json` `{"calls":419,"cap":500}` sha256 `99b2586cd06c5fc6…`; day `results/lme/_budget/budget_day.json` `{"day":"2026-11-02","count":419}` sha256 `78fdbf2498b42d04…`; prior canary budget still `results/legal/_budget/v1b_calls.json` `{"calls":6,"cap":300}`; checks `v1b-gated-{plan,status,smoke4-en-fake,smoke4-en-real,debug16-en-real,val80-en-real,val80-ru-real}` (val80 EN/RU sha256 prefixes `5997493c…` / `062702de…`); runs E4 EN `results/legal/v1b/E4-hyde/en/val80/20261102_011214` / RU `…/015742`; F2 EN `…/F2-iter/en/val80/20261102_015342` / RU `…/020108`; debug16 EN C2/E3/E4/F2/H1 under `20261102_002137`…`004840`; D6-short baselines EN `20261101_161949` / RU `20261101_161955`; splits `val80.json` / `confirm200.json` sha256 prefixes `69c9de45…` / `6f2e433d…` (unchanged); scorer `legal/v1b_score.py` sha256 prefix `0719d846…` (D12 landed); results audit `audits/2026-11-02-audit-experiment-results-v1b-gated-r1.md` sha256 prefix `4ce074cd…` (TRUSTWORTHY WITH CAVEATS). No v1b `confirm200/` dirs. Auditor model: inherit / Composer (cloud Task). Round r1 of 3 (post-gated val80 partial close).

Purpose: given everything executed in s07 through gated v1b val80, should the executor CONTINUE, ADJUST, or STEP BACK? | Decision it feeds: continue, adjust, or step back after gated v1b val80 without confirm200 (confirm200 blocked by stage cap)?

Handoff note: executor claims (E4 confirm#1 yes; F2 #2 with caveats; stage-cap stop justified; mid-v1b hold lifted; no A17 waiver; done-test NOT claimed; D12 landing; budgets 419/500 and day 419) were treated as claims, not evidence, and rechecked from raw metrics/predictions/budgets/code/fix_plan. No provider API calls.

## Verdict
**ADJUST** — the gated ladder through val80 is on course and the stage-cap stop before confirm200 is correct and non-wasteful, but the executor must not keep launching real calls under the current 500 cap; the human has to choose confirm200 headroom (or an explicit stop without confirm) before the trajectory can answer A17 / done-test item 8.

What holds: FakeLLM→real smoke4→debug16→val80 for promoted retrieval methods only; call waterfall `49 → 179 → 339 → 419` reconciles with method `llm_calls` on disk; 0 parse/infra; E4 EN +6.80 (bootstrap 95% CI does not cross 0) is a real MAUD-driven lift and a justified confirm#1; F2 is a caveat-laden #2 (EN CI crosses 0; RU fair +4.95); mid-v1b hold was lifted under AP5; no A17 waiver; done-test is not claimed; D12 scorer fixes (RU `drop_short`, promote ε / paired FC, check merge) are in `legal/v1b_score.py` and rebuilt val80 checks now contain both E4 and F2. What does not hold as “continue as planned”: 81 stage headroom cannot fund even one confirm200 (~200 EN calls at ~1/query), and waiting for the next UTC day resets only the day counter, not the stage counter. Confidence high on the stop and on E4#1; medium on spending a second confirm seat on F2.

Blocking, in order of impact:
1. Stage headroom 81 < confirm200 need → human must raise cap or stop without confirm (#1)

### Alternatives (required for ADJUST)
**(a) Raise stage ≥ ~620 and run confirm200 for E4 only (recommended).** Cost ≈ 200 EN calls (optionally +~100 RU if RU confirm is desired). Day soft headroom today is 331, so day is not binding if done on 2026-11-02; otherwise next UTC day + stage bump. Answers A17 for the clear v1b winner; leaves F2#2 and H1 val80 as a separate spend decision. Risk: low for E4; does not complete done-test §7 (H1 val80) or a second confirm.

**(b) Raise stage ≥ ~820–1000 and confirm E4 + F2 (and optionally H1 val80).** Cost ≈ 400 EN confirm calls (+ RU / H1). Fuller toward done-test §7–8. Risk: F2 EN signal is weak (CI crosses 0; MAUD slightly worse than D6); a second confirm may mainly buy RU complementarity, not an EN win. Higher spend for lower information than (a).

**(c) Stop the stage here without confirm200.** Cost 0. Record provisional val80 winners; escalate incomplete done-test §8 and lingering A17 history to the human (SPEC-CHANGE or explicit “val80-final” acceptance). Risk: later agents may treat val80 as confirmed; A17’s “once for final winners” stays unmet for v1b.

Recommend **(a)**. Do not spend the leftover 81 on C2/E3/H1 pilots — corrected promote would HOLD C2/E3, and 81 cannot finish H1 val80 honestly under the reading-check path.

Re-check this audit after confirm200 for E4 lands (or is explicitly waived), or before any stage-cap raise is spent, or if `v1b_gated_calls` / day count moves without a matching check row.

## Issues

### #1 Stage headroom blocks confirm200; next action is human - BLOCKING (for this decision)
**What's wrong.** Gated plan step 4 is confirm200 once for top 1–2. Stage used is 419/500 (headroom 81). One EN confirm200 method at the observed ~1 real call/query needs ~200 calls. The stop is therefore mandatory under the current cap; “continue the ladder” is impossible without a human change.

**Evidence.**
- `results/legal/_budget/v1b_gated_calls.json`: `{"calls":419,"cap":500}`.
- Waterfall from check `stage_calls`: smoke4 real 49; debug16 179 (+130); EN val80 E4+F2 `llm_calls` 80+80 → 339; RU 40+40 → 419. Matches commit messages and status table.
- `find results/legal/v1b -type d -name confirm200` → empty.
- Day count 419; soft remaining 331 — day is not the binding constraint; stage is.
- Independent paired bootstrap EN: E4 Δ+6.80 CI≈(+1.83,+12.44) no zero; F2 Δ+1.02 CI≈(−1.83,+4.04) crosses 0.

**Why it matters for the goal.** Decision it feeds is exactly “confirm200 headroom vs stop.” Brief A17 + done-test item 8 require confirm for final winners. Severity BLOCKING for that decision (not for trusting val80 numbers).

**How it arises.** Cap 500 (D11/AP5) was sized for smoke+debug+val80 of several methods; promoting two retrieval arms through EN+RU val80 left <200.

**Confidence.** High.

**How to verify or refute.** If stage cap is raised and a v1b confirm200 folder appears with ~200 billed calls, or if the human SPEC-CHANGEs done-test to skip confirm, this issue closes.

**Fix direction.** Human chooses (a)/(b)/(c) above; executor must not invent headroom.

### #2 A17 still unresolved from prior confirm rounds; no waiver - MAJOR
**What's wrong.** Brief A17: confirm200 only for the final 1–3 winners, once. Prior trajectory (#2) already flagged five method arms across two rounds. AP5 named stack ≤3 and explicitly **no A17 waiver**, but did not erase the historical overshoot. This partial close correctly avoids a *new* A17 breach (no v1b confirm yet), yet the acceptance rule remains unsatisfied for the stage as a whole.

**Evidence.** `checks/confirm200.md` lists D6-short, D6-route, B1-2000, B5-parent, B4-sent (+ reference). `fix_plan` AP5: “No A17 waiver.” Status: “No A17 waiver.” No SPEC-CHANGE on A17 in `fix_plan` SPEC-CHANGE table (only SC1/SC2).

**Why it matters for the goal.** Intent limits confirm to a small final set. Stack pick (D6-short / D6-route / B1-2000) partially answers “≤3,” but “once” is already broken historically. Severity MAJOR for done-test / close hygiene; not BLOCKING for stopping now.

**How it arises.** Wave1 confirm then wave2 confirm under D6/D8 before AP5 narrowed the stack.

**Confidence.** High on the count; medium on whether human considers AP5 stack pick sufficient closure.

**How to verify or refute.** Explicit A17 waiver / SPEC-CHANGE, or a written “historical confirms are documentation-only; sole v1b confirm is E4 (and maybe F2).”

**Fix direction.** Keep v1b confirm to 1 (preferable) or 2 under (a)/(b); do not add more 0-call confirms.

### #3 H1 reading check not on val80; done-test incomplete - MAJOR
**What's wrong.** Must-have 9 / A16 / done-test §7 require reading check on debug16 **then val80**. H1 completed smoke4+debug16 (judge yes 75%, guards OK, 2 real calls on debug16) but was not run on val80. Status correctly lists this as an open gap; done-test is not claimed.

**Evidence.** H1 folders only under `smoke4` and `debug16`. Val80 check methods = `{E4-hyde, F2-iter}` only. `fix_plan` open item D11 still open. Status “Open decisions” #3: H1 val80 when headroom exists.

**Why it matters for the goal.** Vision explicitly includes a small reading check. Skipping it leaves the LLM phase half-done even if E4 confirms. Severity MAJOR for stage close; not BLOCKING for the confirm200 ranking decision (H1 is not a retrieval competitor).

**How it arises.** Stage budget prioritized E4/F2 val80; H1 val80 deferred; then headroom collapsed.

**Confidence.** High.

**How to verify or refute.** Presence of `results/legal/v1b/H1-read/{en,ru}/val80/*/metrics.json` with Ultra@8 judge invariants.

**Fix direction.** After (a), schedule H1 val80 only with explicit remaining headroom; do not burn leftover 81.

### #4 F2 as confirm#2 is weak on EN; RU-oriented only - MAJOR (for spending a second confirm)
**What's wrong.** Status proposes F2 as confirm200 #2. EN lift +1.02 with CI crossing 0; MAUD mean falls vs D6 (57.85→56.70); CUAD carries the EN gain. RU fair excl-short +4.95 also has CI crossing 0 at n=39. Treating F2 as a peer EN winner would overclaim; as a RU-complement #2 it is plausible but not compulsory.

**Evidence.** Independent bootstrap (this audit) matches results-audit ranges. Per-sub EN: E4 MAUD +23.12, F2 MAUD −1.15; F2 CUAD +5.25. Results audit #3/#4 (ceiling / sparse movers) still apply after D12 (numbers unchanged).

**Why it matters for the goal.** Decision severity rises because alternative (b) would spend ~200 more calls on a soft signal. For alternative (a) this is a caveat, not a blocker.

**How it arises.** High D6 ceiling on PrivacyQA/ContractNLI; small n of discriminating items.

**Confidence.** High on EN weakness; medium on whether confirm200 would stabilize F2’s RU edge.

**How to verify or refute.** F2−D6 confirm200 paired CI excluding 0 (esp. RU) would strengthen #2; EN-only confirm staying near 0 would refute spending the seat.

**Fix direction.** Prefer (a); only buy F2 confirm if the human weights RU complementarity.

### #5 Historical debug16 promote-all was wrong; operationally mitigated; D12 fixes code - MINOR (was MAJOR at results audit)
**What's wrong.** Stored `v1b-gated-debug16-en-real.json` still lists promotions of all five methods, including C2 (Δ≈4e−5) and E3 (−2.0 via broken absolute FC heuristic). Val80 correctly ran only E4+F2. Current `promote()` requires `BEAT_EPS=0.5` or paired target-FC drop; recomputing on stored debug16 rows → promote C2/E3 **False**, E4/F2 **True**, H1 True.

**Evidence.** Debug16 `state.promotions` length 5. Recompute via `legal.v1b_score.promote` + `_class_fix_vs_baseline` on disk predictions. D12 row in `fix_plan` status done. Code contains `BEAT_EPS`, `after < before`, `_merge_check`.

**Why it matters for the goal.** Inventory still shows a misleading promotion list; risk is future agents re-running from the JSON without reading status. Not BLOCKING because val80 spend avoided C2/E3.

**How it arises.** Pre-D12 promote heuristic + float compare; later manual method filter for val80.

**Confidence.** High.

**How to verify or refute.** Re-run debug16 promote with current code (0 new calls if FakeLLM/cached) and compare promotions list.

**Fix direction.** Rewrite debug16 check `promotions` with corrected gate, or stamp “historical; superseded by D12.”

### #6 Brief default v1b cap 300 vs gated 500 - NOTE
**What's wrong.** Brief A14 / expected values default stage total ≤300 unless approved in `fix_plan`. D11/AP5 approved 500 and billed 419. That is allowed by A14’s “unless approved,” and is recorded as deviation D11, but there is no SPEC-CHANGE updating the brief OPEN default, and the old `v1b_calls.json` cap 300 still sits beside the gated file.

**Evidence.** Brief A14; `v1b_gated_calls.json` cap 500; `v1b_calls.json` still `6/300`; SPEC-CHANGE table has no A14 row.

**Why it matters for the goal.** Hygiene for later readers reconciling 419 with “≤300.” Not a stop trigger given AP5/D11.

**How it arises.** Separate gated budget file after hold lift.

**Confidence.** High.

**How to verify or refute.** SPEC-CHANGE raising default, or clear note that gated 500 supersedes canary 300 for this ladder.

**Fix direction.** One-line SPEC-CHANGE or APPROVAL cross-link; avoid double budget semantics.

### #7 plan.md edited after freeze (again) - MINOR
**What's wrong.** Freeze commit `db323e6`; `plan.md` still changed in D11 (`b87f4fa`) to point at `v1b_score.py`. Prior trajectory already marked this class of edit MINOR (`fix_plan` wins).

**Evidence.** `git log db323e6..HEAD -- plan.md` includes `b87f4fa`. Diff is a one-line hold-lift / D11 pointer, not a silent method redesign.

**Why it matters for the goal.** Process drift only; behaviour lives in code + fix_plan.

**Confidence.** High.

**How to verify or refute.** If further plan edits change arms/caps without fix_plan rows, promote severity.

**Fix direction.** Keep behavioural changes in `fix_plan` only.

## What I could not check
- **Main-track pytest suite green at this snapshot.** Did not re-run the full suite (expensive / out of read-only preference for long tests). Risk: silent main-track break since last recorded pass. Check: run the project’s usual main-track tests + import guard.
- **Per-call cache hit/miss ledger for every billed call.** Role caches exist (`query` 388 / `read` 21 / `judge` 27; 0 empty / 0 `finish_reason=length` in query). Authoritative accounting is the stage counter, not a reconstructed hit rate. Risk: understated recomputes. Check: instrument hit/miss in future runs.
- **Live OpenRouter billing equality to 419.** Only local counters. Risk: desync if a call failed after increment or vice versa. Counters are internally consistent across phases.
- **Official published-baseline gap write-up for v1b winners.** Still a done-test §8 piece beyond confirm tables. Not needed to decide headroom vs stop.

## Ambiguities and questions
1. **Does “final 1–3 winners” for A17 mean stack arms (D6-short/route/B1) or v1b LLM methods (E4/F2)?** Reading A: stack already chosen; v1b confirm is a separate final for LLM arms → (a) with E4 only is cleanest. Reading B: all confirms across v1a+v1b share one 1–3 budget → already overspent; only human waiver unlocks more. **Human decides.** Implications: under A, proceed (a); under B, prefer (c) or waiver before any confirm.
2. **EN vs RU weight for the #2 seat.** If EN-primary, skip F2 confirm. If bilingual story matters, (b) or RU-only F2 confirm. **Human decides** (status open decision #2).
3. **Is done-test §7 H1 val80 required before STOP→human, or can H1 stay debug16-only with a SPEC-CHANGE?** **Human decides.** Affects whether (a) alone can close the stage.

## Outside the inventory
- Full `results/legal/v1b/**` run tree (smoke/debug/val80) — essential raw evidence; inventory named “all s07 runs” broadly, but paths are under `results/legal/v1b/` not only `checks/`.
- `cache/llm/legal/{query,read,judge}` — used for emptiness/truncation spot-check.
- Stale parallel budget `results/legal/_budget/v1b_calls.json` (6/300) beside gated 419/500 — easy to misread.
- `spec/EXPERIMENTS.md` row `s07-v1b-gated-val80` (still says “pending audit” / raw RU deltas) — should be refreshed after this trajectory + results audit.
- Prior `audits/2026-11-01-audit-trajectory-final-r1.md` (ADJUST mid-hold) — context for hold lift; not a substitute for this partial close.

## What I checked and found clean
- Call waterfall 49/179/339/419 reconciles with per-method `llm_calls` and both budget files (stage + day = 419).
- No new real LLM runs after budget mtime 2026-11-02 02:01:04Z (newest v1b metrics = F2 RU 02:01:08).
- Prediction row counts: EN val80 80/80, RU 40/40, debug16 16 — match splits.
- Split files sha256 unchanged vs prior trajectory snapshot prefixes; no redraw after results.
- Parse/infra errors 0 across smoke4 real, debug16, val80 checks.
- E4 EN paired Δ and CI independently recomputed; sign and magnitude match status/results audit.
- RU fair excl-short deltas E4 −1.47 / F2 +4.95 match rebuilt check `delta_vs_d6_short_fair` after D12.
- Corrected promote on stored debug16 holds C2/E3 and keeps E4/F2 — matches status narrative.
- No v1b confirm200 executed (A17 not newly violated this ladder).
- Mid-v1b hold lift recorded as AP5 done; status/plan/D11 agree.
- Done-test not claimed (`fix_plan` D11 open; status “confirm pending headroom”).
- `lme/` shows no `import legal` / track import into core (spot grep).
- Query cache sample: 0 empty, 0 length-truncated responses among 388 files.
- Results audit verdict TRUSTWORTHY WITH CAVEATS is consistent with raw numbers; D12 addressed its #1/#2/#5 class issues in code/checks.

## Executor-claim verification (this round)
| Claim | Verdict |
|---|---|
| E4 confirm#1 yes | **Confirmed** — EN +6.80, CI excludes 0; MAUD +23 pp |
| F2 #2 with caveats | **Confirmed** — plausible RU-oriented #2; EN CI crosses 0 |
| Stage-cap stop justified | **Confirmed** — 81 < ~200 |
| Mid-v1b hold previously lifted | **Confirmed** — AP5 done |
| No A17 waiver | **Confirmed** — AP5 / status / fix_plan |
| Done-test NOT claimed | **Confirmed** — D11 open; confirm/H1 gaps listed |
| D12 landed | **Confirmed** in `legal/v1b_score.py` + rebuilt val80 checks |
| Budgets 419/500 and day 419; no new calls since | **Confirmed** |

---

**ADJUST** — stop real calls under cap 500; human must choose confirm200 headroom (prefer raise ≥~620 for **E4 only**) or explicit stop without confirm.

Blocking: (#1) stage headroom 81 blocks confirm200.

Report path (executor to save verbatim): `spec/stages/s07-legal-retrieval/audits/2026-11-02-audit-trajectory-gated-partial-r1.md`
