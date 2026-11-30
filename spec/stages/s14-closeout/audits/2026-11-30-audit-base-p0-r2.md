sha256-of-body: 126b300814644055619e180f86dc15383294c59de32cad38f95d9b74784d41c7

# audit-base audit - s14-closeout - 2026-11-30 (GATE P0, round r2)

Snapshot: the handoff names commit `071d967` on `cursor/s14-closeout-plan-9e75`. I could not verify the sha. The shell tool was refused again in this session ("Ask mode ... cannot run non read-only tools"), so I only read files and docs.
- Artifacts read: `lme/llm.py`, `lme/leak_guard.py`, `lme/s14_{budget,log,stats}.py`, `scripts/s14_{replay,summarize,final_pack_report,pack_builder,build_m_fresh_v2,build_ledger}.py`, `tests/test_s14_{gates,logging,report,budget,ernie}.py`, `fix_plan.md` §H, `plan.md` §4-6, `methods.md` R1, `checks/arm-R1.md`, `checks/arm-R3.md`, `checks/gold-in-final-pack.md`, `findings-ledger.{md,json}`.
- Ledger state read: `results/lme/_budget/budget_day.json` (`day: 2026-11-28`, `count: 737`), `approvals.json` (has `2026-11-30: 1000`), `results/lme/A72/20261101_103141/{manifest,predictions}`.
- External source: https://openrouter.ai/docs/api-reference/limits, fetched today.

Purpose: GATE P0, may scored (real OpenRouter) calls start? | Decision it feeds: R3 probe, then smoke3/debug8, then R1.

**Read-only constraint.** I did not run pytest, `s14_plant_check.py`, git or hashes. "337 passed, 1 skipped" and "ALL CAUGHT" are the executor's claims, which I did not reproduce. I never opened a held-out id. I made no OpenRouter call; only the documentation page was fetched.

## Verdict

**TRUSTWORTHY WITH CAVEATS.** The r1 fixes are real and nothing I found blocks the R3 probe or the smoke3/debug8 gates on the saved dev pack. R1 should wait for three MAJOR items (#1, #2, #3), which are cheap and need no calls.

**Zero real calls today is corroborated, not proven.**
- `budget_day.json` is dated 2026-11-28, so today reads as 0.
- There is no `checks/attempts-2026-11-30.jsonl`.
- There is no `S14-ERN-*`, `S14-NEM-*` or `S14-R3-probe` folder.
- `cache/llm/s14/` holds no `*.json` files.
- The only run folders dated 20261130 are six `S14-PACK-*` folders and two A72 folders (`20261130_122147`, `20261130_123853`) with `mode: fake`, `real_calls: 0`.
- OpenRouter's own counter was not read, so that part is unchecked.

**Q1: is each r1 finding closed in code and tested, or only in prose?**

| r1 | State | Basis |
|---|---|---|
| #1 probe 8 → 4 | Closed in code, **untested** | `--qids nargs=1` (`s14_replay.py` ~line 447), `qids = qids[:1]` (~line 370), `est = len(qids) * 4`. No test mentions `probe`: `rg probe tests/` finds only an unrelated `test_date_shift_probe_ranks`. The module docstring (line 12) still says `probe ... --qids q1 q2`, which argparse now rejects. See #4. |
| #2 discarded attempts | Closed in code, tested for 2 of 3 branches | `lme/llm.py` lines 825, 843, 865 call `_failed_attempt`. `test_discarded_bodies_are_logged_with_usage` covers `empty_or_refusal` and `reasoning_only_length`. `empty_choices` has no test. Details in #6. |
| #3 budget / `quota_stopped` | **Partly closed** | `BudgetExhausted` is caught in `run_arm`. The test `test_budget_exhaustion_writes_quota_stopped_manifest` runs with `fake=True`, so the real-run branch (`add_calls`, `record_attempts`) and the 1.5× attempts cap have no test. The 429 accounting is not closed, because the stated reason is wrong (#3 below). |
| #4 gold-in-final-pack | Closed for fresh_v2 only | `checks/gold-in-final-pack.md` shows 84.8 % (S), 68.8 % (M, A72), 71.9 % (M, A75), computed over non-`_abs` rows. Dev-set shares are deferred to the S4 screen. `recall-curves.md` line 8 still says "follows with S1h", which is stale. Acceptable for P0 because the fix_plan bars saturation claims until the table is cited. |
| #5 oracle `matched == false` | **Prose only** | The only `matched`/`token_ratio` hits in `scripts/s14*.py` and `lme/s14*.py` are the pack builder and `s14_packs.py`. Nothing in `summarise`, `run_arm` or `s14_stats` reads them, and replay rows do not carry them. This must be wired before S2, not before R1. |
| #6 `reasoning_effort` | Closed by design | `arm-R3.md` was rewritten to the `reasoning.max_tokens` bucket, with the "not exercised by this request form" outcome stated. Code is unchanged, as intended. |
| #7 PARTIAL/ABSENT gain, A2 guard | Mostly closed, tested | `paired_vs_baseline_all_gold`, `correct_by_gold_pack_status` and the set/set_status/judge refusal exist, with tests. Residual holes are in #1 below. |
| #8 `require_guard` loopholes | Closed, tested | `leak_guard.py` lines 129-141 refuse retired `fresh_v1*` names and require `fresh_v2*` qids ⊆ the frozen 70. `--set-status` is `required=True`. `test_require_guard_refuses_retired_name_and_non_subset_fresh_v2` covers it. |
| #9 gate tests | Closed for `run_arm` | `test_s14_gates.py` covers dirty tree, `LME_REPLAY`, held-out, the fresh guard (`fresh_x`), `quota_stopped` and manifest fields. I checked that the held-out and guard tests would fail if the check were removed: the run would fall into `missing_context` and not raise. `probe()` has no tests. |
| #10 650 vs 750 | Prose only | `ARCHITECTURE.md` lines 13 and 24 now say "650". Code unchanged, no test for the 651-750 band. Harmless today because `approvals.json` has `2026-11-30: 1000`. |
| #11 ledger / manifest | Closed | `findings-ledger.json` has 12 `S14-PACK` matches. `findings-ledger.md` line 21 shows `pack-only` EXCLUDED, 6 runs. The replay manifest now carries `git_sha`, `pack_prompts_sha256` and `cache_hits`. |

**Q2: new defects from the fixes.**
- **Double counting.** No double counting of discarded events in budget attempts. `budget.attempts += 1` happens once per loop iteration (llm.py line 739). `_failed_attempt` only appends to `attempt_events`. `record_attempts` uses `budget.attempts` deltas, so the ledger counts each HTTP request once. In `std_cost`, `real` rows have `real_call=True` and discarded rows have `real_call=False`, so there is no overlap there either. The column-overlap problems that do exist are in #6.
- **`require_guard`.** It does not break `s14_pack_builder` or `s14_build_m_fresh_v2`.
  - `_guard` calls `lg.require_guard(set_name, qids)`.
  - For `fresh_v2_s`, `fresh_v2_m` and `fresh_v2_noise40`, the family exclusion works and the subset check reads a plain JSON list of ids (`fresh_v2_qids.json` is a list).
  - `build_m_fresh_v2.py` line 57 passes all 70 frozen ids under the name `fresh_v2`, which is in the subset.
  - `run_arm` maps any `fresh_v2*` name to the literal `"fresh_v2"`.
  - A name like `fresh-v2-s` falls into the "no family" branch and is refused against the fresh_v2 ban, so it fails closed.
- **`summarise` guard.** It is fail-open when both manifests lack the fields: `None == None` raises nothing. If only one lacks them, it refuses. `test_paired_vs_baseline` relies on the fail-open case, because `make_run` writes no `set`, `set_status` or `judge`. Real `s14_replay` manifests always carry all three (lines 343-346). The holes that matter for R1 are in #1.

**Q3: F3 denominator.** Consistent in effect, but not yet fully pinned. See #7.

**Q4: `quota_stopped` and attempts-cap vs plan §5.** Mostly coherent, with gaps. See #3 and #5.

**Q5: GATE P0.**

| Step | May start? | Condition |
|---|---|---|
| R3 probe | **Yes** | Commit first: `run_arm` and `probe` refuse a dirty tracked tree. Recommended: `max_attempts=2` in the probe (#4). |
| smoke3 / debug8 gates (ERN and NEM) | **Yes** | Run after R3 and a commit. Use `results/lme/A72/20261101_103141` under the name `dev_debug8_pack`. I checked that `predictions.jsonl` has `question`, `question_date`, `question_type` and `gold`, and that `manifest.json` has `mode: real`. `orchestration.md` still requires an audit-base pass after the first real ERN smoke3. |
| R1 | **Not yet** | Close #1, #2 and #3 first. |

Blocking, in order of impact:
1. None for R3 or smoke3/debug8.
2. For R1 only, MAJOR: the pairing guard is blind to pack identity (#1), non-success runs enter tables (#2), and the free-quota counter is wrongly dismissed (#3).

## Issues

### #1 `summarise` pairing guard is fail-open and blind to pack, prompt and reasoning identity - MAJOR (before R1)

**What's wrong.** `summarise` refuses a baseline only if `set`, `set_status` or `judge` differ (`s14_summarize.py` ~lines 115-119). `judge` is a model id, so it carries no information about the rule. Two runs with the same `set` name but different packs, prompts or reasoning flags pass silently. For R1 this is the central like-for-like requirement, "ERN vs NEM on identical packs".

**Evidence.**
- Fresh_v2 has two M packs over the same 35 qids (`S14-PACK-A72-M__fresh_v2_m`, `S14-PACK-A75-M__fresh_v2_m`). `arm-R1.md` lists both. The replay docstring suggests `--set-name fresh_v2_s_pack`, and `--set-name` is operator-chosen. Both M arms can plausibly get one name.
- `s14_stats.paired` intersects qids. NEM-on-A72-M vs ERN-on-A75-M would produce a clean-looking table. Nothing refuses it.
- The manifest now stores `pack_prompts_sha256` (`s14_replay.py` line 351), but `summarise` never compares it. It also does not compare `prompt`, `reasoning` or `replicate`.
- The all-gold filter takes `usable` from the arm's rows only (`s14_summarize.py` ~lines 121-123). If the two runs use different packs, a qid that is `ALL` on one pack and `PARTIAL` on the other is counted as a reader gain.
- Fail-open: `test_paired_vs_baseline` passes with manifests that have no `set`, `set_status` or `judge`.

**Why it matters.** A paired W/L across packs mixes packing effects into the reader-gain claim for F3. The A2/A6 rule "same set, same judge rule" is not enforced where it matters.

**How it arises.** The guard was added for set_status and set only. The sha field was added to the manifest in the same round but not wired in.

**Confidence.** High on the code reading.

**How to verify or refute.** Build two fake manifests with the same `set`, `set_status` and `judge` but different `pack_prompts_sha256`, then call `summarise(arm, base)`. I expect no exception. If it raises, I am wrong.

**Fix direction.**
- Require `set`, `set_status`, `judge` and `pack_prompts_sha256` on both sides, fail closed if any is missing, and refuse a mismatch.
- Refuse a mismatch in `prompt` and `reasoning` unless an `--allow-ablation` flag is given.
- Compute `usable` as the intersection of ALL-gold rows from both runs.
- Add a test with different pack shas.

### #2 `load_run` only refuses `INVALID_MODEL`; marked-invalid and partial runs can enter tables - MAJOR (before R1)

**What's wrong.** `run_arm` can now end with `invalid_cache_hits`, `quota_stopped`, `infra_error` or `missing_context`. `load_run` refuses only `INVALID_MODEL` (and fake runs). The new status values appear in the manifest but not in the consumer. A run explicitly marked `invalid_cache_hits` can be summarised and paired. A `quota_stopped` run with n of 35 gets paired on the intersection with no warning.

**Evidence.**
- `s14_summarize.py` lines 41-46.
- `s14_replay.py` ~lines 324-326 and 361-362.
- `test_s14_report.py::make_run` uses `status="ok"` by default and passes, so no non-success status is exercised.
- The ledger markdown does filter `status in (None, "success")` (`s14_build_ledger.py` ~line 540). `summarise` does not.

**Why it matters.**
- Brief A1 says no invalid run in any accuracy table.
- `invalid_cache_hits` means the rows were not live draws.
- A partial arm silently shrinks n, which changes the floor and the sign test.

**Confidence.** High.

**How to verify or refute.** Write a manifest with `status: quota_stopped` and call `load_run`. I expect it to load.

**Fix direction.** Refuse any status other than `success` by default. Add `--allow-partial` for diagnostics, and print n and status in the table.

### #3 Free-model quota: the r1 #3 point 1 rebuttal is contradicted by OpenRouter's docs; no ground truth for calibration - MAJOR (before R1)

**What's wrong.** `fix_plan.md` §H #3 says `/api/v1/key` "reports spend in dollars, not free-model request counts, so it cannot serve as a daily-request source", and plans to "calibrate with R3" by comparing the local ledger to `attempts` and `attempts_429`. That comparison has no external truth, so it cannot tell whether 429s count.

**Evidence.** OpenRouter's limits page, https://openrouter.ai/docs/api-reference/limits, documents `GET /api/v1/key` with this field:
`free_model_daily_requests: { used, limit, remaining }`, "Free-model requests recorded so far in the current UTC day". The page says this field "reports the daily counter and ceiling that gate your free-model requests" and says `GET /api/v1/key` is the way to monitor remaining free-model daily quota before hitting a limit. The page's own example shows `used: 1004, limit: 1000`, i.e. `used` can exceed `limit`. That is only an illustrative payload, but it suggests that rejected requests are recorded. If so, `spent = max(usable, attempts − attempts_429)` undercounts by the number of 429s. The page also says the daily ceiling is 1000 only for accounts with at least 10 credits purchased, otherwise 50; the history in `approvals.json` and `budget_day.json` (737 on 11-28) implies the higher tier.

**Why it matters.** The plan runs at 900/day with a 100 reserve. A 429-heavy ERN day, which the Ernie halt rule itself expects, could spend more than the ledger shows. The server would then answer daily-429 and the arm would stop, which is survivable now thanks to the `quota_stopped` path, but the day plan would be wrong.

**How it arises.** The r1 auditor pointed to the field. The executor looked for it in the wrong place, as a dollar spend, and dismissed it.

**Confidence.** High that the field exists as documented. Medium that 429-rejected requests are included in `used`.

**How to verify or refute.** One `GET /api/v1/key` before and after R3 (a metadata call, not a completion) tells you directly. If `free_model_daily_requests.used` is absent in the live response, the docs and the account disagree and I am wrong about the usable source.

**Fix direction.**
- Have `s14_preflight`, and optionally `run_arm` every N questions, read `free_model_daily_requests.used` and take `max(local spent, used)`.
- Use the response also as the post-R3 calibration (the delta in `used` against `attempts` vs `attempts − attempts_429`).
- This also makes the "100 reserve" meaningful in practice.

### #4 Probe: untested, retry-unbounded, stale docstring - MINOR (R3-relevant; MAJOR if the 1-qid approval is read as a hard cap)

**What's wrong.**
- `probe()` passes no `max_attempts`. The free-route default is 10 attempts per read.
- `chat` retries a reader body with `finish == "length"` and no `ANSWER:` up to `attempts` times on the same model. At temperature 0 with `seed=0` those retries are near-duplicates. The reasoning-on cells are the most likely to hit this.
- Worst case is therefore 4 cells × 10 requests = 40 requests against an approved "2-4 calls".
- Only the final failure is visible in `probe.json` (an `error` string). The evidence is in `calls.jsonl`.
- `probe()` has no test, so the 4-request cap is not pinned.
- The module docstring (line 12) still shows `--qids q1 q2`.
- `probe()` does not catch `BudgetExhausted`, so a real daily-429 would crash with no `probe.json`.

**Evidence.** `s14_replay.py` lines 366-419 and line 12. `llm.py` lines 728-731 and 860-878.

**Why it matters.** Quota impact is small and every attempt is logged, so I do not block R3. It still breaks the 2-4 boundary in its worst case, and the one-line fix is cheap.

**Confidence.** High on the code. Medium on how often it fires.

**How to verify or refute.** Unit-test `probe(..., fake=True)` with a `FakeLLM`-like stub that returns length-capped bodies and count `budget.attempts`.

**Fix direction.** Pass `max_attempts=2` (or 1) in the probe, catch `BudgetExhausted`, add a test that asserts at most 4 `chat` calls, and fix the docstring.

### #5 `--resume` and `quota_stopped` semantics - MINOR (before the first long arm: R2, S2, S3)

**What's wrong.**
- On `--resume`, `est` is computed from the full `todo`, not the remaining rows. The preflight and the 1.5× attempts cap therefore use the wrong base.
- `llm.budget.attempts` restarts at 0, so the cap is per session, not per arm.
- `metrics.json`, `manifest.real_calls` and `n` are computed from the rows of this session only, then overwritten.
- `checkpoint.json` is written into the run folder, but `plan.md` §5.4 says `checks/`.
- `quota_stopped` is one status for both a real daily 429 and the attempts-cap break. The status note and nudge cannot say which. A 429 storm on a per-minute limit looks the same as an exhausted day.
- `infra_error`, `missing_context` and `invalid_cache_hits` exit 0, so a chaining script cannot tell them from success.
- In the exception path, `real_calls += n` is skipped for the failing question, so `manifest.real_calls` is lower than the day ledger.

**Evidence.** `s14_replay.py` lines 194, 207-212, 221-225, 256-270, 321-361, 361-362.

**Why it matters.** "Multi-day, resumes cleanly" is a brief requirement, and the day ledger is the only accounting. These are each small, and they are not hit by R3 or by a one-pack R1 arm that completes.

**Fix direction.** Use `est` over the remaining qids, derive `metrics` from the whole `predictions.jsonl`, add a `stop_reason` field, and exit non-zero for the non-success statuses.

### #6 Cost table: discarded input tokens, overlapping columns, one untested branch - MINOR

- **Input tokens.** `tokens_in_per_q` and `tokens_out_per_q` use only `real` rows. Discarded bodies get `discarded_tokens_out` but no `discarded_tokens_in`. A discarded reader retry re-sends the whole pack, so input tokens, the larger term, stay understated in the Pareto axis.
- **Column overlap.** `failed_attempts` (= failed minus discarded) still includes the 429 rows, so it overlaps `attempts_429`. Summing the columns double-counts 429s.
- **Misleading name.** The field named `attempts` is `len(real)`, the count of usable calls, not HTTP attempts.
- **400-retry request.** In the reasoning-400 path, a failure of the second request is raised as `LLMCallError` without an event row, and its 429 is not counted in `attempts_429` (`llm.py` ~lines 779-796).
- **Untested branch.** `discarded:empty_choices` has no test.

Fix direction: report `discarded_tokens_in`, make the columns disjoint, rename `attempts` to `usable_calls`, and add the missing event and test.

### #7 F3 denominator and R1 estimate - MINOR (pin before R1)

**Is H #12 consistent with brief A6 and methods R1?** In effect yes, but not fully pinned.
- Brief A6 defines "above noise floor" as net > floor "scaled for n". `methods.md` R1 says "ERN vs NEM paired on ALL-gold rows. ... Net ≤ +2 on S (A72) → F3 refuted on S". H #12 uses floor `0.082·n_all_gold` and also reports all-35-rows beside it.
- On S, n_all_gold is about 28-29 (`gold-in-final-pack.md`: 28 of 33 non-`_abs` rows are ALL), so the floor is about 2.3-2.4 and "≤ 2" and "net > floor" are the same integer rule. This holds only while n_all_gold stays in about 25-36.
- On M the two rules diverge. A72-M ALL is 22 of 32 non-`_abs` rows, and A75-M is 23. The threshold is net ≥ 2 if n_all_gold ≤ 24 (floor ≤ 1.97) but net ≥ 3 at n = 25 (floor 2.05). Whether `_abs` ALL rows are included decides it.
- The "weaker of the two labels" clause saves this in effect. The all-rows floor at n = 35 is 2.87, so the combined rule is never looser than `plan.md` §6.

Gaps to close in writing before R1:
1. State the exact n_all_gold per pack, and whether `_abs` ALL rows count.
2. Say whether M is judged per pack (A72-M, A75-M, 35 identical qids each) or pooled. Pooling the same qids twice is not independent.
3. Add "label is the weaker of ALL-gold and all-rows" to `fix_plan.md` as a numbered rule. `plan.md` §6 is frozen and still says n = 35.

**R1 estimate (r1 #12, second half) is not addressed.** `fix_plan.md` §E prices R1 at 70 rows × 2 readers (280), while `arm-R1.md` says 105 rows per reader, about 190 each and 380 for both. The ERN replicate and S2/S3 rows are priced from the same 70-row base.

## What I could not check

- **Tests and git.** I did not run pytest or the plant check, and I did not check the commit sha or any hash. The 337 / ALL CAUGHT claims are unreproduced. `test_files_match_recorded_sha_and_selection_reproduces` should catch drift on the fresh_v2 files.
- **Real-run branches of `run_arm`.** The attempts-cap break, the `BudgetExhausted` real branch (`add_calls`, `record_attempts`) and the `invalid_cache_hits` path are untested in `tests/`, and I did not run them. I read them only.
- **OpenRouter live behaviour.** I did not check Ernie's served-model string, `reasoning` parameter behaviour, 429 accounting, or the account's daily limit tier. The docs say 50/day below 9 credits purchased; I inferred the 1000 tier from the ledger history.
- **Held-out hygiene.** I did not run `scripts/s10_heldout_grep.py` and did not open held-out ids. Guard logic is read, not data.
- **Dev sets in `data/bench`.** `m_fresh_v2.json` and other bench files are outside my view.
- **Modules not exercised before Phase 2/3.** I did not read `lme/s14_extract.py`, `s14_query.py`, `s14_agent.py` or `s14_chain` in depth.

## Ambiguities and questions

- **Does a 429 count toward the 1000/day?**
  - If yes, #3 is a real overspend risk and the ledger formula needs `attempts`, not `attempts − attempts_429`.
  - If no, #3 reduces to "use the authoritative counter anyway".
  - The executor can settle it with `/api/v1/key` before and after R3.
- **Is "2-4 calls approved" for the probe a count of requests or of answers?** If requests, #4 is a blocker for R3 until `max_attempts` is set. If answers, #4 is MINOR as written. Dmitry or the executor decides; the safe default is to cap.
- **F3 on M: per pack or pooled?** Per pack uses the rule above twice on the same qids. Pooled is not independent. The executor should decide before R1 (see #7).

## Outside the inventory

- `results/lme/A72/20261130_122147` and `20261130_123853` are fake debug8 runs sitting under the real `A72` arch folder. They are `real_calls: 0` and the ledger excludes them. Any "newest `A72` folder" tool would pick a fake one; r1 noted this too.
- `results/lme/A72/20261101_103141` is the dev pack for the gates. Its manifest has `git_dirty: true`, so only its prompts and predictions are reusable. That is fine for a mechanics gate and not for any accuracy claim.

## What I checked and found clean

- No double counting of discarded events in `budget.attempts` or in `std_cost` (see Q2).
- `require_guard` family exclusion, retired-name refusal and frozen-subset check are correct, and neither pack builder nor `build_m_fresh_v2` is broken by them.
- `run_arm` refuses LME_REPLAY, a dirty tracked tree, held-out qids and (via `enter_s14_mode`) `LME_ALLOW_PAID`. The held-out and guard tests would fail without the checks.
- A non-ERN served model on an ERN arm gives `INVALID_MODEL`, an empty `predictions.jsonl`, exit 2, and `summarise` refuses it.
- The probe sends at most 4 nominal reads (1 qid × 2 models × 2 settings) and records `served`, `reasoning_tokens` (None, not 0), `tokens_out`, `answer_chars` and `body_dropped`.
- The 650/750 wording is consistent in `ARCHITECTURE.md` lines 13 and 24.
- `fresh_v2` ban and S/M splits, ledger regeneration with `pack-only` rows, and the gold-in-final-pack numbers (84.8 / 68.8 / 71.9 % non-`_abs`; oracle folders 100 %) are consistent with what I read.
- `approvals.json` has `2026-11-30: 1000`, so the day limit is 900 and the soft-cap wording does not bite today.

**Verdict:** TRUSTWORTHY WITH CAVEATS. GATE P0: yes for R3 (after a commit) and for smoke3/debug8; not yet for R1.

**Blocking, in order of impact:**
1. None for R3 or smoke3/debug8.
2. Before R1 (MAJOR): #1 pairing guard blind to pack identity, #2 non-success runs enter tables, #3 free-quota counter (`free_model_daily_requests.used`) not used.

**Report path:** `spec/stages/s14-closeout/audits/2026-11-30-audit-base-p0-r2.md`. I did not write the file (read-only mode); this message is the report for the caller to save verbatim.