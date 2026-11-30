sha256-of-body: dd6b5010dac866873cbce6c202e08a3c093a105ce6fe7dd4cb148878fc3d54f0

# audit-base audit - s14-closeout - 2026-11-30 (GATE P0 re-check, round r3)

Snapshot: branch `cursor/s14-closeout-plan-9e75`. `.git/logs/HEAD` ends at `9b518d9975111c75c1ac88ee87f1e55617987a18` ("record R3 and smoke3 outcomes, day status note"), which matches the handoff.
- Run folders:
  - `results/lme/S14-R3-probe/20261130_134335` (NEM cells plus two ERN cells that got 429).
  - `results/lme/S14-R3-probe/20261130_134630` (ERN-only re-run).
  - `results/lme/S14-NEM-CUR__dev_debug8_pack__rep1/20261130_134652`.
  - `results/lme/S14-ERN-CUR__dev_debug8_pack__rep1/20261130_134721`.
- Ledgers and preflights: `checks/attempts-2026-11-30.jsonl`, `results/lme/_budget/budget_day.json` (`day 2026-11-30`, `count 17`), `checks/preflight-20261130_{134329,134624,134652,134721}.json`.
- Hashes and mtimes were not computed. No shell is available in this session (see "What I could not check").

Purpose: GATE P0 re-check plus the mechanics audit after the first real ERN smoke3. Decision it feeds: may R1 (NEM and ERN CUR on the 105 fresh_v2 pack rows) and the ERN replicate start?

## Verdict

**TRUSTWORTHY WITH CAVEATS.** The three r2 MAJORs are closed in code and mostly in tests. The real runs are mechanically clean and the R3 reasoning numbers match the raw usage exactly. R1 NEM may start now. R1 ERN and the ERN replicate should wait for two cheap, 0-call fixes (#1 and #2). The reason is that the ERN 429 pattern predictably trips the arm attempts cap, and the `--resume` path that follows is untested and unvalidated.

**What holds (all read from raw files):**
- Ledger reconciliation:
  - `attempts-2026-11-30.jsonl` sums to 25 attempts, 8 of them 429, 17 usable.
  - `budget_day.json` is 17.
  - `calls.jsonl` has 16 `real_call:true` rows (probe 2+2, NEM smoke 6, ERN smoke 6).
  - The 17th is the one-token ERN connectivity check, which has no `calls.jsonl` (#3).
  - The four 429 rows in probe folder 1 and the four in the ERN smoke match the ledger's 2+2+4.
- All three ERN smoke reads have `served_model` exactly `baidu/ernie-5.5-flash-preview:free` with provider Baidu.
- Every judge call is served by `nvidia/nemotron-3-ultra-550b-a55b:free`.
- The three qids are debug8 dev ids: `3d86fd0a`, `70b3e69b`, `a89d7624`. They are absent from `artifacts/fresh_v2_qids.json`; they appear only in `dev_x30.json` and the V11 packet key, both dev. The held-out guard ran in `run_arm` and `probe` (both completed), and I did not open any held-out id.
- Manifests carry every required field. Both are `status: success`, `stop_reason: null`, `cache_hits: 0`, `set_status: diagnostic`, `prompt: direct`, `real_calls: 6`, and the same `pack_prompts_sha256` (`0187e4b4…2698`). Their `git_sha` values (`5c9899d` for NEM, `3a582ec` for ERN) match the commit that was HEAD when each started, per `.git/logs/HEAD`.

**Blocking, in order of impact:**
1. For NEM R1: none.
2. For ERN R1 and the ERN replicate: #1 (cap miscalibration plus untested resume) and #2 (the debug8 gate was not run).

## Issues

### #1 ERN arms will hit the attempts cap, and `--resume` is untested and unvalidated - MAJOR (ERN arms only)

**What's wrong.** `run_arm` stops an arm once `llm.budget.attempts > 1.5 × est`, and `attempts` includes 429s. The provider counter shows 429s do not consume quota (see #3). The cap therefore cannot protect quota against 429s, but it will fire on them. After a stop, the documented recovery is `--resume`. That path has no test and several defects.

**Evidence.**
- ERN 429 rate:
  - Across all ERN reads so far, 8 requests were 429 against 6 usable reads, about 1.33 per read.
  - The connectivity check is counted as a read.
  - Smoke3 question `a89d7624` took 4 consecutive 429s and ~276 s (ledger 13:47:36 to 13:52:12).
- Cap arithmetic: a 35-row arm has `est = 70` and a cap of 105. At 1.33 429s per read, 35 reads add ~47 429s, so attempts reach ~117. The cap trips at about question 27. The stop is clean (`quota_stopped`, `attempts_cap`, exit 3), but `stop_reason` `attempts_cap` then looks like quota exhaustion to anyone reading only the status.
- A 10-attempt, 65 s run of 429s (`llm.py` ~lines 729 and 813) is about 11 minutes. Smoke3 already showed 4.6 minutes, so `free-route-exhausted` (status `infra_error`, exit 4) is plausible on some question.
- Resume defects, from `s14_replay.py`:
  - **No identity check (~lines 199-212).** `out = resume` is taken as given, and only qids are read from the old `predictions.jsonl`. Nothing checks that the old manifest's `arch`, `set`, `replicate`, `model_label`, `pack_prompts_sha256`, `prompt` or `reasoning` match this invocation. A wrong `--resume` folder or a changed `--model` appends rows of one arm to another and then overwrites the manifest. `summarise`'s new pairing guard cannot catch it, because the guard reads that overwritten manifest.
  - **Session-only counters.** `real_calls` is a local variable that restarts at 0 each session, so `manifest.real_calls` and `metrics.real_calls` hold the last session only. A resume that finds nothing left to do writes `real_calls: 0` with `mode: real`. The ledger builder excludes `real_calls=0` runs as fake or cached.
  - **Overwritten provenance.** `git_sha` and `ts` are overwritten each session, and `ts` no longer matches the folder name. The final manifest says `status: success, stop_reason: null`, so the interruption is invisible.
  - **Dirty-tree gate.** `attempts-<day>.jsonl` and `budget_day.json` are tracked and are modified by every question. Resume therefore hits the dirty-tree refusal until the operator commits the partial ledger.
  - **No test.** `rg resume tests/test_s14_*` returns no hits.
- Exit codes and stop reasons: exit 2 (`INVALID_MODEL`) and exit 3 (`quota_stopped`) are tested, with `stop_reason == "attempts_cap"` asserted once. Exit 4 (`infra_error`, `missing_context`, `invalid_cache_hits`) has no test. The stop reasons `llm_call_error`, `mid_arm_budget_check` and `daily_quota_429_or_run_cap` have no assertion.

I checked and refuted one worry, so you need not redo it. A resume after a judge failure cannot trip `invalid_cache_hits`. `chat()` sets `read_from_cache = role in {"write","query"} or (replay and ...)`, so read and judge are never served from disk in a real run. The worst cost is one repeated read.

**Why it matters for the goal.** F3 needs two clean ERN replicates, and the ERN preview can vanish. If resume mislabels or mixes sessions, the replicate is not a like-for-like draw. The failure is silent: no manifest field shows it.

**How it arises.** The cap and `est` were designed before the 429 calibration. Resume was patched in r2 (estimate over the remaining qids, metrics from the whole file) without a folder-identity check or a test.

**Confidence.** High on the code. Medium on how often the cap fires, because the 429 sample is only 6 reads and bursty.

**How to verify or refute.** Write a fake test that:
1. Runs 3 of 5 rows with `--limit`.
2. Calls `--resume` on that folder.
3. Asserts `n == 5` and checks the manifest `real_calls` against the sum of per-row `real_calls`. I expect it to fail.
4. Resumes with `model_label="NEM"` against an ERN folder. I expect no refusal.

If either refuses, I am wrong.

**Fix direction.**
- Count only non-429 attempts toward the cap, or set the cap per arm on `attempts − attempts_429`.
- On resume, load the old manifest (or a stub written at arm start) and refuse on any mismatch of the pairing keys plus `model_label` and `replicate`.
- Sum `real_calls` from the rows.
- Record `sessions` or `resumed_from` and the first `git_sha` in the manifest.
- Write a `status: running` manifest at arm start so a killed arm is resumable and identifiable.
- Add tests for resume, exit 4 and each `stop_reason`.

### #2 The per-arm gate `smoke3 → debug8 → scored` was not completed - MAJOR (process, ERN-relevant)

**What's wrong.** Only smoke3 (3 of the 8 debug8 qids) ran for each reader. `brief.md` standing rules say "Every new arm or code path: smoke3 → debug8 → scored set". `plan.md` line 183 and `orchestration.md` section 6 repeat it. `status-2026-11-30.md` and `fix_plan.md` H record smoke3 only.

**Evidence.** There is one run folder per reader, each with n = 3 (`metrics.json`). The 5 remaining debug8 qids never ran.

**Why it matters.**
- Debug8 is the cheap place (~13 more requests per reader) to rehearse the ERN 429, cap and resume path that #1 describes.
- Smoke3 happened to include one ERN question with 4 consecutive 429s, but nothing exercised a stop and resume.

**Confidence.** High that the gate was not run. See Ambiguities for whether it was waived.

**How to verify or refute.** If Dmitry waived debug8 in chat or in `fix_plan.md`, the finding drops to NOTE.

**Fix direction.** After #1, run ERN debug8 with a forced interruption (`--limit 4`, then `--resume`). Run NEM debug8 as a plain gate.

### #3 R3 and counter claims: supported in substance, but some are misstated or unevidenced - MINOR

**Facts checked (match):**
- NEM off: `reasoning_tokens` 0, `tokens_out` 18. NEM on: `reasoning_tokens` 127, `tokens_out` 152 (`completion_tokens_details.reasoning_tokens` in `20261130_134335/calls.jsonl`).
- ERN off: 0 and 16. ERN on: 33 and 49 (`20261130_134630/calls.jsonl`).
- `reasoning_body_dropped` is false for all four cells, `text_source` is `content`, and the ERN on and off answers are identical.
- The ERN cells in the first probe folder are 4 × `http_429`, `real_call:false`, with no usage.

**Misstated or unevidenced:**
- **Counter lag.** `fix_plan.md` H says the provider counter "trails the local count by 0-3". The preflight files show:

  | Time (UTC) | Local usable | Remote | Lag |
  |---|---|---|---|
  | 13:46:24 | 3 | 2 | 1 |
  | 13:46:52 | 5 | 3 | 2 |
  | 13:47:21 | 11 | 6 | 5 |

  The prose "15 vs 17" at 13:53 appears in no artifact I could open. The lag is tens of seconds and not bounded by 3.
- **Do 429s count?** The conclusion "429s are not counted" is still the better reading, because local attempts were 7 at 13:46:24 against remote 2. It is based on lagging readings. Confirm it once with a reading taken ≥ 2 minutes after the last call.
- **Connectivity check.** The 17th usable call has no `calls.jsonl` or raw response. The statements "served by Baidu" and "returned a reasoning field with no reasoning parameter" rest on prose alone. Only the ledger row `S14-ERN-connectivity-check` (`qid "-"`) exists.
- **Overrun wording.** The accounting reads "2 extra requests beyond the planned 4 … overrun of 1". By HTTP request there were 9 against the approved 2-4. By usable request there were 5.
- **Error message.** The `free-route-exhausted … after 2 rate-limit waits` string is misleading. Two attempts produced one wait. Timestamps 13:44:52 and 13:45:58 are 66 s apart for two cells.

**Fix direction.** Correct the lag wording and save the connectivity check as an artifact, or mark it as unsaved. Take one idle counter reading. Fix the error string.

### #4 Served-model checks are weaker than the ERN-only guarantee reads - MINOR

- `served_ok` is a prefix test, `startswith("baidu/ernie-5.5-flash-preview")`. A dated snapshot is accepted, and `test_ern_row_served_by_ernie_is_accepted` endorses that.
- Neither the manifest nor `summarise` reports the set of distinct `served_model` values in an arm.
- The NEM label is never checked at all (`served_ok` returns True).
- The probe records `served` but does not enforce it.

**Why it matters.** Rows are labelled correctly per row, so nothing is wrong today. A mid-arm change of provider snapshot across R1 and the replicate would be invisible in the pairing guard.

**Fix direction.** Store `served_models` in the manifest and refuse a mixed set within an arm. Treat a change between R1 and the replicate as a flagged event.

### #5 429 body is not logged, and the daily-limit test is a text heuristic - MINOR

- `attempt_event` stores `http_status` and the flag `http_429`, with no error text.
- `_daily_limit` raises `BudgetExhausted` when a 429 body contains "daily", "quota" or "credits" (`llm.py` ~lines 957-960). An ERN upstream rate-limit message containing "quota" would stop the arm as `daily_quota_429_or_run_cap`.
- That status, `stop_reason` and exit 3 are shared with the arm's own run cap (`Budget(est+10)`, "real call cap reached"), so the status note cannot tell them apart.
- The halt rule's "≥ 3 retry windows over ≥ 1 hour" has no code support, so nobody can tell from the logs whether a long 429 stretch was one window or many.

**Fix direction.** Log a truncated error body per failed attempt. Split the `stop_reason` values for provider daily limit and own run cap.

### #6 Pairing guard residuals and missing cost fields - MINOR

- r2 #1 is closed: `PAIR_KEYS = set, set_status, judge, pack_prompts_sha256`, plus `prompt` and `reasoning` unless `--allow-ablation`. It fails closed on `None`.
- The guard does not compare the qid set or `n`. A full-length ERN arm and a `--limit 3` NEM arm are both `success` with the same sha, and they pair silently on 3 rows. Manifests record neither `n` nor the limit or qids.
- Three R1 packs share the fresh_v2 family. `arm-R1.md` does not fix the three `--set-name` values. If both M packs get `fresh_v2_m`, the results folder and `run_id` collide. The sha guard still catches cross-pack pairing, but the folders mix packs.
- `std_cost(..., wall_s=None)` is always called without a value, and manifests carry no start or end time. Wall time per arm is a `STD-COST` item in `methods.md` and a brief standing rule, so the cost table will never show it.

**Fix direction.** Require equal qid sets (or `--allow-partial`). Pin the set names, for example `fresh_v2_s_A72`, `fresh_v2_m_A72`, `fresh_v2_m_A75`. Write `wall_s` and `n` into the manifest.

### #7 `probe --models`: no new correctness defect, but untested and poorly recorded - MINOR

- The change is small and correct.
  - `est = len(qids) × 2 × len(models)`.
  - `choices` is validated.
  - A re-run of NEM cells would re-spend, not hit a cache, because read is not read from disk.
- No test covers `models=("ERN",)`. The existing probe tests call it with the default.
- The ERN-only folder has no `models` or `git_sha` field. R3 evidence is split across two folders, one of them holding the failed ERN cells.
- There is no saved R3 result artifact under `checks/`. The outcome lives in `fix_plan.md` prose only.
- R4 "low" has no pinned level. The probe used `reasoning.max_tokens = 800`, and the E4 text says "low level only". Pin the budget before R4 spends anything.
- `--models ERN ERN` doubles the cells. This is trivial.

### #8 r2 #3 provider counter: closed, with one residual - NOTE

- `remote_used()` parses `free_model_daily_requests.used` and `check()` takes `max(local, remote)`. The test `test_remote_counter_raises_spent_and_can_refuse` covers the max rule. The preflight JSONs record `remote_used`, which gives the calibration trail.
- `remote_used()` fails open (None → warning → local ledger), and its response parsing is untested.
- Peer agents may share the key (several peer stores are mounted), which is exactly what this counter exists to catch.
- Consider recording `remote_used` at arm start and end in the manifest, and failing closed on a None reading for long arms.

## Q1 status: are the r2 findings closed in code and tests?

| r2 | Code | Tests | Verdict |
|---|---|---|---|
| #1 fail-closed pairing | Closed (`s14_summarize.py` lines 120-142) | Pack sha, missing field, ablation and ALL-gold-in-both are tested | Closed; residual in #6 |
| #2 non-success refused, exit 2/3/4 | Closed (`load_run` lines 45-52; `run_arm` exit codes) | Status refusal tested for three statuses; exit 2 and 3 tested; **exit 4 and three of four `stop_reason` values untested** | Closed for code; test gap in #1 |
| #3 provider counter, max rule | Closed (`s14_budget.remote_used` and `check`) | Max rule tested; `remote_used` parsing untested | Closed; see #8 |
| #4 probe cap | Closed (`PROBE_MAX_ATTEMPTS = 2`) | `test_probe_sends_four_requests_with_attempt_cap` | Closed |
| #5 resume estimate | Partly closed (estimate over remaining qids, metrics from whole file) | No resume test | Open; see #1 |
| #6 cost columns | Closed (`usable_calls`, disjoint 429, failed and discarded columns) | Tested | Closed |

I could not run `pytest`, so the executor's pass count is not reproduced.

## What I could not check

- **Tests.** `python3 -m pytest -q tests/test_s14_*.py` was not run. The shell tool was refused ("Ask mode … cannot run non read-only tools"), as it was in r2. I read the tests and the code instead. The risk is that a currently failing test would go unnoticed. The executor can run it and attach the output.
- **Git state.** I could not run `git status` or `git rev-parse`. I verified HEAD only through `.git/logs/HEAD`. I did not verify that the working tree is clean or compute hashes. A final `git status --porcelain --untracked-files=no` is needed before R1, because R1 refuses a dirty tree.
- **Live provider.** I made no OpenRouter call and read no live counter. The remote values I used are the ones saved in the preflight JSONs.
- **Held-out ids.** I did not open them. The only evidence is that the guard ran and the runs completed.
- **Ledger regeneration.** `findings-ledger.{md,json}` do not list the new smoke or probe runs. I did not check whether the ledger builder classifies them as diagnostic or excludes them.

## Ambiguities and questions

- **Debug8 gate:** is `smoke3` on the debug8 pack the gate, or was debug8 deferred by Dmitry?
  - If waived, #2 is NOTE.
  - If not waived, #2 stands and the rehearsal doubles as the resume test.
  - Dmitry or the executor should say which.
- **"2-4 calls" for R3:** requests or usable answers?
  - By usable answers: 5 against 4, an overrun of 1 (the connectivity check).
  - By HTTP requests: 9.
  - Dmitry should say which counts for approvals, since 429s do not consume provider quota.
- **Is the ERN halt rule "not triggered"?** I agree, because every 429 burst cleared within ~5 minutes and ERN answered. That reading uses "≥ 1 hour across ≥ 3 retry windows" as defined in `orchestration.md` section 4. No code records retry windows, so the decision is an operator judgement.

## Outside the inventory

- `checks/attempts-2026-11-30.jsonl` contains the row `S14-ERN-CONNECTIVITY-check` with no run folder or script. Its provenance is prose only (#3).
- `results/lme/A72/20261130_122147` and `…_123853` are fake debug8 runs under the real A72 folder, noted in r1 and r2. They remain a trap for any "newest A72 folder" tool, though the new runs name `20261101_103141` explicitly.

## What I checked and found clean

- The attempts ledger reconciles with `calls.jsonl`, `budget_day.json` and the preflight snapshots. Usable is 17 and `max(usable, attempts − 429) = 17`.
- 429 attempts appear as separate `real_call:false, ok:false, http_status:429, flags:["http_429"]` rows. They are excluded from `real_calls`, which is 6 in each manifest and `metrics.json`.
- ERN `served_model` is exactly the requested id on every row. The judge model is exactly `nvidia/nemotron-3-ultra-550b-a55b:free` on every judge call. No row has `reasoning_body_dropped`, `reasoning_fallback` or `cached: true`.
- R3 raw-usage numbers (NEM 127 on and 0 off; ERN 33 on and 0 off) match the `fix_plan.md` claims. The R3 rule (tokens > 0 → R4 for that model) is applied as written, so "R4 low applies to both" follows from it. This is mechanism evidence on one qid, not evidence of benefit.
- The calls and ledger show no fresh_v2 or held-out qid in the smoke or probe. The pack sha is identical across the NEM and ERN smokes.
- The manifest `git_sha` values agree with the commit order in `.git/logs/HEAD`: smoke ERN ran at `3a582ec` and smoke NEM at `5c9899d`.
- No double counting of events in the attempts ledger. The three-way agreement above is the evidence.
- I also checked that `real_calls` counts the usable read once even after 4 × 429 (question `a89d7624`, `real_calls: 2`).
- The paired-table guard refuses non-success statuses, `INVALID_MODEL`, fake runs, and mismatched `set`, `set_status`, `judge` or `pack_prompts_sha256`.

## Next steps for the executor

1. Run `python3 -m pytest -q tests/test_s14_*.py` and attach the output.
2. Confirm `git status --porcelain --untracked-files=no` is empty.
3. Start R1 for NEM on the three fresh_v2 packs. Use distinct `--set-name` values, one arm at a time, and commit between arms because the ledger files are tracked.
4. Before any ERN R1 arm, fix #1 (cap and resume) and run ERN debug8 with a forced `--limit` then `--resume`.
5. Then run ERN R1 in tmux, and the ERN replicate immediately after (SC-3).
6. Add the items from #3 to #7 (counter-lag wording, `models` and `n` and `wall_s` in manifests, R4 low pin) before the audit-experiment-results round.

**Verdict:** TRUSTWORTHY WITH CAVEATS. R1 for NEM may start now. R1 for ERN and the ERN replicate may start once #1 and #2 are closed.

**Blocking, in order of impact:**
1. ERN attempts cap counts 429s, and the `--resume` path is untested and unvalidated (#1).
2. The debug8 gate was not run (#2).

**Report path:** not written. I am in read-only Ask mode, so this message is the full report. Suggested path: `spec/stages/s14-closeout/audits/2026-11-30-audit-base-p0-r3.md`.
