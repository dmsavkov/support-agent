sha256-of-body: e97b6f72b9054751efa34a5dc64accba5c0741a28f52d66941158f536ed0107e

# Audit: experiment results, R1 (ERN vs NEM, CUR prompt, fresh_v2), including ERN rep2

**Snapshot.** Branch `cursor/s14-closeout-plan-9e75`, stage `spec/stages/s14-closeout/`. I read `predictions.jsonl` for 8 of the 9 runs in full and hand-tallied them. The 9th, NEM A72-S, I read in part plus its manifest. I also read `manifest.json` and `calls.jsonl` for all 9 runs and the rules and report files. Only Read, Grep and Glob worked. Every shell command was refused as read-only, so there are no scripted recomputations, hashes, mtimes or commit shas. Nothing was written and no model was called. Held-out ids were not opened. The `*_oracle` arm that is running was ignored.

**Purpose.** Can the R1 numbers be trusted as evidence that a stronger reader (F3, ERN over NEM) helps on S and on M?

**Decision it feeds.** Which F3 labels may go into the findings ledger and EXPERIMENTS, and whether it is safe to scale to the S2/S3 saturation and noise steps.

## Verdict: TRUSTWORTHY WITH CAVEATS

The numbers are sound, but one label is mis-assigned and one label in the table must not be copied.

- **Arithmetic.** Every win/loss, net, exact sign p and floor that I recomputed matches the executor's. The pairing is clean. That covers S, A72-M and A75-M for rep1, and rep2 where checked.
- **n per arm (in / out / excluded).** 35 / 35 / 0 per run. All 9 runs have status `success`. ALL-gold n is 29 (S), 23 (A72-M) and 24 (A75-M). That n is identical for NEM and ERN, because `gold_pack_status` belongs to the pack.
- **Headline deltas (ERN − NEM, rep1, ALL-gold).**
  - S: +3 (4/1), p=0.375, floor 2.38. All-rows net is +2, floor 2.87.
  - A72-M: +5 (5/0), p=0.0625.
  - A75-M: +5 (6/1), p=0.125.
  - Uncertainty: an unrelated rerun of ERN moves the net by ±2–3. That is the same size as the S effect and about half the M effect. NEM has no replicate.
- **PROXY.** None. Reader and judge are the real models in every run. Judge `nvidia/nemotron-3-ultra-550b-a55b:free` is the same in all 9 runs. Abstentions are scored by the string rule.
- **What does not hold.**
  - The S label ("directional") was chosen outside the pre-registered "weaker of the two" rule.
  - The M "confirmed" in the table is a per-pack function output, not the label the rules allow.
  - The "fewer wrong abstentions" claim holds on S only.
  - Several M wins depend on a noisy judge.

## Issues (severity-ranked)

### #1 S label "directional" departs from the pre-registered rule, BLOCKING

- **What's wrong.** `fix_plan.md` H #12 says the primary test is ALL-gold. It also says the all-35-rows result is reported beside it, and that "if the two disagree, the label is the weaker of the two". `scripts/s14_r1_report.py` calls `st.label(...)` only on the ALL-gold numbers. The all-rows reading is never passed to it, and no min() is taken. Plan §6 says the S rule is "net ≤ floor(35) = 2.87, i.e. net ≤ 2 → F3 refuted on S", and "a rule cannot be loosened after the first scored call".
- **Evidence.**
  - S rep1 all-rows: ERN 23 vs NEM 21, net +2, p=0.688. `label(net=2, n=35, …)` returns refuted because +2 ≤ 2.87.
  - S rep1 ALL-gold: +3 > 2.38, p=0.375, so directional.
  - Weaker of the two is refuted. The executor reports "directional".
  - Rep2 (+4 on both readings) cannot rescue this. `label()` applies the floor test to the primary net only and uses replicates only for the confirmed gate.
- **Why it matters.** Recording "directional" lets a within-noise S result stay alive as support for F3. The brief's "still wrong if" list names a net within the floor being over-called.
- **How it arises.** The script implements the ALL-gold half of H #12 and not the weaker-of-two half.
- **Confidence.** High on the arithmetic. High that the executor's label does not follow the pin. Moderate on what the owner intends, which is Ambiguity A1.
- **Verify or refute.** Pass the all-rows `paired` result through `label()` as well and take the weaker. Or point to a written SPEC-CHANGE dated before the first scored call.
- **Fix direction.** Record S as refuted by the pin, with the ALL-gold +3 and the rep2 +4 as footnotes. Or make a documented, owner-approved change to the denominator. Do not record "directional" without that.

### #2 Table says "confirmed" for A72-M, and M has no weakest-of-packs label, MAJOR

- **What's wrong.** `R1-report.md` prints `confirmed` for A72-M. H r2 #7 says an M claim needs both packs to pass, and the M label is the weakest of the two packs and of both readings. The script does not do this aggregation.
- **Evidence.**
  - A72-M rep1: 5/0, p=0.0625, with rep2 the same sign, so `label()` returns confirmed.
  - A75-M ALL-gold: 6/1, p=0.125, so directional. By the pin M is therefore directional.
  - 5/0 is the smallest win count that gives p<0.10. One lost win (a judge flip) gives p=0.125.
  - The packs share the same 35 qids. Four of the five A72 wins (1faac195, 6ade9755, 18c2b244, 4cd9eba1) also win in A75.
  - Question-level pooling across packs, counting only wins that hold in both packs and any loss in either, gives 4 wins and 1 loss (7604 in A75). Net +3 on n=23 is directional (p=0.375, hand-computed).
- **Why it matters.** A copied "confirmed" would be recorded against the rule.
- **Confidence.** High.
- **Verify or refute.** Run `label()` on both packs and both readings and take the minimum.
- **Fix direction.** Record M as directional. Add the aggregation to the script so the table cannot print "confirmed" for a single pack.

### #3 ERN's S gains are mostly NEM's wrong abstentions being answered, MAJOR (interpretation)

- **What's wrong.** Three of the four S rep1 wins are rows where NEM gave the canonical abstention on a non-`_abs` question and ERN answered correctly: 38146c39, 71017277 and 9aaed6a3. Only 2ce6a0f2 is a reasoning win. In rep2, 3 of 5 wins are the same three rows. Rep2 adds gpt4_7bc6cf22 as a reasoning win.
- **Evidence.** Canonical wrong abstentions on S: NEM 4, ERN 0 (r1) and 0 (r2). In M rep1, NEM-abstention fixes account for 1 of 5 wins (A72) and 2 of 6 (A75). The S ERN per-type counts, from the `s_A72` rep1 summary, are SSA 4/4, SSU 5/5, KU 4/6, MS 5/8, TR 4/10.
- **Why it matters.** The net comes mainly from abstention calibration under the CUR prompt, not from better reading of the evidence. "Stronger reader" is a stretch, and the net is small enough that the abstention rows set the S label.
- **Confidence.** High for S. Moderate for M.
- **Fix direction.** State the mechanism when recording the label. Test F3 on rows where neither arm abstains, as an exploratory view.

### #4 The judge decides several M wins, and is inconsistent on hedged answers, MAJOR

- **What's wrong.** The LLM judge (temperature 0) credits some hedged ERN answers and is inconsistent on near-identical text.
- **Evidence.**
  - **f35224e0, A72 r2.** The answer refuses and quotes no final value. Judged yes. It is "no" in the other runs. This is a clear false positive.
  - **9d25d4e0, A75 r2.** The answer says "2 pieces … including it would make 3". Judged yes. Gold is 3 and the final answer is 2, so this is a clear false positive.
  - **51c32626.** The answer says the records do not specify the date but mentions ACL's Feb 1st. It is judged yes in A75 r1 and no in A72 r1 for essentially the same text. It is borderline.
  - **18c2b244.** In A75 r1 the answer self-corrects ("wait, correcting…") and is judged yes. The near-identical A75 r2 answer is judged no.
  - **Effect.** Removing the two clear false positives:
    - A72-M rep2 goes from +7 to +6 (p≈0.031), still positive.
    - A75-M rep2 ALL-gold goes from +2 to +1, below its floor of 1.97.
    - A75-M rep1 without the borderline 51c3 is 5/1, net +4, p=0.219. That is still directional.
    - A72 rep1 wins are not affected by these.
  - **Spot-check.** I read the judge raw verdicts against gold for about 12 flipped rows. These rows were clean: 38146c39, 71017277, 9aaed6a3, 2ce6a0f2, gpt4_7bc6cf22, 1faac195, 6ade9755, 4cd9eba1, and 372c3eed_abs by rule.
- **Why it matters.** A single judge flip moves A72-M r1 from p=0.0625 to p=0.125.
- **Confidence.** High on the two clear false positives. Moderate on 51c3.
- **Fix direction.** Do not call M confirmed. Re-judge the hedged answers with a second judge pass, or hand-adjudicate the disputed rows before any label is final.

### #5 "Fewer wrong abstentions" holds on S, not demonstrably on M, MAJOR

- **What's wrong.** `abstained()` only matches the canonical string and a few paraphrases. It misses answers such as "The records do not state/specify…". The report's OVER-ABS counts therefore undercount ERN's refusals.
- **Evidence.**
  - S: NEM 4 vs ERN 0, plus about 1 long-form refusal (50635ada). This holds.
  - A72-M rep1: NEM 10 vs ERN 6, plus about 4 long-form refusals (51c3, e66b, f352, 7fce), so about 10 effective.
  - A75-M rep1: NEM 10 vs ERN 6, plus about 3 (0edc, 51c3, 7fce), so about 9 effective.
  - The OVER-ANS column also counts the long-form `_abs` refusal gpt4_70e84552 as "answered".
- **Why it matters.** The M abstention reduction is mostly a detector artifact.
- **Confidence.** High.
- **Fix direction.** Report abstentions with a broader detector or manual coding. Report OVER-ABS and OVER-ANS on both definitions.

### #6 Run-to-run noise is as large as the effect, and only ERN was replicated, MAJOR

- **What's wrong.** ERN rep1 vs rep2 flips are 2 (S), 3 (A72-M) and 3 (A75-M) of 35.
- **Evidence.**
  - All-rows net moves from +2 to +4 (S), +5 to +7 (A72) and +6 to +3 (A75).
  - The flips are partly judge noise (18c2b244) and partly reader noise (1faac195, 9522 and others).
  - NEM has one run per pack and no noise estimate (planned for Phase 6).
  - The two M packs share the same 35 questions, so they are not two independent confirmations.
- **Why it matters.** Net +2 or +3 on S cannot be told apart from run-to-run swing.
- **Confidence.** High.
- **Fix direction.** Add NEM rep2 before any label above directional. Record M as one set of evidence.

### #7 The OVER-ANS guard is near-vacuous, MAJOR

- **What's wrong.** fresh_v2 has only 5 `_abs` rows: 2 in S and 3 in M. The brief asked for at least 12. The leak-guard report confirms only 5 candidates passed.
- **Evidence.** The script hard-codes `abs_over_ans_regression=0` and says "checked separately". The separate counts are ≤1 everywhere, but on 2–3 rows that means little.
- **Why it matters.** "OVER-ANS did not regress" is nearly unfalsifiable on this set.
- **Confidence.** High.
- **Fix direction.** State this limit with the label.

### #8 Cost columns incomplete, MINOR

- **What's wrong.** `checks/r1/ERN-vs-NEM_*_rep1.{json,md}` hold only the ERN row. There is no NEM cost row and no rep2 summary files. The brief requires cost on every arm.
- **Evidence.** The summary md has one row. The rep2 and NEM figures are derivable from `predictions.jsonl` and `calls.jsonl` but are not tabulated.
- **Confidence.** High.
- **Fix direction.** Regenerate with the NEM and rep2 rows.

### #9 Reasoning text leaks into some ERN answers, MINOR

- **What's wrong.** Some ERN answers contain self-correction ("Wait — …").
- **Evidence.** gpt4_76048e76 is a loss in A75 r1 and r2. gpt4_18c2b244 has a self-contradicting yes in A75 r1.
- **Confidence.** Moderate.
- **Fix direction.** Note it as a failure type for ERN under the CUR prompt.

## Checks of the executor's claims

1. **F3 on S** (+3 on ALL-gold, +4 rep2, directional). Numbers reproduce, but the label is wrong per #1.
2. **M** (A72 +5/+7, A75 +5/+2, directional). Numbers reproduce. "Directional" is correct by the weakest-pack rule. The table's "confirmed" for A72 is not recordable (#2).
3. **Fewer OVER-ABS than NEM.** Holds on S. Not shown on M (#5). OVER-ANS counts are ≤1 on 2–3 `_abs` rows (#7).
4. **429s did not distort results.** Verified.
   - In all 6 ERN `calls.jsonl` files, every `ok:false` row is a 429 (18, 23, 34, 25, 22, 22 for the six runs).
   - There are no non-429 failures. NEM has none.
   - Reader calls: 35 per run, all served by `baidu/ernie-5.5-flash-preview:free`.
   - `ok:true` equals `real_calls` in every run.
   - `cache_hits` is 0 everywhere. `reasoning_tokens` are all 0. No `finish_reason` of length, content_filter or error.
   - The "7–34" range is imprecise: these six runs span 18–34.

## What I could not check

- **No shell.** All counts are hand-tallied from raw rows and matched the executor's totals. I ran no scripted bootstrap, per-type table or independent minimal parser.
- **Run metadata.** I did not capture commit shas, mtimes or file hashes. I compared `git_sha` only on one NEM manifest. I did confirm that `qids_sha256` is identical per set: S `bc761382…`, M `842eb741…` for both A72 and A75.
- **NEM A72-S.** Not read in full.
- **Spend ledger.** `attempts-2026-11-30.jsonl` has 345 rows for the two CUR arm names. I did not reconcile them to the run totals.
- **Per-type breakdown.** Not computed for every run, only from the ERN rep1 summary.
- **Judge validity.** No human-labelled sample exists. I did not test length bias beyond noting 13 ERN answers over 3× the gold length on S rep1.
- **Fresh_v2 selection.** I did not re-derive how the 70 questions were chosen. The leak guard reports 0 overlap with all ban sets and 0 twin pairs.

## Ambiguities and questions

- **A1.** Is the weaker-of-two rule in H #12 binding for S? The plan §6 n=35 rule says refuted. The script follows only the ALL-gold half. This changes the S label.
- **A2.** For M, should a question-level pooled test be registered? The plan's pooling rule (dedupe by base id) is a no-op here, since fresh_v2 has no twin pairs. My question-level pooling gives directional.
- **A3.** What is "F3 overall"? No aggregation rule is written. I use the weakest of S and M.

## Outside the inventory

- **Exploratory pooled S+M(A72), rep1 ALL-gold:** 9/1, net +8 on n=52, floor 4.26, p≈0.022. With A75 in place of A72: 10/2, p≈0.039. These are hand-computed, not pre-registered, and the packs are not independent. They suggest F3 has directional support in aggregate. Do not use them to upgrade a label.
- **Rep2 patterns.** Every A75 rep1→rep2 flip went from correct to incorrect (1faac195, 9522, 18c2b244). Every A72 flip went the other way. This looks like noise but is worth noting.
- **Missing rep2 summaries.** The `checks/r1` summary files exist for rep1 only.

## What I checked and found clean

- **Reconciliation.** 9 runs, 35 rows each, status success. Same `qids_sha256` per set across NEM and ERN, and between A72-M and A75-M.
- **Pairing.** ALL-gold selection identical for both arms (29/23/24). Per-pack correct counts match the report (S 21/23/25, A72-M 15/20/23, A75-M 15/21/18).
- **Judge and parsing.** Judge model identical across runs. `parse_fallback` is false and `finish_reason` is `stop` in every row I read. Parse-failure rate is 0.0 in the rep1 summaries. Judge-call counts match the abstention counts (35 minus rule-scored abstentions).
- **Calls and cost.** All non-ok calls are retried 429s. Zero failed or discarded attempts. Cost is tabulated for ERN rep1 only.
- **Leak and set checks.** Leak guard shows 0 exact and 0 twin overlap for fresh_v2, and there are no base-id twin pairs in either set.

## Labels that may be recorded

| Scope | Label | Basis |
|---|---|---|
| S (A72-S) | **refuted** by the pin (rep1 all-rows +2 ≤ 2.87) | ALL-gold +3 (p=0.375) is directional. Record both, plus rep2 +4. If the owner prefers ALL-gold only, that needs a SPEC-CHANGE (#1). |
| M (A72-M) | **directional** | The table says confirmed. Not recordable as confirmed (#2, #4). |
| M (A75-M) | **directional** | ALL-gold p=0.125. |
| M (both packs) | **directional** | Weakest of packs and readings; one set of evidence. |
| F3 overall | **directional, M only**; S unsupported; **nothing confirmed** | Weakest of S and M (A3). |

**Scaling.** Proceeding to S2/S3 is acceptable as exploratory work, because no label is promoted. Do not treat ERN as proven stronger in the S2/S3 design. Add NEM rep2 (Phase 6) before any label above directional.

## Next steps

1. Fix the label aggregation in `scripts/s14_r1_report.py`: pass the all-rows reading through `label()`, take the weaker, and take the weakest across the M packs.
2. Get the owner's decision on A1, then record S as refuted by the pin or log the SPEC-CHANGE.
3. Record M and F3 as directional, with the mechanism notes from #3–#5.
4. Re-judge or hand-adjudicate the disputed M rows (f35224e0, 9d25d4e0, 51c32626, 18c2b244).
5. Regenerate the summaries with NEM and rep2 cost rows. Then run NEM rep2 before S2/S3.

**VERDICT: TRUSTWORTHY WITH CAVEATS.** Blocking: #1 (S label must follow the weaker-of-two rule; do not record "directional" for S without a SPEC-CHANGE). Not blocking, but do not record as confirmed: #2 (A72-M "confirmed" in the table). Report path: `audits/2026-11-30-audit-experiment-results-p1a-r1.md`. I did not write the file, so the parent needs to save this text there.
