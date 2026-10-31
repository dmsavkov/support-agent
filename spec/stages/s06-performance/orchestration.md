# orchestration — s06-performance

## Conclusion
One executor (the Cursor coding agent) builds the batched switches and three passes, runs FakeLLM → EVREC → one canary, then the validation, then debug8 on the s04 arms. Two read-only audits, both `audit-base` (`.cursor/agents/audit-base.md`) with stage instructions: **mechanics audit** early (after the first small batched run on smoke3) and **validity audit** at the end of the validation. **`audit-trajectory`** (`.cursor/agents/audit-trajectory.md`) once at close, plus at once on an alarm. No new agent file. Fresh auditor every round; cap **3 rounds**, then the human decides. Invariant checks run after every pass (executor, not a subagent). Real calls: canary + validation (~15) + debug8 sweep, within the day rule.

Goal, Vision, acceptance rules, expected values, done test: [`brief.md`](brief.md). Steps: [`plan.md#steps`](plan.md#steps). Do not copy them here.

## Agent graph
```
build     executor  switches + three passes + rule judge (plan.md#steps)
          executor  FakeLLM single vs batched; invariants after each pass; kill-and-resume demo
          executor  first small batched run on smoke3 (FakeLLM, then one real canary)
          → audit-base: MECHANICS audit (incl. planted wrong mapping)
validate  executor  freeze ~80-pair ID list + pass rules in fix_plan.md BEFORE any call
          executor  Gemma single-mode re-judge vs saved Laguna; batch 16 → 8 (→ 4); one shuffle
          → audit-base: VALIDITY audit
          stop → human if: batch 4 fails, non-monotonic, Gemma-vs-Laguna stop trigger
optional  executor  batched answerer + its debug8 check (only if brief OPEN default allows)
sweep     executor  debug8 on every s04 arm with a method card, canary-only arms first, validated mode
close     audit-trajectory (whole stage) → done test → STOP → human review
any time  unexpected real call, low cache hit, brief stop trigger → audit-trajectory, then human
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
- **Trigger:** after the first small batched run on smoke3 (FakeLLM + one real canary), before the validation spends calls.
- **Decision it feeds:** "are the three passes correct enough to spend real calls on the validation?"
- **Inventory:** brief (Vision, acceptance rules first); plan; fix_plan (read last); switch and pass code; cache key code; FakeLLM single and batched runs; invariant output per pass; kill-and-resume demo output; canary run folder with per-role calls and cache stats; main-track test output; planted-bug fixture run.
- **Per-invocation instructions:** recompute item mapping for every item of ≥ 2 batches from raw prompts and replies; check resume re-pays nothing; check modes share cache hits on the same items; check mode/batch size/judge model recorded per verdict and per run; check no batch mixes methods inside a method; check A1–A6, A15.
- **Why:** mapping and resume bugs are silent and would poison every later verdict.

### validity audit (audit-base, end of validation)
- **Agent file:** `.cursor/agents/audit-base.md`.
- **Trigger:** after the batch-size sweep and Gemma-vs-Laguna re-judge finish.
- **Decision it feeds:** "may batched judging at the chosen size be used for scoring runs?"
- **Inventory:** brief; plan; fix_plan (read last, incl. pre-frozen sample and rules with timestamp); frozen sample ID list; saved single-mode verdicts; Gemma single and batched verdicts per size and shuffle; per-verdict position and judge model; reference-guard results; rule-judge output; validation report.
- **Per-invocation instructions:** recompute agreement and flips by direction from raw verdicts for every size; check comparison is per item vs single mode, not vs accuracy; check rules and sample were frozen before the first call; check position effect from the shuffle; check the 4 canary/gold qids; check fallback verdicts are excluded or validated; check chosen size follows the rule; check A7–A12.
- **Why:** a false positive here makes every later accuracy number wrong.

### audit-trajectory (close + alarms)
- **Agent file:** `.cursor/agents/audit-trajectory.md`.
- **Trigger:** once at close; at once on an unexpected real call, low cache hit rate, or saving < 3x.
- **Decision it feeds:** "continue, adjust, or step back before more calls?"
- **Inventory:** all s06 runs in time order; per-run call logs by role with cache hit/miss; budget day record; latency per pass; fix_plan (last); brief expected values.
- **Per-invocation instructions:** real calls only for canary, validation, debug8 sweep; savings vs single mode; hit rates; run order (canary-only arms first).

## Handoff template
```
Agent: audit-base (mechanics | validity) | audit-trajectory
Stage: spec/stages/s06-performance/
Inventory: orchestration.md#mechanics-audit-audit-base-early | orchestration.md#validity-audit-audit-base-end-of-validation | orchestration.md#audit-trajectory-close--alarms
Decision it feeds: <from the subagent block>
Scope: smoke3 batched run | validation sample (~80) | whole stage
Snapshot: commit <sha>; run ids; frozen sample ID list; invariant output
Round: r<n> of 3
Prerequisites done: tests + FakeLLM output; invariant checks; planted-bug fixture (mechanics only)
```

## Mechanics
- Auditors: fresh `generalPurpose` Task, model `inherit`, read-only; no API calls; report returned as final message; executor saves it verbatim with `sha256:`. Record the auditor model in each report.
- Real calls: canary, validation (~15), optional answerer check (~4–8), debug8 sweep; within the day rule (brief A14).
- Runs in parallel with the messy-documents track; main-track tests must pass unchanged after every change.

## Audits folder
`spec/stages/s06-performance/audits/` — `<YYYY-MM-DD>-audit-base-mechanics-r<n>.md`, `<YYYY-MM-DD>-audit-base-validity-r<n>.md`, `<YYYY-MM-DD>-audit-trajectory-final-r<n>.md`, `<YYYY-MM-DD>-planted-bug-test.md`.

OPEN:
- Auditor model: default `inherit` (s05 planted-bug test caught 3/4); revisit if plant 1 is missed.
- Round cap: default 3 (s05 used 4); the stage is smaller.
- Validity audit before or after the debug8 sweep: default before (the sweep uses the validated mode).
