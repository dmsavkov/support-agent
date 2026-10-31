# orchestration — s06-performance

## Conclusion
One executor (the Cursor coding agent) builds the batched switches and three passes, runs FakeLLM → EVREC → one canary, then the validation, then debug8 on the s04 method-card arms until the free-only day cap. Two read-only audits, both `audit-base` (`.cursor/agents/audit-base.md`) with stage instructions: **mechanics audit** early (after the smoke3 batched run and one canary, before the spot check) and **validity audit** after the size sweep. **`audit-trajectory`** (`.cursor/agents/audit-trajectory.md`) once at close, plus at once on an alarm. No new agent file. Fresh auditor every round; cap **3 rounds**, then the human decides. Invariant checks run after every pass (executor, not a subagent). Real calls: one canary, a 16-pair Gemma single spot check, the batch sweep, one shuffle of the winner, then debug8 under the day cap. Validation stops above 80 calls.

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
optional  executor  batched answerer real debug8 only if validation passed and ≥ 8 free-cap calls remain
sweep     executor  debug8 on s04 method-card arms, canary-only first; stop at 200/UTC day; write checks/sweep-remaining.json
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
- **Per-invocation instructions:** real calls only for the canary, the validation, and the debug8 sweep; validation calls ≤ 80; judge-call saving vs one call per question (reader and writer calls are not the ratio); hit rates; run order (canary-only arms first); remaining list matches the arms not started after the free-cap stop.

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
- Real calls: one canary, spot check (16), size sweep, one shuffle of the winner, optional answerer check (only with ≥ 8 calls of room), debug8 sweep; within the day rule (brief A14). Validation stops above 80 calls. The sweep stops at 200 free calls on that UTC day.
- Runs in parallel with the messy-documents track; main-track tests must pass unchanged after every change.

## Audits folder
`spec/stages/s06-performance/audits/` — `<YYYY-MM-DD>-audit-base-mechanics-r<n>.md`, `<YYYY-MM-DD>-audit-base-validity-r<n>.md`, `<YYYY-MM-DD>-audit-trajectory-final-r<n>.md`, `<YYYY-MM-DD>-planted-bug-test.md`.

OPEN:
- Auditor model: default `inherit` (s05 planted-bug test caught 3/4); revisit if plant 1 is missed.
- Round cap: default 3 (s05 used 4); the stage is smaller.
- Validity audit before or after the debug8 sweep: default before (the sweep uses the validated mode).
