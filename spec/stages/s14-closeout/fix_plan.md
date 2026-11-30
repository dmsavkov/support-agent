# fix_plan — s14-closeout

Priority when files disagree: `brief.md` > this file > `plan.md`. Append-only after the plan is frozen.
**State:** plan DRAFT, awaiting Dmitry's confirmation of §A. No scored calls made. Review pass 1 and 2 done on 2026-11-30 (see §G).

## A. Decisions needed from Dmitry (before freeze)

| # | Question | Why it matters | Default if you say "go" |
|---|---|---|---|
| **E1** | **fresh-v2 cannot hold ≥ 12 `_abs` questions.** Only 5 `_abs` ids survive the leak guard (30 `_abs` exist in S; 25 are banned by exact id or twin). Accept `_abs` n = 5 on fresh_v2? | A6/A9 `_abs` rule is described in the brief with n ≥ 12. With 5 the guard is descriptive only. | Accept n = 5, all included; the `_abs` guard also reported on a pooled dev `_abs` board, labelled diagnostic (SC-1). |
| **E2** | **Estimated total ≈ 12,500 requests (range 10,500–14,000)**; the brief's own stop trigger is "above 12,000". Counting judge calls and gates. | OPEN 4 says re-estimate and ask above 12k. | Proceed; the §E cut list (≈ 1,900 req) is pre-agreed and applies if a phase-end re-estimate exceeds 14,000. |
| **E3** | **Merge conflict between sources.** `spec/common-traps.txt` says git merge is allowed by default; the brief and orchestration say no merge, no push to master. | The brief wins by the stated priority. | No merge and no push to master; one branch, one PR; nothing is merged by me. |
| **E4** | **R4 (reasoning ablation) on dev sets, not fresh_v2.** The brief says reasoning ablation on fresh_v2; but each fresh_v2 use beyond the frozen headline arms needs your chat OK (orchestration §3), and R4 has three levels × two models. | A fresh set used for tuning is no longer fresh. | R4 runs on `overabs23` + `hard30` (diagnostic). The winning setting is tested once on fresh_v2 in Phase 6 (SC-2). |
| **E5** | **Daily approvals.** Plan stays ≤ 900/day. Days above 750 need an `approvals.json` entry plus an approval line here. | Existing rule from s12/s13. | I add `{date: 1000}` at the start of each day and an approval line below; you can veto in chat. |

Critical, not just procedural: **E1** (a brief acceptance number that cannot be met) and **E2** (cost above the brief's trigger). E3–E5 are defaults I would apply anyway.

## B. Operational fixes found in review (O1–O18)

Fixed in plan = covered by `plan.md`; "runtime" = needs code in the S1 phase.

| # | Issue (evidence) | Fix | Where |
|---|---|---|---|
| O1 | `METHODS.md` is linked as `methods.md` in the brief and orchestration (Linux is case-sensitive). | Renamed with `git mv`. | done |
| O2 | The existing runner cannot build a 0-call pack: a real run would spend reader + judge calls. | New `scripts/s14_pack_builder.py` using `run_pipeline` with a raising `NoLLM`. Verified byte-identical on 3 saved qids, 0 calls. Reproduction test on ≥ 10 qids per arch is a gate. | plan §2, S1h |
| O3 | M history file is 2.7 GB; `json.load` is OOM-killed (exit 137 reproduced). `lme/data.py::load_split` does the same. | Stream with `ijson` into `data/bench/m_fresh_v2.json`; M packs read the subset file, not the 2.7 GB one. | plan §2 |
| O4 | `lme/llm.py` stores only `prompt_tokens` / `completion_tokens`; `reasoning_tokens` and raw usage are dropped; `served model` only from `response.model`. The 400-"reasoning" error silently retries without the reasoning body; an empty `content` silently falls back to `message.reasoning` as the answer. | Log the raw usage, `reasoning_body_dropped`, `text_source`, provider, attempts (plan §4). Rows with `reasoning_fallback` are flagged and excluded unless declared. | S1a |
| O5 | `Budget.real_calls_by_role` counts only write/query/read/judge. Extractor, agent, chain and topic calls would spend quota without being counted per role. | Add roles `extract`, `agent`, `chain`, `topic`; the day ledger already counts via `add_calls`, so only per-role reporting changes. | S1a |
| O6 | The day ledger counts **usable** responses only; failed or 429 attempts that the provider counts toward the cap are invisible. Free route today: 737 recorded on 2026-11-28. | Separate attempts ledger; preflight uses `max(usable, attempts − 429-only)`. The 100-request reserve absorbs the rest. | plan §4–5 |
| O7 | Client timeout 120 s and 10 attempts are global; X5 whole-pack, G1b (50–100k tokens) and C1 (100k chunks) can burn 10 attempts × 120 s. | Per-call `timeout_s` and `max_attempts`; long roles 600 s / 3 attempts. | plan §5.6 |
| O8 | `LME_REPLAY=1` reads back only read/judge; write/query come from disk cache always. A replicate run could silently read the cache and look "identical". | Replicate runs use a fresh `cache_namespace` per replicate id; manifest records `cache_hits` and fails the arm if a real arm has `cache_hits > 0` with `real_calls = 0`. | `s14_replay.py`, test |
| O9 | `D-TIME` clamps the date window to 28 days (`_DTIME_MAX_DAYS`) and the query planner falls back to the raw question on JSON parse failure with no log. | Q6/Q7 rows log `fallback`, `window_days`, `empty_range`; fallback rows never count as the method (plant 3). The 28-day clamp is a documented property of the *old* D-TIME arm, not of Q7. | plan §4, `test_s14_query` |
| O10 | The leak guard has no `fresh_v2`; `fresh*` names are not auto-banned. | Add `fresh_v2` after freeze (plan §2.5); `fresh_v1`/`fresh40` stay banned for fresh claims. | S1g |
| O11 | `spec/ARCHITECTURE.md` header says "s10"; no s14 invariants. | Update at P6 (and header now, with this PR): current stage, `fresh_v2` ban, 0-call pack builder, ERN no-fallback rule. | P6 |
| O12 | Gate state "clean git tree before real run" means each arm needs a commit; with ~200 arms a naïve loop is slow. | Commit after each arm (small), not each question; `checkpoint.json` for resume. | plan §5.4 |
| O13 | Free-route pacing is 3.5 s per call → ≈ 1,000 requests ≈ 58 min of pure pacing per day, more with long prompts. Daily 900 is feasible but slow; long calls (100k tokens) dominate. | No change to the cap; schedule long arms (G1b, C1, X5 whole-pack) as separate steps with the checkpoint; day plans keep ≥ 20 % slack. | orchestration day order |
| O14 | The brief's saturation wording ("not significantly different ⇒ F1 holds") is weak: with n = 35 a 3-row gap is noise, and if retrieval ceiling is low, oracle − method says nothing about reader saturation. | Tightened rule in plan §6 (exact 90 % upper bound ≤ floor(n) **and** ceiling reported; else "ceiling-limited"). This tightens, so it is not a loosening SPEC-CHANGE; I list it for your veto (SC-4). | plan §6 |
| O15 | ERN can vanish at any time; the F3 headline (A12) needs two replicates. If ERN disappears after replicate 1, F3 stays *directional* forever. | ERN replicate 2 runs in Phase 1 right after R1 (≈ 140–210 req) rather than in Phase 6 (SC-3). | plan §6 |
| O16 | Noise floor in the brief ("> 5 at 61, > 3 at 40") is two numbers; at n = 35 and 70 it is undefined. | `floor(n) = 0.082·n` (35 → 3, 70 → 6, 61 → 5); strictly greater. | plan §6 |
| O17 | Judge packet (V11) at 50 items is a one-shot; the `analysis/judge_validity` schema exists. | Reuse its bundle schema; blind-rater subagent rates, Dmitry spot-checks 10. | S1i |
| O18 | Several brief wordings use "fresh-v2" for S and M together; S and M share the same 500 qids. A qid in both settings would double-count. | Disjoint qids across settings (35 S + 35 M); pooled tests dedupe on base id. | plan §2 |

## C. Planned deviations from `brief.md` (SPEC-CHANGE proposals, need your yes)

| # | Brief says | Plan does | Reason |
|---|---|---|---|
| SC-1 | fresh_v2 "≥ 12 `_abs`" (A6/A9) | `_abs` n = 5 (all clean ones) + pooled dev `_abs` diagnostic | measured: only 5 clean (E1) |
| SC-2 | R4 on fresh_v2 | R4 on dev (`overabs23`, `hard30`); final config once on fresh_v2 in P6 | keeps fresh_v2 clean (E4) |
| SC-3 | replicate 2 for ERN at HL1 | additional ERN replicate 2 right after R1 | ERN may vanish (O15) |
| SC-4 | saturation by non-significance | tightened with upper bound + ceiling (O14) | non-significance ≠ saturation |

## D. Approval lines (append when given)

- _none yet._ (Day approvals `{date: 1000}` go here with the date, one line per day.)

## E. Cost estimate (requests), central case

Counted: reader calls, judge calls (1 per row, `_abs`-only rule as in s13), extractor calls, controller steps, gates (smoke3 + debug8 ≈ 11 reader + 11 judge ≈ 22–40 per new path). Pack builds and S1 curves are 0.

| Block | Rows × calls | Req |
|---|---|---|
| P1: R3 4; R1 (70 rows × 2 models × reader+judge = 280) + ERN rep2 (140); S2-ERN (oracle + method packs: 2 × 70 × 2 = 280); R2 (union61 × 2 archs × 2 + hard30 oracle 60 ≈ 300); X1/X6-ERN ≈ 500; W1 debug8 ≈ 150; S3-ERN (2 noise points × 70 × 2 = 280); R4 on dev (53 rows × 3 levels × 2 models × 2 = 640, ~320 if the probe limits it to one model); gates ≈ 150 | | 2,100–2,800 |
| P2: S2-NEM (280), S3-NEM (280), S5 (≈ 200), S4 (≈ 0–300 if V6 flags truncation), R4-NEM probe branch | | 650–1,300 |
| P3: query arms (Q1–Q8, retrieval screens 0, reader on survivors) ≈ 1,500; extraction arms (X1–X4, X7, X8; screens 0) ≈ 2,500; X5 ≈ 400; Q8/ERN cells ≈ 500; gates ≈ 300 | | 4,600–5,400 |
| P4: G0–G3 on ≤ 61 rows: G1a/G2/G3 ≈ 6 steps × 61 × 3 arms + judge ≈ 1,100–1,300; G1b ≈ 60 | | ~1,200 |
| P5: C1 on 12–20 M rows × (≈ 10 chunk calls + judge) | | 400–750 |
| P6: HL1 ×2 (≈ 8 arms × 70 rows × 2 reps × 2 calls = 2,240 before sharing with earlier replicas; with cached ERN/NEM CUR replicas reused ≈ 1,500–2,000) | | 1,500–2,000 |
| **Total** | | **≈ 12,500 (10,500–14,000)** |

At 900/day that is ≈ 14 UTC days; the brief's "7+ days" assumes a lower number, so the wall-clock expectation is **two weeks**, not one. Daily re-estimate goes in `checks/status-<date>.md`.

**Cut list if a phase-end re-estimate exceeds 14,000 (≈ 1,900 req, in this order):** (1) S5 many-questions-one-context to 8 rows; (2) X8 only on the two best X methods; (3) Q5/Q6 reader runs skipped when the retrieval screen shows no gain; (4) L1/L2; (5) HL1 drops the non-winning Phase 3 arm. Cutting a method is recorded as "not run — budget" in §F, never as "refuted".

## F. Method-status table (A10; one row per `methods.md` id, updated at each phase end)

| Id | Status | Id | Status | Id | Status |
|---|---|---|---|---|---|
| V1–V12 | pending (P0) | S1–S5 | pending | W1 | pending |
| R1–R5 | pending | X1–X8 | pending | G0–G3 | pending |
| Q1–Q8 | pending | C1 | pending | HL1 | pending |
| L1, L2 | pending (low priority) | | | | |

Legend: `pending`, `done: confirmed / directional / refuted`, `PAUSED (ERN)`, `not run — budget`, `not run — blocked (<why>)`.

## G. Review log

- **Pass 1 (2026-11-30):** read all s14 files, `spec.mdc`, `common-traps.txt`; checked brief claims against code (`lme/llm.py`, `lme/query.py`, `lme/leak_guard.py`, `lme/budget_day.py`, `lme/runner.py`, `lme/data.py`); counted clean fresh pool (175 / 5 `_abs`); verified 0-call pack rebuild on 3 qids; confirmed ERN id live (ctx 1,024,000, supports `reasoning_effort`); baseline `pytest` 207 passed / 1 skipped. Found O1–O18.
- **Pass 2:** plan checked against brief acceptance rules A1–A14 (traceability table in plan §9; every rule has an enforcement point), methods ids V1–V12/R1–R5/S1–S5/X1–X8/W1/Q1–Q8/G0–G3/C1/HL1/L1–L2 all appear in the status table and phase map; layout names match file names that exist (`scripts/s10_heldout_grep.py`, `sets/full500.json`, `sets/s08_pool120.json`, `orchestration.md#ernie-halt`). Open risks, not yet resolved: ERN served-model naming (verified only at R3), ERN per-minute limit (unknown until first run), `reasoning_effort` semantics for NEM-VL (not supported by metadata).
- **Pass 2b (fresh read-only subagent, 2026-11-30):** found 6 ordering defects and 5 contradictions; all fixed in `plan.md`: (a) Phase 0 had no step building the harness modules or the pure-code halves of query/extract/agent that the planted bugs need → new step S1-0; (b) `fresh_v2` would have banned itself → `exclude` form + shared `require_guard`; (c) hard30/union61 packs for R2 and noise/S5 packs had no builder step → S1h and builder modes; (d) X5 batch size vs Phase-1 X1/X6 → one session per call until X5 reports; (e) the later_mentions gate cannot apply to G0/G1a/G2 → gate only where the tool exists; (f) Q8 on Day 3 needs Q1/Q2 → written in S1-0; (g) floor/falsifier wording unified (net ≤ `floor(n)` ⇒ refuted); (h) approvals wording (code 750 vs orchestration 900) reconciled; (i) `overabs23` defined; (j) S1b exclusion counts corrected (fake 244; 81 legacy manifests without `mode` kept); (k) tests added for A10–A14 gaps; (l) Q2–Q5, L1/L2, S5 contracts added.
- **Audit rounds (fresh auditors, cap 3):** none yet; they start after the plan is frozen (orchestration §5).
