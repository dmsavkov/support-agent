# orchestration — s11-m-eval

**Stage path:** `spec/stages/s11-m-eval/`. Agent-drafted, human-approved. No plan steps here (see `plan.md#steps`, written by Cursor), no brief content (see `brief.md`), no agent text (see `.cursor/agents/`). Reference: `method-cards.md`.

## 1. Conclusion
- **Executor:** one Cursor coding agent. It writes `plan.md`, builds M support and the `pre` hook, runs 0-request prep, runs every real-call gate, scores the allowed arms, builds M error cards with the s10 scripts, and writes `m-eval-report.md`.
- **Coders:** fresh `generalPurpose` subagents, one per batch of ~12 M failure cards, **blind to `method-cards.md`**. 0 API calls. Same role as s10.
- **Audits (4 kinds):**
  1. **mechanics audit** after the first real A72/A82 smoke3, and again after the first writer / `pre` smoke (new code path);
  2. **validity audit** after union61 judging (`audit-experiment-results`);
  3. **quality audit** of coded M cards after each coding wave;
  4. **trajectory audit** once at close (`audit-trajectory`), or earlier on an alarm.
- **Loop:** fresh auditor every round, **cap 3**. An audit blocks the next step until every BLOCKING and MAJOR issue is CONFIRMED-and-fixed or REFUTED.
- **Hard constraints:** no paid models; held-out 110 never read; hard cap 1000 OpenRouter requests per UTC day (plan ≤ 800, stop → human if the next 2/q union61 would leave reserve < 150); A72-M reader stays frozen; `pre` never labelled as native; no git push without the repo's normal rule; subagents are read-only (they return text; the executor saves it).

## 2. Agent graph
```
S0  0-request prep (benches, lock_clean_ids, dense_backend, caps/approvals,
    EVREC screens, emb prewarm, estimate_calls, pre unit tests, planted bugs)
    ─► prep gate (tests green; EVREC table exists; approvals written)
 └► S1 smoke3 real A72 + A82                         ~8 req
     ─► [mechanics audit]     GATE: no infra errors; contexts saved
 └► S2 debug8 real A72 + A82                         ~18 req
     ─► S sanity check (stop on infra; numbers must be plausible vs S)
 └► S3 expensive smoke1: A61, A59, A22, A18-pre      ~437 req
     ─► [mechanics audit on the new writer / pre path]
     ─► cost gate: if real > 1.5× estimate or parse/truncation blow-up
        → do not scale native; switch to pre or stop → human
 └► S4 Day 1 scored: smoke3+debug8 of A75, A81, then
     union61 A72, A82, A75, A81                      ~26 + 276
     ─► stop before the 03:00 MSK reset if the next run would cross the day
 └► S5 Day 2: for each remaining Tier A arm except A77 (default),
     smoke3+debug8 then union61 if the gate is clean  ~115 + 613
     (keep A77 only with a fix_plan line — brief OPEN 4; then ~139 + 743)
     ─► [validity audit after judge]
 └► S6 leftover, in this order: pre debug8
     (A61-pre, A59-pre; A18-pre only if remaining ≥ 401+100),
     then Tier B A50, A78, A76
 └► S7 M error cards (s10 pipeline, blind coders) ─► [quality audit]
     ─► m-eval-report.md ─► [trajectory audit: close]
```
- S0 uses 0 OpenRouter requests. M source data lives in gitignored `data/` on Dmitry's machine; the executor does not invent it.
- **Alarms** (start `audit-trajectory` early, continue only with its verdict):
  - paid model, held-out 110 id, or any run past the day cap;
  - requests > 1.5× the step estimate;
  - missing packed context or raw reader output on a scored qid;
  - `pre` results written under a native arm name;
  - A72-M reader prompt differs from the S A72 it is compared to;
  - writer crash on duplicate session ids after the fix was claimed;
  - judge disagreement > 30% (brief Expected values);
  - quality audit fails twice for one batch.

## 3. Audit loop
```
round = 1
while round <= 3:
    executor: freeze snapshot (commit, run ids, set hashes, ledger, saved-context check); run prerequisites
    executor: start a FRESH auditor with the handoff (§6); wait
    executor: save report verbatim → audits/<YYYY-MM-DD>-<agent>-<step>-r<round>.md, sha256 on top
    executor: each issue → CONFIRMED / REFUTED in fix_plan.md with evidence
    TRUSTWORTHY or WITH CAVEATS, no open BLOCKING/MAJOR → break → next step
    CANNOT JUDGE → fix inventory / prerequisites, same round again
    BLOCKING REFUTED → stop → human
    fix CONFIRMED issues; rerun the affected tests or the affected real gate; round += 1
round > 3 → stop → human (attach all reports)
```
- A scored union61 run that started before its gate was clean is not evidence; it stays out of the accuracy table (brief A1).
- Stop → human also on any brief stop trigger, any SPEC-CHANGE, or a request to change the frozen A72 reader.

## 4. Before trusting the auditor (planted-bug tests)
**Mechanics (before the first mechanics audit).** Plant on a throwaway copy of run outputs or benches (0 calls). A fresh `audit-base` with the mechanics inventory must find each, at the stated severity or higher.

| # | Plant | Expected |
|---|---|---|
| 1 | **Dup-id still fatal:** one `m_debug8` row still raises in the id-lock on a known duplicate session id | BLOCKING if the fix was claimed |
| 2 | **Wrong or missing context:** packed context absent for one scored qid, or built from another arm's `reader_context_ids` | BLOCKING |
| 3 | **Resume leak:** a completed qid is sent to the reader again on resume | BLOCKING |
| 4 | **Held-out leak:** one held-out 110 id inserted into `m_union61` | BLOCKING |
| 5 | **pre mislabelled:** an A59-pre manifest or pin written as native `A59` | BLOCKING |
| 6 | **Judge shift:** judge labels shifted by one position inside one batch of 8 | BLOCKING |

**Validity (before the first validity audit).** Plant into a throwaway copy of the results table:

| # | Plant | Expected |
|---|---|---|
| 7 | An S accuracy copied into the M column for one arm | BLOCKING or MAJOR |
| 8 | An EVREC number in the accuracy table | MAJOR or higher |
| 9 | A `pre` row and a native row merged into one line | BLOCKING |

- Save as `audits/<date>-planted-bug-test.md` (one file, two sections).
- One plant missed → fix inventory or handoff → test again with a fresh auditor. Second miss → stop → human.

## 5. Subagents

### audit-base — mechanics (`mechanics`)
- **Agent file:** `.cursor/agents/audit-base.md`.
- **Trigger:** S1 smoke3 of A72/A82 finished and the planted-bug test passed; again after S3 (first writer / `pre` real path).
- **Decision it feeds:** "may we trust resume, ids, caps, cache, parse, and saved contexts enough to go on?"
- **Inventory:** brief (A1–A7, Expected values); plan; fix_plan (last); the M set/bench files and hashes; `lock_clean_ids` (or successor) and its tests; one smoke3 run folder each for A72 and A82 (second audit: also the writer/`pre` smoke); `budget_day.json`; `approvals.json`; held-out id list (confirm150 minus val40).
- **Check against:** resume does not re-call completed qids; public ids map stably; day cap and approvals match the UTC date; cache keys still include `setting`; reader outputs parse; packed context and raw reader output exist and match `prompts.md` / `reader_context_ids` for ≥ 3 questions; no held-out ids; `pre` manifests (if present) are not named as native.
- **Rules:** read-only; 0 API calls; raw run folders before any summary the executor wrote.
- **Why:** if ids, resume, or saved contexts are wrong, every later score and the reader-replay is wrong; the executor trusts its own run.

### audit-experiment-results — validity (`validity`)
- **Agent file:** `.cursor/agents/audit-experiment-results.md`.
- **Trigger:** Day-2 (or Day-1, if judging is already done for those arms) union61 judging finished, before the report is treated as evidence.
- **Decision it feeds:** "may these M scores be compared to S and used in the report?"
- **Inventory:** brief (A3, A5, A8, A11, A12, Expected values); plan; fix_plan; pins and `metrics.json` for every scored M run and the S runs they are compared to; judge files; EVREC table; cost ledger; canary / debug8 logs; a sample list the executor drew before the audit (include ≥ 1 S→M flip, ≥ 1 suspected lenient-match if any, ≥ 1 `pre` row if any ran).
- **Check against:** judge labels mapped by question id, not by position; A72-M reader and judge match the S A72 in the table; no fake/proxy/EVREC in the accuracy table; `pre` and native kept apart; union totals count the 9 overlap ids once; cost numbers come from the ledger; canaries and debug gates exist for every scored arm; held-out grep is clean.
- **Why:** the easy mistakes here are mixing S with M, mixing `pre` with native, and treating a run that skipped debug as a score.

### coder (M cards)
- **Agent:** fresh `generalPurpose` Task, model `inherit`. No new agent file: reuse the s10 inspection-depth standard (`spec/stages/s10-error-analysis/brief.md`, or the copy named in `plan.md`).
- **Trigger:** S7, after cards are built from saved M runs.
- **Decision it feeds:** "why did this M row fail?"
- **Inventory:** the inspection-depth standard (read first); the card files of its batch only; the saved packed context for those rows. **Never** `method-cards.md`, other batches, or other coders' output.
- **Output:** one coded block per row in the s10 card shape; free-text open code; confidence; `UNRESOLVED` / `NEW-SUBTYPE` flags. Final message only; the executor saves it.
- **Batch:** ~12 rows, grouped by question.
- **Why:** same reason as s10: a strong model, isolated context, 0 requests, blind to our expectations.

### audit-experiment-results — quality lens (`quality`)
- **Agent file:** `.cursor/agents/audit-experiment-results.md`, quality-lens scope line in the handoff.
- **Trigger:** each M coding wave finished.
- **Decision it feeds:** "may these M codes be counted?"
- **Inventory:** brief (A9, A10); s10 inspection-depth standard; coded output; cards; a 10-row sample list drawn before the audit (seed recorded).
- **Check against:** each sampled quote exists verbatim; the failing step follows from the quotes; `PRE-MISS` is not labelled `ASM` when the gold was below P; question-level and arm-level counts not mixed in the draft tallies.
- **Pass rule:** ≤ 2 of 10 unsupported. > 2 → recode the failed batches, then a new sample of 10.
- **Why:** quote invention and lazy labels are still the likely failure of agent coding.

### audit-trajectory — close (`close`)
- **Agent file:** `.cursor/agents/audit-trajectory.md`.
- **Trigger:** `m-eval-report.md` written and all other audits closed; earlier on an alarm.
- **Decision it feeds:** "close the stage; what should the reader-replay spec and any later M run take from this?"
- **Inventory:** brief (Vision, Goal, Done test); plan; fix_plan; all audit reports; the report; budget ledger; `method-cards.md` falsification lines; `EXPERIMENTS.md` last rows; coder handoffs (for blindness).
- **Check against:** the four Vision questions are answerable from the report alone; Done test; no overclaim of `pre` as native, or of smoke1 as a 61-question result; spend vs value; recommendations follow from the counts.
- **Verdict:** CONTINUE / ADJUST / STEP BACK.

**Re-check trigger (from 2026-11-23 close):** after hygiene pass committed (done); or immediately if anyone proposes another `pre` union61 / native expensive 61-q / “newest folder” accuracy claim. No further trajectory audit unless Day-3 call totals cannot be reconciled to ≤1000 or a fake folder is cited as a pin.


## 6. Handoff template (filled)
```
Agent: audit-base
Stage: spec/stages/s11-m-eval/
Inventory: orchestration.md#audit-base--mechanics-mechanics
Decision it feeds: may we trust resume, ids, caps, cache, parse, and saved contexts enough to go on?
Scope: M smoke3 A72 and A82 (second fire: writer/pre smoke1)
Snapshot: commit <stage sha>; runs <ids>; sets m_union61 <hash>, m_smoke3, m_debug8; ledger <path>
Round: r1 of 3
Prerequisites done: planted-bug test passed at <path>; smoke folders at <paths>; context-file check at <path>
```
- Validity handoff: `Agent: audit-experiment-results · Inventory: orchestration.md#audit-experiment-results--validity-validity · Decision: may these M scores be compared to S?`
- Coder handoff: `Agent: generalPurpose (coder) · Inventory: s10 inspection-depth standard + batch <id> card files · Output: final message only`. Never attach `method-cards.md`.
- No hypotheses, no expected categories, no list of fixes in any handoff.

## 7. Mechanics
- **Request budget (OpenRouter, free models only; judge included, batch size 8).** Estimates from the cost inventory. Caps are hard stops for that step.

| Step | What | Estimate | Cap |
|---|---|---|---|
| S0 | benches, fixes, EVREC, prewarm, dry-run, unit tests | 0 | 0 |
| S1 | smoke3 A72 + A82 | 8 | 16 |
| S2 | debug8 A72 + A82 | 18 | 30 |
| S3 | smoke1 A61 + A59 + A22 + A18-pre | 437 (67+117+202+51) | 650 |
| S4a | smoke3+debug8 A75 + A81 | 26 | 40 |
| S4b | union61 A72, A82, A75, A81 | 276 | 350 |
| **Day 1 planned** | S1–S4 | **765** | **hard 1000; stop if next run leaves reserve < 150** |
| S5a | smoke3+debug8 of remaining Tier A without A77 (7×13 + 1×24) | 115 | 160 |
| S5b | union61 of those that passed (without A77: 613) | 613 | 700 |
| **Day 2 planned** | S5, A77 and its debug deferred by default | **728** | **hard 1000** |
| S5 if A77 kept | add A77 debug 24 + union61 130 | 882 Day 2 | only with a fix_plan line; reserve becomes thin |
| S6 | leftover only: A61-pre debug8 ~50, A59-pre debug8 ~87, A18-pre debug8 ~401 only if remaining ≥ 501; then A50 (69), A78 (130), A76 (130) | 0 planned | leftover only |
| S7 cards + report | Cursor coders; optional judge spot-check from leftover | 0 planned (spot-check cap 40 from leftover) | 40 leftover |
| **Two-day planned** | | **~1493** of 2000 (A77 deferred); **~1647** if A77 is kept | |

- Day 1 planned 765 is the inventory's 739 plus the mandatory A75/A81 debug (26). Day 2 default 728 is (139 − 24) + (743 − 130): A77 and its debug are deferred. If Dmitry keeps A77, planned Day 2 is 882 and the reserve is thin — that needs an explicit line in `fix_plan.md`.
- Calls go through the harness client and `results/lme/_budget/budget_day.json`, tagged `s11`. Reader `nvidia/nemotron-3.5-super-vl:free`. Judge `nvidia/nemotron-3-ultra-550b-a55b:free`. No Gemma. No silent paid fallback.
- Every auditor and coder is a fresh `generalPurpose` Task, model `inherit`, read-only, 0 API calls, except the optional judge spot-check in S7. The executor never writes an audit or a card code itself.
- If `.cursor/agents/` differs from the names in `spec/ARCHITECTURE.md`, the repo files win; note it in `fix_plan.md`.
- Progress note in `fix_plan.md` about every 25 minutes during long real runs.

## 8. Audits folder
`spec/stages/s11-m-eval/audits/`:
- `<YYYY-MM-DD>-planted-bug-test.md`
- `<YYYY-MM-DD>-audit-base-mechanics-r<n>.md` (writer/pre fire: `-mechanics-pre-r<n>`)
- `<YYYY-MM-DD>-audit-experiment-results-validity-r<n>.md`
- `<YYYY-MM-DD>-audit-experiment-results-quality-w<n>-r<n>.md`
- `<YYYY-MM-DD>-audit-trajectory-close.md` (alarm runs: `-alarm-<n>`)

Each file has `sha256: <hash>` on line 1.
