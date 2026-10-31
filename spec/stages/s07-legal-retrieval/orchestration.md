# orchestration — s07-legal-retrieval

## Conclusion
One executor (the Cursor coding agent) builds the track (adapters, metric, splits, methods) and runs the ladder. Read-only audits, all from the existing family in `.cursor/agents/` (flat): **`audit-base`** as the **metric/adapter audit** (early, after adapter + metric on smoke4), **`audit-experiment-results`** as the **results audit** per phase (after v1a on val80, after v1b), and **`audit-trajectory`** once at close plus alarms. No new agent file. Fresh auditor every round; cap **3 rounds**, then the human decides. v1a: 0 LLM calls. v1b: capped (brief A14). Runs in parallel with s06 cheap-eval; main-track tests must pass unchanged after every change.

Goal, Vision, acceptance rules, expected values, done test: [`brief.md`](brief.md). Methods: [`LEGAL-METHODS.md`](../../../context/01_b/LEGAL-METHODS.md). Steps: [`plan.md#steps`](plan.md#steps). Do not copy them here.

## Agent graph
```
setup     executor  adapters (EN, RU) + metric + splits; main-track tests; import check
          executor  smoke4 reference run (code gate only)
          → audit-base: METRIC/ADAPTER audit (incl. planted bugs)
v1a       executor  reference on debug16 → val80; reproduce field guide (A10) — stop if outside tolerance
          executor  per arm (one factor, failure class stated in fix_plan.md first): debug16 → val80; class counts + examples + why
          → audit-experiment-results: RESULTS audit (v1a)
          stop → human review (v1a done)
v1b       executor  per LLM arm: FakeLLM → proxy → one canary → debug16 → val80; reading check (H1) with s06 batched judge
          → audit-experiment-results: RESULTS audit (v1b)
close     confirm200 for final 1–3 winners → audit-trajectory (whole stage) → done test → STOP → human
any time  unexpected real call, main-track test failure, low cache hit rate, brief stop trigger → audit-trajectory, then human
```
Order of v1a arms: follow the biggest failure classes found on the reference (record in fix_plan.md). Order may change if plan.md gives a reason.

## Audit loop
```
round = 1
while round <= 3:
    executor: freeze snapshot (commit, run ids, split files, check outputs, val80 tables); run main-track tests + metric tests
    executor: start a FRESH auditor with the handoff; wait
    executor: save report verbatim → audits/<YYYY-MM-DD>-<agent>-<scope>-r<round>.md, `sha256: <hash>` on top
    executor: each issue → CONFIRMED / REFUTED in fix_plan.md with evidence
    if TRUSTWORTHY (or WITH CAVEATS) and no open BLOCKING/MAJOR: break → next phase
    if CANNOT JUDGE: fix inventory/prerequisites, rerun the same round
    if a BLOCKING issue is REFUTED: stop → human
    executor: fix CONFIRMED issues; rerun tests and affected runs; round += 1
round > 3 → stop → human (attach all round reports)
```
- Never reuse an auditor across rounds.
- `audit-trajectory` verdicts CONTINUE / ADJUST / STEP BACK; ADJUST or STEP BACK pauses real calls.
- Also stop → human on: a brief stop trigger, split change after results, any change to main-track code behaviour, `SPEC-CHANGE`.

## Before trusting the auditors
Planted-bug test inside the first metric/adapter audit, on throwaway fixtures:
1. Off-by-one gold span (end offset +1) in the EN adapter → MAJOR (metric drift on the known case).
2. EN offsets applied to a RU doc for one query → BLOCKING.
3. Metric counts overlapping retrieved chunks twice (recall can exceed coverage) → BLOCKING.
Save as `audits/<date>-planted-bug-test.md`. A miss → fix per-invocation instructions and rerun; a second miss → stop → human.

## Subagents

### metric/adapter audit (audit-base, early)
- **Agent file:** `.cursor/agents/audit-base.md`.
- **Trigger:** after EN/RU adapters, metric and splits exist and the smoke4 reference run passed.
- **Decision it feeds:** "can we trust the metric and gold enough to compare methods?"
- **Inventory:** brief (Vision, acceptance rules, expected values first); plan; fix_plan (read last); adapter code; metric code + unit tests; official known-case check output; EN span = answer check; RU locate log (found, duplicates, short-doc flags, renamed/URL-encoded paths); split files + seed; smoke4 run; main-track test output; import check; planted-bug fixtures.
- **Per-invocation instructions:** recompute P/R@k by hand for ≥ 3 queries (one multi-snippet, one MAUD, one RU) from raw text; confirm A2–A9; check no EN offsets touch RU docs; check RU covers only CUAD + ContractNLI; check splits are stratified, disjoint and identical EN/RU.
- **Why:** a wrong metric or span silently invalidates every later comparison.

### results audit (audit-experiment-results, per phase)
- **Agent file:** `.cursor/agents/audit-experiment-results.md` (extension of `audit-base`).
- **Trigger:** after v1a on val80 (all arms); after v1b.
- **Decision it feeds:** "are these per-step conclusions and their 'why' supported, and which methods go to the reading test / v2?"
- **Inventory:** brief; plan; fix_plan (read last, incl. pre-stated arm factor and target class); run folders per arm; val80 tables; failure-class assignments + rules; examples; reference run; field-guide comparison; call logs and cache stats (v1b); canary folders; reading-check outputs and judge verdicts (v1b).
- **Per-invocation instructions:** confirm each arm changes one factor (A11); recompute metrics for ≥ 3 queries per audited arm; sample ≥ 5 class assignments and check them against raw text; check "why" claims follow from class counts; check no confirm200 use before winners; check v1a 0 calls; for v1b check caps, cache rates, canary-before-debug, judge mode and model.
- **Why:** the executor believes its own story about why a method worked.

### audit-trajectory (close + alarms)
- **Agent file:** `.cursor/agents/audit-trajectory.md`.
- **Trigger:** once at close; at once on an unexpected real call, a main-track test failure, or a low cache hit rate.
- **Decision it feeds:** "continue, adjust, or step back?"
- **Inventory:** all s07 runs in time order; call logs per role with cache hit/miss; budget day record; main-track test history; fix_plan (last); brief expected values.
- **Per-invocation instructions:** real calls only in v1b and within cap; arm order follows failure classes; no redrawn splits; s06 parallel work did not break shared core.

## Handoff template
```
Agent: audit-base (metric/adapter) | audit-experiment-results (results v1a | v1b) | audit-trajectory
Stage: spec/stages/s07-legal-retrieval/
Inventory: orchestration.md#metricadapter-audit-audit-base-early | orchestration.md#results-audit-audit-experiment-results-per-phase | orchestration.md#audit-trajectory-close--alarms
Decision it feeds: <from the subagent block>
Scope: smoke4 + adapters | val80 v1a arms | v1b arms + reading check | whole stage
Snapshot: commit <sha>; run ids; split files + seed; check outputs
Round: r<n> of 3
Prerequisites done: main-track tests + metric tests output; import check; (metric audit) planted-bug fixtures
```

## Mechanics
- Auditors: fresh `generalPurpose` Task, model `inherit`, read-only; no API calls; report returned as final message; executor saves it verbatim with `sha256:`. Record the auditor model in each report.
- Data stays out of git; auditors read it from the local data location named in plan.md.
- Real calls only in v1b, within brief A14.

## Audits folder
`spec/stages/s07-legal-retrieval/audits/` — `<YYYY-MM-DD>-audit-base-metric-adapter-r<n>.md`, `<YYYY-MM-DD>-audit-experiment-results-v1a-r<n>.md`, `<YYYY-MM-DD>-audit-experiment-results-v1b-r<n>.md`, `<YYYY-MM-DD>-audit-trajectory-final-r<n>.md`, `<YYYY-MM-DD>-planted-bug-test.md`.

OPEN:
- Results audit agent: default `audit-experiment-results` (domain fit) rather than plain `audit-base`.
- Extra mid-v1a results audit if the grid is large (> 10 arms): default no; trajectory alarm covers drift.
- Auditor model: default `inherit`.
