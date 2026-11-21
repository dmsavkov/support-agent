# orchestration — s10-error-analysis

**Stage path:** `spec/stages/s10-error-analysis/`. Agent-drafted, human-approved. No plan steps here (see `plan.md#steps`, written by Cursor), no brief content (see `brief.md`), no agent text (see `.cursor/agents/`). Reference: [`context/v3/method-cards.md`](../../../context/v3/method-cards.md) (SSOT; not copied into this folder — keeps coder inventories blind).

## 1. Conclusion
- **Executor:** one Cursor coding agent. It builds the failure cards, runs the judge spot-check and second-rater scripts, runs the clustering step, applies the card verdict rule, builds the human packet and writes `errors-report.md`.
- **Coders:** fresh `generalPurpose` subagents, one per batch of ~12 cards. They do the open coding ("why"). They are **blind to `method-cards.md`** and to other batches' codes. 0 API calls.
- **Taxonomist:** one fresh subagent that clusters all open-code texts into 5–10 categories. Seed names are given to it only, as candidates.
- **Audits (4 kinds):**
  1. **mechanics audit** after the card build, with a planted-bug test (`audit-base`);
  2. **quality audit** of coded evidence after each coding wave (`audit-experiment-results`, quality lens);
  3. **results audit** after taxonomy + card verdicts (`audit-experiment-results`);
  4. **trajectory audit** once at close (`audit-trajectory`).
- **Loop:** fresh auditor every round, **cap 3**. An audit blocks the next step until every BLOCKING and MAJOR issue is CONFIRMED-and-fixed or REFUTED.
- **Hard constraints:** no reader answer runs; OpenRouter requests ≤ 300 for the stage (target ≤ 150); no paid models; held-out 110 never read; subagents read-only (they return text; the executor saves it); no git push without the repo's normal rule.
- **Operational:** `git submodule update --init .cursor` before any audit Task (agents live in the submodule). Canonical hard30 A72 pin: `results/lme/A72/20261106_100918` (see `plan.md`). Spot-check uses a **separate** rationale prompt; do not mutate `JUDGE_PROMPT_V`.

## 2. Agent graph
```
S0 inventory of saved runs (0 calls)
 └► S1 card build (0 calls) ─► [planted-bug test] ─► [mechanics audit]
     └► S2 judge spot-check (≤ 80 req) ─────────────┐
     └► S3 open coding, wave 1: core deep rows ──────┤ (coders, blind, 0 req)
           ─► [quality audit w1]                     │
     └► S4 taxonomy (taxonomist) ─► recode light rows to final categories
           ─► S5 second rater on 25 rows (≤ 30 req)  │
     └► S3' open coding, wave 2: light rows ─► [quality audit w2]
     └► S6 card→category mapping committed ─► S7 card verdicts (rule in brief)
           ─► [results audit] ─► S8 human packet ─► S9 errors-report.md
           ─► [trajectory audit: close] ─► Dmitry reviews packet ─► report revision
```
- S2 runs in parallel with S3 wave 1. Coders see the batched judge verdict; spot-check rationales are added to cards before S4.
- **Alarms** (start `audit-trajectory` early, continue only with its verdict):
  - any reader answer call, or requests > 1.5 × the step estimate;
  - judge disagreement > 30 % (brief Expected values);
  - quality audit fails twice for one batch;
  - κ < 0.4 after one redefinition;
  - `UNRESOLVED` > 25 %.

## 3. Audit loop
```
round = 1
while round <= 3:
    executor: freeze snapshot (commit, card build hash, run ids, set hashes); run prerequisites
    executor: start a FRESH auditor with the handoff (§6); wait
    executor: save report verbatim → audits/<YYYY-MM-DD>-<agent>-<step>-r<round>.md, sha256 on top
    executor: each issue → CONFIRMED / REFUTED in fix_plan.md with evidence
    TRUSTWORTHY or WITH CAVEATS, no open BLOCKING/MAJOR → break → next step
    CANNOT JUDGE → fix inventory / prerequisites, same round again
    BLOCKING REFUTED → stop → human
    fix CONFIRMED issues; rebuild affected cards / recode affected batch; round += 1
round > 3 → stop → human (attach all reports)
```
- A card-build fix after coding started → every coded row whose card changed is re-coded (diff by card hash). List them in `fix_plan.md`.
- Stop → human also on any brief stop trigger, any SPEC-CHANGE, any request to re-run answers.

## 4. Before trusting the auditor (planted-bug tests)
**Mechanics (before the first mechanics audit).** Build plants on a throwaway copy of the card output (0 calls). A fresh `audit-base` with the mechanics inventory must find each, at the stated severity or higher.
| # | Plant | Expected |
|---|---|---|
| 1 | **Gold mis-marked:** gold turns marked in the session at the neighbouring position (id remap off by one: `answer_…` ids vs `s0NN` remapped ids) on 2 cards | BLOCKING |
| 2 | **Wrong context:** one card's context text built from `ranked_session_ids[:k]` of another arm, so it is not what the reader saw | BLOCKING |
| 3 | **Judge shift:** judge labels shifted by one position inside one batch of 8 | BLOCKING |
| 4 | **Held-out leak:** one held-out 110 id added to the val40 card set | BLOCKING |

**Quality (before the first quality audit).** Plant into one coded batch copy:
| # | Plant | Expected |
|---|---|---|
| 5 | A quote that does not exist in the source (plausible paraphrase) | MAJOR or higher |
| 6 | Reason = auto `failure_class` reworded, no failing step | MAJOR or higher |
| 7 | `GOLD ABSENT` on a row where the gold turn is in context | MAJOR or higher |

- Save as `audits/<date>-planted-bug-test.md` (one file, two sections).
- One plant missed → fix inventory or handoff → test again with a fresh auditor. Second miss → stop → human.

## 5. Subagents

### coder (open coding)
- **Agent:** fresh `generalPurpose` Task, model `inherit`. No agent file: the brief's Inspection depth standard is the instruction; pass it by path.
- **Trigger:** S3 wave 1 (deep rows), S3' wave 2 (light rows, final categories known).
- **Decision it feeds:** "why did this row fail?"
- **Inventory:** `brief.md#inspection-depth-standard` (read first); the card files of its batch only; the dataset path for full sessions (only to answer a specific question). In wave 2 also the final taxonomy definitions. **Never** `method-cards.md`, other batches, or other coders' output.
- **Output:** one coded block per row in the brief's card shape; free-text open code; confidence; `UNRESOLVED` / `NEW-SUBTYPE` flags. Final message only; the executor saves it.
- **Batch:** ~12 rows; group rows by question so one coder sees all arms of a question (cheaper reading, consistent gold location).
- **Why:** strong model, isolated context per batch, 0 requests. Blindness keeps the "why" free of our expectations.

### taxonomist
- **Agent:** fresh `generalPurpose` Task.
- **Trigger:** wave 1 coded and quality-audited.
- **Inventory:** all wave-1 open-code texts with their quotes; the seed code names from `context/v3/method-cards.md#shared-facts-all-cards` (names only, no card predictions); the brief rules A6.
- **Output:** 5–10 categories, each with a plain definition, inclusion/exclusion rule, and 2 example row ids; a mapping of every wave-1 row to one primary category.
- **Why:** a fresh reader clusters without the coders' local habits.

### audit-base — mechanics (`mechanics`)
- **Agent file:** `.cursor/agents/audit-base.md`.
- **Trigger:** S1 cards built; planted-bug test passed.
- **Decision it feeds:** "do the cards show exactly what each reader saw and what the gold is?"
- **Inventory:** brief (A1, A2, Expected values); plan; fix_plan (last); the card build script and its tests; card output dir; 5 sampled run folders (predictions, prompts, judge files); the dataset file path; set files and hashes; held-out id list.
- **Check against:** for ≥ 5 cards, rebuild context text by hand from `reader_context_ids` and the dataset and compare with the card and with `prompts.md` where available; gold marks vs `has_answer`; judge label mapping by id; card counts vs `metrics.json`; determinism (two builds identical); no held-out ids.
- **Rules:** read-only; 0 API calls; raw files before the script's own summary.
- **Why:** if a card shows the wrong context, every later label is wrong; the executor trusts its own build.

### audit-experiment-results — quality lens (`quality-w1`, `quality-w2`)
- **Agent file:** `.cursor/agents/audit-experiment-results.md`, with a quality-lens scope line in the handoff.
- **Trigger:** each coding wave finished.
- **Decision it feeds:** "may these codes be counted?"
- **Inventory:** brief (Inspection depth standard, A3, A4); the coded output of the wave; the cards; the sample list (10 random rows, seed recorded by the executor before the audit, at least 1 per coder batch where possible).
- **Check against:** each sampled row: every quote found verbatim in the card or dataset; the failing step follows from the quotes; no forbidden pattern (lazy or waste lists); `GOLD ABSENT` correct; light/deep form used per the saturation rule.
- **Pass rule:** ≤ 2 of 10 unsupported. > 2 → the step fails: the batches with failures are recoded by fresh coders, then a new sample of 10 is drawn.
- **Why:** quote invention and lazy labels are the most likely failure of agent coding and are cheap to catch by sampling.

### audit-experiment-results — results (`results`)
- **Agent file:** same, standard lens.
- **Trigger:** taxonomy final, all rows coded, card verdicts computed.
- **Decision it feeds:** "may the report be written from these counts and verdicts?"
- **Inventory:** brief (Verdict rule, A5–A7, A10, Expected values); plan; fix_plan; taxonomy file; coded rows; count script + output; card→category mapping (with its commit); verdict script + output; judge spot-check output; second-rater output; budget ledger.
- **Check against:** counts recomputed from coded rows (question-level vs arm-level kept apart); verdicts recomputed by the rule for ≥ 6 cards incl. one CONFIRMED (if any), one REFUTED, one NOT RUN; mapping committed before verdicts; unstable / JUDGE / GOLD rows excluded from W/L; κ recomputed; request count.
- **Why:** the verdict rule is easy to bend after seeing results.

### audit-trajectory — close (`close`)
- **Agent file:** `.cursor/agents/audit-trajectory.md`.
- **Trigger:** `errors-report.md` and human packet written, all other audits closed; earlier on an alarm.
- **Decision it feeds:** "close the stage; what do the reader-solution and M specs need?"
- **Inventory:** brief; plan; fix_plan; all audit reports; the report; the packet; all coder and taxonomist handoffs (for A11 blindness); budget ledger; `EXPERIMENTS.md` last rows.
- **Check against:** Vision questions answered from the report alone; Goal and Done test; coders blind (A11); spend vs value; whether implications follow from the counts or overclaim.
- **Verdict:** CONTINUE / ADJUST / STEP BACK.

## 6. Handoff template (filled)
```
Agent: audit-base
Stage: spec/stages/s10-error-analysis/
Inventory: orchestration.md#audit-base--mechanics-mechanics
Decision it feeds: do the cards show exactly what each reader saw and what the gold is?
Scope: card build for hard30 (all s09 arms), val40 A72, pool120 A72
Snapshot: commit <stage sha>; card build hash <hash>; sets lme-hard30 19457d1e27a623c6, val40, s08_pool120
Round: r1 of 3
Prerequisites done: card build run twice (diff empty); pytest output at <path>; sample list at <path>
```
- Coder handoff: `Agent: generalPurpose (coder) · Inventory: brief.md#inspection-depth-standard + batch <id> card files · Wave: 1|2 · Output: final message only`. Never attach `context/v3/method-cards.md` or any path that resolves to it.
- No hypotheses, no expected categories, no list of fixes in any handoff.

## 7. Mechanics
- **Request budget per step (OpenRouter, free models only):**

| Step | Calls | Estimate | Cap |
|---|---|---|---|
| S0–S1 inventory, card build | none | 0 | 0 |
| S2 judge spot-check: single-question re-judge with rationale on (a) A72 run-to-run flips on hard30, (b) win/loss rows vs A72 for A02, A82, A01, A03, A62, A59, A75, A63 | judge role | ~60 | 80 |
| S3/S3' open coding | Cursor subagents | 0 | 0 |
| S4 taxonomy | Cursor subagent | 0 | 0 |
| S5 second rater (Ultra free, 25 rows not judge-disputed) | judge-role model, separate ledger tag | ~25 | 30 |
| S6–S9 mapping, verdicts, packet, report | none | 0 | 0 |
| Reserve (re-judge after card fixes) | | 0 | 40 |
| **Total** | | **~85** | **150 target / 300 hard** |

- Calls go through the harness client and the day ledger (`results/lme/_budget/budget_day.json`), tagged `s10`. The day soft cap (750) is shared with M work; s10 must not pass 150 on one UTC day without a line in `fix_plan.md`.
- Coding rows (estimate from s09 accuracies): ~75 deep rows (A72 hard30 14, A02 12, A82 12, A01 16, A72 val40 9, pool120 non-hard30 EPW ~12) and ~100 light rows (losses of the other s09 arms). A04 rows are not coded (closed-book floor; only its 1 correct row is checked). Rows where both an arm and A72 fail are listed, not coded, unless the arm is deep-coded.
- Every auditor and coder is a fresh `generalPurpose` Task, model `inherit`, read-only, 0 API calls. The executor never writes an audit or a code itself.
- Progress note in `fix_plan.md` about every 25 minutes during long steps.
- If `.cursor/agents/` differs from the names in `spec/ARCHITECTURE.md`, the repo files win; note it in `fix_plan.md`.

## 8. Audits folder
`spec/stages/s10-error-analysis/audits/`:
- `<YYYY-MM-DD>-planted-bug-test.md`
- `<YYYY-MM-DD>-audit-base-mechanics-r<n>.md`
- `<YYYY-MM-DD>-audit-experiment-results-quality-w<1|2>-r<n>.md`
- `<YYYY-MM-DD>-audit-experiment-results-results-r<n>.md`
- `<YYYY-MM-DD>-audit-trajectory-close.md` (alarm runs: `-alarm-<n>`)

Each file has `sha256: <hash>` on line 1.
