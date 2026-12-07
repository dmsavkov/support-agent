sha256-of-body: da9b773a172fc80da93e20a862e7a56c75347bcd01513c5c61a77f61d41c97c4

# audit-experiment-results audit - s14-closeout - Phase 1b (S2, R2, S3-ERN) - 2026-12-01

I could not save this report to `audits/`. Ask mode forbids file creation, so the executor should save it as `spec/stages/s14-closeout/audits/2026-12-01-audit-experiment-results-p1b-r1.md` with a sha256 line.

Snapshot: the commit named in the handoff is `f5ec41c`. I could not confirm it, because the shell was blocked, so `git rev-parse` and `sha256sum` were not run. The run manifests record the code commit each run used.

- **Runs read.**
  - S2 ERN oracle: `S14-ERN-CUR__fresh_v2_{s_A72,m_A72,m_A75}_oracle__rep1` (2026-11-30 18:24–19:17 UTC).
  - S2 NEM oracle: `…_oracle__rep1` (2026-12-01 09:37–09:47).
  - Baselines: R1 method rep1 and rep2 (2026-11-30), ERN and NEM.
  - R2: `S14-ERN-CUR__union61_A72` (`20261201_095337`), `union61_A75` (`20261201_105109`), `hard30_oracle_A72` (`20261201_114319`), and `S14-NEM-CUR__hard30_oracle_A72` (`20261201_121526`). NEM union61 came from `S13-CUR-RERUN__m_union61` (`20261126_025249`) and `m_union61_a75` (`20261127_000747`).
  - S3-ERN: `S14-ERN-CUR__fresh_v2_noise40_{s,m}_n{30k,100k}__rep1` (`122026`, `123811`, `124928`, `130543`).
- **Artifacts read.** `checks/s2/*`, `checks/r2/*`, `checks/s3/*`, `checks/arm-{S2,R2,S3,Q3,X1}.md`, `lme/s14_stats.py`, `scripts/s14_{s2,s3}_report.py`, `lme/s14_packs.py`, `lme/parse.py`, `scripts/s14_replay.py`, and `findings-ledger.{md,json}`.
- **Purpose:** can these results be trusted as evidence for the stage's goal?
- **Decision it feeds:** which Phase 1b labels may enter the ledger and EXPERIMENTS, and whether NEM S3 and Tier 2 (X1, Q3) may proceed.

## Verdict

**NOT TRUSTWORTHY as currently labelled.** The run data and arithmetic are sound, but three labels (NEM "saturated", the S2 primary reading, and the R2 ERN-minus-NEM deltas) are not supported and must not enter the ledger as written.

I did not read the executor's narrative until after I had looked at the raw outputs. The raw data holds up:

- All 14 scored Phase 1b arms are `status: success` with `cache_hits: 0`.
- Every row has the exact served model id.
- There are 0 parse fallbacks, 0 non-`stop` finish reasons, and 0 non-`content` text sources.
- Every correct-count in the reports matches `predictions.jsonl`.
- I recomputed the S3 sign-test p-values, the floor values and a sample of the S2 upper bounds by hand. All agree.
- ERN S3-S 30k harm counts of 4/3 reproduce row by row.

The problems are in what the labels claim.

**n per arm (in / out / excluded):**

| Arm | n |
|---|---|
| S2, per pack | 35 / 35 / 0 (ALL-gold primary: 29 S, 23 A72-M, 24 A75-M) |
| R2 ERN union61 | 61 / 61 / 0 |
| R2 hard30 | 30 / 30 / 0 |
| NEM union61 (S13) | 61 and 60 (one A75 row lost to the old loader bug) |
| S3, per point | 40 / 40 / 0 (primary 39, excluding the one `_abs` row) |

**Headline deltas and uncertainty:**

- ERN S2 all rows, oracle minus method: S +4 (7/3, p 0.34), A72-M +8 (8/0, p 0.008), A75-M +7 (8/1, p 0.039).
- NEM S2 all rows: -1, +2, +1; none is significant.
- S3-ERN harm: +3 (7/4, p 0.55) at +30k and +4 (7/3, p 0.34) at +100k, both with upper90 above 7 against a floor of 3.2.

**PROXY components:** none found. Every row has `mode: real`, `fake: false` and `cache_hits: 0`.

**What may enter the ledger:**

- The S3-ERN label "no harm shown (underpowered)" may enter, with caveats (#5, #6).
- The S2-ERN label "saturation not shown" may enter, but its interpretive text must change (#1).
- R2 raw counts may enter as diagnostic, single-run, selected-set numbers.

**What may not enter:**

- "Saturated on both M packs" (NEM).
- The ERN-minus-NEM +7/+6 deltas as comparisons.
- "A75 minus A72 equals 0 under NEM".
- "hard30 failures not reader-limited".

**What may proceed:**

- NEM S3 may proceed. No blocker touches it, but it can only return "no harm shown (underpowered)" or "harm shown". It cannot return "does not hurt" (see Ambiguity 2).
- X1 and Q3 may proceed. They are diagnostic arms on selected sets. Q3's baseline is a single ERN run (37/61), so it needs a paired test and a noise control (see "Tier 2 note").

Blocking, in order of impact:
1. S2's "primary" ALL-gold reading is not an oracle-headroom test, because oracle and method packs are the same sessions on those rows (#1).
2. NEM "Saturated on both M packs" is produced by a bound that ignores how many pairs disagreed (#2).
3. R2 ERN-minus-NEM +7/+6 and "A75 minus A72 = 0 under NEM" are unpaired, cross-session comparisons on a selected set (#3).

## Issues

### #1 S2 "primary" ALL-gold reading cannot show reader headroom, because oracle equals method on those rows - BLOCKING

**What's wrong.** `s14_s2_report.py` calls the ALL-gold rows the primary reading and labels cells "saturated" or "saturation not shown" from it. On an ALL-gold row, the method pack already contains every gold session. `oracle_at_k` builds gold first, then the next-ranked non-gold sessions until k. For these rows that reproduces the same session set, with at most a reordering. So oracle minus method on ALL-gold rows measures re-ordering plus run-to-run noise. It cannot measure headroom from better evidence. The question "does perfect retrieval at the same k help?" lives in the all-rows reading, which the report demotes.

**Evidence.**
- `lme/s14_packs.py:130-168` (`oracle_at_k`) builds `chosen = gold` and then appends `rest` (ranked, non-gold) until `len(chosen) >= k` and the size target is met.
- Oracle pack `0e5e2d1a` (ALL-gold): `method_pack_ids == oracle_pack_ids` and `"token_ratio": 1.0`.
- The same qid has identical `tokens_in` in the method and oracle runs: ERN 9445 in rep1, rep2 and oracle; NEM 9785 in method and oracle.
- `"token_ratio": 1.0` on 30/35 (S), 25/35 (A72-M) and 26/35 (A75-M) oracle rows. 2/3/3 of those are `_abs` rows that keep the method pack by design. The remaining ALL-gold non-abs rows are therefore size-identical.
- Same-prompt discordance on the primary ALL-gold reading:
  - ERN: 6/29 (S), 2/23 (A72-M) and 4/24 (A75-M), which is 12/76 = 15.8%.
  - NEM: 5/29, 0/23 and 1/24, which is 6/76 = 7.9%.
  - ERN rep1 versus rep2 on the same packs flipped 2, 3 and 3 of 35, which is 8/105 = 7.6% (R1 audit #6).
  - ERN oracle versus method therefore flips about twice as often as same-config reruns do. A rate near 7.6% would give 12 or more of 76 only about once in 50 times. This points to an ordering or position effect, or to day-to-day drift. I have medium confidence in that reading.

**Why it matters for the goal.** F1 has two halves: "retrieval is near saturation" and "the reader fails on evidence already in the pack". A "saturated" or "consistent with F1" label from the ALL-gold reading says only that moving gold to the front of an identical pack changes nothing net. That is evidence about neither half. `fix_plan.md` (S2 ERN) states "consistent with F1 (reader near ceiling on retrieved evidence)". That sentence is not supported by this reading. The decision is a ledger entry for F1, so this is BLOCKING.

The all-rows reading is the real oracle-at-same-k test. It says:

| Reader | S | A72-M | A75-M |
|---|---|---|---|
| ERN net (W/L, p) | +4 (7/3, 0.34) | +8 (8/0, 0.008) | +7 (8/1, 0.039) |
| NEM net | -1 | +2 | +1 |

Better retrieval at the same k therefore helps ERN on M, and nothing is shown on S. This is largely a retrieval effect on M, not reader saturation.

**How it arises.** The oracle is constructed as gold-first plus top-ranked fill. When gold is already inside the top-k, that reconstructs the same set.

**Confidence.** High on set identity (the code and the matching `tokens_in`). Medium on the cause of the excess flips (ordering versus drift).

**How to verify or refute.** For each ALL-gold qid, compare `reader_context_ids` between the method rep1 run and the oracle run: set equality, then order equality. Compare `prompt_sha256` per row; it is a content hash, since S13 and S14 rows with the same pack carry the same value. If most ALL-gold rows have different session sets, I am wrong.

**Fix direction.** Report the all-rows reading as primary for F1(a). Keep ALL-gold as an ordering and noise control. Apply plan section 6's ceiling clause: the script computes `ceiling_limited` but never uses it in a label, and it is true for the ALL-gold cells.

### #2 NEM "Saturated on both M packs" rests on a bound that ignores uncertainty in the number of discordant pairs - BLOCKING

**What's wrong.** `saturation_cell` computes `net_upper = d·(2·p_up − 1)`. Here `d` is the observed number of discordant pairs and `p_up` is the Clopper-Pearson upper bound on P(win | discordant). The bound conditions on `d` as if it were fixed. With `d = 0` it returns 0 and the cell becomes "saturated" automatically. Observing 0 or 1 disagreements among 23 or 24 rows is ordinary under any moderately noisy reader (see #1: same-prompt discordance is 8% for NEM and 16% for ERN).

**Evidence.**
- `s14_stats.py:108-134` (`saturation_cell`).
- `S2-NEM-report.md`: A72-M ALL-gold is 0/0 on n=23, upper90 0.00, floor 1.89, "saturated". A75-M ALL-gold is 0/1 on n=24, upper90 0.80, floor 1.97, "saturated".
- Treat each row as an independent possible win, and look at the 0 observed wins on A72-M. The exact 90% upper bound on the win rate is 1 − 0.1^(1/23) = 9.5%, which is up to 2.19 rows. That exceeds the floor of 1.89, so the saturation condition fails. A75-M gives about 2.2 against 1.97 under the same simple bound.
- EXPERIMENTS row `s14-S2-NEM` and `fix_plan.md` repeat "Saturated on both M packs" and interpret it as "NEM's weakness on M is retrieval plus abstention".
- The ERN side shows how knife-edged this is. ERN A72-M is 2/0 with upper90 2.00 against floor 1.89, so one fewer win would flip it to "saturated".

**Why it matters for the goal.** This is a bold, bolded label feeding F1, and per #1 it comes from an ordering-only comparison. BLOCKING.

**How it arises.** The conditional bound is correct for a different question (how large can the net be among the pairs that disagreed). It is wrong for "can an unobserved gain of at least the floor hide here".

**Confidence.** High for A72-M. Medium for A75-M, where a joint bound could land slightly under 1.97.

**How to verify or refute.** Recompute with an unconditional bound, such as a multinomial (win, loss, tie) interval or a paired bootstrap on the 23/24 per-qid outcomes. If the upper bound on net is at most the floor under that, I am wrong for that cell.

**Fix direction.** Replace "saturated" with "no oracle gain observed (0/0, 0/1 on n=23/24); not a saturation test (#1)". If a saturation rule is kept, bound the net unconditionally, and re-run the ERN cells with it too.

### #3 R2 "ERN minus NEM +7/+6" and "A75 minus A72 = 0 under NEM" are unpaired cross-session comparisons on a selected set - BLOCKING for use as comparisons

**What's wrong.** The NEM side is the S13 reruns from 2026-11-26/27, not an S14 run. The comparison is different in several ways:

- The runs are different sessions and days.
- The NEM manifests (`S13-CUR-RERUN__m_union61`) lack `set_status`, `served_models`, `pack_prompts_sha256`, `qids_sha256` and `git_sha`. They record `setting: "s"` on an M pack.
- NEM A75 has n=60 against ERN's 61. The fix_plan notes one row was lost to the loader bug.
- The numbers are all-rows, with no ALL-gold restriction. ERN's own table shows 24/61 (A72) and 14/61 (A75) rows lack all gold.
- NEM's per-qid predictions cannot be gold-status-filtered, because S13 rows carry no `gold_pack_status`. `H #7` in `fix_plan.md` pre-registered "reader-gain rows are ALL-gold in both runs".
- There is no sign test, because nothing was paired by qid.
- `methods.md` R2 said "rerun NEM CUR once on the same packs as noise control". `arm-R2.md` deferred it to Tier 3. That is a recorded deviation, but the comparison it was meant to support is still being printed.
- `union61` is hard30 ∪ val40 (plan section 2). It was selected on Nemotron's failures, so NEM's numbers are biased low, and the bias is not symmetric across readers.

**Evidence.** `S14-ERN-CUR__union61_A72` 38/61 and `union61_A75` 37/61 (counts verified by grep). `S13-CUR-RERUN__m_union61` 31/61 and `m_union61_a75` 31/60 (counts verified). Spot check: S13 NEM and S14 ERN have the same `prompt_sha256` for `3d86fd0a` and `c8c3f81d`, and `tokens_in` ratios of 1.037 and 1.047, consistent with NEM's tokenizer. So the packs are probably the same text, but I only checked two rows.

**Why it matters for the goal.** The ledger row would carry "ERN-NEM +7/+6" next to F3. The rule caps selected-set results at "directional" anyway, but a number with no pairing and no like-for-like conditions should not be shown as a delta. It becomes MINOR if the row is restated as "ERN 38/61 and 37/61; NEM (S13, different session) 31/61 and 31/60; not paired, not compared".

**How it arises.** The NEM rerun was dropped to save quota.

**Confidence.** High on the pairing and manifest gaps. Medium on pack identity (only two rows checked).

**How to verify or refute.** Compare `prompt_sha256` per qid between the S13 and S14 union61 runs (all 61, and 60 for A75). If all match, the pack-identity concern goes away. The other gaps remain.

**Fix direction.** Either buy the NEM union61 rerun (about 110 requests per pack, Tier 3) or report the S13 numbers as an unpaired context line, with no delta column.

### #4 hard30 "failures are not reader-limited" is unsupported - MAJOR

**What's wrong.** The R2 rule says ERN at most 22/30 on oracle hard30 means data or question limits, not the reader. The observed values are ERN 20/30 and NEM 19/30. Several things prevent that inference:

- There is no non-oracle control for ERN on the hard30 method pack, so the effect of the oracle is unmeasured for the reader the rule is about.
- The 22/30 threshold has no stated derivation.
- R5 residual labelling has not run.
- The overlap of the two readers' failures was not computed. Equal totals do not mean the same items fail.
- The failure profiles differ. NEM over-abstains with oracle evidence (OVER-ABS 4, against ERN's 1). ERN answers are verbose (`answers_over_3x_gold` 17 of 30, against NEM's 6, median answer-to-gold length 5.9 against 1.0).
- hard30 is selected on Nemotron's failures, so equal ERN and NEM accuracy there is not evidence they are equally capable.

**Evidence.** `checks/r2/ERN-CUR__hard30_oracle_A72.json` and `NEM-CUR__hard30_oracle_A72.json`. `methods.md` R2.

**Why it matters for the goal.** This is the only data pointing at F3 ("what remains is mostly data problems, not capacity") from Phase 1b. It is MAJOR rather than BLOCKING because the EXPERIMENTS row is already marked diagnostic.

**How it arises.** The threshold-and-count shortcut was used in place of R5.

**Confidence.** High.

**How to verify or refute.** Compute the set of failed qids for both readers and their intersection. If the intersection is at least about 8 of 10 or 11, a data/question limit is plausible. R5 must label those items before the claim is made.

**Fix direction.** Report 20/30 and 19/30 as descriptive numbers. Hold "not reader-limited" until R5 and the overlap are done.

### #5 Single baseline replicate and uncharacterised run-to-run noise - MAJOR

**What's wrong.** S2 compares the oracle against R1 rep1 only. ERN rep2 exists (R1) and was not used. The choice changes the nets. Using correct counts of ERN oracle (27, 28, 28) against rep2 (25, 23, 18), the all-rows nets are +2 (S), +5 (A72-M) and +10 (A75-M). Against rep1 they are +4, +8 and +7. On S, the rep2 net (+2) is below the floor of 2.87.

The floor `0.082·n` also underestimates ERN noise at n=35. The ERN same-prompt discordance is 8–16% (#1). That puts a net of 3 about 1.2 standard deviations from zero at n=35 (`SD ≈ √d`).

S3 compounds this. ERN oracle points were run on 2026-11-30 and the noise points on 2026-12-01. That is a different session, and `arm-S3.md` known-limit (c) already says so. The noise comparison changed outcomes on 11 of 39 rows at +30k and 10 of 39 at +100k, against a same-prompt baseline of 8–16%. That is more flips than noise alone, but with no consistent direction beyond +3 and +4.

**Evidence.** Correct counts by grep (see the run list). R1 audit #6. `arm-S3.md` known limits. `S3-ERN-report.md`.

**Why it matters for the goal.** The S3-ERN label is right. It is a statement about power. But "ERN is not harmed by length" is also not supported, and the point estimate leans toward harm.

**How it arises.** Only one replicate was used for the baseline, and the oracle and noise runs were on different days.

**Confidence.** High on the arithmetic. Medium on the noise-rate inference.

**How to verify or refute.** Re-run `s14_s2_report.py ERN` with `rep=2` (the `rep` argument exists) and report both. Count per-qid flips between rep1 and rep2 directly.

**Fix direction.** Report S2 against both ERN replicates. For S3, state the same-prompt noise rate next to the harm estimate, and describe the result as "no harm detected; up to about 7 of 39 rows of harm not excluded".

### #6 Long-form refusals are not detected, so OVER-ABS and `_abs` guards undercount and `_abs` scoring path varies - MAJOR

**What's wrong.** `abstained()` (`lme/parse.py:48`) matches only the canonical phrase and a few paraphrases such as "don't have enough information". ERN regularly writes "The records do not state/specify…" and "No cashback amount was recorded…". These are scored by the LLM judge, not by the rule, and are not counted as abstentions. The `abstain_long` field is `abstained(answer) and len(answer) > 2·len(ABSTAIN_TEXT)`, so it only flags already-detected abstentions. It is `true` on 0 of all S14 rows (grep count: no matches).

**Evidence.**
- ERN S3 30k harms: S `50635ada` ("The records don't state a previous United frequent flyer status… No earlier status is mentioned") and S `9aaed6a3` ("No cashback amount was recorded…"). Both were correct in the oracle run. That is two of the four S 30k harms.
- M `gpt4_7fce9456` ("The records do not state how many properties…") is a refusal at both +30k and +100k. It was wrong in the oracle run too (`"2 properties…"`), so it does not add to harm.
- `union61_A75` `2133c1b5_abs` is a long-form refusal. It was judged correct by the LLM (`judge_model: nvidia/nemotron-3-ultra`). The same question in `union61_A72` was a canonical abstention scored by the rule (`judge_model: rule:abstention`). The scoring path therefore differs by pack for the same behaviour.
- `6456829e_abs` (A72, A75) is a hedged partial answer, correct by judge. It is counted as OVER-ANS(_abs) while being marked correct. That explains why A72 shows `abs_correct 7 of 9` and `over_ans_on_abs 3`.
- R1 audit #5 flagged the same weakness. `fix_plan.md` left it "as is and the limit is stated". The stage now has more rows that depend on it.

**Why it matters for the goal.** OVER-ABS and OVER-ANS(_abs) guards feed the A6 "no OVER-ANS regression greater than 1" condition. The S3 harm mechanism (refusal under long context) is invisible in the reports. MAJOR.

**How it arises.** The regex is narrow, and `abstain_long` was defined for a different purpose.

**Confidence.** High on the mechanism. The count of affected rows is a floor, because my regex was loose and I read only the rows it hit.

**How to verify or refute.** `rg '"abstain_long": true' results/lme/S14-*/*/predictions.jsonl` should return nothing. Then grep answers for "do not state|do not specify|not recorded|no .* recorded" with `"abstained": false`.

**Fix direction.** Add an `abstain_like` flag (separate from the scoring rule) and report refusal rate per arm. Do not change scoring mid-stage; report both.

### #7 Findings ledger stale, EXPERIMENTS rows written before audit, STD columns missing for S2 and S3 - MAJOR

**What's wrong.**
- `findings-ledger.json` and `.md` contain no S14 scored run. A grep for `S14-ERN-CUR` and `S14-NEM-CUR` finds zero matches, including R1. The ledger header says 703 manifests, a Phase 0 snapshot. A1 ("every cited run in the ledger") is not met for anything cited in Phase 1b.
- EXPERIMENTS rows `s14-S2-ERN`, `s14-S2-NEM`, `s14-R2` and `s14-S3-ERN` already exist. The `.mdc` spec says a row exists only after its audit. Their Evidence columns cite `checks/…`, not an audit path. They have no CI in the "Main metric" column. The NEM row says "Saturated" in bold. EXPERIMENTS is append-only, so correcting these needs `supersedes` rows.
- The S3 arm card (`arm-S3.md`) links S3 to "F1 and F3". The EXPERIMENTS row says "F2".
- The EXPERIMENTS rows show "oracle correct" in an accuracy column. `ARCHITECTURE.md` says ORACLE never appears in an accuracy table.
- STD-ACC and STD-COST summaries exist for R1 and R2. None exist for S2 (6 arms) or S3 (5 arms), although `arm-S2.md` says "STD-ACC / STD-COST: as R1". R2's `.md` tables omit finish-reason, per-role calls and reasoning tokens. In the R2 JSON, `wall_s` is `null`, while the manifest has `wall_s: 3451.1`. No Pareto view script exists (`rg -i pareto scripts lme` returns nothing).

**Evidence.** Greps above. `spec/EXPERIMENTS.md` rows near line 131. `orchestration.md` section 8 inventory.

**Why it matters for the goal.** This is a process failure, not a data one. A1 and A4 are not satisfied yet, and EXPERIMENTS would carry the bolded NEM "Saturated" row (#2) unless it is superseded.

**Confidence.** High.

**How to verify or refute.** Re-run `scripts/s14_build_ledger.py` and grep for `S14-ERN-CUR__fresh_v2_m_A72_oracle`.

**Fix direction.** Regenerate the ledger. Append superseding rows for the four rows above, with audit paths and CIs. Produce STD summaries for S2 and S3 arms. Fix the `wall_s` null. Add the Pareto view before Phase 6.

### #8 Handoff and budget gaps: one NEM S3 arm already ran; day ledger is not reconciled - MINOR

**What's wrong.**
- The handoff says NEM S3 "has not run yet". `S14-NEM-CUR__fresh_v2_noise40_s_n30k__rep1/20261201_132625` is a completed arm: 14/20 correct, 38 real calls, `status: success`. `fix_plan.md` and `status-2026-12-02.md` both say it ran. It is not in the inventory, and no report covers it.
- `preflight-20261201_132624.json` records local usable 689 against `remote_used` 836 at the start of that arm. That is 147 requests on the provider counter that are not in the local ledger. The sum of the 12-01 manifests' `real_calls` is 727 (689 plus the NEM arm's 38), against "about 874" in the handoff. Other consumers of the shared key are the likely cause (`fix_plan.md` H, r3 #8 notes this), but I could not confirm it.

**Why it matters for the goal.** It does not change any Phase 1b label. It matters for A14 (day spend at most 1000), where the provider counter is the conservative measure.

**Confidence.** High on the existence of the arm. Low on the cause of the 147 gap.

**How to verify or refute.** Compare the provider counter against the sum of `usable` in `attempts-2026-12-01.jsonl` after the day closes.

### #9 Smaller items - MINOR

- S2 includes `_abs` rows in the primary n, which is 29 for S, and up to 7 of 76 primary rows. Their oracle is the method pack, so their discordance is pure noise. S3 excludes its one `_abs` row from the primary. The two reports should agree.
- Judge: `06878be2` (A75 ERN, preference) was judged correct for an answer recommending Godox, Gitzo, Anker, Mophie and others. The gold says the user may not prefer other brands. This looks like a possible false positive, but the preference rubric is loose. The net effect is at most 1 row on A75.
- Q3's rule in `arm-Q3.md` says "by at least +3 with a sign test p < 0.10". At n=61 that second clause cannot be satisfied (3/0 gives p=0.25). It is vacuous, and the real criterion is net at least 6.
- The S3 pooled primary averages S (where +100k is nearly the whole haystack) and M (about the top 40 of 50 ranked sessions). The arm card states this. The pooled `mean tokens_in` of 100264 hides the difference.

## What I could not check

- **Per-qid recomputation of S2 and R2 sign tests.** The shell was blocked, and each `predictions.jsonl` row is about 2 KB on one line. I recomputed counts by grep, S3-S 30k W/L by reading rows, and all S3 and several S2 p-values and bounds by hand from the reported W/L. I did not recompute S2 and R2 W/L from raw rows for every pack. A scripted pass would close this.
- **Pack identity across all ALL-gold oracle rows** (#1) and between S13 and S14 union61 (#3). I checked two to three rows each.
- **The 147-request counter gap** (#8).
- **Test suite and git state.** I did not run pytest and could not verify `f5ec41c` or file hashes.
- **Judge false positives beyond a sample.** I read the hedged and long answers that my patterns matched. I did not read all 61 + 61 + 30 ERN rows.
- **ERN same-prompt noise.** The rep1-versus-rep2 figure is from the R1 audit, not recomputed.

## Ambiguities and questions

1. **What does "oracle-at-same-k" mean for F1?** Reading A: the all-rows comparison (does perfect retrieval at k help). Reading B: the ALL-gold subset (given gold is in the pack, does reader capacity limit). Under A, ERN shows real headroom on M and unproven on S. Under B, the comparison is empty (#1). The brief's text ("the reader fails on evidence that is already in the pack") points to B, which then needs a different test, such as accuracy on ALL-gold rows. Decision: human and executor.
2. **Can S3 ever say "length does not hurt"?** The frozen rule needs both net and upper90 at most the floor of 3.2. With 39 rows the upper90 is under 3.2 only if there are about 3 or fewer discordant pairs. Same-prompt noise alone gives about 3–6. So that label is effectively unreachable for ERN. If the intent was a positive claim, the design needs more rows or a stated margin. Decision: human.

## Outside the inventory

- `S14-NEM-CUR__fresh_v2_noise40_s_n30k__rep1/20261201_132625` (#8).
- `results/lme/S14-PACK-A75-M__union61-sweep3/20261201_145555` is a pack-only folder for Q3 (0 calls). It carries `predictions.jsonl` with 61 rows and is not scored. It matters only for the Tier 2 note below.
- ERN rep2 runs (3 folders) exist and were unused by S2 (#5).
- Three NEM S2 oracle manifests and the debug8 gate folders are not in the inventory. They did not affect any finding.

## Tier 2 note (X1, Q3)

Proceed. Neither arm depends on a Phase 1b label.

- Q3's reference is a single ERN run, `union61_A75` 37/61, with ERN same-prompt flips of 8–16%. At n=61 that is about 5–10 flips, so the floor of 5.0 is roughly one standard deviation. Treat anything under net +6 as noise. If Q3 lands at net +3 to +8, buy the ERN A75 baseline rerun (about 112 requests) before labelling it.
- The Q3 pack is 1.14–1.46 times longer than the baseline. S3 shows long contexts change about 25% of ERN outcomes with a small negative lean. A Q3 gain or loss is confounded with length.

## What I checked and found clean

- All 14 scored Phase 1b arms: `status: success`, `cache_hits: 0`, `mode: real`, `fake: false`, `replay_only: true`.
- `served_model` exact on every row: ERN `baidu/ernie-5.5-flash-preview:free`, NEM `nvidia/nemotron-3.5-super-vl:free`, judge `nvidia/nemotron-3-ultra-550b-a55b:free` (or `rule:abstention`).
- 0 `parse_fallback`, 0 non-`stop` finish reasons, 0 `reasoning_body_dropped`, 0 non-`content` text sources, `cap_hits 0`, `excluded_reasoning_fallback 0`.
- Reasoning is `off` everywhere (`reasoning_tokens_total 0`), so no row claims reasoning.
- Row counts match: S2 35/35/35, R2 61/61/30/30, S3 20 per arm.
- `n` reconciles with the reports. S2 ALL-gold plus ceiling rows equals 35 (29+6, 23+12, 24+11).
- Floor values: `0.082·n` is 2.378 (n=29), 1.886 (23), 1.968 (24), 2.87 (35), 3.198 (39), 3.28 (40), 1.64 (20), 5.0 (61).
- S3 sign tests recomputed by hand and reproduced: 7/4 gives 0.5488, 8/4 gives 0.3877, 7/3 gives 0.3438, 4/1 gives 0.375, and 4/3 and 3/2 give 1.0.
- S3 count consistency: oracle 32, noise 29 and 28 are internally consistent with the W/L; the S 30k harm count (4/3) reproduces from named rows.
- S2 upper bounds: ERN S (3/3, d=6) gives 3.59 (CDF check 0.0989). ERN A75-M (3/1, d=4) gives 3.79. The code matches the stated formula.
- `set_status` is `diagnostic` for union61 and hard30, and `clean` for fresh_v2 sets. `label()` caps selected sets at directional.
- Oracle and noise pack prefix identity: the previous audit (`2026-12-01-audit-base-p2-noise-packs.md`) verified it, and the S3 report asserts it.
- STD-ACC and STD-COST columns are present in R1 and R2 JSON, with tokens, calls by role, latency, finish_reason and parse rate. They are absent for S2 and S3 (see #7).

## Next steps for the executor

1. Save this report verbatim with a sha256 line. Mark each issue CONFIRMED or REFUTED in `fix_plan.md`, using the verification steps above.
2. Before the next ledger or EXPERIMENTS write:
   - Regenerate `findings-ledger` so Phase 1b runs are present.
   - Append superseding rows for `s14-S2-NEM` (drop "Saturated"), `s14-S2-ERN`, `s14-R2` and `s14-S3-ERN`, each with an audit path and CIs.
   - Rerun S2 against both ERN replicates, with the all-rows reading as primary.
3. Let NEM S3 run as scheduled (UTC 2026-12-02 00:02). Report it as "harm shown" or "no harm shown (underpowered)" only.
4. Start X1 and Q3, with the Q3 noise-control rule above.
5. Start a fresh `audit-experiment-results` round (r2) after the fixes. The round cap is 3, so this is r1 of 3.

**Verdict:** NOT TRUSTWORTHY as currently labelled; run data and arithmetic hold, but three labels must change before they enter the ledger.

**Blocking:** #1 S2 primary reading is not an oracle test; #2 NEM "saturated" bound ignores discordant-pair uncertainty; #3 R2 ERN-minus-NEM and A75-minus-A72 deltas are unpaired and cross-session.

**Report path:** `spec/stages/s14-closeout/audits/2026-12-01-audit-experiment-results-p1b-r1.md` (to be saved by the executor; I could not write it in Ask mode).
