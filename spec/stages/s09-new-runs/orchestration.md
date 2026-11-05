# orchestration — s09-hard-set-sweep

**Stage path:** `spec/stages/s09-hard-set-sweep/` (brief OPEN-1). Agent-drafted, human-approved. This file has no plan steps (see `plan.md#steps`), no brief content (see `brief.md`) and no agent text (see `.cursor/agents/`).

## 1. Conclusion
- **Executor:** one Cursor coding agent. It runs all prerequisites, arms and reports. It also does a cheap **mechanics self-check** on the first FakeLLM/smoke run of each new arm type. That check is not a subagent.
- **Results audits:** `audit-experiment-results` (reused; it extends `audit-base`). It is results-only and never reads the trajectory. One audit per group:
  - main G1;
  - main G2;
  - main G3 + combined arm;
  - legal real-call arms (E4, H1, plus the 0-call tables they depend on);
  - the confirm step (held-out 110 + legal fresh set). The repo rule "no audit path → no EXPERIMENTS row" requires this one before any Winner row.
- **Trajectory audit:** `audit-trajectory` (reused), **once**, at stage close. It runs earlier only on an alarm (§2).
- **Loop:** a fresh auditor every round, **cap 3** (as in s06/s07). An audit blocks the next group until every BLOCKING and MAJOR issue is CONFIRMED-and-fixed or REFUTED.
- **Before the first audit:** a planted-bug test (§4).
- **Hard constraints:** no paid call without Dmitry's approval in chat (this gates G3); day count ≤ 750 without an approval line, never > 950; subagents are read-only and make 0 API calls; no git push.

## 2. Agent graph
```
P1–P6 (0 calls) ─► executor self-check per new arm type ─► canaries
   │
   ├─ Main:  A72 + G1 ─► [results audit: main-g1] ─► G2 ─► [results audit: main-g2]
   │         ─► G3 (if approved) + combined ─► [results audit: main-g3c]
   │         ─► held-out 110 (≤ 2 arms + A72) ─┐
   ├─ Legal: 0-call tables ─► E4, H1 ─► [results audit: legal] ─► fresh confirm (if candidate) ─┤
   │                                                                                     ▼
   │                                                             [results audit: confirm]
   ▼
 stage report ─► [audit-trajectory: close] ─► human
```
- The planted-bug test runs once, before the main-g1 audit. Legal adds 1 plant before the legal audit.
- The legal track may run in parallel with main G1/G2 inside the same day budget. Its audit does not block main groups, and main audits do not block legal.
- **Alarms** (start `audit-trajectory` early, then continue only with its verdict):
  - an unplanned real call;
  - a run above 1.5 × its estimate;
  - an arm INVALID twice;
  - brief E1 or E2 fails;
  - two groups in a row with no candidate;
  - a scoring run with cached read/judge rows.

## 3. Audit loop
The standard spec.mdc loop, cap 3:
```
round = 1
while round <= 3:
    executor: freeze snapshot (stage commit, run ids, set hashes); run prerequisites (§6)
    executor: start a FRESH auditor with the handoff (§6); wait
    executor: save report verbatim → audits/<YYYY-MM-DD>-<agent>-<group>-r<round>.md, sha256 on top
    executor: each issue → CONFIRMED / REFUTED in fix_plan.md with evidence
    TRUSTWORTHY or WITH CAVEATS, no open BLOCKING/MAJOR → break → next group
    CANNOT JUDGE → fix inventory / prerequisites, same round again
    BLOCKING REFUTED → stop → human
    fix CONFIRMED issues (re-run only the affected arms, same commit); round += 1
round > 3 → stop → human (attach all reports)
```
- A fix that changes code changes the stage commit. Then all arms of the open group are re-run at the new commit (brief P5), and the earlier groups are listed for re-run in `fix_plan.md` → stop → human if that would pass the day budget.
- Stop → human also on any brief stop trigger (E1–E13), a change to frozen sets, or a `SPEC-CHANGE`.

## 4. Before trusting the auditor (planted-bug test)
Build these from **FakeLLM runs on hard30, on a throwaway branch** (0 calls). Give them to a fresh `audit-experiment-results` with the main-g1 inventory. The auditor must find each one with evidence, at the stated severity or higher.

| # | Plant | Expected |
|---|---|---|
| 1 | **Dead strategy:** an A62 copy whose temporal-prompt key is never read, so its prompts and answers equal A72's | BLOCKING (catalogue #3, ablation identical to parent) |
| 2 | **Set id mismatch:** one hard30 id swapped for a held-out id; the manifest still shows the frozen hash | BLOCKING |
| 3 | **Judge batch misalignment:** two verdicts swapped inside one batch of 8, so the labels belong to the wrong ids | BLOCKING |
| 4 (legal, before the legal audit) | hard40 scored on a hard40-only corpus instead of the val80 corpus | MAJOR or higher |

- Save as `audits/<date>-planted-bug-test.md` (one file; add the legal section when it runs).
- One plant missed → fix the inventory or handoff (not the agent file, unless the gap is generic) → test again with a fresh auditor. A second miss → stop → human.

## 5. Subagents

### executor mechanics self-check (not a subagent)
- **Trigger:** the first FakeLLM smoke3 (legal: smoke4) of each new arm type, then its 1-question real canary.
- **Checks:**
  - the prompt differs from A72's in the intended part only;
  - calls per question by role match the brief's cost table;
  - the brief A5 evidence field exists in the raw rows;
  - the manifest has `git_dirty` from the start and the set hash;
  - read/judge cache is off.
- **Output:** one line per arm in `checks/mechanics.md`; a failure → fix before the group runs.
- **Why no subagent:** this is cheap and mechanical. A missed case costs at most one group, and the group audit catches it (catalogue #3, config leakage). `audit-base` could audit mechanics as it did in s06, but here it would add a round per arm type for little gain.

### audit-experiment-results — main groups (`main-g1`, `main-g2`, `main-g3c`)
- **Agent file:** `.cursor/agents/audit-experiment-results.md` (extends `audit-base`).
- **Trigger:** all arms of the group are scored and the group table is written.
- **Decision it feeds:** "may these verdicts be logged and the next group start?"
- **Inventory:**
  - `brief.md` (read first: Vision, main decision rule, A1–A10, E1–E7, E13);
  - `plan.md`;
  - `fix_plan.md` (read last);
  - the frozen set files and hashes;
  - every run folder of the group plus the A72 stage run (manifests, predictions with reader raw, judge rows with batch and position);
  - resolved configs per arm;
  - `checks/mechanics.md`;
  - the group table and its script;
  - `_budget/budget_day.json`;
  - test output.
- **Check against:**
  - A5: strategy fired, from raw rows;
  - A1–A3: one commit, clean at start, set hash, n, no held-out ids, no cached read/judge;
  - no cache sharing across arms that should differ;
  - A9: judge mapping by id, guards right per batch, position effects;
  - A6–A7: wins, losses and exact McNemar recomputed from raw rows for every arm and subgroup; verdict rule applied as written;
  - A10: calls vs estimate.
- **Rules / overrides (ordered):**
  1. Results only: do not review the execution path or plan choices.
  2. Raw rows before tables.
  3. Read-only; 0 API calls; may write to a temp dir.
- **Group notes:**
  - g2: also check the A72-k10 comparison for A30-k10, A59, A63.
  - g3c: check the paid approval line and the `reader=judge-family` label for G3, and that the combined arm's parts are the declared group bests.
- **Connections:** final message → saved verbatim → CONFIRMED/REFUTED in `fix_plan.md` → fixes → fresh auditor.
- **Why:** dead strategies and id/batch mix-ups passed s04–s06 unnoticed; the executor trusts its own code.

### audit-experiment-results — legal (`legal`)
- **Agent file:** same.
- **Trigger:** E4 and H1 are scored on hard40, with the 0-call tables done.
- **Decision it feeds:** "is there a legal candidate worth a fresh confirm set?"
- **Inventory:**
  - `brief.md` (legal track, A11–A14, E8–E11);
  - `plan.md`;
  - `fix_plan.md`;
  - legal run folders (val80, hard40, route-miss9, E4, H1) with per-query rows;
  - the τ tuning output on the tune half and the split ids;
  - the corpus id lists per scored set;
  - the stage cap counter.
- **Check against:**
  - honest stack only (no title or path in any real-call arm);
  - A12: same corpus as val80;
  - A13: τ from the tune half only, and no overlap with the confirm half;
  - fallback rate > 0 on the fallback-on arms;
  - recall recomputed for ≥ 5 queries;
  - paired Δ and bootstrap CI recomputed;
  - H1 judge mapping by id;
  - k order.
- **Rules:** as for the main groups.
- **Why:** the s07 title leak passed until s08; legal numbers depend on the corpus and the stack.

### audit-experiment-results — confirm (`confirm`)
- **Trigger:** the held-out 110 runs (and the legal fresh set, if built) are scored.
- **Decision it feeds:** "may a Winner/Promising row go into EXPERIMENTS.md?"
- **Inventory:** as for main + legal, limited to the confirm runs, the frozen held-out and fresh-set hashes, and the group verdicts that chose the arms.
- **Check against:**
  - A15: each id set used once; the arms are the ones the rule chose;
  - same commit;
  - McNemar and CI recomputed;
  - ledger verdict words match the brief rule.

### audit-trajectory — close (`close`)
- **Agent file:** `.cursor/agents/audit-trajectory.md`.
- **Trigger:** the stage report is written and all results audits are closed; earlier on an alarm (§2).
- **Decision it feeds:** "close the stage, and what does the next stage need?"
- **Inventory:**
  - brief;
  - plan;
  - fix_plan;
  - every audit report in `audits/`;
  - the stage report;
  - the budget files;
  - the run index (all run ids in order, with commit and calls);
  - `EXPERIMENTS.md` (last group).
- **Check against:** brief Vision and Goal; done test; spend vs value per group; stop triggers that should have fired; whether the screen-only label holds in the report.
- **Verdict:** CONTINUE / ADJUST / STEP BACK.
- **Why:** this is the only place the run as a whole is judged; Dmitry asked for one trajectory review, not one per group.

## 6. Handoff template (filled)
```
Agent: audit-experiment-results
Stage: spec/stages/s09-hard-set-sweep/
Inventory: orchestration.md#audit-experiment-results--main-groups-main-g1-main-g2-main-g3c
Decision it feeds: may G1 verdicts be logged and G2 start?
Scope: group main-g1 — arms A72, A62, A63, A38, A41, A64, A64-retrieval, A57, A40 (new id)
Snapshot: commit <stage sha>; runs <run ids>; sets lme-hard30 19457d1e27a623c6
Round: r1 of 3
Prerequisites done: pytest output at <path>; group table rendered at <path>; checks/mechanics.md filled; budget_day.json at <path>
```
- Other groups change only Inventory, Decision, Scope and Snapshot.
- Legal snapshot sets: `legal-hard40 f68974c2a829d3bb`, `legal-route-miss9 4ddc17c4aa2f0dba`, plus the tune/confirm split hash.
- No hypotheses, no results reading, no list of fixes.

## 7. Mechanics
- Every auditor is a fresh `generalPurpose` Task with model `inherit`, read-only, 0 API calls. Record the auditor model in the report header.
- **"Use a subagent" means a real Task.** The executor never writes an audit itself (PROJECT.md).
- The report is the auditor's final message, saved verbatim by the executor with `sha256:` on top.
- The executor runs all prerequisites: tests, tables, the mechanics file. The auditor does not.
- Progress note in `fix_plan.md` about every 25 minutes during long runs (PROJECT.md nudges).
- If `.cursor/agents/` differs from the box copies this file was drafted from (dated 2026-10-30), the repo files win. Note the difference in `fix_plan.md`.

## 8. Audits folder
`spec/stages/s09-hard-set-sweep/audits/`:
- `<YYYY-MM-DD>-planted-bug-test.md`
- `<YYYY-MM-DD>-audit-experiment-results-<group>-r<n>.md`, with group ∈ `main-g1`, `main-g2`, `main-g3c`, `legal`, `confirm`
- `<YYYY-MM-DD>-audit-trajectory-close.md` (alarm runs: `-alarm-<n>`)

Each file has `sha256: <hash>` on line 1.
