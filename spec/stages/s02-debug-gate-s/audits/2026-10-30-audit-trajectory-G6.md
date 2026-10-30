sha256: ac88d96041f884be9a5bba06a857158bf7457d96f5ca16cd1cc11d2391c30e58
auditor model = Composer (Task inherit)
source: G6 audit-trajectory (bc-092c6294-c8b0-5a80-818f-d7c05650c7dd)

# audit-trajectory audit - s02-debug-gate-s - 2026-10-30

Snapshot: commit `3ae82071b22648b5668488a4131c01278939783d` (handoff `a2f6e36+`; plan still frozen at `b7a7a41`, `git diff b7a7a41 HEAD -- plan.md` = 0 lines); pin `results/lme/gate_s02.json` sha256 `0b209a3d605be6d105436b4f79df58b0864db3e25f438da5fc56899a960e4cda` mtime 2026-10-30 13:23:43Z; invariant `results/lme/_gate/G6-20261030_132448.json` sha256 `dab085449bd30b494faacb5990e2732a8964ee1ccdfe69763143ce1926143a41` (`ok: true`); budget `cache/budget_day.json` sha256 `530ec8242580a2eac86f75fbc01553ed7de8a4bee11bb6c80d48d53e3f53c686` `{day:2026-10-30, count:212}`; G6 pins A38=`20261030_120641` A39=`20261030_120742` A40=`20261030_120835` A41=`20261030_120937`.

Purpose: Given everything executed so far in this stage, should the executor continue as is, adjust, or step back? | Decision it feeds: CONTINUE to G7, ADJUST, or STEP BACK?

Handoff note: pointers named an experiment-audit path and a “TRUSTWORTHY WITH CAVEATS” label. That label was disregarded as evidence; raw pins/gates/budget/git were read first.

## Verdict
**ADJUST** — G1→G6 execution is on course for the stage goal, but launching G7 fulls “as is” today is unsafe: remaining budget and live writer estimates do not clear the process-lock headroom bar, and `ensure_room` under-reserves whenever `cache/llm/s/v2/write/` exists.

G6 closed the read-only ladder under the planned canary→full→gate loop: pinned runs are `status=success`, `setting=s`, pinned models, `real_calls` equals estimates (16/16/32/16), today’s budget count **212** reconciles exactly to the sum of all `20261030_*` `real_calls`, and G6 gate `132448` is green after a documented Reading-B carve-out for instruction/score null effects. Writer prerequisites (T01–T04/T11/T12) are present in code and in prior writer canaries (`writer.jsonl`, `max_tokens` 8000, v2 cache schema). The next risk is not “wrong direction” but **burning G7 without honest headroom**. Re-check after G7 canaries land (or immediately if any writer real run is started before the budget/ensure_room issues below are handled); also re-check if a canary shows `finish_reason=length`, `writer_parse_fail>10%`, or empty `items/`.

Blocking, in order of impact:
1. None that force STEP BACK on the stage.
(ADJUST drivers are MAJOR #1–#3 below.)

## Issues

### #1 Remaining day budget cannot fund G7 under the stage’s own headroom rule - MAJOR
**What's wrong.** Process lock requires remaining ≥ 1.5× group estimate before starting a group. Today `budget_day.count=212` → remaining **738**. Brief G7 estimate is 536 → 1.5×=**804** and 2×=**1072**. Live runner-style estimate (first debug8 question has 55 sessions) is **168×6=1008** → 1.5×=**1512**, 2×=**2016**. Per-question true sum across debug8 session counts is **888** → 1.5×=**1332**. All of these exceed 738. Starting G7 fulls today violates the lock and risks a mid-group hard stop.

**Evidence.**
```text
$ python3 -c "import json; print(json.load(open('cache/budget_day.json')))"
{'day': '2026-10-30', 'count': 212}
```
Sum of `real_calls` on all `results/lme/A*/20261030_*` manifests = **212** (matches budget). G6 slice today = 90 (canaries 2+2+4+2 plus fulls 16+16+32+16). Live estimates from `data/longmemeval_s_cleaned.json` session lengths on `sets/debug8.json` + `lme.pipeline.estimate_calls`: runner-style total **1008**; true per-q sum **888**; canary (1× first qid) total **126**.

**Why it matters for the goal.** G7 is the first must-have writer-validity gate. An incomplete G7 day leaves unpinned writer arches and invites thrash/re-runs (already seen on A28). Severity raised by the decision: this alone forbids CONTINUE-into-G7-fulls today.

**How it arises.** Non-writer groups were cheap (~80 for G6 fulls). Writer cost scales with `ceil(n_sessions/batch_n)` per question; brief’s 536 is below the current estimator on real S histories.

**Confidence.** High — arithmetic from budget file + estimator + dataset session counts.

**How to verify or refute.** Recompute remaining after UTC day rollover; re-run `estimate_calls` on each G7 arch with the runner’s printed `sessions≈` line. Refuted only if remaining ≥ 1.5× the printed estimates for all six arches (or a documented lower bound after measured canaries).

**Fix direction.** Do not start G7 fulls until a fresh UTC day (or until remaining clears 1.5× *live* estimate). Optionally spend today only on G7 canaries if manually capped.

### #2 `ensure_room` under-reserves when `v2/write/` exists - MAJOR
**What's wrong.** For every real run, if `cache/llm/s/v2/write` exists as a directory, room is collapsed to `(1+samples)*n_questions+4` (~20 on debug8), then passed to `ensure_room`. That directory already exists (47 files). A cold G7 arch still needs ~168 real writer calls, but the daily guard only checks ~20. Chaining arches can start runs that the process lock would forbid and that will hit the 950 cap mid-group.

**Evidence.** `lme/runner.py` lines 104–109:
```python
room = estimated
if (cache_dir / "write").exists():
 samples = 3 if methods.get("answer") == "G-SC" else 1
 room = min(estimated, (1 + samples) * len(pairs) + 4)
ensure_room(day_path, daily_cap, room)
```
`cache/llm/s/v2/write` exists with 47 JSON files. For estimated=168, room becomes **20**; with count=212, `212+20≤950` passes while `212+168` would also pass today, but near end-of-day `930+20` would pass and `930+168` must not. Historical comment (removed in `6917cb1`) said this was for a *warm* cache; the predicate only tests directory existence.

**Why it matters for the goal.** Writer runs are the expensive, truncation-sensitive path. A false green on daily headroom recreates the A43-style waste pattern the trajectory agent exists to catch. For the CONTINUE-to-G7 decision this is effectively blocking unless headroom is enforced manually or the guard is fixed.

**How it arises.** Warm-cache optimization keyed off directory presence rather than predicted cache hits / `write_calls==0`.

**Confidence.** High on mechanism; medium on whether executor already bypasses this via fix_plan manual gate (they partially do — see Ambiguities).

**How to verify or refute.** With `count` temporarily thought-experimented at 930, call `ensure_room` path for A15: if it allows the run while `estimated_calls≈168`, finding stands. Or start a writer with remaining < estimated and observe whether preflight raises.

**Fix direction.** For arches with `write_calls>0` (or always), pass full `estimated` into `ensure_room`; only shrink room when predicted/actual cache hits make cold writes impossible. Until then, enforce headroom outside the helper.

### #3 Brief/plan G7 call estimate (536) is stale vs live estimator (~888–1008) - MAJOR
**What's wrong.** Planning still cites brief G7 ≈536 with 2× headroom ≈1072. Live `estimate_calls` on current YAMLs (`batch_n: 3`) and real S session counts gives **888–1008** for full debug8 across A13–A16/A20/A24, and canary total **126**. Using 536 understates need by ~40–90%.

**Evidence.** Brief table: G7 est. calls 536. Computed: each of six arches 148 (true) or 168 (runner first-qid); totals 888 / 1008. A15 canary `20261029_155123` already printed `estimated_calls=21` / `real_calls=21` on one question — ×8 ≈168/arch if session counts stay similar.

**Why it matters for the goal.** Wrong planning number → false confidence that one budget day holds G7; conflicts with “plan with 2×” for writers.

**How it arises.** Brief estimate from older manifests (`est=104`/arch was common on fake/pre-fix runs); `batch_n` and estimator changed (T17 / batch_n=3).

**Confidence.** High on live numbers; medium on whether human wants brief edited (agents propose via fix_plan only).

**How to verify or refute.** Run one G7 arch fake or canary and compare printed `estimate_calls` to 536/6≈89; if ≈168, finding stands.

**Fix direction.** Plan G7/G8 days from runner prints / canary×8, not brief 536; record SPEC/brief update proposal in `fix_plan.md`.

### #4 G6 answer vectors mostly ≡ A07; attribution is prompt/confidence/samples, not accuracy - NOTE
**What's wrong.** Not a trajectory failure, but a standing assumption under strain: A38/A39/A41 answers match parent 8/8; A40 matches 6/8. Gate first failed (`G6-20261030_132343.json` identical-to-parent on A38/A39/A41), then Reading B was extended (`a2f6e36`) and re-gate passed.

**Evidence.** Predictions on pins: A38 confidences all `None`, prompts differ (`First think step by step…` ×8 vs A07). A39 confidences `{0.0,0.9,1.0}`, `CONFIDENCE` ×8 in prompts.md vs 0 in A07. A40 `samples` length 3; unique answers on 4/8 questions; conf ∈ {⅔,1}. A41 confidences ∈ ≈0.94–1.0 (populated); thr=0.05 never fires. Abstain counts 3/8 on all four (within brief G6 1–6/8). Models pinned on every row.

**Why it matters for the goal.** Stage goal is attribution, not ranking. Trajectory remains valid if ledger does not treat ≡A07 as method wins. Severity kept at NOTE because brief G6 stop triggers (constant confidence / abstain 8/8) are not hit, and the gate change is explicit.

**How it arises.** Answer-side ablations often null on n=8; score threshold below observed RRF-normalized confidence.

**Confidence.** High on raw equality/spans; gate policy is a stage rule choice.

**How to verify or refute.** Diff answer vectors vs A07 pin `20261029_160637`; re-read `scripts/check_gate.py` attributable_null branch.

**Fix direction.** No re-runs for trajectory; keep honesty in EXPERIMENTS (null-effect / no coverage claim). Do not widen Reading B further without brief alignment.

### #5 Pre-v2 write cache still on disk beside v2 - NOTE
**What's wrong.** `cache/llm/s/write/` still holds **555** old entries (`finish_reason` absent). Runner uses `…/v2` only. Low risk if nothing reads the old tree, but it is a footgun for ad-hoc scripts.

**Evidence.** `ls cache/llm/s/` shows `write/` and `v2/`; sample old cache keys `['text','model']`; v2 keys include `finish_reason`, `cache_schema`, `max_tokens`.

**Why it matters for the goal.** HANDOFF forbids reusing pre-T03 write cache; inventory expects v2.

**Confidence.** High on presence; low on active misuse.

**How to verify or refute.** Confirm no code path joins `cache/llm/<setting>/write` without `v2` (`rg` on repo).

**Fix direction.** Leave unused, or quarantine/delete outside the run loop; never point runner at it.

### #6 Historical rerun thrash (A28=9 real n≥1 runs) - NOTE
**What's wrong.** Inventory flags >2 reruns/arch as signal. A28 has 9; several writers have 3–5 from the invalid pre-fix era. G6 itself was disciplined: 1 canary + 1 full per arch.

**Evidence.** Count of real runs with `metrics.n≥1`: A28=9; G6 arches=3 each (older folders + canary + full).

**Why it matters.** Waste pattern to avoid on G7 (writer fulls are ~10× G6).

**Confidence.** High on counts.

**Fix direction.** Keep 1 canary → 1 full → gate; named harness before any second full.

### #7 HANDOFF status table still marks T01–T04/T11/T12 “open” - MINOR
**What's wrong.** `context/v1/HANDOFF-technical-issues-stage2.md` status column still says open for writer/cache/abstention fixes that `fix_plan.md` W1 marks `[done]` and that code/tests/canaries exercise.

**Evidence.** HANDOFF table rows T01–T04, T11, T12 vs `configs/base.yaml` `writer.max_tokens: 8000`, `tests/test_invariants.py::test_writer_uses_writer_config`, A15 canary writer rows with `max_tokens=8000`, `finish_reason=stop`, `parse_ok` majority true; T11 normalizer in `lme/pipeline.py`.

**Why it matters.** Stale HANDOFF can cause false STEP BACK on G7 prerequisites.

**Confidence.** High that code landed; medium that every HANDOFF acceptance test was run in this environment (`python` not on PATH here; `python3` available but full pytest not executed in this audit).

**Fix direction.** Refresh HANDOFF statuses from fix_plan; do not block G7 on the stale table alone.

### #8 Estimator uses only the first question’s session count - MINOR
**What's wrong.** `runner.py` sets `n_sessions = len(pairs[0][0].sessions)` then multiplies by `len(pairs)`. Debug8 first id `3d86fd0a` has 55 sessions; others 44–50. Runner overestimates vs true sum (1008 vs 888 for G7).

**Evidence.** Session counts listed in #1; `lme/runner.py` lines 91–92.

**Why it matters.** Slightly inflate headroom needs (conservative — safer than underestimating). Combined with #2’s under-reserve, the two bugs pull opposite directions.

**Fix direction.** Sum per-question estimates; until then prefer runner prints (conservative).

## What I could not check
- Full `pytest` suite / OpenRouter live quotas (no test run in this readonly pass) — risk: a latent writer invariant failure; mitigate with G7 fake smoke + canary before fulls.
- Whether any of the 47 v2 write cache files would key-hit G7 full prompts (arch/setting/version in key prefix suggests mostly cold) — residual surprise cache-hit rate.
- Contents of the G6 experiment-audit file as evidence (disregarded by method); dispositions in `fix_plan.md` read last only as deviation facts.
- Story page / leaderboard freshness (derived; read-last rule).

## Ambiguities and questions
1. **Anti-stall vs budget gate.** `fix_plan.md` both demands immediate next-group start and already records “Do not start G7 fulls today” (remaining 738 < 1.5×536). Reading A: ADJUST is already decided by executor — this audit concurs. Reading B: anti-stall wins and G7 starts anyway — that would make #1/#2 BLOCKING in practice. **Executor should follow the budget gate; human only if they want to override the 1.5× rule.**
2. **Brief 536 vs live ~1000.** Update brief estimate (human) vs keep brief and always use 2× live (executor). Affects how many UTC days G7–G9 need.
3. **A41 thr=0.05 never fires.** Accept as attributable-null (confidence live) vs raise threshold / SPEC-CHANGE before calling G6 “done” for score-abstain. Experiment dispositions already chose accept; trajectory does not reopen it.

## Outside the inventory
- `results/lme/_gate/G6-20261030_132343.json` (failed pre-carve-out) and `G6-20261030_132756.json` (duplicate ok, untracked) — useful history; pin trust remains on `132448` / pins file.
- Untracked canary dirs `A38–A41/20261030_1137*` and assorted other `20261030_*` folders from G1/G4/G5 repairs — expected; do not pin.
- Pre-v2 `cache/llm/s/write` (555) and `cache/llm/s/query` — see #5.
- `results/lme/_gate/all-20261029_201543.json` — stale mixed gate; do not use for G7 go/no-go.

## What I checked and found clean
- `plan.md` unchanged since freeze commit `b7a7a41` (still frozen).
- Group order G1→G6 respected; G6 canary then full then gate; pins point at fulls not canaries.
- G6 manifests: `mode=real`, `setting=s`, reader/judge pinned, `judge_prompt=lme-official@9e0b455…`, `cache_key_prefix` includes `v2`, `cache_hits` all zero, `n_errors=0`, `n=8`.
- Budget day count equals sum of today’s run `real_calls` (212).
- G6 expected-value stop triggers not fired (confidence not constant on A39/A40/A41; abstain not 8/8; A40 samples not all identical).
- Parent A07 pin present; closed-book A04 still 1/8 pattern; G6 not averaged with A02.
- Writer stack present for G7: `writer:` block 8000, v2 cache writes with `finish_reason`, `writer.jsonl` schema on prior canaries, A24 not `placeholder` (tree implemented).
- No evidence G6 used paid fallback (`fallback_used` absent/false in sampled rows).
- Pinned G1–G6 real/est totals 519/528 — no systematic call undercount on the pin set.

---

### Alternatives (ADJUST) — pick one

**(a) Wait for UTC day reset; fix or bypass #2; then G7 canary→full→gate→audits.** 
Cost: 0 real calls today; tomorrow ~126 canary + ~888–1008 fulls (likely 2 UTC days at 2× planning). 
Risk: low. Tells you: clean writer validity under honest headroom. **Recommended** if harness fix for `ensure_room` can land before first writer full.

**(b) Today: G7 canaries only (6×~21 ≈ 126 calls, remaining 738 ≫ 126), manually ignoring `ensure_room`’s false comfort; fulls after reset.** 
Cost: ~126 today. 
Risk: medium (canary truncation/parse issues burn a little budget). Tells you: whether current writer config still truncates before spending ~1000. **Recommended** if anti-stall requires progress today.

**(c) Start G7 fulls now on remaining 738.** 
Cost: up to 738 today; likely 3–4 arches then cap. 
Risk: high — incomplete group, pressure to skip audits, possible mid-run `BudgetExhausted`, thrash. Tells you: partial writer signal at the price of a broken group loop. **Not recommended.**

---

**Verdict: ADJUST** 
**Blocking for STEP BACK: None.** 
**Do not CONTINUE into G7 fulls until #1 headroom clears; treat #2 as a preflight hazard.** 
**Report path:** return-only (executor saves as `spec/stages/s02-debug-gate-s/audits/2026-10-30-audit-trajectory-G6.md`).
