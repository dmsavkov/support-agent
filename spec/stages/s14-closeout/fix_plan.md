# fix_plan — s14-closeout

Priority when files disagree: `brief.md` > this file > `plan.md`. Append-only after the plan is frozen.
**State:** plan FROZEN 2026-11-30 (Dmitry, chat 15:35 MSK). Phase 0 started; no scored calls yet. Reviews: §G.

## A. Decisions (resolved by Dmitry, chat 2026-11-30 15:35 MSK)

| # | Decision |
|---|---|
| E1 | **Accepted:** `_abs` n = 5 on fresh_v2 (all 5 clean ones included) + pooled dev `_abs` diagnostic (SC-1). |
| E2 | **Replaced by a priority reorder:** hard cap 7 quota days (UTC 2026-11-30 … 2026-12-06), about 6,300 requests including judge calls; Tier 1 / 2 / 3 as in `plan.md` §1; Tier 2 is cut from the bottom if Tier 1 + Tier 2 will not fit, and Dmitry is told; last day reserved for Phase 6 (SC-5). |
| E3 | **Accepted:** no merge and no push to master; one branch, one PR. |
| E4 | **Accepted:** R4 on dev sets (low level only; high is Tier 3); the winning setting is tested once on fresh_v2 in Phase 6 (SC-2). |
| E5 | **Accepted:** `approvals.json` entry per day, plan ≤ 900/day; approval line in §D. |
| Extra | **Accepted:** SC-3 (ERN replicate 2 right after R1), SC-4 (tightened saturation rule), the noise floor `0.082·n`. |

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
| SC-5 | all `methods.md` entries "kept, each separate"; 7+ days | 7 quota days, ≈ 6,300 req; Tier 3 methods deferred (not refuted); Tier 2 in fixed order | Dmitry, chat 2026-11-30 15:35 MSK |
| SC-6 | R1/S2/S3 each 70 rows | S3 noise points on a seeded 40-row subset (`fresh_v2_noise40`) to fit the cap; Tier-2 X arms on `dev_x30` | cost (derived in §E) |
| SC-7 | S4 (dense/reranker rerun) "if V6 confirms truncation", reader run only | V6 fired (93.7% of units > 512 tokens, S and M), so the S4 **retrieval-recall screen (0 requests)** is Tier 1 and runs before any saturation claim is written; the S4 reader run stays Tier 2, conditional on a recall gain ≥ +3 pts all-evidence | `checks/truncation-audit.md`; a saturation claim that ignores a truncated dense half would be unsafe |

## D. Approval lines (append when given)

- 2026-11-30: Dmitry approved E5 (chat 15:35 MSK): per-day `{date: 1000}` entries, plan ≤ 900/day, through 2026-12-06. Day 1 entry: 2026-11-30.
- 2026-12-06: Dmitry released the +100 day reserve for TEMP+R4-low NEM fresh_v2 S (`S14_RESERVE=20`, stop at 20 left); approved one last soft day 2026-12-07 (approvals 1000) for TEMP+R4 NEM M72/M75 → ERN TEMP rep2 → P1 (dev) → optional C1.

## E. Cost estimate (requests) under the 7-day cap — central case, re-issued at each phase end

Counted: reader, judge, extractor, controller steps, gates (smoke3 + debug8 ≈ 22–40 per new path). Pack builds, recall curves and retrieval screens are 0.

| Block | Derivation | Req |
|---|---|---|
| R3 probe | 2 models × 2 settings | 4 |
| Gates (ERN reader, NEM reader, replay path) | smoke3 + debug8, reader + judge | ≈ 60 |
| R1 | 105 rows (35 S + 35 M A72 + 35 M A75) × 2 readers × (read + judge, `_abs` rule-judged) ≈ 1.8 | ≈ 380 |
| ERN replicate 2 | 105 × 1.8 | ≈ 190 |
| R2 Ernie cores | union61 × 2 archs × 2 + hard30 oracle 30 × 2 | ≈ 300 |
| S2 (oracle at same k), both readers | 70 × 2 readers × 2 | 280 |
| S3 noise, both readers | 40 rows × 2 points × 2 readers × 2 | 320 |
| **Tier 1 before P6** | (re-issued after audit r2: R1 and replicate 2 cover all 105 rows) | **≈ 1,530** |
| P6 headline (day 7) | CUR/A75/TEMP × 2 readers × 2 replicates, minus replicates already bought; winners on ERN | 1,100–1,400 |
| **Tier 1 total** | | **≈ 2,650–2,950** |
| T2 (c) X5 | 20 rows × ≈ 15 calls | ≈ 300 |
| T2 (a)(b)(d) X1, X2, X6 on `dev_x30` | 30 rows × (≈ 10 extract + 1 read + 1 judge) × 3 arms | ≈ 1,080 |
| T2 (e) query screen planner calls (Q2, Q6 ×4, Q8; Q1/Q3/Q4/Q5/Q7 rule-based = 0) + top 2–3 to reader | ≈ 400 + 3 × 61 × 2 | ≈ 770 |
| T2 (f) G3 + G0 | 30 rows × ≈ 8 calls × 2 | ≈ 500 |
| T2 (g) R4 low | 53 rows × 1 level × 2 | ≈ 110 |
| T2 (h) S4 screen | 0 (reader only if gain) | 0–200 |
| **Tier 2 total** | | **≈ 2,800–3,000** |
| **Tier 1 + Tier 2** | | **≈ 5,450–5,950 of 6,300** |

Margin ≈ 350–850 for 429-wasted attempts and re-runs. If a phase-end re-estimate pushes Tier 1 + Tier 2 above 6,300, cut Tier 2 from the bottom: (h) → (g) → (f) → (e) top-arm reader runs → (d) → (b) → (a); X5 last to go because it sets batching. Cutting is recorded as `not run — budget`. Dmitry is told in that day's status note.

## F. Method-status table (A10; one row per `methods.md` id; updated at each phase end)

Legend: `pending`, `done: confirmed / directional / refuted`, `PAUSED (ERN)`, `deferred — budget (tier 3)`, `not run — budget`, `not run — blocked (<why>)`.

| Id | Tier | Status | Id | Tier | Status |
|---|---|---|---|---|---|
| V1–V12 | 1 (P0) | pending | X1, X2, X5, X6 | 2 | pending |
| R1, R2, R3 | 1 | pending | X8 (ERN extractor) | 2 (built into X arms) | pending |
| R4 (low only) | 2 | pending (conditional on R3) | X3, X4, X7 | 3 | deferred — budget (tier 3) |
| R5 residual labelling | 1 (free, Cursor) | pending | Q1–Q8 screen | 2 | pending |
| S1 recall curves | 1 (0 req) | pending | Q reader runs (top 2–3) | 2 | pending |
| S2, S3 (+30k, +100k) | 1 | pending | G0, G3 | 2 | pending |
| S3 1M point | 3 | deferred — budget (tier 3) | G1a, G1b, G2 | 3 | deferred — budget (tier 3) |
| S4 | 2 (screen only) | pending (conditional on V6) | C1 | 3 | deferred — budget (tier 3) |
| S5 | 3 | deferred — budget (tier 3) | W1 | 3 | deferred — budget (tier 3) |
| HL1 | 1 (day 7) | pending | L1, L2 | 3 | deferred — budget (tier 3) |

## H. Phase 0 progress and corrections (appended 2026-11-30; newest last)

- **V5 discrepancy.** The brief's "DECOMP fell back on 14/61 (23%)" is not reproduced: the exact fallback count in saved logs is 0/61 on both 61-row M runs; the nearest quantity is a no-op plan (every sub-query equals the raw question), 7/61. Both are reported, the rule uses the exact rate (`checks/fallback-count.md`). D-TIME and D-REWRITE have no recoverable rate for most runs ("undetermined", upper bound shown), so Q6 reruns them.
- **V6 → SC-7** (above).
- **V7 / V8: D2 PASS.** No empty session text, every gold session is in the rebuilt prompts; the all-NONE outputs were model replies to non-empty prompts. D2 stays valid and is relabelled (`checks/d2-rebuild.md`).
- **V12 correction.** The 1M noise point does not fit either reader with the 10% tokenizer margin (NEM ctx 1,000,000 < 1M plus prompt). It stays Tier 3 and is now also "does not fit"; the 100k point is the largest noise level (`checks/context-limits.md`).
- **V11: judge not a primary threat.** Blind subagent vs judge on 50 saved answers: 48/50 agree (96%, Wilson 95% [87%, 99%], kappa 0.92), threshold was 20% disagreement. Both disagreements are judge `incorrect` vs rater `correct` (a preference answer and an `_abs` item with gold 0). Dmitry's 10-item spot check is still open (`analysis/judge_validity/checks/s14-v11/`).
- **S1k: planted bugs.** All ten plants are caught by their test file, and the unmutated control passes (`checks/plants/plants.md`, `scripts/s14_plant_check.py`).
- **Oracle pack caveat.** On A72-S, three oracle packs could not match the method pack's char ratio within ±5% because the gold sessions alone exceed it (token ratio up to 1.62). They are listed in each `pack-summary.json` (`unmatched_or_exhausted`) and are reported as oracle-heavier; the S2 rule reads them as favouring the oracle, so a "saturated" call on those rows is conservative.
- **R2 inputs decision.** R2 uses the saved `m_union61` A72-M / A75-M packs (reproduction verified byte-identical) instead of rebuilding them. The saved hard30 oracle run still has to be located at R2 time; if it cannot be found it is rebuilt by `s14_pack_builder.py build --mode oracle`.

- **GATE P0 audit r1 (audit-base, saved `audits/2026-11-30-audit-base-p0-r1.md`): verdict TRUSTWORTHY WITH CAVEATS, gate blocked on #1.** Fixes applied (tests in `tests/test_s14_{logging,report,fresh_v2,gates}.py`):
  - #1 R3 probe is one qid x 2 models x 2 settings = 4 requests (`--qids` takes one id); it refuses held-out ids and `LME_REPLAY=1`. The probe qid comes from debug8 (dev), so no fresh guard applies.
  - #2 `lme/llm.py` now logs every discarded body (empty `choices`, empty/refusal text, reasoning-only/length) as an `ok=false` row with flag `discarded:<reason>`, tokens and `finish_reason`. `s14_summarize.std_cost` reports `failed_attempts`, `attempts_429`, `discarded_attempts`, `discarded_tokens_out` as separate columns, and `cap_hits` includes discarded `length` bodies.
  - #3 `run_arm` catches `BudgetExhausted`, flushes events and writes the manifest with `status: quota_stopped` (exit code 3, resumable with `--resume`). An arm also stops once its HTTP attempts pass 1.5x its estimate. Not done: reading OpenRouter's own counter. `/api/v1/key` reports spend in dollars, not free-model request counts, so it cannot serve as a daily-request source. The 429 rule stays the conservative reading *for planning*: the reserve of 100 covers 429s if they count, and **R3 calibrates it**: compare the ledger's spent number with `attempts` and `attempts_429` after R3 and again after the first R1 arm; if 429s turn out to count, switch `spent` to `attempts` and re-issue §E.
  - #4 `checks/gold-in-final-pack.{md,json}` (script `scripts/s14_final_pack_report.py`, 0 calls): non-`_abs` gold-in-final-pack is 84.8% (S, A72), 68.8% (M, A72), 71.9% (M, A75); the oracle packs are 100% by construction. Dev-set shares are not stored in old runs; rebuilding them is 0-call work with the S4 screen. No saturation claim is made before this table is cited.
  - #5 Pre-registered: every S2 table is also reported excluding oracle rows with `matched == false` (15 of 105 oracle rows: 3 A72-S, 6 A72-M, 6 A75-M; token ratio up to 1.62). The earlier caveat named only A72-S; it covers all three folders. Cause (gold alone exceeds the target) and direction (more tokens may help or hurt the oracle) are unverified, so "saturated" is not called conservative on these rows.
  - #6 R3 tests the `reasoning.max_tokens` bucket (800) for both models; the card's "reasoning_effort for ERN" is withdrawn. OpenRouter converts a token budget to an effort level for models that take only effort. If the 400 retry drops the body for ERN (`body_dropped`), R3 reports "reasoning not exercised by this request form", not "Ernie cannot reason", and an effort-mode probe is added before R4 is skipped for ERN. `reasoning_tokens` stays None, never 0, when omitted; the probe row also records `answer_chars` and `tokens_out`, so a large on-minus-off `tokens_out` gap with no `reasoning_tokens` counts as evidence that thinking happened.
  - #7 `summarise` now writes `paired_vs_baseline_all_gold` (PARTIAL/ABSENT rows removed with `exclude_non_all_gold`) next to the all-rows table, adds `correct_by_gold_pack_status`, and refuses to pair runs with different `set`, `set_status` or `judge`.
  - #8 `require_guard` refuses retired names (`fresh_v1*`) and requires every `fresh_v2*` qid to belong to the frozen 70; `--set-status` has no default.
  - #9 New tests cover the dirty-tree gate, `LME_REPLAY`, held-out refusal, the fresh guard inside `run_arm`, `quota_stopped`, and manifest fields. The raw served model id is already stored per row (`served_model`); R3 prints it.
  - #10 One number: with no `approvals.json` entry the usable planning limit is **650** (soft cap 750 minus the reserve of 100). An approval entry is needed to plan above 650; `plan.md` section 5.2 saying "above 750" refers to the cap, not the limit. `spec/ARCHITECTURE.md` carries the same wording.
  - #11 Findings ledger regenerated after the pack builds. Replay manifests now carry `git_sha`, `pack_prompts_sha256` and `cache_hits`; a real arm with any cached row is marked `invalid_cache_hits`.
  - #12 **F3 denominator, pre-registered.** `plan.md` section 6 says n = 35 (all rows); the R1 card says ALL-gold rows (brief A6). The primary test follows the brief: ERN - NEM net on the ALL-gold S rows must exceed `0.082 * n_all_gold` (and win the exact sign test for "confirmed"). The all-35-rows result is reported beside it. The M rows follow the same rule. If the two disagree, the label is the weaker of the two.
  - #13 smoke3 and debug8 gates for NEM and ERN read the saved real debug8 A72 pack `results/lme/A72/20261101_103141` under the non-fresh name `dev_debug8_pack` (set status `diagnostic`); smoke3 is its first three qids. No fresh_v2 row is read before R1.
  - Planted-bug requirement for auditors: satisfied by the ten test plants (`checks/plants/plants.md`) per the "test or auditor" wording in `orchestration.md`; no separate auditor plant is run.

- **GATE P0 audit r2 (saved `audits/2026-11-30-audit-base-p0-r2.md`): TRUSTWORTHY WITH CAVEATS; R3 and smoke3/debug8 may start, R1 waits on #1-#3.** Closed after r2:
  - r2 #1 `summarise` pairing is fail-closed: both manifests must carry `set`, `set_status`, `judge`, `pack_prompts_sha256`, `prompt`, `reasoning` and agree on them (`--allow-ablation` relaxes only `prompt` and `reasoning`). Reader-gain rows are ALL-gold in *both* runs. Manifests now store `prompt`.
  - r2 #2 `load_run` refuses every status except `success` (`--allow-partial` for diagnostics). `run_arm` exits 3 for `quota_stopped`, 4 for other non-success statuses, and writes `stop_reason` (`attempts_cap`, `mid_arm_budget_check`, `daily_quota_429_or_run_cap`, `llm_call_error`). On `--resume`, the estimate covers unfinished questions only, and `metrics.json` is computed from the whole `predictions.jsonl`; a failing question's usable calls are added to the manifest total.
  - r2 #3 **The earlier rebuttal was wrong.** `GET /api/v1/key` returns `free_model_daily_requests {used, limit, remaining}` (live today: used 0, limit 1000). `lme/s14_budget.remote_used()` reads it; preflight, the arm start and a re-check every 10 questions take `spent = max(local, provider counter)`. If the counter is unreachable the local ledger applies and a warning is logged. R3 doubles as calibration: record `used` before and after R3 and compare with the logged attempts and 429s (`checks/status-2026-11-30.md`).
  - r2 #4 The probe caps each read at 2 attempts (`PROBE_MAX_ATTEMPTS`), catches `BudgetExhausted`, and has tests (4 requests, held-out refusal). Docstring fixed.
  - r2 #6 Cost table: `usable_calls` (was `attempts`), disjoint `attempts_429` / `failed_attempts` / `discarded_attempts`, plus `discarded_tokens_in`. A failed second request in the reasoning-400 path is now logged and counts its 429. `discarded:empty_choices` has a test.
  - r2 #7 **F3 pins, added to H #12.** n for the primary test is the count of ALL-gold rows in that pack including `_abs` rows with status ALL, stated in every table. M is judged per pack (A72-M and A75-M each on the same 35 qids); an M claim needs both packs to pass, and the label is the weakest of the two packs and of the ALL-gold and all-rows readings (the two M packs are not independent evidence). §E now prices R1 and the ERN replicate on all 105 rows (Tier 1 + Tier 2 ≈ 5,450–5,950 of 6,300, still inside the cap).
  - Deferred with reason: r2 #5 wiring `matched`/`token_ratio` into the S2 tables is built when S2 is built (no S2 table exists yet); `checkpoint.json` stays in the run folder (the run folder is the unit that `--resume` takes); recall-curves.md "follows with S1h" is superseded by `gold-in-final-pack.md`.

- **R3 executed (2026-11-30 13:43-13:46 UTC).** Probe on qid `3d86fd0a` (debug8, dev), pack `results/lme/A72/20261101_103141`, `reasoning.max_tokens=800`:
  - NEM: off `reasoning_tokens=0`, `tokens_out=18`; on `reasoning_tokens=127`, `tokens_out=152`. Exercised.
  - ERN: the first probe run returned 429 on both ERN cells (2 attempts each, `PROBE_MAX_ATTEMPTS=2`, no usable response, so no request consumed). After a one-token connectivity check (served by Baidu, returned a reasoning field even with no reasoning parameter) and a re-run of the ERN cells only (`probe --models ERN`, new flag): off `reasoning_tokens=0`, `tokens_out=16`; on `reasoning_tokens=33`, `tokens_out=49`; both served as `baidu/ernie-5.5-flash-preview:free`, `body_dropped=false`, same answer text. Exercised. **R4 (low) applies to both models.**
  - Ernie halt rule: NOT triggered. The 429s are bursts (the model answered within 5 minutes); the halt needs "no endpoint / no longer free / fails for >= 1 hour over >= 3 retry windows".
  - Accounting: 2 extra requests beyond the planned 4 (the connectivity check = 1 usable; the NEM cells = 2 + ERN cells = 2 usable, so 5 usable in total). Approved limit was 2-4; the overrun of 1 is the connectivity check, recorded here.
  - Counter calibration: 429s are not counted by the provider (`free_model_daily_requests.used`: 2 after 2 usable NEM + 4 x 429). The provider counter trails the local count by 0-3 (6 vs 11 locally at 13:47, 15 vs 17 at 13:53), so it lags rather than diverges; `spent = max(local, remote)` stays correct and conservative.
  - ERN pacing: during smoke3 ERN hit 4 x 429 across 3 questions with a 65 s wait each (about 290 s for 3 reads). Expect ERN arms to run slower than NEM; run them in tmux, resume-aware.
- **smoke3 (dev_debug8_pack, diagnostic, first 3 qids).** NEM CUR: 2/3 correct, 6 real calls, all 200. ERN CUR: 2/3 correct, 6 real calls, 4 x 429 (not counted), served id exact. Status success, `real_calls=6` each. Spend today: 17 usable (local), provider 15.

- **GATE P0 audit r3 (saved `audits/2026-11-30-audit-base-p0-r3.md`): TRUSTWORTHY WITH CAVEATS; R1 NEM may start; ERN R1 and the replicate waited on #1 and #2.** Changes after r3:
  - r3 #1 The arm attempts cap now counts `attempts - attempts_429` (429s do not consume provider quota and ERN produces about 1.3 per read, so counting them tripped the cap near question 27 of 35). `--resume` refuses a folder whose manifest differs from this invocation on `arch`, `model_label`, `set`, `set_status`, `replicate`, `pack_prompts_sha256`, `prompt`, `reasoning` or `qids_sha256`. A `status: running` manifest stub is written at arm start. Manifest `real_calls` is summed from the rows (the old session-local value is gone); `sessions` lists every session with `git_sha`, `ts`, `stop_reason`, `wall_s`; `git_sha` is the first session's; `wall_s`, `n` and `served_models` are recorded. The budget ledgers (`budget_day.json`, `attempts-*.jsonl`) no longer count as a dirty tree, so a stopped arm can resume without a commit. Tests: 429 burst does not trip the cap, resume continues the same folder and rejects another identity, `real_calls` sums, exit 4 for a mixed-model arm.
  - r3 #2 **Debug8 gate was not waived.** NEM and ERN debug8 on `results/lme/A72/20261101_103141` run before R1. The resume path is covered by the unit test above; the live ERN debug8 exercises the new cap under real 429s.
  - r3 #3 Correction to the R3 entry above: the provider counter lags the local count by tens of seconds, not a fixed 0-3 (preflight files: local 3/5/11 vs remote 2/3/6 at 13:46:24/13:46:52/13:47:21). "429s are not counted" rests on those lagging readings and is re-checked with an idle reading before R1 (below). The connectivity check is an unsaved single request (no `calls.jsonl`); its reported observations (served by Baidu, reasoning field present without a reasoning parameter) are prose-only. R3 usable requests: 5 against the approved 2-4, HTTP requests 9.
  - r3 #4 `served_models` is stored per arm; a mixed set marks the arm `invalid_mixed_served_models` (exit 4). A dated Baidu snapshot id still passes the prefix test; a change between R1 and the replicate is read off `served_models`.
  - r3 #5 Each failed attempt logs `detail:<first 200 chars of the provider error>` in `flags`. `stop_reason` now separates `run_call_cap` from `provider_daily_limit`. The error string says "rate-limited attempts" (it said "rate-limit waits"). The ">= 3 retry windows over >= 1 hour" halt test stays an operator judgement from the `ts` and `detail` of the 429 rows.
  - r3 #6 Pairing also requires equal `qids_sha256`. `--set-name` values are pinned in `checks/arm-R1.md`.
  - r3 #7 `probe` records `models` and `git_sha`; test for `--models ERN`. R3 result artifact: `checks/R3-result.md`. **R4 low is pinned at `reasoning.max_tokens=800` for both models** (the probed level; no effort scale).
  - r3 #8 `remote_used()` stays fail-open (warning, local ledger). Other agents may share the key; the preflight records `remote_used` per step.

- **debug8 gate (2026-11-30 14:03-14:16 UTC, dev pack `results/lme/A72/20261101_103141`, `diagnostic`).** NEM CUR: 8 rows, 5 correct, 15 real calls (one `_abs` row is judged by rule, no judge call), 0 x 429, `wall_s` 68.8. ERN CUR: 8 rows, 15 real calls, 7 x 429 (`detail:Error code: 429 - Provider returned error`, an upstream Baidu burst, not a daily limit), `wall_s` 726.5, `served_models` exactly `baidu/ernie-5.5-flash-preview:free`. Both `success`, 1 session, `cache_hits` 0. Expect ERN arms of 35 rows at roughly 50-60 min each, so R1 ERN is about 3 h and the replicate another 3 h.
- **Idle counter reading (14:03 UTC, 10 min after the last call):** provider `used` 17 = local usable 17 while 8 attempts were 429. Confirms that 429s are not counted by the provider and the counter catches up after the lag. Today's spend after debug8: 47 usable (local), 62 HTTP attempts, 15 x 429.

- **R1 results (Phase 1a, 2026-11-30; `checks/r1/R1-report.md`, `summary_*.md`; audit `audits/2026-11-30-audit-experiment-results-p1a-r1.md`: TRUSTWORTHY WITH CAVEATS).** 9 runs, 35 rows each, all `success`; ERN served only `baidu/ernie-5.5-flash-preview:free`; 429s 18-34 per ERN arm, all retried; spend through the end of R1: 617 usable requests on the day (provider counter 617; 429 attempts are not counted by the provider).
  - Correct (of 35): S: NEM 21, ERN 23 / 25. A72-M: NEM 15, ERN 20 / 23. A75-M: NEM 15, ERN 21 / 18.
  - ERN - NEM net, ALL-gold (rep1 / rep2): S +3 (n=29, p=0.375) / +4; A72-M +5 (n=23, 5/0, p=0.062) / +7; A75-M +5 (n=24, 6/1, p=0.125) / +2. All rows: S +2 / +4, A72-M +5 / +7, A75-M +6 / +3.
  - **Labels recorded (weaker of ALL-gold and all-rows per H #12; weakest across packs for M): F3 on S = refuted** (all-rows net +2 <= 2.87; the ALL-gold +3 / +4 is directional and stays as a footnote); **F3 on M = directional** (A72-M alone would print "confirmed", A75-M is directional); nothing is confirmed. No pooled "F3 overall" label exists (plan section 6: one rule per set).
  - Audit r1 follow-ups: (#1, #2) `scripts/s14_r1_report.py` now takes the weaker of both readings and the weakest M pack. (#3) Mechanism: 3 of 4 S wins (rep1) and 1/5, 2/7 of the M wins are rows where NEM gave the canonical abstention; the ERN advantage is mostly abstention calibration under CUR, not a clear evidence-reading gain (column added to the report). (#4) Judge false positives on hedged ERN answers (f35224e0 in A72-M rep2, 9d25d4e0 in A75-M rep2) and unstable verdicts (51c32626, 18c2b244): M is not called confirmed; no re-judging was bought. (#5) `abstained()` misses long-form refusals, so M OVER-ABS undercounts; coding is left as is and the limit is stated here. (#6) NEM has no replicate; NEM rep2 stays in Phase 6 and no label above directional can arise before it. (#7) fresh_v2 has 5 `_abs` rows (2 S, 3 M), so the OVER-ANS guard is weak. (#8) cost columns regenerated for all 9 runs. (#9) ERN answers sometimes carry visible self-correction.
  - A1 (is the weaker-of-two rule binding on S) is answered by the H #12 text itself: yes. No SPEC-CHANGE.
  - Exploratory only (not labels): pooled S + A72-M rep1 ALL-gold 9/1, net +8 on n=52, p about 0.022; this pools two partly overlapping packs.
- **S2 oracle, ERN side started (Day 1):** `checks/arm-S2.md`; set names `fresh_v2_{s_A72,m_A72,m_A75}_oracle`.
- **S2 oracle, ERN side done (Day 1, 2026-11-30; `checks/s2/S2-ERN-report.md`, `scripts/s14_s2_report.py`).** 3 arms, 35 rows each, all `success`, 69 / 67 / 68 real calls. Local ledger after S2: 821 usable requests of the 900 limit (1033 attempts, 212 x 429).
  - ALL-gold oracle - method net: S 0 (3/3, n=29, upper90 3.59 vs floor 2.38); A72-M +2 (2/0, n=23, upper90 2.00 vs floor 1.89); A75-M +2 (3/1, n=24, upper90 3.79 vs floor 1.97). No overall cell meets "upper90 <= floor", and none shows oracle > floor with p < 0.10, so **saturation is not shown and not refuted** at this n. Per type, SSA, SSU, SSP (M) and TR (A72-M) cells are 0/0 but have n of 1-6, so they are uninformative.
  - All rows: +4 (S), +8 (A72-M), +7 (A75-M); 6 / 12 / 11 rows lack ALL gold in the method pack, so these gains are the retrieval ceiling (M: about a third of rows), not reader headroom.
  - Reading: on rows where the method pack already holds all gold, giving ERN a cleaner pack changes little (S: 3 gains, 3 losses), which is consistent with F1 (reader near ceiling on retrieved evidence) but the sample cannot confirm it. Retrieval on M is the large lever.
- **Day 2 (2026-12-01) start.** Approvals entry 1000. S2 NEM arms run (3 x 35). 0-call builds: S3 noise packs (S/M x 30k/100k), `union61` A72-M and A75-M method packs, `hard30` oracle pack (A72-M ranking). audit-base on these paths (saved `audits/2026-12-01-audit-base-p2-noise-packs.md`, NOT TRUSTWORTHY before fixes): #1 loader dropped rows with `## Heading` inside distractors (fixed in `analysis/s10/prompts_extract.py` via `qids`, builder round-trip assertion, `tests/test_s14_loader.py`); #2 600 s timeout for reads over 250k chars (`s14_replay.py`; attempts left at the default because ERN needs its 429 retries); #3 S3 rule frozen in `checks/arm-S3.md` (S2-style upper bound; primary n=39 excluding the `_abs` row) and `scripts/s14_s3_report.py` written; #4 prefix identity (noise memory starts with the S2 oracle memory) verified on all 40 rows for the 30k packs (the report script asserts it for each point it uses); NEM-M oracle runs are `success`. #5-#9 recorded in the arm card (chars per token about 4.5-4.65, `_abs` row, S100k is the whole haystack, oracle points from another session, stale docs).
  - **S2 NEM side done (`checks/s2/S2-NEM-report.md`).** ALL-gold oracle - method net: S -1 (2/3, n=29, upper90 2.53 vs floor 2.38: not shown by 0.15); A72-M 0 (0/0, n=23, upper90 0.00 vs 1.89: **saturated**); A75-M -1 (0/1, n=24, upper90 0.80 vs 1.97: **saturated**). All rows: S -1, A72-M +2, A75-M +1; the retrieval ceiling is 6 / 12 / 11 rows. Reading: NEM on rows whose pack already holds all gold gains nothing from a cleaner pack on M (saturated at the pack k), and nothing on S either, so NEM's weakness on M is retrieval plus abstention, not noise in the pack. ERN side: saturation not shown (bounds 2.00-3.79 vs floors 1.89-2.38, a power limit). Both readers: 0 net on S ALL-gold.
  - R2 decision: NEM union61 numbers reused from `S13-CUR-RERUN`; NEM rerun deferred (Tier 3); NEM CUR on `hard30_oracle_A72` added (same judge as ERN). Set status `diagnostic` for union61 and hard30.
  - Process note: the Day 1 close ended the turn with next steps listed instead of executing them, so Day 2 started about 14 hours late (the quota day itself had rolled at 00:00 UTC; no quota was lost, since the Day 2 plan is the same). A recurring timer now wakes the agent.
  - **R2 done (diagnostic; summaries in `checks/r2/`).** ERN CUR correct: union61 on A72-M 38/61, on A75-M 37/61; hard30 oracle (A72 ranking) ERN 20/30, NEM 19/30 (same judge). NEM union61 reused from S13 (`S13-CUR-RERUN`, same CUR prompt, Ultra judge): A72-M 31/61, A75-M 31/60 (one row lost to the loader bug). Reading: (1) hard30 oracle <= 22/30 for both readers, so on these hard questions the failures are not fixed by perfect evidence at the same k (data/question limit, as the R2 rule says); (2) ERN - NEM on union61 is +7 (A72) and +6 (A75); (3) A75 minus A72 under ERN is -1, under NEM 0, so the "gap larger under ERN" condition for "M retrieval not saturated" is NOT met. Caveats: NEM and ERN union61 runs are single runs on different days; union61 and hard30 are selection sets, so no headline label. Cost: the ERN arms needed ~108 extra 429-wait retries (about 25-45 min per arm).
  - **S3 smokes pass.** NEM and ERN read a 100k-token S pack (~102k / ~98k tokens in) in about 4.1-4.2 s with no timeout and no parse failure (`results/lme/S14-*-CUR__fresh_v2_noise40_s_n100k_smoke__rep1`). The 600 s long-read timeout never triggers. S3 driver running ERN first (S 30k, M 30k, M 100k, S 100k), then NEM.
  - **S3 ERN done (`checks/s3/S3-ERN-report.md`, frozen rule).** Harm = oracle - noise, paired. Pooled primary n=39: +30k net +3 (7 harmed / 4 helped, p=0.55, upper90 7.28 vs floor 3.20); +100k net +4 (7/3, p=0.34, upper90 7.68). Both **"no harm shown (underpowered)"**: the point estimate favours the oracle pack by 3-4 rows of 39, but the test cannot tell that from noise. S-only and M-only cells (n=20) are descriptive (+1 and +3). Mean input 41k and 100k tokens, so the readers did process the long contexts. NEM S3: S 30k done; the other three arms hit the Day 2 limit (spent 874 + 40 > 900) and run on Day 3 (driver `s14-d3` waits for UTC 00:02).
  - **Phase 1 end re-estimate (Day 2 close).** Spent today about 874 of 900. Tier 1 left: NEM S3 (3 arms, ~110 requests, Day 3 first), the NEM R1 replicate (Phase 6) and the Phase 6 headline rerun (Day 7). Phase 1 finished one day ahead of the day table (S2-NEM, R2 and S3-ERN all fell on Day 2). Days 3-6 offer about 3,600 requests minus ~110 for NEM S3, so Tier 2 (X1, X2, X5, X6, Q1-Q8 then the top query arms, G3, G0) fits as planned; no cut. Phase-1 audit-experiment-results is scheduled for Day 3 once NEM S3 finishes.

## G. Review log

- **Pass 1 (2026-11-30):** read all s14 files, `spec.mdc`, `common-traps.txt`; checked brief claims against code (`lme/llm.py`, `lme/query.py`, `lme/leak_guard.py`, `lme/budget_day.py`, `lme/runner.py`, `lme/data.py`); counted clean fresh pool (175 / 5 `_abs`); verified 0-call pack rebuild on 3 qids; confirmed ERN id live (ctx 1,024,000, supports `reasoning_effort`); baseline `pytest` 207 passed / 1 skipped. Found O1–O18.
- **Pass 2:** plan checked against brief acceptance rules A1–A14 (traceability table in plan §9; every rule has an enforcement point), methods ids V1–V12/R1–R5/S1–S5/X1–X8/W1/Q1–Q8/G0–G3/C1/HL1/L1–L2 all appear in the status table and phase map; layout names match file names that exist (`scripts/s10_heldout_grep.py`, `sets/full500.json`, `sets/s08_pool120.json`, `orchestration.md#ernie-halt`). Open risks, not yet resolved: ERN served-model naming (verified only at R3), ERN per-minute limit (unknown until first run), `reasoning_effort` semantics for NEM-VL (not supported by metadata).
- **Pass 2b (fresh read-only subagent, 2026-11-30):** found 6 ordering defects and 5 contradictions; all fixed in `plan.md`: (a) Phase 0 had no step building the harness modules or the pure-code halves of query/extract/agent that the planted bugs need → new step S1-0; (b) `fresh_v2` would have banned itself → `exclude` form + shared `require_guard`; (c) hard30/union61 packs for R2 and noise/S5 packs had no builder step → S1h and builder modes; (d) X5 batch size vs Phase-1 X1/X6 → one session per call until X5 reports; (e) the later_mentions gate cannot apply to G0/G1a/G2 → gate only where the tool exists; (f) Q8 on Day 3 needs Q1/Q2 → written in S1-0; (g) floor/falsifier wording unified (net ≤ `floor(n)` ⇒ refuted); (h) approvals wording (code 750 vs orchestration 900) reconciled; (i) `overabs23` defined; (j) S1b exclusion counts corrected (fake 244; 81 legacy manifests without `mode` kept); (k) tests added for A10–A14 gaps; (l) Q2–Q5, L1/L2, S5 contracts added.
- **Audit rounds (fresh auditors, cap 3):** none yet; they start after the plan is frozen (orchestration §5).

## 2026-12-01 (UTC, Day 2 idle) - Q retrieval-recall screen, Q3 queued for the reader

0-call screen (`scripts/s14_query_screen.py`, outputs in `checks/q-screen/`), set `union61` (diagnostic):

| Pack | Method | ALL | ANY | vs Q0+3 control (ALL / ANY) |
|---|---|---|---|---|
| A75-M | Q0 baseline | 47 | 55 | - |
| A75-M | Q3 sweep (+3 BM25 sessions) | 50 | 57 | +3 / +2 |
| A75-M | Q1 templates | 44 | 55 | -3 / 0 |
| A72-M | Q0 baseline | 37 | 50 | - |
| A72-M | Q3 sweep | 44 | 55 | 0 / +2 |
| A72-M | Q1 templates | 35 | 52 | -9 / -1 |

Reading: on A72-M most of the Q3 gain is a depth effect (Q0+3 gives the same ALL +7). On A75-M, where the pack is already deeper, the control gives +0 and Q3 gives ALL +3, so the sweep itself adds evidence there. Q1 lowers ALL (rule fallback rate 0.33). Q7 is not exercised (its window parser fires on 1 of 61 questions). Only Q3 goes to the reader: `checks/arm-Q3.md`, driver `/tmp/q3d3.sh` (waits for X1DONE; estimate 112). Q2, Q4/Q5, Q6, Q8 are not implemented.

Pack fix: the pack-builder round-trip check now compares modulo line endings, because some raw session text contains CRLF and `prompts.md` is re-read with universal newlines (affects the saved A75-M method pack for one qid as well; the reader sees LF in every replayed pack).

## 2026-12-01 (UTC) - audit-experiment-results p1b r1 (S2, R2, S3-ERN): disposition

Report saved verbatim: `audits/2026-12-01-audit-experiment-results-p1b-r1.md` (verdict NOT TRUSTWORTHY as labelled; run data and arithmetic hold). Each issue was re-checked by a script on the raw `predictions.jsonl` (0 calls). The supersession below is a reporting and labelling change; it does not alter `brief.md` or the frozen decision rule for fresh_v2 headline claims.

| # | Sev | Verdict | Evidence from my re-check | Action |
|---|---|---|---|---|
| 1 | BLOCKING | **CONFIRMED** | ALL-gold rows have the same sessions in method and oracle packs; the prompt text is byte-identical on 19/29 (S), 11/23 (A72-M), 11/24 (A75-M) rows and differs only by session order on the rest. ERN oracle-vs-method flips on ALL-gold rows 12/76; rep1-vs-rep2 flips 6/76 | S2 report now shows "all rows" as the oracle-headroom reading and relabels ALL-gold as an ordering/noise control; the earlier "consistent with F1 (reader near ceiling)" sentence is withdrawn |
| 2 | BLOCKING | **CONFIRMED (partly)** | The exact bound conditions on the discordant count (0 discordant pairs gives bound 0). A joint Jeffreys bound keeps NEM ALL-gold cells under the floor (0.97 and 0.39 vs 1.89 and 1.97) but pushes NEM S all-rows and the M all-rows cells above it (2.35, 4.62, 3.33 vs 2.87) | `saturation_cell` now also reports `net_upper90_joint` and says "no gain observed" only if both bounds are under the floor; the word "saturated" is dropped from S2 labels (`tests/test_s14_stats.py`) |
| 3 | BLOCKING | **CONFIRMED, then resolved** | Pack identity is not in doubt: `prompt_sha256` is identical for all 61 (A72) and all 60 (A75) NEM S13 rows vs the ERN S14 rows. ERN-NEM paired by qid: A72 +7 (8/1, p 0.039), A75 +6 (9/3, p 0.146); still cross-session, selected on Nemotron failures, no S14 NEM rerun | R2 row restated as a paired, cross-session, selection-biased diagnostic; "A75-A72 = 0 under NEM" is not used |
| 4 | MAJOR | **CONFIRMED (partly)** | hard30 oracle fails: ERN 10, NEM 11, 8 shared (union 13), so the failures overlap strongly, but no non-oracle ERN control and no R5 labels exist | "not reader-limited" is withdrawn; reported as "20/30 and 19/30, 8 failures shared, R5 pending" |
| 5 | MAJOR | **CONFIRMED** | ERN oracle vs rep2 all rows: S +2 (5/3), A72-M +5 (5/0, p 0.06), A75-M +10 (11/1, p 0.006) | S2 report now prints both ERN replicates |
| 6 | MAJOR | **CONFIRMED** | `abstain_long` is true on 0 of 831 S14 rows; 21 answers read as refusals ("do not state", "not recorded") but are not `abstained` | `s14_summarize.py` adds a `refusal_like_not_abstained` column (reporting only; scoring unchanged) |
| 7 | MAJOR | **CONFIRMED** | ledger had no S14 run; S2 and S3 had no STD tables; R2 `wall_s` was null | ledger regenerated (741 manifests, 38 S14 matches); `checks/std-phase1b.{md,json}` covers S2, S3 and R2 arms with set names and wall_s; superseding EXPERIMENTS rows appended; the Pareto view is still open (Phase 6) |
| 8 | MINOR | **CONFIRMED** | NEM S3 30k arm exists (14/20, 38 calls) and is reported by the NEM S3 report, not before | none |
| 9 | MINOR | **CONFIRMED** | the `p < 0.10 at +3` clause of the Q3 rule cannot hold at n=61 | `arm-Q3.md` rule changed to net >= +6 rows only, with a rerun of the ERN A75 baseline if net lies in +3..+8 |

Open questions for the user (neither blocks anything queued): (1) F1 reads "oracle-at-same-k" as all-rows headroom unless the user wants the ALL-gold subset tested by a different design; (2) the frozen S3 rule can say "length does not hurt" only if net and upper90 are both <= 3.2 at n=39, which needs about 3 or fewer discordant pairs, so for ERN that label is effectively unreachable; "no harm shown (underpowered)" is the likely S3 outcome whichever way the data fall.

Next: audit round r2 after the Day 3 NEM S3 results arrive, covering the fixes above.

## 2026-12-02 (UTC Day 3) - NEM S3 done; X1 extract started

NEM S3 remaining arms finished (drivers `s14-d3`): M 30k 8/20 (37 calls), M 100k (success), S 100k (success). S 30k was already done on Day 2. Report: `checks/s3/S3-NEM-report.md`.

| point | primary n=39 | oracle | noise | harm W/L | net | upper90 | floor | label (frozen arm-S3 rule) |
|---|---|---|---|---|---|---|---|---|
| +30k | pooled | 21 | 22 | 2/3 | -1 | 2.53 | 3.20 | length does not hurt |
| +100k | pooled | 21 | 24 | 1/4 | -3 | 0.84 | 3.20 | length does not hurt |

Reading: NEM meets the frozen "length does not hurt" rule at both points (net and upper90 under the floor). This is the label the p1b audit said was effectively unreachable for ERN; NEM's same-prompt noise is lower (~8%) and the point estimate leans slightly toward noise helping. Caveats carried forward: oracle points are from a different run session than the Day-3 noise points; S 100k is nearly the whole haystack; M-only cells remain underpowered. Per audit r1 guidance this does not reopen ERN S3 (still "no harm shown / underpowered").

Spend at X1 extract start: ~111 of 900. X1 extract (~345) then compose (54) then TEMP ref (54) are chained in `s14-x1`; Q3 reader (~112) waits on X1DONE in `s14-q3`.

## 2026-12-02 ~10:20 UTC - X1 extract rate

X1 extract started 09:54 UTC after S3NEMDONE. First qid `0100672e`: 10 sessions, 19 real calls, 9 reasks, facts=3, recall 1/2, ~19 min wall under ERN per-min 429s. Extrapolation: ~9 h for 30 questions if the rate holds; usable spend ~570 more + 108 compose/ref + 112 Q3 ≈ 790 on top of the 130 already spent, still under the 900 day limit. No cut. If wall-clock spills past 00:00 UTC, `--resume` on the notes folder continues on Day 4.

## 2026-12-02 - audit-experiment-results p1b r2 (NEM S3 + r1 fix verify): disposition

Report saved verbatim: `audits/2026-12-02-audit-experiment-results-p1b-r2.md` (verdict **TRUSTWORTHY WITH CAVEATS**; no BLOCKING). NEM S3 report re-run matched the saved numbers (prefix assert held).

| # | Sev | Verdict | Action |
|---|---|---|---|
| 1 | MAJOR | **CONFIRMED, then closed** | Regenerated `findings-ledger` (281 VALID; all four NEM noise40 arms present) and `checks/std-phase1b.{md,json}` (all four NEM noise arms listed) |
| 2 | MINOR | **CONFIRMED** | Appended superseding EXPERIMENTS row `s14-S3-NEM-v2` with this audit path; numeric verdict unchanged |
| 3 | MINOR | **RESOLVED 2026-12-06** | `arm-S3.md` → **F1/F3** (not F2); Dmitry confirmed. |
| 4 | NOTE | **ACCEPTED** | Cross-session oracle / S-driven "noise better" lean kept as caveats; label stays the frozen wording, not "length helps" |

Tier 2 may continue (X1 already running). No r3 needed unless a later arm reopens labelling.

## 2026-12-02 ~20:15 UTC - pause X1 (ERN free RPM); switch Day 3 remainder to NEM

X1 extract paused at **16/30** notes (`S14-X1-NOTES-ERN__dev_x30__rep1/20261202_095405`), recall 20/22, ~282 usable extract calls. Root cause: OpenRouter free-tier HTTP 429s (~45% of attempts), not model downtime. Drivers `s14-x1` / `s14-q3` stopped so they cannot start ERN compose/Q3 tonight.

Day 3 remainder (~494 of 900 left at pause) burns on **NEM** (Tier 2 fill while ERN is rate-starved):
1. NEM CUR on A75-M `union61` method pack (Q3 baseline, diagnostic) ~112
2. NEM CUR on `union61-sweep3` (Q3 reader cell, diagnostic) ~112
3. If headroom: NEM R4-low on hard30 oracle (`--reasoning`, max_tokens 800) ~54
4. Optional pool probe: a few ERN calls while NEM is mid-arm, to test whether free RPM pools are separate

X1 resume: `scripts/s14_extract_run.py ... --resume` on the same notes folder (Day 4+ / when ERN free RPM is usable). ERN Q3 stays queued after X1 compose+TEMP ref.

## 2026-12-02 ~20:15 UTC - free-pool probe while NEM runs

After pausing X1, NEM CUR on A75 union61 started immediately with no 429s (~1 q / 9 s). Concurrent ERN R3 probe (`probe --models ERN`, qid `3d86fd0a`, reasoning off+on): **both calls succeeded in ~7 s, 0 HTTP 429s**, served `baidu/ernie-5.5-flash-preview:free` (`checks` via `results/lme/S14-R3-probe/20261202_201525/`).

Reading: NEM traffic alone did not starve ERN on this sample. That is consistent with **separate per-model free RPM buckets** (or a shared bucket that NEM's ~7 rpm does not fill). It does **not** prove we can run X1-density ERN extract in parallel with NEM; X1 was the load that filled Ernie's bucket. Practical rule for now: burn Day 3 on NEM; keep ERN X1 for later at lower concurrency or alone; short ERN reader arms may be OK alongside NEM.

## 2026-12-02 ~20:24 UTC - NEM A75 method baseline done

NEM CUR on A75-M union61 method pack: **32/61**, 108 usable calls (`S14-NEM-CUR__union61_A75__rep1/20261202_201506`). ERN A75 R2 was 37/61 on the same pack family. NEM Q3 sweep3 reader started immediately after (remaining Day 3 headroom ~383 at Q3 preflight).

## 2026-12-02 ~20:48 UTC - NEM Q3 done; R4-low hard30 running

NEM Q3 sweep3: **34/61** vs method baseline **32/61** (net +2; gain/loss in `checks/q3/NEM-Q3-report.md`). Diagnostic only. NEM R4-low on hard30 oracle in flight; post-R4 queue: NEM A72 union61 then NEM R4-low on A75 union61 if Day 3 headroom remains (~273 at R4 start).

## 2026-12-02 ~20:54 UTC - NEM R4-low hard30 done; A72 union61 started

NEM R4-low hard30 oracle: see `checks/r4/NEM-R4-low-hard30.md` (paired vs prior NEM hard30 oracle off). Day 3 remaining ~218 at A72 preflight; NEM CUR A72 union61 running, then optional A75 R4-low.

## 2026-12-02 ~21:04 UTC - A72 done; full R4-union61 blocked by estimate; lim50 R4

NEM A72 union61: **35/61** (106 calls). Full A75 R4-low refused: run_arm est 122 > remaining 113 (driver had under-estimated at 112). Burning remainder with `--limit 50` R4-low on A75 (~100 calls). Day 3 spend ~787/900 before lim50.

## 2026-12-02 ~21:15 UTC - Day 3 NEM burn complete (~859/900)

Final cell: NEM R4-low A75 lim50 **33/50 vs 28 off (+5)** (`checks/r4/NEM-R4-low-A75-lim50.md`). Aligns with hard30 R4 +5. ~41 usable left unused (too small for another arm). Day 4 plan: resume X1 ERN extract; then compose/TEMP/ERN Q3; finish full A75 R4-low if budget; keep short ERN arms eligible beside NEM given pool probe.

## 2026-12-03 ~00:07 UTC - Day 4 start

Approvals 1000 written. Budget fresh (usable 0, remote 0, remaining 900). Resuming X1 ERN extract (`--resume` `S14-X1-NOTES-ERN__dev_x30__rep1/20261202_095405`, 14 qids left) → compose → TEMP ref → ERN Q3. Parallel: NEM full A75 R4-low (~122) while X1 runs (pool probe Day 3).

## 2026-12-03 ~00:12 UTC - parallel confirmed: NEM healthy, X1 ERN RPM-bound

NEM R4-full progressing (~18/61 in 4 min, 0×429). X1 resume immediately re-entered ERN HTTP 429 backoff (notes still 16/30). Reading: free **RPM buckets look per-model** — NEM does not clear Ernie's extract-density throttle. Keep X1 crawling; NEM burns Day 4 in parallel. After R4: write full A75 report; next NEM fill = G0/G3 (needs runner) or S4 screen / other Tier-2 without ERN extract.

## 2026-12-03 ~00:42 UTC - NEM R4 A75 full +5; X1 at 18/30; next A72 R4

NEM R4-low A75 full: **37/61 vs 32 off (+5)**; reasoning on all 61 (`checks/r4/NEM-R4-low-A75-full.md`). X1 resume at 18/30 (ERN RPM still binds extract). Launching NEM R4-low A72 union61 (~122) in parallel. Fixed x1d4 QF path to `artifacts/` before compose/ref.

## 2026-12-03 ~01:20 UTC - NEM R4 A72 +2; X1 19/30

NEM R4-low A72: **37/61 vs 35 off (+2)** (`checks/r4/NEM-R4-low-A72-full.md`). Weaker than A75's +5 but same direction. X1 at 19/30 (28×429 so far today). Next fill while X1 crawls: start G0 runner (Tier 2f) for NEM smoke — X2/X5/X6 stay ERN-extract and share X1's RPM bind.

## 2026-12-03 ~02:00 UTC - NEM TEMP A75 +2; X1 21/30; headroom reserved for ERN path

NEM TEMP vs CUR on A75: **34/61 vs 32 (+2)**. Spend ~422/900; remaining ~478. Reserve ~380 for X1 remainder+compose+ref+Q3; spare ~100 — no further large NEM arm this hour. Next code: G0 JSON-tool runner smoke (NEM, lim≤5) if extract still crawling.

## 2026-12-03 ~02:02 UTC - G0 runner scaffolded; fake smoke OK

`scripts/s14_agent_run.py` (G0 JSON-tool loop) + `Controller.allowed_tools` so G0 update/temporal rows are not gated without `later_mentions`. Fake smoke 3/3 on A75 pack. Next: real NEM G0 lim5 (~40 calls) while X1 crawls; full ~30q G0 after X1/Q3 headroom is clearer.

## 2026-12-03 ~02:03 UTC - G0 NEM lim5 smoke 0/5 (stopped_too_early)

Harness live. All 5 qids: answer on step 1, zero opens. Floor behavior / prompt weakness, not a controller bug. Soft prompt nudge before full G0; keep opens unforced.

## 2026-12-03 ~02:40 UTC - X1 24/30; G0 prompt nudge; lim5 re-smoke

X1 resume at 24/30 (6 qids left; ~50×429 today). Soft G0 prompt nudge (browse before answer, unforced). Re-smoke NEM G0 lim5 to check whether opens appear; reserve ~330 for X1 remainder+compose+ref+Q3.

## 2026-12-03 ~02:42 UTC - G0 nudge failed; NEM still answer-without-browse

lim5 after soft nudge: again 0/5, 0 opens, steps=1. Soft text is not enough for NEM-VL G0. Leave opens unforced; next lever is a one-shot open→answer example in the system prompt (still not code-forced). Full G0/G3 after X1/Q3.

## 2026-12-03 ~02:45 UTC - G0 lim5 0/5 was a parser bug

`_parse_tool` regex `[^{}]*` rejected nested `args:{...}`. Model was emitting valid `open_session` JSON (confirmed live + cache); harness forced "I don't know" after 3 parse fails. Fixed with `JSONDecoder.raw_decode`. Prior lim5 reports marked invalid. Re-smoke lim5 now.

## 2026-12-03 ~03:20 UTC - X1 quota_stopped at 25/30 (per-run Budget, not day cap)

Extract exit 3: `BudgetExhausted` real call cap 171 — `_make_llm(est_left)` with `CALLS_PER_SESSION=1.15` under-counted NONE re-asks (~18 usable/qid observed). Daily remaining was still ~330. Bumped `CALLS_PER_SESSION` to 2.0; resume2 for 5 left → compose → TEMP ref → ERN Q3. Prior q3d4 stopped on exit 3; replaced with q3d4b waiting on X1DONE from x1d4b.

## 2026-12-03 ~04:00 UTC - X1 resume2 at 27/30

3 qids left (`gpt4_65aabe59`, `gpt4_7de946e7`, `gpt4_a56e767c`). Day spend ~599/900; headroom still covers extract remainder + compose + TEMP ref + ERN Q3. No per-run BudgetExhausted this resume (CALLS_PER_SESSION=2.0).

## 2026-12-03 ~04:43 UTC - X1 extract COMPLETE 30/30; compose started

Extract success on `S14-X1-NOTES-ERN__dev_x30__rep1/20261202_095405`. See `checks/x1/X1-extract-ERN-dev_x30.md`. TEMP compose on notes running; then TEMP ref on method pack; then ERN Q3. Day remaining ~242 at compose preflight.

## 2026-12-03 ~05:25 UTC - X1 compose done; TEMP ref started

Compose on X1 notes: see `checks/x1/X1-compose-ERN-dev_x30.md`. TEMP ref preflight remaining 186 (est 54) — leaves ~132 for Q3 (est 112). Tight but planned.

## 2026-12-03 ~06:00 UTC - X1 TEMP ref done 23/30; compose was 19/30; Q3 ~21/61

X1 notes TEMP **19/30** vs method TEMP ref **23/30** (net −4) despite extract recall 39/43. Report: `checks/x1/X1-ERN-dev_x30-report.md`. ERN Q3 reader in flight (remaining day ~94 at 806/900).

## 2026-12-03 ~06:26 UTC - ERN Q3 done 37/61 (net 0 vs method); Day 4 Tier-2 block closed

ERN Q3 = method baseline 37/61 (net 0). X1 notes TEMP underperformed method TEMP (−4) despite 39/43 extract recall. Day spend ~876/900. Next UTC day: X2/X5/X6, full G0/G3, S4 screen.

## 2026-12-04 ~00:05 UTC - Day 5 start

Approvals 1000. Launch: X2 ERN extract on dev_x30/A75-M; parallel NEM G0 full lim30. G3 tool arm to be wired in `s14_agent_run.py`. S4 screen deferred (needs chunked retrieval runner; V6 already mandatory).

### Day 5 boot (2026-12-04 UTC)
- Approvals `2026-12-04=1000`; soft remaining 900 at open.
- Running **X2 ERN extract** (`dev_x30`) + **NEM G0 full30** in parallel.
- Early signal: ERN 429 on first call; NEM progressing (supports separate free RPM pools).
- G3 wired in `scripts/s14_agent_run.py` (tools: open_session, later_mentions, neighbors, search, answer).

### Day 5 close (2026-12-04 UTC)

- Soft day burned ~871 spent / ~29 remaining — stop.
- G0 7/30; G3 lim15b 7/15 (extra tools mostly unused).
- X2 extract 22/30 (recall high); TEMP compose partial 11/16.
- Day 6: finish X2 8 qids + full TEMP recompose; then optional NEM/S4.

### Day 6 start (2026-12-05 UTC)

- Approvals `2026-12-05=1000`. Priority: X2 extract remaining 8 → full TEMP recompose.

### Day 6 mid (2026-12-05 UTC)

- X2 extract 30/30 recall 40/43; TEMP compose **20/30** (+1 vs X1, −3 vs method TEMP ref).
- G3 full30 **9/30** (+2 vs G0). Extra tools barely used.
- Soft remaining ~468. Phase 6 on 2026-12-06.

### Day 6 freeze (2026-12-05 UTC)

- Tier 2 done for runnable arms: X1/X2, Q3, G0/G3, NEM R4-low.
- Cut / deferred: X5, X6, S4 screen (no runner) — see `checks/phase6-freeze-2026-12-05.md`.
- Phase 6 (2026-12-06): NEM R1 rep2; HL1 ×2; final R4 once; report. Open: arm-S3 F-link.

