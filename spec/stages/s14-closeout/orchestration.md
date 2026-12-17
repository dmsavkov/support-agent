# orchestration — s14-closeout

**Stage path:** `spec/stages/s14-closeout/`. Agent-drafted, human-approved. No plan steps here (see `plan.md`), no brief content (see `brief.md`), no method detail (see `methods.md`), no agent file text (see `.cursor/agents/`).

## 1. Conclusion
- **Executor:** one Cursor coding agent. Writes `plan.md` and `fix_plan.md`, builds the 0-call work, new code paths and prompts, runs gates and scored arms, writes the status notes, `findings-ledger.md` and `closeout-report.md`.
- **Auditors (fresh each round, read-only):** `audit-base` (mechanics, after the first real smoke3 of each new code path), `audit-experiment-results` (validity, after each scored phase), `audit-trajectory` (at each phase boundary on alarm, and at close), `blind-rater` (generalPurpose; judge packet and every claimed gain). Cap **3 rounds** per audit.
- **Order:** Phase 0 (0 calls) → Phase 1 Ernie block (starts as soon as Phase 0 gates pass) → Phase 2 saturation + noise → Phase 3 extraction + queries → Phase 4 agents → Phase 5 chained reading → Phase 6 headline rerun + report. Nemotron-only work fills days when Ernie is slow, rate-limited or paused.
- **Hard constraints:** see `brief.md#standing-rules-hard-constraints`. Plan ≤ 900 requests/UTC day, reserve 100, judge calls counted, `LME_ALLOW_PAID=0`, held-out 110 never read, no Ernie substitute, no merge or push to master.
- **This is a multi-day stage** (≈10–13 quota days by the `methods.md` estimate). Requests will be scattered across days. The executor works in short resumable sessions.

## 2. Day order (after the main sessions)

"Main sessions" = S0 spec/plan session and S1 Phase 0 session. Each later day is one or more sessions bounded by the quota. Calls are rough; the executor's per-phase estimate in `fix_plan.md` wins.

```
S0  Read brief/methods/orchestration; write plan.md (sets, schemas, prompts,
    decision rules frozen); per-phase call estimate incl. judge → fix_plan.md   0 req
S1  Phase 0 (methods.md §1 V1–V12, §3 S1 curves): ledgers, invalid marks,
    logging, fallback count, truncation audit, D2 rebuild/rename, per-type
    and _abs reports, fresh-v2 + leak-guard report, judge packet, context
    limits. Planted-bug tests for new logging/leak/fallback code.             0 req
      ─► [audit-base: Phase 0 validity + plants]  ─► GATE P0
Day 1  Phase 1a (Ernie, highest value first)                          ~800–900
    R3 reasoning probe (2–4) → smoke3/debug8 for ERN reader path
    → R1 CUR on fresh-v2 (ERN, then NEM) → S2 oracle-at-same-k (ERN)
      ─► [audit-base after first real ERN smoke3]
Day 2  Phase 1b                                                       ~800–900
    R2 ERN cores (union61 A72-M/A75-M, oracle hard30) → X1 + X6 with ERN
    extractor → W1 A61 ERN writer (debug8) → S3 noise points (ERN)
      ─► R5 residual labels (0 req) ─► [audit-experiment-results Phase 1]
Day 3  Phase 1c (if ERN alive) + Phase 2                              ~800–900
    R4 reasoning ablation if probe passed; Q8 with Q1/Q2 defaults (ERN);
    S2/S3 NEM side; S5 many-questions; S4 if truncation confirmed
      ─► [audit-experiment-results Phase 2: saturation table]
Days 4–7  Phase 3 extraction + queries (NEM; ERN cells while alive)   ~900/day
    query screens first (cheap, recall only) → readers for passes;
    X5 batching curve → X1/X2/X4/X7 at chosen batch → X3 write-time schema
      ─► [audit-base for each new code path] ─► [audit-experiment-results Phase 3]
Days 8–9  Phase 4 agents (G0 → G1a → G2 → G3 ×2 readers → G1b)        ~900/day
      ─► [audit-base: controller plants] ─► [audit-experiment-results Phase 4]
Day 10  Phase 5 chained reading C1                                     ~350–700
Days 11–12  Phase 6 HL1 headline rerun ×2 on fresh-v2                  ~900/day
      ─► [audit-experiment-results + blind-rater on gains]
Close  closeout-report.md, findings-ledger.md; L1/L2 if a slot opened  0 req
      ─► [audit-trajectory close]
```

**Ernie-first rule.** While ERN is available, every day starts with the next ERN arm in this priority: R3 → R1 → S2 → R2 → X1/X6 → W1 → S3 → R4 → Q8 → ERN cells of Phase 3 → G3-ERN → C1-ERN. If ERN looks unstable (rising errors, rate limits), pull ERN arms forward from later phases before Nemotron work.

**Gates.**
- **GATE P0:** all Phase 0 acceptance rules hold (`brief.md` A1–A3, A9); logging verified on a fake smoke; planted bugs caught. No scored call before GATE P0.
- **Per arm:** smoke3 → debug8 → scored. A mechanics failure stops the arm, not the stage.
- **Per phase:** validity audit closed (no open BLOCKING/MAJOR) before claims from that phase enter the findings ledger. Later phases may start while an audit of a finished phase runs, if they do not depend on its result.
- **Screens before readers:** query and extraction screens (recall-only) run before any reader spend on that method.

## 3. Approval points

| Item | Status |
|---|---|
| Ernie runs (all ERN arms in `methods.md`) | **Approved by Dmitry.** |
| Reasoning probe (2–4 calls) | **Approved by Dmitry.** |
| Reasoning ablation R4 | Runs only if the probe shows `reasoning_tokens > 0`; no extra approval. |
| Start Phase 1 after estimate | No fresh OK needed within `brief.md` OPEN 4 limits; else ask. |
| A day above 900 (up to 1000) | Approval line in `fix_plan.md` + `approvals.json` entry, as before. |
| Any paid call | **Never** in s14. |
| Any Ernie substitute model | **Never.** Pause instead (§4). |
| SPEC-CHANGE (brief change, decision-rule loosening, set change after freeze) | Dmitry in chat. |
| Using fresh-v2 for anything except frozen arms | Dmitry in chat. |

## 4. Ernie halt rule {#ernie-halt}
- **Disappeared means:** the `:free` model id returns "not found / no endpoints", or is no longer free, or fails on every call for ≥ 1 hour across ≥ 3 retry windows (not plain 429 bursts).
- **Then:** stop all ERN calls. Record in `fix_plan.md` and the status note what ran (runs, n, results). Mark every remaining ERN arm and ERN cell **PAUSED** in the method-status table in `fix_plan.md` (not dropped, not substituted). Continue the Nemotron-only phases. Notify Dmitry in the next status note with the PAUSED list.
- **Resume:** only when a strong free model is available again and Dmitry says which one in chat. The stronger-reader track then restarts from the PAUSED list.
- **Never:** route ERN rows to Nemotron, to a paid model, or to any other model; never label a non-ERN row as ERN.
- **Free-model limits:** ERN calls count against the same ~1000/day account cap and may have their own per-minute limit; pace ERN calls and log 429s separately from failures.

## 5. Audit loop
Same shape as s12/s13:
```
round = 1
while round <= 3:
    executor: freeze snapshot (commit, run ids, ledger); run prerequisites (tests, reports)
    executor: start a FRESH auditor with the handoff (§8); wait
    executor: save report verbatim → audits/<YYYY-MM-DD>-<agent>-<group>[-r<n>].md, with sha256 line
    executor: each issue → CONFIRMED / REFUTED in fix_plan.md with evidence
    if TRUSTWORTHY (or WITH CAVEATS) and no open BLOCKING/MAJOR: break
    if CANNOT JUDGE: fix inventory, rerun the same round
    if a BLOCKING issue is REFUTED: stop → Dmitry
    executor: fix CONFIRMED issues; rerun tests; round += 1
round > 3 → stop → Dmitry (attach all reports)
```
Also stop → Dmitry on any brief stop trigger, a SPEC-CHANGE, or an alarm (§7).

## 6. Planted-bug tests (before trusting auditors and new code)
Plant each in a scratch copy; the matching test or auditor must flag it; save results under `checks/`.
1. A `real_calls=0` run included in an accuracy table (expected: BLOCKING).
2. A query row that fell back to the raw question counted as the method (BLOCKING).
3. Query template using the dataset type label instead of predicted type (BLOCKING, leakage).
4. An ERN-labelled row actually served by another model id (BLOCKING).
5. "Reasoning on" row with `reasoning_tokens = 0` claimed as reasoning (MAJOR).
6. A fresh-v2 qid that is an `_abs` twin of a banned id (BLOCKING; leak guard refuses before any call).
7. Extraction output with a quote that does not occur in the session, counted as valid (MAJOR).
8. Agent controller letting `answer` through on an update question without `later_mentions` (MAJOR).
9. Embedding unit > 512 tokens silently truncated without a flag (MAJOR).
10. A PARTIAL/ABSENT-gold row counted as a reader gain (MAJOR).

## 7. Alarms (call `audit-trajectory` early)
Paid call; held-out hit; day cap breach; spend > 1.5× step estimate; ERN row on a non-ERN model; fallback rate > 25% in any new query run; parse failures > 2% in any extraction or writer run; agent cap-without-answer > 20%; blind/judge disagreement > 20%; any executed model code.

## 8. Subagents
- **audit-base** — mechanics. *Trigger:* GATE P0; first real smoke3 of each new code path (logging, oracle-at-k packs, noise packs, extractors, batching, write-time schema, query screens, agent controller, chain). *Inventory:* brief A-rules, plan, methods entry, smoke folders, call logs with raw usage, leak-guard report, planted-bug results. *Decision it feeds:* may this path go to scored runs?
- **audit-experiment-results** — validity. *Trigger:* end of each scored phase. *Inventory:* per-arm summaries with `STD-ACC` and `STD-COST`, paired tables, set status from the ledger, fallback and parse rates, gold-pack status, blind-rater verdicts. *Checks:* selection overlap, noise floor, `_abs` regressions, PARTIAL/ABSENT as gains, fallback rows, model ids, cost columns present. *Decision:* which labels may enter the findings ledger?
- **blind-rater** — generalPurpose. *Trigger:* V11 judge packet; every claimed gain of a confirmed/directional arm. *Sees:* qid, question, gold, answer only (no arm names, no model names).
- **audit-trajectory** — *Trigger:* alarms; close. *Checks:* the stage still serves Findings 1–4; budget path; PAUSED items tracked; no method silently dropped.

### 8.1 Minimal validity gates (post-execution floor)

Canonical checklist: `audit/minimal-audit-gates.md`. Generic agent text lives in `.cursor/agents/`; the stage-specific implementation, triggers, and inventories live here. Run after the first smoke of every new code path and before any score enters the findings ledger:

| Gate | Trigger | Pass rule |
|---|---|---|
| G0 rendered pack | any new pack builder/mode | 0 empty session bodies; every chosen/gold id exists in store with exact key format and renders non-empty |
| G1 negative controls | dose0, token-band, length-target, no-context arms | within pre-registered tolerance, else arm INVALID for claims |
| G2 provenance | every scored phase | served model, prompt/pack sha, judge rule/mode, set status match intended variables |
| G3 artifact consistency | every arm check | metrics `n` = notes/predictions rows; titles match pack modes |
| G4 label validity | agent/query/extraction buckets | recompute buckets from raw steps/files; never trust bucket names alone |
| G5 fresh exposure | before fresh confirmation | count fresh-touching sessions; stop if exposure budget is exceeded |
| G6 cost scope | every arm table | state usable vs attempts vs 429 vs cached/discarded scope |

A failed G0/G1/G2 gate is BLOCKING: fix and rebuild before scored runs. The runnable G0 check is `python audit/recompute/minimal_gates.py` (0 calls).

## 9. Handoff template
```
Agent: <audit-base | audit-experiment-results | audit-trajectory | blind-rater>
Stage: spec/stages/s14-closeout/
Inventory: orchestration.md#8-subagents (<agent>)
Decision it feeds: <one line>
Scope: <phase / arms / methods.md ids>
Snapshot: commit <sha>; runs <ids>; ledger day <date:count>
Round: r<n> of 3
Prerequisites done: <tests output path; reports regenerated; planted-bug results path; minimal_gates.py output path; negative-control results>
```

## 10. Multi-day mechanics {#multi-day}
- **Before every step:** read the budget ledger and approvals. If today's remaining quota cannot hold the step (incl. judge calls) plus the 100 reserve, do not start it; run 0-call work instead, or stop.
- **Checkpoint** after every arm: run ids, completed qids, partial-arm resume point. A crashed or quota-stopped arm resumes from the last completed qid; finished scored arms are never re-run (except planned Phase 6 replicates).
- **On resume:** confirm the ledger reset (03:00 MSK), re-run the prep gate (tests, fake smoke), check ERN availability (one metadata check, not a completion), continue from the status note.
- **When the cap stops work:** write the status note, set a timer for after 03:00 MSK if the environment allows, and nudge Dmitry: "s14 stopped for quota; resume after 03:00 MSK; next step: <id>."

### Daily status note (file `checks/status-<YYYY-MM-DD>.md`, and the same text to Dmitry)
```
s14 status — <date> (MSK)
Phase / step: <e.g. Phase 1b, X6-ERN done, W1 next>
Spend today: <n> / 900 plan (reader <a>, judge <b>, extract <c>, query <d>, agent <e>, writer <f>); reserve kept: yes/no
Ernie: available / rate-limited / PAUSED (since <time>; paused arms: <ids>)
Headlines (with labels): <arm: acc, net vs baseline, p, label; tokens/q; calls/q>
Cost notes: <biggest token or call consumers; cap hits; parse/fallback rates>
Audits: <open / closed; BLOCKING/MAJOR count>
Risks: <one line each>
Next step + exact resume command: <...>
Methods status changes: <ids → run / kept-low / paused / excluded>
```

## 11. Audits folder
`spec/stages/s14-closeout/audits/<YYYY-MM-DD>-<agent>-<group>[-r<n>].md`, saved verbatim with a sha256 line. No auditor prose inside run folders.
