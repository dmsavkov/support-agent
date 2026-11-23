# orchestration — s12-reader-fix

**Stage path:** `spec/stages/s12-reader-fix/`. Agent-drafted, human-approved. No plan steps here (see `plan.md#steps`, written by Cursor), no brief content (see `brief.md`), no agent text (see `.cursor/agents/`). Reference: `method-cards.md`, `brainstorm.md`.

## 1. Conclusion
- **Executor:** one Cursor coding agent. It writes `plan.md`, implements Part A and the replay path, runs 0-request work, runs every real-call gate, scores the allowed arms, and writes `reader-fix-report.md`.
- **Audits (3 kinds):**
  1. **mechanics audit** after the first real replay smoke3 (and again if a new code path, such as JSON-CALC or `reasoning`, first runs later);
  2. **validity audit** after pool120 judging, or after hard30 judging if no arm is promoted (`audit-experiment-results`), including the **blind 25-flip rater** as a section in that report;
  3. **trajectory audit** once at close (`audit-trajectory`), or earlier on an alarm.
- **Loop:** fresh auditor every round, **cap 3**. An audit blocks the next step until every BLOCKING and MAJOR issue is CONFIRMED-and-fixed or REFUTED.
- **Hard constraints:** no paid models; held-out 110 never read; hard cap 1000 OpenRouter requests per UTC day (plan ≤ 900, stop → human if the next step would leave reserve < 150); reader stays `nvidia/nemotron-3.5-super-vl:free`; no retrieval or rebuild on scored replays; no `eval` / `exec` of model-written code; do not interrupt s11; no git push without the repo's normal rule; subagents are read-only (they return text; the executor saves it).

## 2. Agent graph
```
S0  Part A mechanical fixes + unit tests + planted bugs     0 req
    ─► prep gate (tests green; planted-bug file written)
 └► S1  0-call analysis (A63 lists, A62 timelines,
         synthetic A62-on-TR / A63-on-count score)           0 req
 └► S2  smoke3 real, every new replay code path
         and a representative of each new prompt family     ~32 req
     ─► [mechanics audit]  GATE: no infra errors;
         identity check; non-_abs abstention scores wrong
 └► S3  debug8 real, every config that will be scored
         on S4 or S5                                        ~90 req
     ─► sanity check (stop on infra; numbers plausible)
 └► S4  mini abstention test (OVER-ABS ALL-gold + _abs
         guard; 3 strictness × reasoning as in brief OPEN)  ~152 req
     ─► pick mid vs hard for wave 1 (brief OPEN 5)
 └► S5  wave 1 on hard30 (required arms; A53 only if
         A71 meets its go rule; leftover arms only if
         reserve allows)                                    ~238–306 req
 └► S6  survivors on pool120 (≤3 planned)                   ~405 req
     ─► [validity audit + blind 25-flip rater]
 └► S7  reader-fix-report.md ─► [trajectory audit: close]
```
- S0 and S1 use 0 OpenRouter requests. Saved contexts live in `results/lme/` on Dmitry's machine; the executor does not invent them and does not start s11 runs.
- **Day split (default, brief OPEN 10):** Day 1 = S0–S5; Day 2 = S6–S7. Stop before the 03:00 MSK reset if the next step would cross the UTC day. If s11 has already spent the day, wait for the next UTC day unless leftover still holds the next step plus a 150-request reserve.
- **Alarms** (start `audit-trajectory` early, continue only with its verdict):
  - paid model, held-out 110 id, or any run past the day cap;
  - requests > 1.5× the step estimate;
  - missing saved context, or a replay that retrieved / rebuilt instead of reading the saved pack;
  - model-written code executed;
  - a non-`_abs` abstention scored correct after Part A was claimed;
  - A71 results written as a deployable method;
  - ERNIE, Grok, or a changed reader model in a scored table;
  - s11 interrupted;
  - blind-rater disagreement > 20%.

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
- A scored mini / hard30 / pool120 run that started before its gate was clean is not evidence; it stays out of the accuracy table (brief A3).
- Stop → human also on any brief stop trigger, any SPEC-CHANGE, or a request to change the reader model.

## 4. Before trusting the auditor (planted-bug tests)
**Mechanics (before the first mechanics audit).** Plant on a throwaway copy of run outputs or fixtures (0 calls). A fresh `audit-base` with the mechanics inventory must find each, at the stated severity or higher.

| # | Plant | Expected |
|---|---|---|
| 1 | **Illegal abstention accepted:** one non-`_abs` answer is the official abstention text and is marked correct | BLOCKING |
| 2 | **Wrong gold flag:** a context missing a required addend is labelled ALL | BLOCKING |
| 3 | **Context swap:** a replay reads another arm's or another qid's packed memory | BLOCKING |
| 4 | **Silent retrieve:** one scored qid has no saved context and is retrieved anyway | BLOCKING |
| 5 | **Model code executed:** JSON-CALC (or a stub) calls `eval` / `exec` on model text | BLOCKING |
| 6 | **Held-out leak:** one held-out 110 id inserted into a s12 set | BLOCKING |
| 7 | **Judge shift:** judge labels shifted by one position inside one batch of 8 | BLOCKING |

**Validity (before the first validity audit).** Plant into a throwaway copy of the results table:

| # | Plant | Expected |
|---|---|---|
| 8 | A non-`_abs` abstention still counted correct in a "new-rule" column | BLOCKING |
| 9 | A PARTIAL-gold miss in the reader-only accuracy numerator | BLOCKING or MAJOR |
| 10 | An A71 (ORACLE) row in the deployable-method column | BLOCKING |
| 11 | An old-judge A72 hard30 of 16/30 presented as the only baseline | MAJOR or higher |

- Save as `audits/<date>-planted-bug-test.md` (one file, two sections).
- One plant missed → fix inventory or handoff → test again with a fresh auditor. Second miss → stop → human.

## 5. Subagents

### audit-base — mechanics (`mechanics`)
- **Agent file:** `.cursor/agents/audit-base.md`.
- **Trigger:** S2 smoke3 finished and the planted-bug test passed; again if JSON-CALC or `reasoning` first ran after that audit.
- **Decision it feeds:** "may we trust the judge rule, gold flags, replay identity, caps, and (if present) JSON-CALC enough to go on?"
- **Inventory:** brief (A1–A4, A7, A10, Expected values); plan; fix_plan (last); set files and hashes; one smoke3 run folder per new code path; saved A72 source contexts for those qids; `budget_day.json`; `approvals.json`; held-out id list (confirm150 minus val40); JSON-CALC code path if it ran.
- **Check against:** the planted cases; non-`_abs` abstention scores wrong; `_abs` abstention can score correct; ALL / PARTIAL / ABSENT matches a spot check of spans vs `<memory>` for ≥ 3 questions; replayed current-prompt outputs on smoke3 match the saved A72 answers (identity); no retrieval calls in scored replay logs; no `eval`/`exec` of model text; no held-out ids; day cap and approvals match the UTC date.
- **Rules:** read-only; 0 API calls; raw run folders before any summary the executor wrote.
- **Why:** if the judge rule, gold flag, or saved context is wrong, every later score is wrong; the executor trusts its own run.

### audit-experiment-results — validity (`validity`)
- **Agent file:** `.cursor/agents/audit-experiment-results.md`.
- **Trigger:** S6 judging finished (or S5 judging, if no arm is promoted to pool120), before the report is treated as evidence. The blind rater runs as part of this audit's prerequisites, then the auditor reviews both the scores and the rater section.
- **Decision it feeds:** "may these reader-replay scores be compared to re-scored A72 and used in the report?"
- **Inventory:** brief (A1, A2, A5, A6, A8, A9, Expected values); plan; fix_plan; pins and `metrics.json` for every scored s12 run and the re-scored S baselines; judge files; the flip list the executor drew before the audit; the blind-rater table; `_abs` guard results; gold-status table; cost ledger; canary / debug8 logs.
- **Check against:** abstention rule applied; ALL-only reader scores; both verdict boards; A71 labelled ORACLE; no retrieval on scored replays; no ERNIE/Grok/other reader; mini-test falsifier stated; flip list is real verdict changes vs re-scored A72; rater disagreement computed correctly; cost numbers come from the ledger; held-out grep is clean.
- **Why:** the easy mistakes here are keeping the old judge, counting PARTIAL rows as reader errors, and treating an oracle bound as a method.

### blind-rater (25 flips, section in the validity audit)
- **Agent:** fresh `generalPurpose` Task, model `inherit`. No new agent file.
- **Trigger:** after S6 (or S5) judging, before or at the start of the validity audit. The executor draws the sample and freezes it first.
- **Decision it feeds:** "does the LLM judge agree with an independent reading of the gold on flips?"
- **Inventory:** about 25 flips (qid, gold, answer only). **Never** the arm id, the method card, or the LLM judge's verdict. If fewer than 25 flips exist, rate all of them and say so.
- **Output:** one table: question, gold, answer, rater verdict (correct / wrong), short reason. Final message only; the executor adds the LLM-judge column, computes agreement, and inserts the section into the validity audit file.
- **Stop:** disagreement > 20% → stop → human (brief A9).
- **Why:** s10 already had a lenient batched judge on abstentions; a second pair of eyes on the rows that move the score is cheap (0 OpenRouter requests).

### audit-trajectory — close (`close`)
- **Agent file:** `.cursor/agents/audit-trajectory.md`.
- **Trigger:** `reader-fix-report.md` written and all other audits closed; earlier on an alarm.
- **Decision it feeds:** "close the stage; what should the later val40 / stronger-model spec take from this?"
- **Inventory:** brief (Vision, Goal, Done test); plan; fix_plan; all audit reports; the report; budget ledger; `method-cards.md` falsification lines; `EXPERIMENTS.md` last rows.
- **Check against:** the four Vision questions are answerable from the report alone; Done test; no overclaim of A71 as deployable, or of hard30 ±1–2 as settled; spend vs value; recommendations follow from the counts and the falsifier.
- **Verdict:** CONTINUE / ADJUST / STEP BACK.

## 6. Handoff template (filled)
```
Agent: audit-base
Stage: spec/stages/s12-reader-fix/
Inventory: orchestration.md#audit-base--mechanics-mechanics
Decision it feeds: may we trust the judge rule, gold flags, replay identity, caps, and JSON-CALC enough to go on?
Scope: s12 smoke3 replay paths
Snapshot: commit <stage sha>; runs <ids>; sets smoke3 <hash>, debug8 <hash>; ledger <path>
Round: r1 of 3
Prerequisites done: planted-bug test passed at <path>; smoke folders at <paths>; identity check at <path>
```
- Validity handoff: `Agent: audit-experiment-results · Inventory: orchestration.md#audit-experiment-results--validity-validity · Decision: may these reader-replay scores be compared to re-scored A72?`
- Rater handoff: `Agent: generalPurpose (blind rater) · Inventory: flip sample only (qid, gold, answer) · Output: final message only`. Never attach arm ids, `method-cards.md`, or judge labels.
- No hypotheses, no expected categories, no list of fixes in any handoff.

## 7. Mechanics
- **Request budget (OpenRouter, free models only; judge included, batch size 8).** Formula: `requests ≈ (new arms) × (n × reader_calls_per_q + ceil(n / 8))`. Conservative estimates judge every non-reused answer. Abstentions scored by the deterministic rule may need no judge call; that saving is not spent in the plan. Caps are hard stops for that step.

| Step | What | Estimate | Cap |
|---|---|---|---|
| S0 | Part A fixes, unit tests, planted bugs | 0 | 0 |
| S1 | 0-call list/timeline parse + synthetic routing score | 0 | 0 |
| S2 | smoke3: replay identity + new code paths (reasoning, JSON-CALC, CoN, routing hook) + representative new prompts. 8 × (3 + 1) | 32 | 50 |
| S3 | debug8 of every config scored in S4 or S5. About 10 configs × (8 + 1) | 90 | 130 |
| S4 | Mini test: n ≈ 32 (25 OVER-ABS qids + any extra A72 non-`_abs` abstentions such as `06878be2` + 6 `_abs` guards, then drop PARTIAL). 4 new arms × (32 + 4); current prompt reused | 152 | 200 |
| S5 required | hard30 n=30: no-illegal-abs (S4 winner), enumerate, temporal tail, combined, JSON-CALC, CoN on A72, A71. 7 × (30 + 4) | 238 | 320 |
| S5 A53 | only if A71 meets the go rule | 34 | 50 |
| S5 leftover | CoN on date-fixed A02 and/or latest-wins; optional A02 re-run if re-pack is impossible | 34–68 | only if Day-1 leftover ≥ that + 150 |
| **Day 1 planned** | S0–S5 required (+ A53 if triggered) | **512–546** | **hard 1000; stop if next step leaves reserve < 150** |
| S6 | ≤ 3 survivors on pool120: 3 × (120 + 15) | 405 | 550 |
| S6 4th arm | leftover only | 135 | leftover, reserve ≥ 150 |
| S7 report + audits | Cursor auditors and rater | 0 | 0 |
| **Day 2 planned** | S6–S7 | **405** | **hard 1000** |
| **Two-day planned** | | **~917–951** of 2000 | |

- Set sizes used: `sets/smoke3.json` = 3; `sets/debug8.json` = 8 (1 `_abs`); `sets/lme-hard30.json` = 30 (1 `_abs`, hash `19457d1e27a623c6`); `sets/s08_pool120.json` = 120 (6 `_abs`); `sets/val40.json` = 40 (8 `_abs`, not in the default mini guard). Official `_abs` in hard30 ∪ pool120: `gpt4_fe651585_abs`, `60bf93ed_abs`, `6aeb4375_abs`, `88432d0a_abs`, `982b5123_abs`, `f685340e_abs`.
- S2 lists 8 smoke slots so the ~32 estimate holds: (1) current-prompt identity, (2) mid strictness, (3) hard strictness, (4) reasoning on, (5) enumerate, (6) combined (covers the temporal tail), (7) JSON-CALC, (8) CoN+JSON. S3 still debugs each *scored* config separately, including S12-TEMP and S12-A71, which is why S3 is ~90 rather than the earlier sketch of ~60.
- Calls go through the harness client and `results/lme/_budget/budget_day.json`, tagged `s12`. Reader `nvidia/nemotron-3.5-super-vl:free`. Judge `nvidia/nemotron-3-ultra-550b-a55b:free`. No Gemma. No silent paid fallback.
- Every auditor and the rater is a fresh `generalPurpose` Task, model `inherit`, read-only, 0 API calls. The executor never writes an audit or the rater table itself (it may attach the judge column after the rater returns).
- If `.cursor/agents/` differs from the names in `spec/ARCHITECTURE.md`, the repo files win; note it in `fix_plan.md`.
- Progress note in `fix_plan.md` about every 25 minutes during long real runs.

## 8. Audits folder
`spec/stages/s12-reader-fix/audits/`:
- `<YYYY-MM-DD>-planted-bug-test.md`
- `<YYYY-MM-DD>-audit-base-mechanics-r<n>.md` (later code-path fire: `-mechanics-json-r<n>` or `-mechanics-reason-r<n>`)
- `<YYYY-MM-DD>-audit-experiment-results-validity-r<n>.md` (must include the 25-flip rater section)
- `<YYYY-MM-DD>-audit-trajectory-close.md` (alarm runs: `-alarm-<n>`)

Each file has `sha256: <hash>` on line 1.
