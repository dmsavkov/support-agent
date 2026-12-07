sha256-of-body: 9b2e920f2e13d88bda37570f37e58d513b014e29add5c2dcaa06cc239421a8e6

# audit-base audit - s14-closeout - 2026-12-01

Snapshot: commit `92631049abc7df27a31eb97fd3d17dad4cde0909` (branch `cursor/s14-closeout-plan-9e75`, from `.git/refs`). Working-tree cleanliness was not verified.

Runs and artifacts read:
- Noise packs, each with its `prompts_sha256` from its manifest:
  - S noise30k `…093934`: `84ac7057…`
  - S noise100k `…093945`: `17342d95…`
  - M noise30k `…093930`: `54f1fdff…`
  - M noise100k `…093941`: `0c5b4d42…`
- Oracle packs: `S14-PACK-A72-S__fresh_v2_s-oracle/20261130_130346` (`d7ff1eca…`) and `…M__fresh_v2_m-oracle/20261130_131244` (`a0b83771…`). Both hashes equal the `pack_prompts_sha256` stored in the S2 NEM and ERN manifests.
- Also read: `hard30-oracle/…094423`, `A72-M__union61/…094458`, `A75-M__union61/…094519`.
- S2 runs: `S14-{ERN,NEM}-CUR__fresh_v2_{s,m}_A72_oracle__rep1`.

Purpose: mechanics audit of the 0-call pack paths that scored arms depend on. Decision it feeds: may the S3 arms (noise30k and noise100k, NEM and ERN, 40 fresh_v2 rows) run on the packs built today?

**Tooling limit.** This session had no shell (ask mode). I could not run Python, `sha256sum`, `git status` or the builder. I recomputed numbers with file reads and regex counts, and I took byte sizes from the read tool's size errors. Section "What I could not check" lists the consequences.

## Verdict

**NOT TRUSTWORTHY** as a set. The S3 arms may not all run on today's packs, because the S noise100k pack cannot be read back by `s14_replay.py`.

The pack construction logic holds: gold is kept, distractors are non-gold and rank-ordered, and the guards are clean. The oracle prefix matches the S2 oracle packs on every row I checked. Window fit is not a problem. The defects are in the plumbing around the packs:
- **Loader (blocker).** The prompt loader drops one S noise100k row.
- **Timeouts.** The first ~100k-token reads would use the 120 s timeout and 10-attempt retry default.
- **Analysis.** No S3 analysis path or frozen rule exists yet.

**Go / no-go per pack**

| Pack | Decision |
|---|---|
| S noise30k, M noise30k, M noise100k | Go after fixes #2 and #3 and a 1-row smoke per reader (the #4 identity check is advised). The loader returns all 20 qids for each. |
| S noise100k | No-go until fix #1 is applied. |

Blocking, in order of impact:
1. `load_memories` drops qid `6d550036` from the S noise100k pack (#1).

## Issues

### #1 S noise100k: `load_memories` loses `6d550036` (spurious `##` headers inside the memory) - BLOCKER

**What's wrong.**
- `analysis/s10/prompts_extract.py` splits `prompts.md` on any line matching `^## (\S+)\s*$`.
- A pack that contains most or all of a haystack will contain distractor text with one-word markdown headings.
- In the S noise100k pack, qid `6d550036` has eight such lines (`## Introduction` and `## Relevance`, four times each) inside its `<memory>`.
- The section for `6d550036` is cut before its `</memory>`, so `extract_memory` returns `None`. The row has no memory.
- In `s14_replay.run_arm`, a row with no memory logs `MISSING memory`, sets `status="missing_context"` and `continue`s.
- The arm still spends requests on the other 19 rows. It then writes `metrics.json` with n=19 and exits with code 4. `s14_summarize` refuses non-`success` runs unless `--allow-partial`.

**Evidence.**
- `^## \S+\s*$` counts in `prompts.md`:

| Pack | Matches | Expected |
|---|---|---|
| S noise100k | 28 | 20 |
| S noise30k | 20 | 20 |
| M noise30k | 20 | 20 |
| M noise100k | 20 | 20 |
| S oracle | 35 | 35 |
| M oracle | 35 | 35 |
| hard30-oracle | 30 | 30 |
| A72 union61 | 61 | 61 |
| A75 union61 | 62 | 61 |

- Line listing for the S noise100k file: `42456:## 6d550036`, then `45157:## Introduction`, `45162:## Relevance`, `45191`, `45196`, `45223`, `45228`, `45251`, `45256`, then `47420:## 8c18457d`.
- The regexes are `_SECTION = ^## (?P<qid>\S+)\s*$` and `_MEMORY = <memory>\n(.*?)\n</memory>`, so the closing tag must sit in the same section as the opening tag.
- `</?memory>` line counts are 41 in each of the four noise packs (1 system-prompt mention + 20 + 20). So the closing tags are intact; only the splitter is wrong.
- The same artifact is already known: the A75-M union61 pack has `71289:## Origins` inside `5d3d2817`. `s13 fix_plan.md` lines 85, 100 and 106 record "parser artifact … Parser not changed". That is why s13 A75 ran with n=60.
- `5d3d2817` is gold-ABSENT, so skipping it was safe in s13. `6d550036` is a multi-session row. In `pack-summary.json` the noise packs are ALL-gold 20/20, so this row is part of the evidence.

**Why it matters.**
- The S100k point would be n=19 or a failed arm, and about 38 requests would be spent on a run the summariser refuses.
- The oracle-to-100k pairing on S would lose a multi-session row.
- R2 on A75-M union61 will also run with n=60.
- Severity is BLOCKER for the S noise100k arms. This is not a retrieval or pack defect: the pack text itself is fine.

**How it arises.** The pack file uses `## <qid>` as a delimiter, which can also occur in session text. A 100k-token S pack is mostly the whole haystack of ShareGPT and UltraChat text, so one-word headings are likely.

**Confidence.** High. I read the lines and the regexes, and the count discrepancy is exact.

**How to verify or refute.**
- Run `python -c "from analysis.s10.prompts_extract import load_memories; …"` on each noise pack folder and compare `set(load_memories(d))` with the `question_id`s in `predictions.jsonl`.
- Expected: the S noise100k result is missing `6d550036`, and the other three packs are complete. If `6d550036` is present, I am wrong.

**Fix direction.**
- In `s14_replay.run_arm`, split the file only at headers whose qid is in `preds`. Use a regex built from `re.escape`d qids, or add a `qids=` argument to `split_prompt_sections`. Then `## Introduction` stays inside the memory.
- This does not change `prompts.md`, so `pack_prompts_sha256` and the pack folder stay as they are. Commit the fix first, because replay refuses a dirty tracked tree.
- Add two guards:
  - A test that `load_memories(pack)` returns every qid for all four noise packs and for A75 union61.
  - A builder assertion after `write_pack_run` that `load_memories(out)[qid] == memory_text` for every row.
- Do not rebuild the packs unless you accept new shas.

### #2 Long-context reads would use the 120 s timeout and 10 attempts; no real read above ~20k tokens has been tried - MAJOR

**What's wrong.**
- `run_arm` calls `llm.chat(...)` with no `timeout_s` or `max_attempts`.
- The client default is `timeout=120.0` (`lme/llm.py:439`) and free models get `attempts = 10` (`lme/llm.py:729`).
- Plan §5.6 and `fix_plan.md` O7 say long roles use 600 s and 3 attempts, but only for the X5, G1b and C1 arms. The S3 path was never wired.
- The largest scored reads so far are ~14–20k tokens (S oracle `tokens_in` 9.8k–19.9k).
- The S3 reads will be about 43k and about 105k NEM tokens (estimate in #5).
- With `fallbacks=[]`, a timeout becomes 10 counted HTTP attempts of 120 s each, about 20 minutes on a dead primary.
- That conflicts with the trap "do not sit on a dead primary for many minutes".
- The arm's own cap is `ATTEMPTS_CAP_FACTOR × est = 1.5 × 40 = 60` non-429 attempts. One stuck 100k row can use 10 of them.

**Evidence.** `scripts/s14_replay.py` lines 275-287 (no timeout arguments); `lme/llm.py:439`, `:729-731`; `fix_plan.md` O7 and O13 ("long calls (100k tokens) dominate").

**Why it matters.** This is a quota and day-plan risk, not a correctness risk. At ~320 requests for all S3 arms, a few retry storms are a large share of the day.

**Confidence.** High on the code. Medium on whether 100k reads will time out; no 100k read has ever been issued on these routes.

**How to verify or refute.** Issue 1 row per reader at noise100k as a smoke and read `latency_ms` in `calls.jsonl`. If latency is well under 120 s the wiring is optional; I still recommend setting it.

**Fix direction.** Pass `timeout_s=600, max_attempts=3` (as plan §5.6 says) for `role="read"` when the pack's memory is above a size threshold, or for the S3 arms as a whole. Run `--limit 1` smokes (1 qid per reader on noise100k). That is part of the "first real smoke of each new code path" gate in `orchestration.md` §8.

### #3 The S3 comparison cannot be computed by the existing tools, and the S3 rule is not frozen - MAJOR

**What's wrong.**
- `s14_summarize.py --baseline` requires `set`, `set_status`, `judge`, `pack_prompts_sha256` and `qids_sha256` to be equal (`PAIR_KEYS`, line 120). `--allow-ablation` relaxes only `prompt` and `reasoning`.
- The S2 oracle run (35 rows, oracle pack sha) and a noise run (20 rows, another pack sha) differ on all of those keys. So the paired oracle-to-noise table cannot be produced; the tool refuses.
- There is no `scripts/s14_s3_report.py`, and `checks/` has no `arm-S3.md`. Plan §7 says the arm card comes before the smoke and carries the copied rule.
- The only rule text is `methods.md` S3: "slope from oracle to +100k ≤ noise floor → length does not hurt this reader". It is silent on:
  - net sign;
  - the one-sided test;
  - pooling S and M;
  - the `_abs` row.
- Plan §6 tightened S2 to "exact 90% upper bound ≤ floor(n)", but S3 never got that treatment.
- At n=40 and floor 3.28, "net ≤ 3" labels length harmless even for 3 losses and 0 gains (sign-test p=0.25, discordant n=3).
- With about 6 or more discordant pairs, the upper90 bound exceeds 3.28. In the S2-ERN report, 3 wins and 3 losses on n=29 gave upper90 +3.59 against floor 2.38. So "length does not hurt" can only be read as "no harm detected, underpowered".
- Plan §6 says a rule cannot be loosened after the first scored call, so this must be frozen first.

**Evidence.** `scripts/s14_summarize.py:120-134`; `lme/s14_stats.py` (`floor_n`, `paired`, `upper_bound_p`, `saturation_cell`); `methods.md` S3; `plan.md` §6; `Glob scripts/s14_*` (no S3 report); `checks/arm-*.md` (only R1, R2, R3, S2).

**Is the planned rule computable from what the packs give?**
- Yes, in principle. Each noise row pairs with the S2 oracle row of the same qid. Per reader you get net, W/L and the exact sign test on 40 rows (39 if the `_abs` row is split out; see #6), plus the 30k midpoint.
- It needs a dedicated report script that:
  - subsets S2 rows to the 40 qids;
  - checks per-qid prefix identity (see #4);
  - computes the upper90 bound.

**Fix direction.** Write `checks/arm-S3.md` before the smoke with a frozen rule. Suggested wording: report net, W/L, two-sided exact p, and upper90 of (oracle − 100k). Label "length does not hurt" only if both net ≤ floor(40) and upper90 ≤ floor(40) (or a stated margin). Otherwise label "no harm detected, underpowered". Use the same function as S2 (`saturation_cell`-style). The per-setting cells (n=20, floor 1.64) are descriptive only.

### #4 Oracle-part identity with the S2 oracle packs holds on every row I checked, but is not proven for all 40, and S2 NEM-M is not finalized - MINOR

**What's wrong.** Reusing the S2 oracle point is valid only if each noise row's first block equals the S2 oracle memory for that qid.

**Evidence for.**
- The code path is shared. `noise_pack` calls `oracle_at_k` and renders the same ordered ids with the same `scores`; the ids are remapped with `inv`.
- Row-level checks (ids and relative line offsets in `prompts.md`):
  - S `0bc8ad93`: oracle `s008, s011, s022, s028, s015` at lines 598, 700, 821, 933, 998 (deltas 102, 121, 112, 65). Noise30k has the same ids at lines 16, 118, 239, 351, 416 (same deltas).
  - S `184da446` and `21436231`: the same ids appear in the same order.
  - S `91b15a6e`: the oracle ids (`s014, s028, s023, s018, s017`) are the first five of the noise30k row, and the added 12 sessions follow `ranked_session_ids` positions 6-17 exactly. Added chars are 120,946 against 120,000 requested.
  - S `6d550036` (noise100k): gold first (`answer_ec904b3c_1,4,3,2`), then the ranked order with gold skipped, 47 distinct remapped ids (`s000`..`s046`), no duplicates.
  - M `gpt4_70e84552_abs`: see #6.
- All 20 qids of each noise list are in the matching S2 oracle `predictions.jsonl` (20/20 on each of the S and M packs).
- `noise40_s` ∪ `noise40_m` equals `fresh_v2_noise40.json` (40 ids, S and M disjoint).

**Residual risks.**
- I could not byte-compare. I checked ids and line offsets only for a handful of rows, and for 5 of the 35 non-`_abs` rows.
- Haystacks can repeat an original session id. `91b15a6e` has `sharegpt_fgnzLtE_0` twice. `noise_pack` builds `inv` as orig→remapped with last-wins, so if a duplicated id ever lands in the oracle part, the prefix could render another copy (different `sNNN` and possibly a different date header). It was not triggered for `91b15a6e` (not in the oracle ids).
- The S2 NEM-M A72 oracle run folder `…094300` is not finalized:
  - `manifest.json` says `status: running`;
  - there is no `metrics.json`;
  - `checkpoint.json` lists 32 completed qids with `next_qid=gpt4_70e84552_abs`;
  - `predictions.jsonl` has 35 rows, and `attempts-2026-12-01.jsonl` shows the last three qids at 09:47:30-09:47:45.
- This looks like a snapshot or finalization lag. Until `metrics.json` shows `status: success` and `n=35`, treat the NEM-M oracle point as unavailable. The three affected noise40_m rows are `gpt4_70e84552_abs`, `gpt4_76048e76` and `gpt4_7fce9456`.

**Why it matters.** If identity fails on any row, that row's oracle point must be re-run, which costs requests. The NEM-M oracle correctness on the 20 subset rows is 9/20 (S 12/20; ERN S 16/20, ERN M 17/20).

**How to verify or refute.** A 0-call script that, for each of the 40 qids and each of the 4 noise packs, loads the S2 oracle memory and the noise memory (with the fixed loader from #1) and asserts `noise.startswith(oracle)`. It also asserts that the remapped session ids in `reader_context_ids_remapped` are all distinct.

### #5 Realised length: the `4 chars per token` assumption is about 10-14% high; both new packs fit both windows comfortably - MINOR

**Evidence.**
- Method packs, same templates, and the R1 `tok in/q` from `summary_{s,m}_A72.md`:

| Pack | Bytes per qid | Reader | tokens in per qid | chars per token |
|---|---|---|---|---|
| S | 2,349,261/35 = 67,122 | NEM | 14,989.8 | 4.478 |
| S | 67,122 | ERN | 14,419.8 | 4.655 |
| M | 2,235,156/35 = 63,862 | NEM | 14,324.0 | 4.458 |
| M | 63,862 | ERN | 13,758.9 | 4.642 |

- The NEM ratio is ≈4.5 and the ERN ratio ≈4.65 (token counts include ~300 tokens of system and instruction text, so the true ratios are slightly higher).
- `prompts.md` sizes (bytes per qid, 20 qids per noise pack):

| Pack | Bytes per qid |
|---|---|
| S noise30k | 193,061 |
| S noise100k | 472,754 |
| M noise30k | 194,703 |
| M noise100k | 474,688 |
| S oracle (35 qids) | 68,609 |
| M oracle (35 qids) | 66,233 |

- Estimated realised added tokens: about +28-29k at "30k" and about +88-92k at "100k" for NEM, and about 2-4% less for ERN.
- Estimated total reader context: about 43k and 105k NEM tokens (about 41.5k and 101.5k for ERN).
- `added_chars` per row, from regex counts:
  - noise30k: every row between 120,000 and 140,000.
  - noise100k: every row between 400,000 and 420,000, except `6d550036`.
- Window fit: the largest realistic prompt is under ~125k tokens (an oracle of ≤20k tokens + 400k chars + one session of overshoot). `checks/context-limits.md` gives usable input of 896,800 (NEM) and 918,400 (ERN), after the 10% margin and the 2,000 + 1,200 reserve. That is about 14% of usable, so it fits with a large margin.
- `6d550036` at noise100k: added 388,868 chars against 400,000 requested (97.2%, about −2.5k NEM tokens). The pack is already the whole 47-session haystack, so the shortfall adds no distortion to the curve. Only that row carries `exhausted: true`.

**Why it matters.** The x-axis nominal labels "30k" and "100k" overstate tokens by about 10%, and a ShareGPT code distractor may have a different chars-per-token ratio than the oracle sessions. Plots should use the measured `tokens_in` per call, not the labels.

**Fix direction.** Record the realised `tokens_in` per row in the S3 report and use it for the curve. Do not change the packs.

### #6 `_abs` row and field hygiene in noise rows - MINOR

**What's wrong.**
- The only `_abs` row among the 40 is M `gpt4_70e84552_abs`. The code keeps the method pack as its oracle (`oracle_kind: "method_pack"`) and adds noise to it, as `ARCHITECTURE.md` line 23 says.
- So gold is not "fixed first" for this row, and its oracle point in S2 is the same method-pack read.
- Evidence from the row: `evidence_ids` are `answer_b3070ec4_abs_1/_2`; `method_pack_ids` begin with exactly those two; `gold_pack_status: "ALL"`; `added_chars: 406798`, not exhausted.
- `n_gold_in_method_pack` is hard-coded to 0 for `_abs` rows (`lme/s14_packs.py` lines 139-148), which is wrong here: the method pack does hold both abs-evidence sessions.
- Noise rows inherit the oracle's `token_ratio` and `matched` (via `**base`). The `6d550036` noise row shows `token_ratio: 1.6212`, `matched: false` and `exhausted: true`, which can be misread as describing the noise pack.
- 8 of the 40 rows have an oracle part larger than the method pack by more than 5%: S `4adc0475`, `6d550036` and `gpt4_d6585ce8`; M `0f05491a`, `5c40ec5b`, `bc149d6b`, `d682f1a2` and `eac54add`. They are listed in the `unmatched_or_exhausted` lists of the S2 pack summaries.

**What the S3 comparison for this row is, as the code implements it.** It reads "method pack → +30k → +100k", and its correctness comes from the `_abs` rule judge. The plan and methods do not state this.

**Fix direction.** State it in `arm-S3.md`: n=39 gold-fixed rows plus 1 `_abs` row; report the primary test on 39 and a sensitivity on 40. Rename or move the inherited fields (for example `oracle_token_ratio`) and compute `n_gold_in_method_pack` for `_abs` rows. This is cosmetic for S3, but a downstream reader of the noise rows could be misled.

### #7 S noise100k is close to the whole haystack, and distractors beyond the pool of 50 are not rank-ordered - MINOR

**Evidence.**
- S haystacks have about 47-50 sessions. `6d550036` has 47 and `oracle_pack_ids` lists all 47. For `91b15a6e`, 49 sessions are in the history and 17 in the noise30k pack.
- Three rows in the S noise100k file have ≥50 sessions in the final context (regex over `reader_context_ids_remapped`). The pool is 50, so any session beyond the ranked list comes from `unranked`, in haystack order, not retrieval rank (`lme/s14_packs.py` lines 190-196).
- No row in M noise100k reaches 46 sessions, so M stays rank-ordered.
- Plan §2 says "seeded, by descending retrieval rank". The code uses rank and has no seed. It is fully deterministic, so the seed wording is just stale.

**Why it matters for interpretation.**
- The S100k point is essentially "read the whole haystack with no retrieval", whereas the M100k point is "top ~40 of the 50 ranked sessions".
- Pooling S and M into one slope mixes two different manipulations.
- Gold stays first and the hardest distractors come right after it. Length effects found here may understate harm from realistic retrieval where gold can sit in the middle.

**Fix direction.** State this in `arm-S3.md`. Report S and M cells separately as descriptive, and say "gold-first placement" in any claim. No pack change needed.

### #8 Confounds for the oracle-to-noise slope - NOTE

- **Different run sessions.**
  - ERN oracle S and M: 2026-11-30 (git `c7e3b6f` for S).
  - NEM oracle S: 12-01 at git `31afaec`.
  - NEM oracle M: 12-01 at git `21af171`.
  - Noise arms: 12-01 or 12-02 at HEAD `9263104`.
- Judge is Ultra free on temperature 0 in every run, but it is a different calendar day and a different set of calls. The s13 run-to-run noise is 1-2 rows on 40, close to the floor of 3.28. So a 2-3 row oracle-minus-noise net can be run-to-run noise.
- **Missing controls.** A same-day oracle replicate on the 40 rows costs about 80 requests per reader (see `methods.md` R2: "rerun NEM CUR once on the same packs as noise control"). A cheaper control is re-judging the stored oracle answers (`reader_raw` is kept) in the same session as the noise answers, which needs judge calls only.
- **The 30k point as a dose-response check.** If 30k is not between the oracle and the 100k point, the slope claim is weaker.
- **Distractor hardness.** The first distractors added are the top-ranked non-gold sessions (hard negatives); later ones are easy. The 30k pack therefore contains the hardest noise.
- **Ceiling.** ERN is at 33/40 on the oracle rows; NEM is at 21/40, so a loss of up to 21 rows is possible for NEM and 33 for ERN.

### #9 Tests and docs - MINOR

- `tests/test_s14_packs.py` is skipped when `data/longmemeval_s_cleaned.json` or the saved A72 run is missing. It covers neither the loader round-trip, nor `exhausted`, nor an `_abs` noise path (it uses the first non-`_abs` row of 3), nor determinism by rebuild, nor duplicate original ids.
- `plan.md` §2 still says "seeded" for noise packs, and `ARCHITECTURE.md` line 23 says "to +30k / +100k tokens (~4 chars per token)". Update both after #5.
- The reproduction test (`checks/pack-reproduction.json`) covers method-mode builds on 10 qids per arch. It does not cover oracle or noise modes.

## What I could not check

- **History files.** `data/bench/m_fresh_v2.json`, `m_union61.json`, `m_hard30.json` and `data/longmemeval_s_cleaned.json` are not in this checkout (gitignored, none found under `/agent`). So I could not verify the pack qids against them.
  - What I did instead: the pack qids equal the stored set files. The 61 qids of both union61 packs match `sets/m_union61.json`, and the 30 qids of `hard30-oracle` match `sets/lme-hard30.json`, which has the same 30 ids as `sets/m_hard30.json`. The builds succeeded, which implies the qids exist in the history files.
  - Risk: a history file could differ from the one used at build time. To check, hash each `data/bench` file against the manifest of the build session, or rebuild one pack and compare the sha.
- **Byte-level prefix identity** for all 40 rows (see #4), the remaining row-level gold-first checks (checked on the rows named in #4 and #6, the rest rely on the builder logic and ALL 20/20), and per-qid chars-per-token (only aggregated). All need a shell.
- **`prompts_sha256` against the actual file.** I could not hash. The oracle packs' shas match the S2 manifests (stable since build); the noise packs have not yet been consumed by a run.
- **Whether a rebuild is deterministic**, and the state of the working tree (dirty tracked files block real runs).
- **`lme.leak_guard` was read, not executed.** `require_guard` (lines 129-142) refuses `fresh_v2*` qids outside the frozen 70 and runs `assert_disjoint` against the other ban sets, and the builder refuses held-out qids. The noise40 qids are all in the frozen fresh_v2 oracle packs.
- **Free-route behaviour at ~100k tokens** (latency, tokens-per-minute limits, provider context). No prior evidence exists; the smoke settles it.

## Ambiguities and questions

- **Does a loader fix count as a "pack change"?**
  - Reading A: no. `prompts.md` and the sha stay, so existing manifests remain valid. This is my recommendation.
  - Reading B: the executor prefers a builder-side change, which would write new packs with new shas and invalidate the `pack_prompts_sha256` already recorded for any arm that used them.
  - Executor decides; either works if the round-trip assertion in #1 is added.
- **What should the S3 label mean?**
  - Reading A: the methods.md rule as written ("net ≤ floor"), which is satisfiable with few discordants.
  - Reading B: the tightened S2-style upper bound, which at n=40 will usually say "not shown".
  - Dmitry should decide before the first scored call (plan §6 forbids loosening later).
- **Should the S and M rows be pooled in the headline?** They are different manipulations (#7). The plan's n=40 treats them as one test. I would report pooled n=40 with per-setting cells next to it.

## Outside the inventory

- `results/lme/S14-PACK-A72-M__fresh_v2_m/…` and `…S__fresh_v2_s/…` method packs, `A75-M__fresh_v2_m` and its oracle: not used by S3, clean for the loader (35 headers each).
- `checks/attempts-2026-12-01.jsonl` shows two successive 35-row NEM M passes (09:43:02-09:47:50 and 09:47:52 onward). The `arm` field records only `S14-NEM-CUR`, not the set, so these are likely the A72 and A75 M oracle arms, not a re-run. A set or run id in the attempts record would remove the ambiguity.
- `sets/m_hard30.json` is not listed in the inventory; it equals `sets/lme-hard30.json`.
- `results/lme/S14-PACK-*` folders are tracked in git (the `.gitignore` re-includes `results/lme/**`). The four noise packs add about 26 MB of `prompts.md`.

## What I checked and found clean

- Packs are 0-call: all manifests `mode: pack-only`, `real_calls: 0`, `llm_calls: 0`.
- The four noise packs hold 20 rows each, with qids exactly the two stored lists, all of them in the matching S2 oracle pack.
- `gold_pack_status` is `ALL` for 20/20 in every noise pack, and the builder computes it on the final variant's `reader_context_ids` (`scripts/s14_pack_builder.py` lines 93-100).
- Gold sessions come first on the rows I read, and distractors are non-gold, deduplicated by remapped id and ranked in order. Held-out and leak guards are applied in the builder (`_guard`) and again in replay (`lg.require_guard`).
- The remapped ids (`s000…`) hide `answer_*` ids in the prompt.
- Pack folder format matches what `s14_replay.py` reads. Of the 8 pack runs reviewed, `predictions.jsonl` carries `question`, `question_date`, `question_type`, `gold`, `deletion_abstention`, `setting` and `gold_pack_status`, and `manifest.json` carries `prompts_sha256` (the only exception is the loader issue in #1).
- `<memory>` and `</memory>` appear once per row (41 lines per noise pack).
- The union61 packs: A72-M ALL 37 / PARTIAL 13 / ABSENT 11 and A75-M 47 / 8 / 6, equal to the numbers stored in `s13 fix_plan.md` line 81. Their qids equal `sets/m_union61.json` (61/61 on both).
- `hard30-oracle`: ALL 29 / PARTIAL 1, where the PARTIAL row is `gpt4_fe651585_abs` (the one `_abs` row, which keeps the method pack); token ratio 0.964-1.327, with 10 of 30 rows above the ±5% band, listed in its summary.
- S2 oracle point counts for the S3 subset are correct on 20/20 for S and M.
- Traps from `spec/common-traps.txt`:
  - Paid models: `s14_replay` refuses `LME_ALLOW_PAID`.
  - Executor and judge: NEM or ERN reader with the Ultra free judge, so reader and judge differ.
  - ERN: `fallbacks=[]` and a served-model check.
  - Dead-primary retries: affected by #2.

## Exact fixes before spend

1. Fix the loader (#1): restrict section splitting to known qids in `s14_replay.run_arm`. Add the builder round-trip assertion and the test. Commit. Verify all four noise packs and A75-M union61 load every qid.
2. Wire `timeout_s=600, max_attempts=3` (or at least a short retry count) for the S3 reads (#2). Run a 1-row smoke per reader on noise100k and read the latency.
3. Write `checks/arm-S3.md` with the frozen rule (#3, #6, #7), and a 0-call S3 report script that pairs by qid on the 40 rows.
4. Run the 0-call prefix-identity check for all 40 rows and 4 packs (#4). Confirm `metrics.json` of the NEM-M A72 oracle run shows `status: success`, n=35.
5. Optional: plan a same-day oracle or re-judge control (#8), and record realised `tokens_in` for the x-axis (#5).

**Next steps for you:** apply fixes 1 and 2, then run smoke on S noise100k with `--limit 1` per reader. Then start with noise30k (S, M) and M noise100k, and the S noise100k arm only after fix 1 is merged and the loader check passes.

**Verdict: NOT TRUSTWORTHY** (S noise100k blocked; the other three noise packs are fine to run after fixes 2-3 and a smoke).
**Blocking:** #1 `load_memories` drops `6d550036` from the S noise100k pack.
**Report path:** not saved (no file edits allowed in this run); the text above is the report.
