sha256: 9c60ebdc8d4c40a924c07758dc744487aefcfebda08e9794f4671eb0f7817678

# audit-trajectory audit - s07-legal-retrieval - 2026-11-01

Snapshot: commit `1db2d764c90099fee13307be5f666c65df2e2f4f`; runs non-v1b `results/legal/**/metrics.json` (67 files, all `llm_calls: 0`), confirm200 pins in `checks/confirm200.md`, v1b pin `results/legal/v1b/20261101_212441` ≡ `checks/v1b-ladder.json` (sha256 prefix `7cc526a208cc0387`), superseded ladders `20261101_205523` / `210030` (Gemma labels, `canary: null`) / `210755` (5 VL) / `212411` (C2 re-canary); budget `results/legal/_budget/v1b_calls.json` (`992af4aa…`, `calls: 6`) and `results/lme/_budget/budget_day.json` (`2cd8aeb1…`, day `2026-11-01`, count `6`); splits `val80.json` / `confirm200.json` sha256 prefixes `69c9de45…` / `6f2e433d…` (seed 42, unchanged mtimes); cache `cache/llm/legal/{query×4,read×1}`. Auditor model: inherit (Composer / cloud Task). Round r1 of 3.

Purpose: standing trajectory audit — given everything executed in s07 so far, should the executor continue as is, adjust, or step back? | Decision it feeds: continue, adjust, or step back at s07 close after wave2 + v1b canaries (no batched-judge scoring sweeps yet)?

Handoff note: executor bullet list (0-LLM scoring, confirm winners, 6 VL canaries, Gemma abandoned, Ultra judge / VL executor, batched sweeps blocked, F1/D5/C2 / D10) treated as claims and re-checked from raw artifacts; not adopted as evidence. Parallel v1b results audit was absent at snapshot (`audits/` has mechanics + wave2, no `*v1b*results*`); trajectory judged on the ladder pin and v1a/wave2 evidence without waiting.

## Verdict
**ADJUST** — the free→confirm→canary→block-scoring path is directionally right and not wasteful, but treating this checkpoint as orchestration “close → done test → STOP” is premature and would paper over an incomplete done test, an A17 winner-set stretch, and a missing EXPERIMENTS ledger; keep the pause on real scoring, but change the close framing and a few bookkeeping/selection steps before claiming stage readiness.

The stage has a coherent story: harness reference accepted after a failed field-guide gate (human D4); failure-class-ordered v1a waves with 0 LLM calls; confirm200 only after val80/debug16 picks; v1b Fake→proxy→VL canary with Gemma abandoned (D9) and batched-judge sweeps correctly blocked until s06; D10 fixed the wave2/mechanics MAJORs (F1 splice, D5 pool, C2 query cache, day budget). Relative arm rankings on confirm200 recompute from predictions. What does **not** hold is “close as done”: reading check A16 / done-test items 7–8 are unmet by design; five arms were confirm200’d across two rounds against brief A17’s 1–3 once; `spec/EXPERIMENTS.md` still has zero s07 rows after multiple results audits. Confidence high on the empirical trajectory; medium on how the executor will label the pause (close vs mid-v1b hold).

Blocking, in order of impact:
1. Premature close / done-test gap under a “close” handoff (#1)
2. confirm200 winner set vs A17 (five arms, two rounds) (#2)
3. EXPERIMENTS ledger empty for s07 (#3)

None of these warrant STEP BACK (re-plan the method grid or re-open the gate). They warrant ADJUST before the next real-call phase.

### Alternatives (required for ADJUST)
**(a) Mid-v1b hold (recommended).** Stop real calls; do not run done-test as pass; append EXPERIMENTS rows for audited wave1/wave2/confirm/canary; human names final ≤3 stack arms from the five confirmed; await s06 + v1b results audit before any debug16/val80 LLM scoring. Cost ≈ 0 calls. Risk low. Tells you whether the stage is ready to resume under A14–A16.

**(b) Force close now.** Mark stage STOP→human with done-test red on reading check / v1b scoring / open audit items. Cost 0. Risk: human may read “close” as retrieval-track finished; later agents skip H1. Only appropriate if the human explicitly narrows the done test (SPEC-CHANGE).

**(c) Unblock H1 / v1b scoring with single-mode Ultra now.** ~tens–hundreds of calls toward the 300 cap without a validated batched judge (A16 / D8). Answers reading-check numbers early but burns budget and fights the stage’s own block. Not recommended.

Recommend **(a)**.

Re-check this audit after s06 validates batched judge **or** before any new real v1b call beyond the pinned canaries **or** if `v1b_calls` / day count jumps without a matching ladder row.

## Issues

### #1 Premature “close” relative to done test and must-have 9 - MAJOR
**What's wrong.** The handoff frames this as s07 close after wave2 + v1b canaries. Orchestration’s close path is `confirm200 → audit-trajectory → done test → STOP`. The brief done test still requires (7) v1b arms with canaries **and** reading check on debug16 then val80, (8) confirm200 winners plus published-baseline gap write-up, (9) audits TRUSTWORTHY and `fix_plan` with no open items. At this snapshot: no H1 debug16/val80 runs exist under `results/legal/`; only canary ladders; `fix_plan` still lists open “results after v1b + trajectory”; v1b results audit file absent. Batched sweeps are correctly blocked (`batched_sweeps: blocked_until_s06_validated` in the pin). Calling done-test pass (or implying stage completion) would be false.

**Evidence.** `find results/legal -iname '*H1*'` → only `results/legal/v1b/` ladders. Pin: `"judge": "single-mode-nemotron-ultra-canary-only"`, `"batched_sweeps": "blocked_until_s06_validated"`. Brief done test §7–8; must-have 9 / A16. `fix_plan.md` Open items: “results after v1b + trajectory at close still open.”

**Why it matters for the goal.** Vision needs a capped LLM phase **including** a reading check with cited spans. Canaries prove wiring, not H1. Severity MAJOR (not BLOCKING for STEP BACK) because the execution correctly refused to score without s06; the defect is the close framing / next-step label, which the decision-it-feeds elevates above a pure NOTE.

**How it arises.** Orchestration “close” was scheduled after confirm200; v1b canaries were bolted on under D8 while A16 remains gated on s06 — two clocks on one “close” label.

**Confidence.** High.

**How to verify or refute.** List `results/legal/**/debug16` and `**/val80` for any v1b method; if H1 reading metrics exist with judge verdicts in validated s06 mode, refute. If the human SPEC-CHANGEs done test to “canaries only,” demote.

**Fix direction.** Label the pause **mid-v1b hold**, not done-test close; keep the scoring block; resume after s06.

### #2 confirm200 used for five arms across two rounds vs A17 - MAJOR
**What's wrong.** Brief A17: confirm200 only for the final 1–3 winners, once. Execution confirm200’d reference + D6-short + D6-route + B1-2000 (wave1) then B5-parent + B4-sent (wave2) — five method arms, two rounds. Human D6/D8 authorized pieces of this, so it is not rogue spend, but the acceptance rule’s “final 1–3 / once” is not met, and stacking has no named ≤3 set.

**Evidence.** `checks/confirm200.md` runs table (12 folders). Raw EN confirm200 recall@64 all (recomputed from `predictions.jsonl` means ×100): D6-short 85.05, D6-route 80.08, B1-2000 64.17, B5-parent 48.92, B4-sent 39.37, reference 34.41 (n=200). RU headline n=98: short 90.09 > route 87.90 > B1 78.12 > B4 65.00 > B5 63.50 > ref 46.24. Matches `checks/confirm200.md`.

**Why it matters for the goal.** Intent forbids using confirm200 to choose methods (val80 did the choosing — good) but also limits confirm to a small final set. Five confirmed arms blur which 1–3 get stacked or fed to H1. Decision severity MAJOR for stacking/close; not BLOCKING for the pause itself.

**How it arises.** Wave1 confirm before wave2 (AP3/D6), then D8 added wave2 confirm winners — process that outgrew A17’s single final shot.

**Confidence.** High on the count; medium on whether human D8 was meant as an A17 waiver (fix_plan does not say SPEC-CHANGE on A17).

**How to verify or refute.** If fix_plan gains an explicit A17 waiver / SPEC-CHANGE allowing two confirm rounds and five arms, demote to NOTE. If a later stack uses all five without a new pick, promote.

**Fix direction.** Human picks final ≤3 (likely D6-short, D6-route, B1-2000 for EN; keep B4/B5 as documented non-routed/RU notes, not stack defaults) before any stacking or LLM retrieval arms.

### #3 EXPERIMENTS.md has no s07 rows after audited batches - MAJOR
**What's wrong.** `spec/EXPERIMENTS.md` is append-only and says a row is written only after `audit-experiment-results` (or orchestration exemption). v1a, debug16, and wave2 results audits all completed TRUSTWORTHY WITH CAVEATS; zero rows mention s07 / legal / D6 / B5.

**Evidence.** `rg -n 's07|legal' spec/EXPERIMENTS.md` → no matches. Audits present: `audits/2026-11-01-audit-experiment-results-{v1a,debug16,wave2}-r1.md`.

**Why it matters for the goal.** Vision’s second reader (later agent choosing v2 methods) is told to read failure classes and scores; the project ledger is the cross-stage index. Closing without rows hides the track from anyone who starts at EXPERIMENTS. Severity MAJOR for close hygiene; does not invalidate raw `results/legal/` numbers.

**How it arises.** Executor saved stage `checks/*.md` tables and audits but never appended the global ledger.

**Confidence.** High.

**How to verify or refute.** `rg s07 spec/EXPERIMENTS.md` after a fix; if rows exist with run ids matching confirm/val80 pins, refute.

**Fix direction.** Append rows for reference gate, wave1, dense, wave2, confirm200, v1b canary pin — verdicts from the existing audits.

### #4 v1b results audit missing while mechanics caveats were fixed - NOTE
**What's wrong.** Orchestration requires results audit after v1b. Only `audits/2026-11-01-audit-base-v1b-mechanics-r1.md` exists; no experiment-results v1b file. Handoff said it may be launching in parallel. Mechanics MAJORs (C2 write uncacheable; day budget) show as fixed at this snapshot (C2 `role: query` with cache `c918eafd…`; day count 6).

**Evidence.** `ls audits/` — no `*v1b*results*`. `legal/v1b.py` METHODS C2 role query; `budget_day.json` day 2026-11-01 count 6; pin `llm_calls: 6` with five method canaries + C2 re-canary accounting.

**Why it matters for the goal.** Canary pin is enough to judge “don’t score yet”; not enough to mark v1b phase results trustworthy. NOTE unless the executor treats canaries as scored evidence.

**How it arises.** Mechanics audit and D10 landed; results audit not in tree at freeze.

**Confidence.** High that the file is absent; low on parallel status.

**How to verify or refute.** Appearance of `audits/*audit-experiment-results-v1b*` with TRUSTWORTHY* and no open BLOCKING/MAJOR.

**Fix direction.** Run/save v1b results audit on pin `212441` before any scaling.

### #5 plan.md edited after freeze commit - MINOR
**What's wrong.** Plan header: frozen design; later changes go to `fix_plan.md`, not here. `git diff db323e6 HEAD -- plan.md` shows post-freeze edits (D6-route/short registry, wave2 ready, v1b paragraph). Deviations D5/D7/D8/D9 exist in fix_plan, so intent was recorded, but the freeze file itself moved.

**Evidence.** Freeze `db323e6`; current plan sha256 `48ad67ed…` ≠ freeze blob `2065f26b…`.

**Why it matters for the goal.** Weakens “plan frozen” as an audit anchor; agents may disagree which text is authoritative (`fix_plan` says it wins on conflict).

**Confidence.** High.

**How to verify or refute.** If plan is restored to freeze and all deltas live only in fix_plan, refute.

**Fix direction.** Prefer fix_plan-only deltas; or re-freeze with an Approvals row.

### #6 Stale Gemma ladder folders beside the VL pin - MINOR
**What's wrong.** Early folders advertise Gemma canary models with `canary: null` / `llm_calls: 0`. Successful pin is VL-only, no `gemma` substring. Risk is pinning the wrong folder.

**Evidence.** `20261101_205523` `model_canary: google/gemma-3-27b-it:free`; `210030` `google/gemma-4-31b-it:free`; pin `212441` / checks copy: executor VL, judge Ultra, five real VL canaries, `gemma in pin? False`.

**Why it matters for the goal.** D9 abandonment is real; stale paths can confuse the next agent.

**Confidence.** High.

**How to verify or refute.** `jq '..|.model?|strings' checks/v1b-ladder.json | grep -i gemma` empty; document superseded folders.

**Fix direction.** Pin only `checks/v1b-ladder.json`; mark older dirs superseded in fix_plan (already partially done).

### #7 Field-guide A10 gate failed; relative comparisons use harness baseline - NOTE
**What's wrong.** Gate `pass: false` with four cells outside ±1 (EN CUAD −2.31, RU stem ContractNLI +1.52, RU stem CUAD −3.17, RU raw CUAD −1.48). Wave1 proceeded under D2/D4 human acceptance. Assumption “reference reproduces field guide” is weakened; assumption “arm deltas vs fixed harness are meaningful” still holds.

**Evidence.** `checks/gate.json` `pass: false`, `misses` list; `checks/gate.md`.

**Why it matters for the goal.** Done-test / Vision item “how far from published baseline” still needs an explicit gap essay; method-vs-method learning on the harness is intact.

**Confidence.** High.

**How to verify or refute.** Retune that hits ±1 without changing the written reference definition would restore A10; human already forbade silent retune.

**Fix direction.** Keep harness labeling in every table; write the published-baseline gap before true close.

### #8 Wave2 (and most wave1) skipped debug16 before val80 - NOTE
**What's wrong.** Plan/orchestration default ladder is debug16 → val80 per arm. Wave2 went straight to val80 then confirm for winners. debug16 metrics exist only for reference / B1-2000 / D6-route / D6-short. Human D8 asked for wave2 fully; efficiency was fine at 0 calls, but the stage’s own cheap gate was skipped for most arms.

**Evidence.** `find results/legal -path '*/debug16/*' -name metrics.json` → 8 files, all wave1 winners/reference.

**Why it matters for the goal.** Low risk at 0 LLM cost; would matter if a costly arm were scaled the same way.

**Confidence.** High.

**How to verify or refute.** Presence of wave2 debug16 runs; or fix_plan note that val80-first is approved for 0-call arms.

**Fix direction.** Keep val80-first only for 0-call arms; restore debug16-first for any LLM arm.

## What I could not check
- **Live OpenRouter call logs / HTTP traces** for the six canaries — only ladder JSON + disk cache + budget counters. Risk: under-count if a failed Gemma attempt billed outside stage counters (early ladders show `llm_calls: 0` and null canaries, which argues no bill). Would need provider usage export.
- **v1b results audit contents** — file absent. Risk: unknown residual MAJOR after D10. Ladder pin was enough for this trajectory call.
- **Main-track pytest green at this commit** — not re-run (read-only, no test execution required for trajectory). Import boundary checked statically: no `lme/`/`main.py` imports of `legal`. Risk: unrelated test flake undetected.
- **Official published baseline table re-read** — not in checks beyond field-guide gate numbers. Risk: done-test §8 gap essay incomplete.
- **s06 batched-judge validation status** — out of scope; block string trusted as policy, not as proof s06 is ready.

## Ambiguities and questions
1. **Is this “close” or “mid-v1b hold”?** Close ⇒ done-test semantics (#1). Hold ⇒ CONTINUE-like pause with bookkeeping. **Who decides:** human (or executor via fix_plan label). Verdict ADJUST assumes hold is the right reading.
2. **Did D8 waive A17?** Two confirm rounds / five arms may be intentional. If waived, #2 → NOTE. **Who decides:** human SPEC-CHANGE or explicit fix_plan waiver.
3. **Stack order when RU and EN disagree on B4 vs B5?** confirm200 RU favors B4 over B5; EN favors B5. **Who decides:** human when naming ≤3.

## Outside the inventory
- Superseded v1b ladders `205523`, `210030`, `210755`, `212411` (inventory implied “call logs”; these matter for Gemma abandonment and the 6th call).
- `results/legal/D6-doc1/` historical short variant still present (held arm).
- `cache/llm/legal/` five files (C2 first write canary left no write cache — consistent with pre-D10 bug).
- `spec/EXPERIMENTS.md` (global ledger) — empty for s07; inventory did not stress it.
- Wave2-only val80 arms without confirm (E2, G2, G3, G4, B6, F1, D5) — correctly non-winners; F1 after D10 still ~reference (EN all 33.0 vs 33.5); D5 after fix 36.9 — real but below B5.

## What I checked and found clean
- Splits seed 42; pairwise disjoint smoke4/debug16/val80/confirm200; RU confirm headline drops 2 short docs (100→98).
- All 67 non-v1b `metrics.json` have `llm_calls: 0`; wave1/wave2 JSON call fields empty/zero.
- confirm200 prediction qids: EN 200/200 match split; RU 100/100 with short-doc flags.
- Recomputed confirm200 means match `checks/confirm200.md` ordering (short > route > B1 > B5 > B4 > ref on EN).
- Latest val80 EN ranking places D6-short/route/B1 above B5/B4 above reference; E2/G* below — consistent with winner picks.
- F1/D5 first cuts identical to reference on per-qid recall@64 (80/80); post-D10 F1 78/80 identical (mean slightly down), D5 65/80 identical (mean 36.9) — fixes real, F1 still not a winner.
- v1b pin: Fake→proxy→EVREC→one VL canary ×5 methods; judge Ultra; no Gemma in pin; stage 6/300; day budget 6; C2 role query; `batched_sweeps` blocked.
- Core does not import `legal`; `data/legal` not git-tracked; `results/legal` intentionally force-added per `.gitignore` whitelist.
- Failure-class justification for wave2 cited in `checks/wave2.md` (FC4/FC2/FC5/FC6/FC9) aligns with running those arms before LLM work.
- No evidence of confirm200 used to *discover* winners (val80 first); no redrawn splits (hashes stable).

---

**ADJUST** — pause as mid-v1b hold (not done-test close); keep the no-scoring-until-s06 rule; append EXPERIMENTS rows; name final ≤3 confirm arms before stacking.

Blocking: #1 premature close / done-test gap; #2 A17 five-arm confirm set; #3 empty EXPERIMENTS ledger.

Report path: returned in full here (read-only auditor; executor should save as `spec/stages/s07-legal-retrieval/audits/2026-11-01-audit-trajectory-final-r1.md` with `sha256:`).
