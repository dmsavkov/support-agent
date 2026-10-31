# orchestration — s05-robustness

## Conclusion
One executor (the Cursor coding agent) builds each variant, runs its checks, FakeLLM, EVREC and one canary. Read-only self-audits from the existing family (extensions of `audit-base`): **`audit-experiment-results`** (correctness: label validity, leaks, cache keys, EVREC recomputed) and **`audit-trajectory`** (process: real calls, cache hit rates, run order). No new agent file. `audit-experiment-results` runs after the LoCoMo adapter, after LongMemEval-M, after each finished mutation, and at the end. `audit-trajectory` (step back) runs only 3 times: after all 5 mutations, after both datasets (LongMemEval-M + LoCoMo), and final; plus at once on an unexpected real call or low cache hit. Fresh auditor every round; cap **4 rounds**, then the human decides. Real calls: one canary per bench/mutation only. Stop after all variants + EVREC + canaries.

Goal, Vision, acceptance rules, expected values, done test: [`brief.md`](brief.md). Steps: [`plan.md#steps`](plan.md#steps). Do not copy them here.

## Agent graph
```
per variant (order: clean cache fill → date shift → deletion → distractors → noise → D12 → LongMemEval-M → LoCoMo;
             small sets before large)
  executor  state rule, seed, expected EVREC effect, expected change counts (in fix_plan.md) BEFORE generating
  executor  generate → acceptance checks → 5-sample self-review → HTML diff page
  executor  FakeLLM → EVREC vs clean → one real canary
  end:      audit-experiment-results (variant scope)
after all 5 mutations      audit-trajectory (mutations block)
LongMemEval-M: first step = ID-reuse + gold-presence check; mismatch → STOP → human
LoCoMo:       adapter → audit → ladders → full-set EVREC
after M + LoCoMo           audit-trajectory (datasets block)
close     final audit-experiment-results + audit-trajectory (whole stage) → done test → STOP → human review
any time  brief stop trigger, unexpected real call, low cache hit → audit-trajectory, then human
```
Order may change if plan.md gives a reason (record in fix_plan.md).

## Audit loop
```
round = 1
while round <= 4:
    executor: freeze snapshot (commit, variant ids + seeds, check output, EVREC tables, diff page); run checks + FakeLLM
    executor: start a FRESH auditor with the handoff; wait
    executor: save report verbatim → audits/<YYYY-MM-DD>-<agent>-<variant>-r<round>.md, `sha256: <hash>` on top
    executor: each issue → CONFIRMED / REFUTED in fix_plan.md with evidence
    if TRUSTWORTHY (or WITH CAVEATS) and no open BLOCKING/MAJOR: break → next variant
    if CANNOT JUDGE: fix inventory/prerequisites, rerun the same round
    if a BLOCKING issue is REFUTED: stop → human
    executor: fix the RULE (never hand-patch items); regenerate; rerun checks; round += 1
round > 4 → stop → human (attach all round reports)
```
- Never reuse an auditor across rounds.
- `audit-trajectory` verdicts CONTINUE / ADJUST / STEP BACK; ADJUST or STEP BACK pauses real calls.
- Also stop → human on: a brief stop trigger, any change to original data or frozen assets (judge), `SPEC-CHANGE`.

## Before trusting the auditors
Planted-bug test once, on throwaway fixture variants:
1. Deletion leaves the answer string in a non-gold session → `audit-experiment-results` BLOCKING.
2. Date shift misses an absolute in-text date inside an evidence session → MAJOR.
3. Noise inserts a filler turn into a frozen evidence session → BLOCKING.
4. Cache key includes the dataset name, so a mutation re-writes unchanged sessions → `audit-trajectory` ADJUST/STEP BACK (and MAJOR from audit-experiment-results).
Save as `audits/<date>-planted-bug-test.md`. A miss → fix the per-invocation instructions first.

## Subagents

### audit-experiment-results (per variant + final)
- **Agent file:** `.cursor/agents/audit-experiment-results.md` (extension of `.cursor/agents/audit-base.md`). The Task tool has no type with this name. The executor starts a fresh `generalPurpose` Task whose prompt is this handoff plus "follow those two files, stay read-only, return the report as the final message". Model: inherit. Do not `resume` an auditor. After it returns, `git status` must show no auditor writes; if it does, discard them and save only the final message.
- **Trigger:** after the LoCoMo adapter; after LongMemEval-M; after each finished mutation; final (whole stage).
- **Decision it feeds:** "is this variant valid enough to enter the bench and be run by any architecture?"
- **Inventory:** brief (Vision, acceptance rules first); plan; fix_plan (read last, incl. the pre-stated rule/seed/expectations); generator rule code; base split and variant data; per-item change log; acceptance-check output; 5-sample self-review; HTML diff page (open in browser); EVREC tables vs clean; canary folder; cache key code; LoCoMo adapter and source file (for LoCoMo).
- **Per-invocation instructions:** independently sample ≥ 5 items NOT in the executor's self-review; for each, check the label is still true and no new valid answer exists; recompute EVREC for ≥ 3 items; confirm A1–A11, A13–A16 for this variant. On a fixture or smoke set smaller than debug8, re-read every item (a disjoint sample of 5 does not exist). Mutation-specific: deletion — grep remaining history for the source answer, and confirm the id did not gain `_abs`; date shift — scan evidence, answer, and question text for unshifted absolute dates; noise — diff frozen sessions byte-for-byte; distractors — check filters and timestamps vs gold sessions; D12 — read ≥ 10 paraphrases for hints and near-copies; LongMemEval-M — ID and gold-presence check; LoCoMo — category mapping, cat 5 → abstention, no summaries/observations reach methods, turn→session evidence mapping.
- **Connections:** report → saved verbatim → CONFIRMED/REFUTED in fix_plan → rule fix + regenerate → fresh auditor.
- **Why:** a broken label is silent; the executor believes its own rule.

### audit-trajectory (3 checkpoints + alarms)
- **Agent file:** `.cursor/agents/audit-trajectory.md`. Same Task invocation as audit-experiment-results (fresh `generalPurpose`, model inherit, no resume).
- **Trigger:** 3 checkpoints only: (1) after all 5 mutations are done, (2) after LongMemEval-M and LoCoMo are done, (3) final close. Alarm trigger, at once: an unexpected real call or a cache hit rate below expectation. Not per variant: canaries cost a few calls each and data errors are caught by audit-experiment-results.
- **Decision it feeds:** "continue, adjust, or step back before more calls?"
- **Inventory:** all s05 runs in time order; per-run call logs (per role, cache hit/miss); daily budget record; cache key code; fix_plan (last); brief expected values.
- **Per-invocation instructions:** real calls = canaries only; hit rate per variant vs expectation (frozen evidence never re-written); run order clean → mutations, small → large.
- **Why:** cache misses and stray calls are invisible inside one run.

### executor self-review (not a subagent)
Per mutation: 5 random items (seeded), original vs mutated side by side; one verdict per item: label still correct / no new valid answer / change realistic. Any fail → fix the rule, regenerate. Output: HTML diff page for Dmitry (~5 items per mutation; D12: 10 paraphrases).

## Handoff template
```
Agent: audit-experiment-results | audit-trajectory
Stage: s05-robustness
Inventory: orchestration.md#audit-experiment-results-per-variant--final | orchestration.md#audit-trajectory-3-checkpoints--alarms
Decision it feeds: variant <name> enters the bench? | continue before next variant?
Scope: variant <name> on <smoke3/debug8/debug10>  (or: whole stage, final)
Snapshot: commit <sha>; variant ids + seeds; check output, EVREC tables, diff page, canary run dirs
Round: r<n> of 4
Prerequisites done: acceptance checks + FakeLLM output at <path>; diff page rendered at <path>
```

## Mechanics
- Auditors read-only; no API calls; return the report as the final message; executor saves it verbatim with `sha256:`.
- Auditor model is inherit (approved 2026-10-31). Record the model name in each report. Independence is the fresh context, not a second model.
- Executor and audit-experiment-results open the HTML diff page and stability matrix in Cursor's browser.
- Real calls: canaries only (A12). The cloud agent currently runs free-only with a 200/day cap.

## Audits folder
`spec/stages/s05-robustness/audits/` — `<YYYY-MM-DD>-<agent>-<variant>-r<n>.md`; final `<date>-<agent>-final-r<n>.md`; planted-bug test `<date>-planted-bug-test.md`.

OPEN:
- Audit per mutation vs per pair of cheap mutations (date shift + deletion): default per mutation.
- Variant order: default as in the agent graph.
