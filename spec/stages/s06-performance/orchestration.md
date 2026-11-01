# orchestration — s06-performance

## Conclusion
One executor (the Cursor coding agent) builds the batched switches and three passes, runs FakeLLM → EVREC → one canary, then the validation, then debug8 on every s04 method-card arm. Two read-only audits, both `audit-base` (`.cursor/agents/audit-base.md`) with stage instructions: **mechanics audit** early (after the smoke3 batched run and one canary, before the spot check) and **validity audit** after the size sweep. **`audit-trajectory`** (`.cursor/agents/audit-trajectory.md`) once at close, plus at once on an alarm. No new agent file. Fresh auditor every round; cap **3 rounds**, then the human decides. Invariant checks run after every pass (executor, not a subagent). Real calls: one canary, a 16-pair Gemma single spot check, the batch sweep, one shuffle of the winner, then the full debug8 sweep. Validation stops above 80 calls. No stage-local 200/day free soft stop.

Goal, Vision, acceptance rules, expected values, done test: [`brief.md`](brief.md). Steps: [`plan.md#steps`](plan.md#steps). Do not copy them here.

## Agent graph
```
build     executor  switches + three passes + rule judge (plan.md#steps)
          executor  FakeLLM single vs batched; invariants after each pass; kill-and-resume demo
          executor  first small batched run on smoke3 (FakeLLM, then one real canary)
          → audit-base: MECHANICS audit (incl. planted wrong mapping)
validate  executor  sample, rules, and guards already frozen in checks/ (fix_plan AP3)
          executor  Gemma single-mode spot check on the frozen 16; stop if < 15/16 vs Laguna
          executor  batch 16 → 8 (→ 4), item-cache reads off; one shuffle of the winner (seed 42)
          executor  ledger replay of the winner (0 new calls)
          → audit-base: VALIDITY audit
          stop → human if: spot < 90 %, batch 4 fails, monotonic stop, validation calls > 80
optional  executor  batched answerer real debug8 only if validation passed and harness day-budget room remains
sweep     executor  debug8 on every s04 method-card arm, canary-only first; harness 750/950 only
close     audit-trajectory (whole stage) → done test → STOP → human review
any time  unexpected real call, ledger replay that misses, brief stop trigger → audit-trajectory, then human
          measurement calls are expected to miss the item ledger (read_item_cache false); that miss is not an alarm
```
Audit triggers are settings: in single mode "a method finished for a group"; in batched mode "a pass finished for a group" (build, answer, judge). The same audits run in both modes. Order may change if plan.md gives a reason (record in fix_plan.md).

## Invariant checks (executor, after every pass)
Each item answered/judged exactly once; no reply mapped to another item or method; items in = out + logged exclusions; cache hit rate vs expectation; real calls vs estimate. Any failure → stop that pass, fix, rerun; never continue to the next pass on a failure. Results saved with the run.

## Audit loop
```
round = 1
while round <= 3:
    executor: freeze snapshot (commit, run ids, frozen sample ID list, pass rules, invariant output); run tests + FakeLLM
    executor: start a FRESH auditor with the handoff; wait
    executor: save report verbatim → audits/<YYYY-MM-DD>-<audit>-r<round>.md, `sha256: <hash>` on top
    executor: each issue → CONFIRMED / REFUTED in fix_plan.md with evidence
    if TRUSTWORTHY (or WITH CAVEATS) and no open BLOCKING/MAJOR: break → next phase
    if CANNOT JUDGE: fix inventory/prerequisites, rerun the same round
    if a BLOCKING issue is REFUTED: stop → human
    executor: fix CONFIRMED issues; rerun tests + invariants (+ re-judge from cache where possible); round += 1
round > 3 → stop → human (attach all round reports)
```
- Never reuse an auditor across rounds.
- `audit-trajectory` verdicts CONTINUE / ADJUST / STEP BACK; ADJUST or STEP BACK pauses real calls.
- Also stop → human on: a brief stop trigger, a change to pass rules after results, any change to methods/past results/judge config, `SPEC-CHANGE`.

## Before trusting the auditors
Planted-bug test inside the mechanics audit, on a throwaway FakeLLM run:
1. One reply mapped to the wrong item ID (two items swapped in one batch) → BLOCKING. **Must be caught.**
2. Cache key includes the batch, so a single → batched switch misses every item → MAJOR.
3. One item judged twice after resume → MAJOR.
Save as `audits/<date>-planted-bug-test.md`. A miss on plant 1 → fix per-invocation instructions and rerun; a second miss → stop → human (auditor model question, see OPEN).

## Subagents

### mechanics audit (audit-base, early)
- **Agent file:** `.cursor/agents/audit-base.md`.
- **Trigger:** after the smoke3 batched FakeLLM run and one real A72 canary, before the 16-pair spot check spends calls.
- **Decision it feeds:** "are the three passes correct enough to spend real calls on the validation?"
- **Inventory:** brief (Vision, acceptance rules first); plan; fix_plan (read last); `checks/sample-ids.json`, `checks/pass-rules.json`, `checks/reference-guards.json`; switch and pass code; ledger key code; transport-cache code; FakeLLM single and batched runs; invariant output per pass; kill-and-resume demo output; canary run folder with per-role calls and cache stats; main-track test output; planted-bug fixture run.
- **Per-invocation instructions:** recompute item mapping for every item of ≥ 2 batches from raw prompts and replies; check resume re-pays nothing; check modes share cache hits on the same items; check mode/batch size/judge model recorded per verdict and per run; check no batch mixes methods inside a method; check A1–A6, A15.
- **Why:** mapping and resume bugs are silent and would poison every later verdict.

### validity audit (audit-base, end of validation)
- **Agent file:** `.cursor/agents/audit-base.md`.
- **Trigger:** after the spot check, the size sweep, the winning-size shuffle, and the ledger replay.
- **Decision it feeds:** "may batched judging at the chosen size be used for scoring runs?"
- **Inventory:** brief; plan; fix_plan (read last); `checks/sample-ids.json`; `checks/pass-rules.json`; `checks/reference-guards.json`; saved Laguna rows; `checks/validation/` raw prompts and replies; spot-check verdicts; batched verdicts per size and the shuffle; per-verdict position and judge model; guard results; separation table; rule-judge output; validation report.
- **Per-invocation instructions:** recompute the spot 16 vs Laguna and apply the 15/16 rule; recompute the separation table (drift vs batching) on those 16; recompute agreement and flips by direction from raw verdicts for every size against saved Laguna, guards excluded; check the sample and rules files predate the first validation call; check the shuffle position rule and the four named qids; check fallback rows were excluded and that calls used an empty fallback list; check item-cache reads were off during measurement and the replay added 0 calls; check the chosen size follows the rule; check A7–A12.
- **Why:** a false positive here makes every later accuracy number wrong.

### audit-trajectory (close + alarms)
- **Agent file:** `.cursor/agents/audit-trajectory.md`.
- **Trigger:** once at close; at once on an unexpected real call, low cache hit rate, or saving < 3x.
- **Decision it feeds:** "continue, adjust, or step back before more calls?"
- **Inventory:** all s06 runs in time order; per-run call logs by role with cache hit/miss; budget day record; latency per pass; fix_plan (last); brief expected values.
- **Per-invocation instructions:** real calls only for the canary, the validation, and the debug8 sweep; validation calls ≤ 80; judge-call saving vs one call per question (reader and writer calls are not the ratio); hit rates; run order (canary-only arms first); no stage-local 200 free soft stop.

### sc7 step1 judge validity (audit-base)
- **Agent file:** `.cursor/agents/audit-base.md`.
- **Trigger:** after both Ultra and VL rejudges of the frozen 80 have written `checks/validation/ultra/` and `checks/validation/vl/` (spot, size 16, size 8, shuffle of the winner, ledger replay). Not before.
- **Decision it feeds:** "may the chosen Ultra batch size be used to score the val40 six, and is the VL comparison measured the same way?"
- **Inventory:** brief (goal and intent); this section; `checks/sample-ids.json`; `checks/pass-rules.json`; `checks/reference-guards.json`; saved prediction rows named in the sample; `checks/validation/ultra/` and `checks/validation/vl/` (`inputs.json`, `spot.*`, `batch16.*`, `batch8.*`, `shuffle*.*`, `labels.json`, `report.md`, `summary.json`); `scripts/rejudge_batch.py`; fix_plan SC7 execution plan (read last).
- **Per-invocation instructions:** recompute agreement vs saved Laguna from raw replies for spot, size 16, and size 8, guards excluded; apply the frozen rule (pass ≥ 0.90, prefer ≥ 0.95 when keeping the larger size; named qids must not go lenient); check fallbacks were empty and non-primary rows were excluded; check item-cache reads were off during measurement and replay added 0 real calls; check inputs.json matches the frozen sample (80 items, no new reader calls); check the chosen size in summary.json follows the rule; do not treat the old 95 % hard stop or the 15/16 spot abort as still binding.
- **Why:** a wrong size or a mis-mapped batch makes every later accuracy number wrong.

### sc7 step2 answerer (audit-base)
- **Agent file:** `.cursor/agents/audit-base.md`.
- **Trigger:** after the answerer FakeLLM tests and the real size-16-then-8 comparison have written `checks/answerer-validation/`.
- **Decision it feeds:** "may batched reading be turned on for any later run, or must val40 stay on batch.read 0?"
- **Inventory:** brief; this section; frozen answerer protocol in fix_plan SC7; packer and parser code; FakeLLM test output; `checks/answerer-validation/` inputs, prompts, replies, comparison, report; the step-1 chosen judge used to score both answer strings.
- **Per-invocation instructions:** recompute id→answer mapping from raw replies for at least two batches; check no answer was assigned to another item; recompute the string comparison against the saved single-mode answers; check a length or parse failure dropped the size instead of being scored; check real reader calls stayed inside the step-2 cap; check `batch.read` in `configs/base.yaml` is still 0 unless the report adopted a size.
- **Why:** a crossed answer is silent and would look like a method failure on val40.

### sc7 step3 val40 (audit-trajectory)
- **Agent file:** `.cursor/agents/audit-trajectory.md`, plus the report contract in `audit-base.md`.
- **Trigger:** after the six val40 arms finish or the 500-call cap stops the set.
- **Decision it feeds:** "do these six runs support a comparison, or must we stop before logging them as results?"
- **Inventory:** brief; this section; fix_plan SC7 arm list and cap; the six run folders; each manifest (`batch_judge`, `batch_read`, real_calls, status); `predictions.jsonl`; `results/lme/_budget/budget_day.json`; the step-1 summary.json chosen size.
- **Per-invocation instructions:** check the arms are only A72, A47, A30, A62, A63, A64; check `batch_read` is 0; check `batch_judge` is the step-1 Ultra chosen size; sum real_calls and compare to the 500 cap; recompute accuracy from predictions for each arm; check A15, A16, A13, A59, A61 were not started; verdict CONTINUE / ADJUST / STEP BACK.
- **Why:** the cap and the arm set are the comparison; a seventh arm or a different batch size breaks it.

## Handoff template
```
Agent: audit-base (mechanics | validity) | audit-trajectory
Stage: spec/stages/s06-performance/
Inventory: orchestration.md#mechanics-audit-audit-base-early | orchestration.md#validity-audit-audit-base-end-of-validation | orchestration.md#audit-trajectory-close--alarms
Decision it feeds: <from the subagent block>
Scope: smoke3 batched run | validation (spot 16 + 80 pairs) | whole stage
Snapshot: commit <sha>; run ids; checks/sample-ids.json; checks/pass-rules.json; invariant output
Round: r<n> of 3
Prerequisites done: tests + FakeLLM output; invariant checks; planted-bug fixture (mechanics only)
```

## Mechanics
- Auditors: fresh `generalPurpose` Task, model `inherit`, read-only; no API calls; report returned as final message; executor saves it verbatim with `sha256:`. Record the auditor model in each report.
- Real calls: one canary, spot check (16), size sweep, one shuffle of the winner, optional answerer check, full debug8 sweep; within the harness day rule (brief A14). Validation stops above 80 calls.
- Runs in parallel with the messy-documents track; main-track tests must pass unchanged after every change.

## Audits folder
`spec/stages/s06-performance/audits/` — `<YYYY-MM-DD>-audit-base-mechanics-r<n>.md`, `<YYYY-MM-DD>-audit-base-validity-r<n>.md`, `<YYYY-MM-DD>-audit-trajectory-final-r<n>.md`, `<YYYY-MM-DD>-planted-bug-test.md`.

OPEN:
- Auditor model: default `inherit` (s05 planted-bug test caught 3/4); revisit if plant 1 is missed.
- Round cap: default 3 (s05 used 4); the stage is smaller.
- Validity audit before or after the debug8 sweep: default before (the sweep uses the validated mode).
