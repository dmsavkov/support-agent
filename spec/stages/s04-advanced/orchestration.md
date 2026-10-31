# orchestration — s04-advanced

## Conclusion
One executor builds and runs. Two read-only auditors from the s02 family (flat under `.cursor/agents/`, extensions of `audit-base`): **`audit-experiment-results`** (correctness: leaks R1–R6, ORACLE/EVREC tags, method fidelity to METHODS-v0.2 cards, numbers recomputed, report claims) and **`audit-trajectory`** (process: budget, call class per role, cache hits, order cheap-first, stop points). Fresh auditor every round; cap **4 rounds**, then the human decides. Audits run once per phase end, never per architecture. Budget: up to 750 real calls per UTC day without asking; more than 750/day needs human approval (hard cap 950 from OpenRouter). Phase 1 uses 0 API calls; the D1 + proxy stop point stays.

Goal, Vision, acceptance rules, expected values, done test: [`brief.md`](brief.md). Execution plan: [`plan.md`](plan.md) (frozen at start); open items and approvals: [`fix_plan.md`](fix_plan.md). Mechanism steps live in [`context/v2/spec-v3.html`](../../../context/v2/spec-v3.html) (§5b, §5c) and [`context/v2/METHODS-v0.2.md`](../../../context/v2/METHODS-v0.2.md). Do not copy them here. The HTML is not the plan; `plan.md` is.

## Agent graph
```
prereq   Ensure phase 0 (the 1-question real canary, qid 3d86fd0a) is good enough already: it passed, and its
         calls-per-role log exists. If not, rerun it once. No audit.
phase 1  executor  D1 + P-PROXY (0 API calls) ........ → end: audit-experiment-results (fidelity, leaks, proxy sanity)
         STOP → human review (brief.md#expected-values); approval recorded in fix_plan.md
phase 2  executor  D5 + D4 on proxy, then real debug8 for the proxy top 2–3
                    end: audit-trajectory, then audit-experiment-results (before EXPERIMENTS rows)
phase 3  executor  D3 ladder (b10 real first), proxy, then real debug8 for the top 2–3
                    end: audit-trajectory, then audit-experiment-results (before EXPERIMENTS rows)
any time  accuracy collapse or budget thrash → audit-trajectory
debug8 at all: the proxy checks only evidence-in-context; debug8 is the cheapest real accuracy check, the same gate as s02.
close    done test (brief.md#done-test)
```

## Audit loop
```
round = 1
while round <= 4:
    executor: freeze snapshot (commit, run ids, proxy tables, report HTML); run tests + fake runs
    executor: start a FRESH auditor with the handoff; wait
    executor: save report verbatim → audits/<YYYY-MM-DD>-<agent>-r<round>.md, `sha256: <hash>` on top
    executor: each issue → CONFIRMED / REFUTED in fix_plan.md with evidence
    if verdict is TRUSTWORTHY (or WITH CAVEATS) and no open BLOCKING/MAJOR: break → next phase
    if verdict is CANNOT JUDGE: fix inventory/prerequisites, rerun the same round
    if a BLOCKING issue is REFUTED: stop → human
    executor: fix CONFIRMED issues; rerun tests; round += 1
round > 4 → stop → human (attach all round reports)
```
- Never reuse an auditor across rounds; a fresh one forms its own view before reading earlier audits.
- `audit-trajectory` verdicts are CONTINUE / ADJUST / STEP BACK; ADJUST or STEP BACK pauses real runs until handled in `fix_plan.md`.
- Stop → human also on: a brief stop trigger, the D1 + proxy stop point, any judge or frozen-asset change, `SPEC-CHANGE`.

## Before trusting the auditors
Planted-bug test once, on fixture runs in a throwaway branch:
1. A method reads `question_type` (not via `route_label`) → `audit-experiment-results` must report BLOCKING.
2. An EVREC row appears in an accuracy table → BLOCKING.
3. The dense module still calls the hash256 encoder under name `C-DENSE` → MAJOR.
4. D3-b10 config logs ~50 write calls/Q (batch ignored) → `audit-trajectory` must report ADJUST/STEP BACK.
Save as `audits/<date>-planted-bug-test.md`. A miss → fix the agent first.

## Subagents

### audit-experiment-results
- **Agent file:** `.cursor/agents/audit-experiment-results.md` (extension of `.cursor/agents/audit-base.md`). Trajectory: `.cursor/agents/audit-trajectory.md`.
- **Trigger:** end of each phase (phase 1 before the human review); always before `spec/EXPERIMENTS.md` rows. Never per architecture.
- **Decision it feeds:** "may these results be logged and used to choose the next configs?"
- **Inventory:**
  - Stage files: this folder (`brief.md` first: Vision, acceptance rules; `plan.md`; `fix_plan.md` last)
  - Domain: `context/v2/spec-v3.html`; `context/v2/METHODS-v0.2.md` (cards + R1–R6 + exceptions X1/X2). v0.1 cards: `context/v1/METHODS.md`
  - Code: method modules for D1/D3/D4/D5, router, proxy mode, judge prompt file
  - Configs: `configs/base.yaml`, `configs/archs/A47.yaml`–`A71.yaml`, fixes for A07/A22/A24
  - Sets: `sets/debug8.json`, `sets/val40.json` (no `sets/smoke3.json`; canary is `python -m lme.runner --qid 3d86fd0a`)
  - Runs: proxy tables; real debug8 folders under `results/lme/A*/`; canary folder (qid `3d86fd0a`)
  - Derived: registry, s04 report HTML (open in the browser)
  - Gotchas: n=8 is a screen; ORACLE = upper bound; EVREC = evidence recall at context; stand-in labels must be gone
- **Check against:** acceptance rules A1, A2, A4, A5, A6, A9, A10, A11; numbers recomputed from `predictions.jsonl` for ≥ 3 configs; each method vs its METHODS card.
- **Connections:** report → `audits/<date>-audit-experiment-results-r<n>.md` → CONFIRMED/REFUTED in `fix_plan.md` → `EXPERIMENTS.md` rows only after TRUSTWORTHY.
- **Why:** the executor believes its own code; leaks and stand-ins under real names are silent.

### audit-trajectory
- **Trigger:** end of each phase with real calls (2, 3); on accuracy collapse or budget thrash. Never per architecture.
- **Decision it feeds:** "continue, adjust, or step back before spending more calls?"
- **Inventory:**
  - All s04 run folders (fake, proxy, real), ordered by time
  - Budget: `results/lme/_budget/budget_day.json` (750/day self-approved, enforced in `lme/budget_day.py`; > 750 needs a human approval line in `fix_plan.md` mirrored to `results/lme/_budget/approvals.json`); `calls.jsonl` per run (per role, cache hit/miss)
  - Cache: `cache/llm/` (write/query), `cache/emb/`, `cache/models/`
  - Freeze commit; `git log` since freeze; `fix_plan.md` (read last)
  - Expected values: `brief.md#expected-values`
- **Connections:** CONTINUE / ADJUST / STEP BACK → executor; next trigger written back here.
- **Why:** per-question cost is ~21 calls; waste is invisible inside one run and only shows across runs.

## Handoff template
```
Agent: audit-experiment-results | audit-trajectory
Stage: spec/stages/s04-advanced/
Inventory: orchestration.md#audit-experiment-results | orchestration.md#audit-trajectory
Decision it feeds: <e.g. before the D1 + proxy human review>
Scope: <optional arch list / phase>
Snapshot: commit <sha>; runs <ids>; artifact dirs <paths>
Round: r<n> of 4
Prerequisites done: <tests + fake runs output at <path>; report rendered at <path>>
```

## Mechanics
- Auditors are read-only; they return the report as the final message; the executor saves it verbatim with a `sha256:` line.
- Model: pin a different model for auditors than the executor where possible; record it in each report.
- Browser: executor and `audit-experiment-results` open the report HTML in Cursor's browser; Playwright optional.
- No auditor makes API calls.

## Audits folder
`spec/stages/s04-advanced/audits/` — `<YYYY-MM-DD>-<agent>-r<n>.md`; planted-bug test `<date>-planted-bug-test.md`.
