sha256-of-body: b5e146f04dfbf293af1c61d79c618a49063fa80886eb937ed9efacf383db21d4

# audit-base audit - s14-closeout - 2026-11-30

Snapshot: commit not verifiable by me. The shell tool was refused in this session, so I read files only. `.git/HEAD` points to `cursor/s14-closeout-plan-9e75`, and the handoff says `e21bfee`. Runs read: `results/lme/S14-PACK-{A72-S__fresh_v2_s, A72-M__fresh_v2_m, A75-M__fresh_v2_m}` (method and `-oracle` folders, ts 20261130_1303xx to 1313xx), `results/lme/A72/20261130_122147` and `20261130_123853` (fake), and `checks/fake-smoke/`. Budget files read: `budget_day.json` (`day: 2026-11-28`, `count: 737`), `approvals.json` (`2026-11-30: 1000`).

Purpose: GATE P0, "may scored calls start?" | Decision it feeds: GATE P0, Phase 0 steps S1a-S1k, with A1-A3, A9 and A7/A8/A14 for the harness.

**Read-only constraint.** I executed nothing: no pytest, no git, no hashes, no counts. Every statement below comes from reading code, JSON and markdown. "326 passed" is the executor's claim, which I did not reproduce. I never opened or printed a held-out id.

## Verdict

**TRUSTWORTHY WITH CAVEATS.** The Phase 0 evidence is real and mostly sound, but GATE P0 cannot be passed as of this snapshot because of one small blocking defect: the R3 probe, as coded, makes 8 requests against an approved maximum of 4. After that one fix, the first scored calls (R3 and the smoke3/debug8 gates) may start. Two MAJOR items must be closed before R1, the first large arm (#2 and #3). Two more must be closed before any saturation claim (#4 and #5).

Zero scored calls so far is corroborated, not proven. `budget_day.json` is stale (2026-11-28, 737), so today reads as 0. There is no `checks/attempts-2026-11-30.jsonl`. There is no `S14-ERN-*`, `S14-NEM-*` or `S14-R3-probe` run folder. `cache/llm/s14/` is empty. The only folders dated today are the six pack-only folders and two `mode: fake, real_calls: 0` A72 debug8 folders. The only real-call evidence I could not check is OpenRouter's own counter.

On the rules:
- **A1-A3:** hold. The ledger, judge-rule tags, logging schema, historical fallback count and fake smoke all exist. The ledger is slightly stale (#11).
- **A9:** holds. The guard code is correct in both twin directions, and the report and frozen sha256 values exist.
- **A7:** holds statically in code and tests. The served-model naming for Ernie is unverified until R3, as the executor already notes.
- **A14:** the code paths are right on reading, but several refusals are untested and the 429 accounting is optimistic (#3, #9).
- **A8:** only partly holds. Oracle packs satisfy the contract. The recall curves lack the gold-in-final-pack measure (#4).

Blocking, in order of impact:
1. R3 probe as coded sends 8 requests; Dmitry approved 2-4, and the arm card and preflight say 4 (#1). Blocking for R3 only.

## Issues

### #1 R3 probe sends 8 requests, not the approved 4 - BLOCKING (for R3 only)

**What's wrong.** `scripts/s14_replay.py` `probe()` loops over `label in (NEM, ERN)`, then `reasoning in (False, True)`, then `qid in qids[:2]`. That is 2×2×2 = 8 reads, and `est = len(qids) * 4 = 8`. The CLI declares `--qids nargs=2, required=True`, so exactly 8 requests happen.

**Evidence.**
- `s14_replay.py` ~lines 337-352: `est = len(qids) * 4` and `for qid in qids[:2]:`. The docstring says "2 items -> 4 reads", which is wrong.
- `checks/arm-R3.md`: "4 requests ... preflight `--step R3 --estimate 4`".
- `fix_plan.md` §E: "R3 probe | 2 models × 2 settings | 4".
- `brief.md` standing rules: "Reasoning probe (2-4 calls) is approved."

**Why it matters.** Eight requests is double the explicit human approval. The quota cost is trivial, but it breaks an approval boundary on the first scored step. The preflight run by hand (estimate 4) would also disagree with the probe's internal check (estimate 8).

**How it arises.** The loop multiplies models × reasoning × qids, while the plan and card mean one probe call per (model, setting).

**Confidence.** High. It is plain control flow in the file I read.

**How to verify or refute.** Run `python3 scripts/s14_replay.py probe --fake --pack-run <any pack> --qids a b` and count `probe.json` rows. 8 rows confirms; 4 refutes me.

**Fix direction.** Probe one qid (`nargs=1`) so 2 models × 2 settings = 4 requests. Alternatively, record a Dmitry approval for 8 in `fix_plan.md` §D. Fix the docstring and the card either way. Also add a hard `Budget` cap of 4 or 8 on the probe run.

### #2 Discarded HTTP attempts that carried a body are not logged; the cost table cannot see silent retries - MAJOR

**What's wrong.** In `lme/llm.py` `_call`, three paths consume a real HTTP request and then `continue` without writing any `calls.jsonl` event:
- empty `choices`;
- empty or refusal text;
- the reader's "reasoning-only / length" retry.

Only transport errors and `APIStatusError` go through `_failed_attempt`. The final success row carries `attempts=N`, but the discarded responses' tokens, `finish_reason` and latency are lost.

**Evidence.**
- `llm.py` ~lines 805-853: these three `continue` branches have no `_failed_attempt` or event call.
- `scripts/s14_summarize.py` `std_cost` counts only `c.get("real_call")` rows. It labels the count `attempts`, so failed rows with `real_call=False` are excluded. `cap_hits` counts only `finish_reason == "length"` among the surviving real rows.
- `tests/test_s14_logging.py::test_per_call_max_attempts_bounds_retries` asserts only `budget.attempts <= 2`, not the logged events.
- `plan.md` §4 says calls.jsonl has "one per failed attempt with ok=false".

**Why it matters.** The brief names "silent retry" as a hole to close (A3, A4: tokens, `finish_reason`, cap hits, parse/fallback per arm). `fix_plan.md` §E assumes Ernie's reasoning-only/length retries (s12 follow-up) are a known behaviour. Those are exactly the attempts that vanish. Tokens/q, calls/q and cap hits will be understated, and the Pareto cost axis for Ernie will look cheaper than it was.

**How it arises.** The s14 logging was bolted onto the old `continue` branches, which were written before attempts were tracked per call.

**Confidence.** High on the code reading. Medium on how often it fires on Ernie.

**How to verify or refute.** In a test, monkeypatch `_create` to return a length-capped reasoning-only body once and then a good body. Check that `llm.attempt_events` has 2 rows. Currently I expect 1 row with `attempt: 2`.

**Fix direction.** Emit an `ok=false`, `real_call=false` (or a distinct `discarded` flag) event with usage, tokens and `finish_reason` for each discarded body. Make `std_cost` report failed attempts, discarded attempts and 429s as separate columns.

### #3 Budget accounting is optimistic about 429s and does not bound attempts inside an arm - MAJOR

**What's wrong.** Three linked gaps:
1. `s14_budget.spent_today` uses `max(usable, attempts − attempts_429)`, so every 429 is treated as free. OpenRouter documents the opposite: "Failed attempts count toward that daily cap" (pricing FAQ, rate-limit docs). The ledger's own docstring calls it an assumption.
2. The per-run `Budget(est + 10)` caps only usable responses (`before_call` checks `real_calls`). Retries, 429s and discarded bodies are not capped. With `max_attempts=10` and 65 s waits on `:free`, one arm can burn far more than its estimate. `s14_budget.check` runs only before the arm, not per question.
3. `BudgetExhausted` (a `RuntimeError`, raised on a real daily 429 or when the run cap is reached) is not caught by `run_arm`, which catches only `(LLMCallError, InvalidModel)`. The arm dies without `metrics.json` or `manifest.json`. The in-flight question's usable count, attempts and `calls.jsonl` events are lost. A rerun with `--resume` would report the day's spend slightly low.

**Evidence.**
- `lme/s14_budget.py` line ~62 (`max(usable, attempts - attempts_429)`) and the module docstring ("per-minute 429s are rejected before they cost quota").
- `lme/llm.py` ~lines 92-106 (`Budget`) and ~753-760 (`attempts_429` incremented, then `_daily_limit` raises `BudgetExhausted`).
- `s14_replay.py` ~lines 236-248, where only `LLMCallError` and `InvalidModel` are caught.
- `plan.md` §5 and `fix_plan.md` O6: the 100 reserve is the only buffer.
- OpenRouter docs: https://openrouter.ai/pricing ("Failed attempts count toward that daily cap"). `GET /api/v1/key` returns `free_model_daily_requests.used`, the authoritative counter.

**Why it matters.** The plan runs at 900/day with a 100 reserve, and A14 and the brief say never to cross the cap. If 429s count (my reading of the docs), a 429-heavy Ernie day (the halt rule itself expects rate limiting) can reach 1000 before the ledger says so. The server then answers daily-429 and the arm crashes uncleanly, with no paid fallback. Day-1 R3 is too small to hit this. R1 onward can.

**How it arises.** The formula was designed to avoid double counting while keeping a reserve. It encodes an unverified provider rule.

**Confidence.** High on points 2 and 3 (code). Medium on point 1, since the docs do not say explicitly that per-minute 429 rejections count; the FAQ sentence says "Failed attempts".

**How to verify or refute.** For point 1, `curl` `/api/v1/key` before and after a deliberate per-minute 429. This is a metadata call, not a completion; a scored run cannot supply it before R3. If `used` rises, I am right. For points 2 and 3, unit-test `run_arm` with a `FakeLLM` that raises `BudgetExhausted` on the second question and inspect the output dir.

**Fix direction.**
- Have `s14_preflight` and the in-arm check read `free_model_daily_requests.used` and take the maximum with the local number.
- Add an attempts cap per arm, for example ⌈3×est⌉.
- Re-check remaining day budget every N questions.
- Catch `BudgetExhausted` in `run_arm`, flush events and attempts, write `manifest.json` with `status: quota_stopped`, and exit with a resumable code.

### #4 Recall curves lack the third measure and the fresh_v2 curve (A8 not fully met) - MAJOR

**What's wrong.** `brief.md` A8 and `methods.md` S1 define the three measures as all-evidence, gold-in-final-pack and evidence-turn. `checks/recall-curves.md` delivers all-evidence, an unlisted any-evidence, and evidence-turn. It states that gold-in-final-pack was "Not computed here ... follows with S1h", and that the "fresh_v2 curve is added after the fresh_v2 packs exist". The packs now exist. Neither follow-up is on disk.

**Evidence.** `recall-curves.md` lines 5 and 8. `methods.md` line 123. `plan.md` S1f.

**Why it matters.** Finding 4 ("gold in top-50 but does not fit the final pack") rests on exactly the missing measure. The saturation table (A8) is built on these curves.

**Confidence.** High.

**How to verify or refute.** Grep `recall-curves.json` for a `final_pack` key. If it is absent for dev sets and fresh_v2, I am right.

**Fix direction.** This is 0-call work, so it need not delay R3 or R1. Compute it from the built packs' `gold_pack_status` (fresh_v2) and from saved dev runs or new 0-call dev packs. Close it before any S2 claim.

### #5 Oracle-pack token mismatch: disclosed, but understated and not wired into the analysis - MAJOR (before S2, not for P0)

**What's wrong.** The three oracle pack-summaries list rows whose oracle pack is more than 5% larger than the method pack:
- A72-S: 3 rows, max ratio 1.6212.
- A72-M: 6 rows, max 1.4149.
- A75-M: 6 rows, max 1.2063.

Together that is 15 of 105 oracle rows. I take "3 oracle packs" in the handoff to mean the 3 folders, which carry 3, 6 and 6 unmatched rows. `fix_plan.md` H describes only "On A72-S, three oracle packs", so the 12 M rows are missing from the caveat. Its explanation ("because the gold sessions alone exceed it") is not shown for every row. In `oracle_at_k`, the loop pads to `k` sessions even when the chosen sessions already exceed the target size, so some excess may be non-gold padding. Its direction claim is also unproven. Both "more tokens helps the oracle" and "longer context hurts it" are plausible. The caveat's "so a 'saturated' call is conservative" holds only if more tokens help.

Nothing downstream consumes `matched` or `token_ratio`. `lme/s14_stats.saturation_cell` and `s14_summarize` have no handling or sensitivity analysis for these rows.

**Evidence.**
- `pack-summary.json` in the three oracle folders.
- `lme/s14_packs.py` ~lines 161-165: `while pos < len(rest) and (len(chosen) < k or len(memory) < target * (1 - TOKEN_BAND))`. There is no upper stop.
- `grep matched|token_ratio` over `scripts/s14*.py lme/s14*.py` shows only builder code and one test that checks `matched == |ratio-1| <= 0.05`.
- `fix_plan.md` line 110.

**Honesty verdict.** Not hidden: the lists and per-row `token_ratio`/`matched` fields are in the artifacts, and the caveat is written down. It is not yet handled: the scope is understated, the stated cause is unverified, and no analysis step uses it. These unmatched rows are also probably the multi-session cases where retrieval fails, so they carry most of the saturation signal.

**What also holds.** I checked the oracle contract directly:
- Every non-`_abs` oracle row has `gold_pack_status: ALL`.
- The PARTIAL rows are all `_abs` rows (S line 33; M lines 5 and 29 in both M folders). `_abs` rows keep the method pack (`oracle_kind: method_pack`) by design, so those are not oracle failures.

**Confidence.** High on the facts. Medium on how much it distorts S2.

**How to verify or refute.** For each unmatched row, compare `n_gold_in_method_pack` and the character length of the gold sessions alone against the method pack length. If gold alone exceeds the target in all 15, the cause claim is right. The direction question stays open.

**Fix direction.**
- Add to `plan.md` §6 (as a pre-registered rule) that every S2 table is also reported excluding `matched == false` rows.
- Extend the caveat to the M packs.
- Optionally cap padding when gold alone is at or above the target.

### #6 R3 card promises `reasoning_effort` for Ernie; the code never sends it - MAJOR (design risk for R4)

**What's wrong.** `arm-R3.md` says "`reasoning_effort` for ERN". `lme/llm.py::_create` sends `reasoning: {enabled: true, max_tokens: N}` and states "Never send `reasoning_effort`". `probe()` passes `enable_reasoning=True` with `reasoning_max_tokens=800` to both models. `s14_context_limits.py` says effort is listed for Ernie, not for NEM-VL.

**Why it matters.** If Ernie rejects or ignores `max_tokens` buckets, the 400-retry path sets `reasoning_body_dropped=True`. The card then says such rows "do not count as on". R3 would conclude "reasoning not exercised", and R4 low would be skipped for the model most likely to benefit. This is a false negative caused by the probe design, not by Ernie.

**Confidence.** Medium. Whether Ernie accepts `max_tokens` is unknown until R3 runs.

**How to verify or refute.** Check OpenRouter's model metadata for ERN, or read the `supported_parameters` field printed by `checks/context-limits.md`.

**Fix direction.** Add an effort mode to `_create`, used only for models whose metadata lists it. Have the R3 ERN-on row use it, or amend the card to say the probe tests the `max_tokens` bucket only. Add `reasoning_chars` (whether `message.reasoning` is non-empty) to the probe row. Today, "reasoning present but not counted by the provider" and "no reasoning" look identical, because `reasoning_tokens` is `None` in both.

### #7 Plant 10 is vacuous, and two plan traceability claims are not implemented - MINOR (becomes MAJOR for S2)

**What's wrong.** All ten plants are caught by their test files. Control passes (`checks/plants/plants.md`). But plant 10 mutates `exclude_non_all_gold`, and no production code calls that function. `s14_summarize.summarise` computes `paired_vs_baseline` on all rows. The arm-R1 card says PARTIAL/ABSENT rows "are excluded from reader-gain tests (`exclude_non_all_gold`)". `std_acc` only counts `gold_pack_status` values per arm; it does not split accuracy by status, though the card lists an "ALL/PARTIAL/ABSENT split".

Separately, `plan.md` §9 says A2 is enforced by "`s14_stats` refuses cross-rule comparisons". `s14_stats.paired` takes plain dicts and has no judge-rule or set-status guard. The only A2 enforcement is the ledger's text.

**Why it matters.** "Caught" proves the helper is tested, not that gain tables are protected. For R1 (same pack, ERN vs NEM) this barely matters. For S2 and Phase 6 it does.

**Fix direction.** Wire the filter into `summarise` (or the S2 table builder). Make `paired` carry and check `judge_rule` and `set_status`. Add a test that goes through `summarise`.

### #8 Guard and label loopholes - MINOR

- `require_guard(set_name, ...)` excludes the set's own family from the ban list by prefix. `run_arm` calls `lg.require_guard(set_name, todo)` for any name starting with `fresh`. A run named `fresh_v1` therefore excludes the retired `fresh_v1` entry (BAN_NAMES contains it). Its qids are disjoint from the other bans, so I expect the guard to return without raising. `ARCHITECTURE.md` says the s13 runner refuses it.
- A `fresh_v2*` name is never checked as a subset of the frozen 70.
- `s14_build_ledger.infer_set_status` returns `"clean"` for any set name starting `fresh_v2`.
- `run_arm` defaults `--set-status clean`. The ledger recomputes status itself, but `manifest.json` and `predictions.jsonl` carry the CLI value.
- `test_require_guard_covers_every_fresh_name` checks only `fresh_x` with pool120 ids.

Verify by calling `lg.require_guard("fresh_v1", <fresh_v1 qids>)`. Fix by refusing retired names outright, requiring `set(qids) ⊆ FRESH_V2` for the `fresh_v2*` family, and making `--set-status` required. All of this is misuse-path only today.

### #9 Several refusals the handoff asked about are correct in code but untested through `run_arm` - MINOR

On reading, `s14_replay.py` does all of this:
- It refuses `LME_REPLAY=1` for real runs (~lines 181-183).
- It refuses a dirty tracked tree (~lines 184-185), using `git status --porcelain --untracked-files=no`.
- It refuses held-out ids always, including in fake mode (~lines 174-176).
- `main()` calls `enter_s14_mode()`, which refuses `LME_ALLOW_PAID` set to `1`, `true` or `yes`.
- `fallbacks=[]` is passed on the reader and the judge.
- A non-Ernie served model gives `INVALID_MODEL`, a `SystemExit(2)`, and an empty `predictions.jsonl` (`test_ern_row_served_by_another_model_is_invalid`).

The tests cover only `LME_REPLAY` (via `run_arm`), `INVALID_MODEL`, and `enter_s14_mode` directly. No test covers the dirty-tree gate, the held-out refusal, or the `require_guard` call inside `run_arm`. `probe()` has none of the leak-guard, held-out or replay checks. Add small tests, and put `require_guard` and the held-out check in `probe`.

Two behaviours to be aware of:
- The served-model test is `startswith(ERN_STEM)`, so it cannot tell the free variant from a paid variant with the same stem. Paid is blocked elsewhere (the `:free` filter), so this is a NOTE.
- `used = getattr(response, "model", None) or model` makes the check vacuous if the provider omits `model`. R3 should log the raw `model` field.

### #10 Soft-cap wording differs across plan, code and architecture - MINOR

With no approvals entry, `check` sets `cap = 750` and `limit = 650`, so planning above 650 is refused (message "limit 650 (cap 750 − reserve 100)"). The "needs approvals.json" message appears only above 750. `plan.md` §5.2 and the test docstring say approval is needed "above 750"; `ARCHITECTURE.md` says "above 650". The handoff said 750. The code errs conservative and is harmless today, because `approvals.json` has `2026-11-30: 1000` (limit 900, consistent with "plan ≤ 900"). No test covers the 651-750 band. State one number in all three documents.

### #11 Ledger and manifest hygiene - MINOR

- `findings-ledger.json` includes both fake `results/lme/A72/20261130_*` folders. It has no `pack-only` mode and no `S14-PACK` rows, so it was generated before the six pack folders (13:03-13:13 UTC). Pack folders carry no accuracy, so no accuracy table is affected. Regenerate it after the last pack build so the "every run" claim in A1 holds.
- `s14_replay.py` manifests have no `git_sha`, config or data hash, `pack prompts_sha256`, `real_calls_by_role` or `cache_hits`. `pack_run` is stored as an absolute path. `fix_plan.md` O8 promised that "manifest records `cache_hits` and fails the arm if a real arm has `cache_hits > 0` with `real_calls = 0`". It is not implemented (grep finds no `cache_hits` in the script). The underlying risk is controlled elsewhere: `LME_REPLAY=1` is refused, and replicates use their own cache namespace. Record the sha so runs are reproducible.
- The JSON ledger marks a run `VALID` even when `manifest.status` is `INVALID_MODEL` or `infra_error`. The markdown table filters `status in (None, "success")` (line ~540), so the table is safe. A consumer of the JSON must filter too.

### #12 Pre-registration and estimate ambiguities to resolve before R1 - MINOR

- `plan.md` §6 states the F3 falsifier as "n = 35 → net ≤ 2" on all S rows. `arm-R1.md` says the comparison is "ERN vs NEM paired on ALL-gold rows". On the S pack that is 29 rows (floor 2.4, same integer threshold). On A72-M it is 23 rows (floor 1.9 vs 2.87 at n=35), so the thresholds differ. Rules cannot be loosened after the first scored call; fix the denominator now.
- The R1 card prices 105 rows per reader (three packs). `fix_plan.md` §E prices 70. The difference is about +100 requests, inside the plan margin.

### #13 Gaps against the plan's Phase 0 list and the orchestration - MINOR / NOTE

- **No packs for the smoke3/debug8 gates.** Only fresh_v2 packs exist. The R3 card says "packs from the saved debug8 A72 run", which exists, so R3 can avoid fresh_v2. Build smoke3/debug8 packs under a non-`fresh*` set name before the gates, so the gates never read fresh_v2 outputs (brief: fresh-v2 not used to design anything).
- **The R2 inputs from S1h** (A72-M/A75-M packs for `m_union61`, hard30 oracle) are deliberately not built. `fix_plan.md` H records the decision to reuse the saved union61 packs (reproduction verified) and to locate or rebuild the hard30 oracle run at R2 time.
- **`audits/<date>-planted-bug-test.md` does not exist.** `orchestration.md` §6 and `spec.mdc` expect a planted-bug test of the auditors before trusting them. The plants that exist test code, not auditors. Treat this audit with that caveat.
- **No `checks/status-2026-11-30.md`, no `preflight-*.json`, and no `approvals` approval line for 12-01..12-06** (§D line says through 12-06, but `approvals.json` has only 11-30). Fine for now.
- **Dmitry's 10-item spot check of the judge packet is still open** (`fix_plan.md` H). V11 was 48/50. Both disagreements are judge `incorrect` vs rater `correct`, with 0/25 on judge-correct items. One of the two (`80ec1f4f_abs`, "Answer 0 matches gold's 0") conflicts with the rater's own abstention rule, so it is a rater inconsistency rather than a judge error. The rater is an LLM that was handed the judge's rules, so agreement is partly built in.

## What I could not check

- **Test suite and git state.** I could not run pytest, `git log`, `git status`, or hash anything. The 326/1 pass count, the commit sha, and the sha256 values in `fresh-v2-selection.json` are unverified. A `test_files_match_recorded_sha_and_selection_reproduces` test exists and should catch drift. Fix: run `python3 -m pytest -q tests` and `sha256sum` on the four fresh_v2 files.
- **Held-out hygiene.** I did not run `scripts/s10_heldout_grep.py` and did not open held-out ids. The guard report says 0/0 overlap; I verified the guard logic, not the data.
- **Data files.** `data/bench/m_fresh_v2.json` is not visible to my tools (not committed or ignored). I trust the pack folders and the byte-identical reproduction on union61 saved runs. The M fresh_v2 packs themselves were reproduced only through the union61 reproduction, not on the m_fresh_v2 history file. The plan's "run twice, outputs identical" check for that file is not evidenced.
- **Provider facts.** Ernie's served-model string, its `reasoning` parameter behaviour, and whether per-minute 429s cost quota are all unknown until R3 or a `/key` read.
- **Other modules.** I read `lme/s14_extract.py`, `s14_query.py`, `s14_agent.py`, `s14_chain` and the truncation, d2, and report scripts only through the plant results, not in depth. They are not exercised by any scored arm before Phase 2/3.
- **Judge-rule tags.** The 53 runs tagged via `git_sha_lacks_rule_commit_dirty_tree` rely on a heuristic I did not re-derive.

## Ambiguities and questions

- **Is the probe meant to be 4 or 8 requests?** If "2-4 calls" means up to 4 total, #1 is blocking until fixed. If Dmitry accepts 8, record it in `fix_plan.md` §D and #1 drops to NOTE. Dmitry/executor decides.
- **Do per-minute 429s count against the daily cap?** If yes, #3 point 1 is a real overspend risk (MAJOR); if no, it is a documentation fix. A `/api/v1/key` read before and after settles it.
- **Is "oracle-heavier favours the oracle" the intended reading?** If longer context hurts the reader, the unmatched rows bias toward declaring saturation, the opposite of the caveat. The fix_plan wording is silent. Executor decides, with a sensitivity table.

## Outside the inventory

- `results/lme/A72/20261130_122147` and `20261130_123853`: fake debug8 runs, `real_calls: 0`, committed under the real A72 arch folder. The ledger classes them `EXCLUDED_NO_REAL_CALLS`, but any tool that takes the newest `A72` folder would pick a fake one. Pins and the ledger are fine. Consider a `fake` or scratch location.
- `checks/fake-smoke/` (3 predictions, 6 calls rows, `mode: fake`) uses the fresh_v2_s pack with `FakeLLM`. It exposes no fresh_v2 model outputs.
- `analysis/judge_validity/checks/s14-v11/*` and `artifacts/judge-packet-v11.*`: read; the packet mixes dev sets and includes fresh_v1/fresh40 runs. Not a leak (all dev sets).
- `scripts/s14_build_m_fresh_v2.py` is not named in the plan §3 layout, but is a builder script.

## What I checked and found clean

- **Leak guard.** Disjointness and twin logic are correct in both directions, held-out is computed inside the guard, and `test_s14_fresh_v2.py` covers sizes, the S/M split, twins and the self-ban. fresh_v2 has 70 unique base ids, 5 `_abs`, and 35 S + 35 M.
- **Set overlap.** `sets/smoke3.json` and `sets/debug8.json` ids are disjoint from `fresh_v2_qids.json` (checked by eye on the 70 ids).
- **Pack builders.** `NoLLM.chat` always raises, pipelines contain no broad `except`, and a test shows a writer-requiring arch aborts. All non-`_abs` oracle rows have gold status `ALL` on all three packs.
- **calls.jsonl schema.** `CallLog` matches `plan.md` §4 field for field and forbids extras. `reasoning_tokens` is `None`, not 0, when the provider omits it (`_usage_fields`, `FakeLLM`, the cache round trip, plant 5). The fake-smoke rows show `reasoning_tokens: null`. `reasoning_requested` also emits `omitted`, which the plan does not list.
- **Budget arithmetic.** The reserve, approvals and hard-cap arithmetic is correct and tested for the 850/1000 and 700/no-approval cases. `approvals.json` has `2026-11-30: 1000`, so the limit is 900.
- **Paid and fallback handling.** `enter_s14_mode` and the client refuse paid flags consistently, and Ernie arms use `fallbacks: []`.
- **Plan vs disk.** Every script and module in the plan §3 layout and §8 test list exists, except the Tier-3 chain files. Arm cards R1 and R3 exist.
- **V11 and V5.** The V11 sample is balanced (25/25) and its rater prompt is blind. V5 honestly reports "not recoverable" and the 14/61 mismatch.

**Verdict:** TRUSTWORTHY WITH CAVEATS. GATE P0 may not be passed until #1 is fixed; once #1 is fixed, the first scored calls (R3 and the smoke3/debug8 gates) may start. #2 and #3 must close before R1. #4 and #5 must close before any saturation claim.

**Blocking, in order of impact:**
1. R3 probe sends 8 requests against an approved 2-4 (#1), blocking for R3 only.

**Report path:** `spec/stages/s14-closeout/audits/2026-11-30-audit-base-p0-r1.md`