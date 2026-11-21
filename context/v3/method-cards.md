# Method expectation cards — s10-error-analysis

Reference file for stage `s10-error-analysis`. Owner: Dmitry. Written 2026-11-21 against master `c8ab3fe` (merge of s09, 2026-11-09 02:11 MSK), from a read-only snapshot.
Sources: `context/v2/METHODS-v0.2.md` (method cards §3, mapping §7), `configs/archs/*.yaml` (the `prediction:` line and the real settings), `spec/stages/s09-new-runs/checks/{experiment-analytics-report,main-g1,main-g2,explore-main}.md`, `spec/stages/s08-minor-issues-and-run/checks/{pool120-summary.json,evidence-recall-ksweep.md,s06-reclass.json,strategy-status.json}`, `sets/lme-hard30.meta.json`.

## Conclusion
- 24 cards cover every main-track family: bounds, retrieval and ranking, unit size, query rewriting, reader and abstention prompts, memory construction, summary tree, graph and CRUD memory.
- Each card says what we **expected** the method to fix and where. s10 checks this against what the reader **really did** on the same questions, and gives each card a verdict: CONFIRMED / REFUTED / MIXED / NO SIGNAL / NOT FIRED / NOT RUN.
- Before s10, the data already points one way: on S, the gold evidence is almost always in context (A72 k=5: any-gold 97.5 % val40, 98.3 % pool120), but the reader fails to use it. So most retrieval cards predict little gain on S. Most reader cards predict gains that did not appear. s10 must explain *why*.
- Text marked **EXPECTATION** is our guess before the analysis. It is not a measured fact. Text marked **Observed** is copied from committed checks.

## How s10 uses these cards
1. The coding agents do **not** read these cards before they code a failure. This keeps the "why" free of our expectations.
2. After coding, the executor maps each card's "Should fix" list onto the final taxonomy. The categories may get new names, so this is a mapping step. The mapping is written down before any verdict.
3. For each arm that ran on hard30, s10 reads its wins and losses against A72 and applies the verdict rule in `brief.md#verdict-rule-for-cards`.
4. Every verdict quotes at least one reader output that shows the mechanism working or failing.

## Shared facts (all cards)
- **Baseline A72.** Session unit; hybrid in-repo Okapi BM25 + fastembed bge-small; RRF k=60; pool 50; top-5 sessions; relevance order; direct answer. Reader `nemotron-3.5-super-vl:free`. Judge `nemotron-3-ultra-550b-a55b:free`, batched, size 8.
- **Observed A72.** val40 31/40 (EPW 7, ABS 1, ASM 1). pool120 71/120 (EPW 16, ABS 17, ASM 16; MS 12/34, TR 17/34). hard30 16/30 in s09 (EPW 7, ASM 5, ABS 2; reading_fail 11, retrieval_fail 7). At set build (commit `b92807b`) A72 scored 10/30 on the same hard30 ids.
- **Observed retrieval ceiling.** A72 at k=5: any-gold 97.5 % / 98.3 %, all-gold 92.5 % / 83.3 % (val40 / pool120). At k=10: all-gold 97.5 % / 95.0 %, context ≈ 20k tokens.
- **Observed oracle.** A02 (gold sessions only) 18/30 on hard30, 6 wins / 4 losses vs A72. Perfect evidence lifts only +2.
- **Noise.** On hard30 one question = 3.3 points. A72 moved 10 → 16 on the same ids across commits. Nets of ±2 are inside that band. Two same-commit A72 val40 runs had 0 flips.
- **hard30 makeup.** 9 val40 movers, 17 pool120 A72 errors (6 EPW, 6 ABS, 5 ASM), 4 guards. TR is overweighted (13/30). It is a screen set, built from A72 errors, so it favours arms that fix A72's errors.
- **Auto failure classes** (`lme/metrics.py::failure_class`): `evidence_present_wrong` (EPW, all gold in context, answer wrong), `assembly_drop` (ASM, all gold ranked in the pool of 50, but some gold cut out of the top-k context), `retrieval_partial` (some gold not even ranked), `retrieval_miss` (no gold ranked), `abstention_error` (ABS, abstained when it should answer, or the reverse), `infra_error`, `unknown`. Note: for session-unit arms, ASM in practice means "a gold session was ranked 6–50", so it is a retrieval-depth failure, not a prompt-assembly bug.
- **Seed failure codes used in the cards** (names may change after open coding): `RET-MISS` gold not in context; `RET-PART` some gold sessions missing; `AGG` count or list is incomplete or double-counted with the evidence present; `TEMP` wrong date arithmetic or wrong event order; `STALE` older value used after an update; `BURIED` gold line present but ignored ("not mentioned"); `OVER-ABS` abstained with evidence present; `FALSE-ANS` answered an `_abs` question; `FORMAT` answer right in the reasoning but wrong or missing after `ANSWER:`; `JUDGE` verdict wrong; `GOLD` gold doubtful.

## Card index
| # | Arm | Family | One-line change vs A72 | hard30 (net vs A72) | Calls hard30 |
|---|---|---|---|---|---|
| 1 | A72 | baseline | — | 16/30 | 34 |
| 2 | A02 | bound | gold sessions only (oracle file) | 18/30 (+2, 6/4) | 34 |
| 3 | A01 | bound | full S history (~115k tokens), no retrieval | 14/30 (−2, 5/7) | 34 |
| 4 | A03 | bound | full history + Chain-of-Note + JSON | 16/30 (0, 6/6) | 34 |
| 5 | A04 | bound | no history (closed book) | 1/30 (−15, 1/16) | 34 |
| 6 | A75 | retrieval depth | k=10 sessions | 14/30 (−2, 2/4) | 34 |
| 7 | A47 | retrieval | dense only (no BM25) | 12/30 (−4, 1/5) | — |
| 8 | A48 | ranking | cross-encoder rerank of pool 50 | 12/30 (−4, 2/6) | 34 |
| 9 | A50 | ranking | MMR diversity, λ 0.7 | 13/30 (−3, 1/4) | 34 |
| 10 | A73 | assembly | chronological order + date headers | 10/30 (−6, 1/7) | — |
| 11 | A82 | unit | user turns, k=10 | 18/30 (+2, 6/4) | 34 |
| 12 | A81 | unit | rounds, k=10 | 14/30 (−2, 4/6) | 34 |
| 13 | A74 | unit (scoring) | session scored by best ~400-token piece | 14/30 (−2, 5/7) | 34 |
| 14 | A77 / A76 / A78 | query | HyDE / decomposition + k=10 / multi-query | 15 / 15 / 14 (−1 / −1 / −2) | — |
| 15 | A62 | reader | temporal reasoning prompt, chrono, dates | 17/30 (+1, 4/3) | 34 |
| 16 | A63 | reader | enumerate-then-count, k=20 | 11/30 (−5, 3/8) | — |
| 17 | A38 | reader | chain of thought | 11/30 (−5, 1/6) | — |
| 18 | A64 / A41 | abstention | verbal confidence gate / RRF-score gate | 12/30 (−4) / 10/30 (−6) | — |
| 19 | A79 | answer | self-consistency n=3 + abstain | 10/30 (−6, 0/6) | — |
| 20 | A80 | answer | second-pass verification may abstain | 9/30 (−7, 1/8) | — |
| 21 | A59 | construction | dated facts, batch 10, newest-wins, facts first | 17/30 (+1, 4/3) | 358 |
| 22 | A14 / A16 | construction | fact-augmented keys / fact+date keys | not run | — |
| 23 | A61 | summary tree | 2-layer session + period summaries | 13/30 (−3, 3/6) | 218 |
| 24 | A22 / A23 / A18 / A19 | graph + editable memory | entity graph walk / PPR / CRUD / validity | not run | — |

"—" in Calls = not copied into the s09 check tables; read it from the run manifest.

---

## L0 · Baseline and bounds

### 1 · A72 — hybrid session retrieval (baseline)
- **Changes:** — (reference arm).
- **Mechanism:** BM25 catches exact words; dense catches paraphrase; RRF fuses ranks; top-5 whole sessions go to the reader with dates.
- **Expected strengths (EXPECTATION):** single-session questions (IE) with distinctive words; KU when the newest session ranks high.
- **Expected weak spots (EXPECTATION):** MS questions whose evidence spreads over more than 5 sessions (`RET-PART`, shows as ASM); TR questions that need dates from several sessions; long sessions where the gold line is one turn in ~2k tokens (`BURIED`).
- **Observed:** see Shared facts. EPW is the largest A72 failure class on val40 and hard30; on pool120 EPW, ABS and ASM are about equal (16/17/16).
- **What s10 must answer:** for the A72 failures, which share is reading (`AGG`, `TEMP`, `STALE`, `BURIED`, `OVER-ABS`) vs retrieval depth (ASM) vs judge or gold problems.

### 2 · A02 — oracle evidence (gold sessions only)
- **Changes:** reader sees only the gold sessions, in date order. Not deployable (reads the oracle file).
- **Mechanism:** removes every retrieval error and all distractor sessions.
- **Should fix (EXPECTATION):** all `RET-MISS`, `RET-PART`, ASM; also much of `BURIED`, because the context is short.
- **Predicted vs A72 (EXPECTATION):** large gain (we expected near the val40 rate, ~0.75+); all ASM rows flip to correct unless they are also reading errors.
- **Cost:** 1 read per question; tiny context.
- **Falsified if:** A02 fails on rows where A72 is correct, with the gold line visible in both contexts. That means the reader is unstable, not the retrieval weak.
- **Observed:** 18/30, 6 wins / 4 losses. **Status before s10: largely REFUTED** on size. The 4 losses are the most informative rows in the stage: same evidence (or less), worse answer.
- **What s10 must answer:** what the 12 A02 failures are (reading types, judge, gold). If they are mostly `AGG`/`TEMP`, the ceiling is the reader, and every memory method on S is capped by it.

### 3 · A01 — full history in context
- **Changes:** no retrieval; all ~45 sessions (~115k tokens) in date order.
- **Mechanism:** nothing can be missed by retrieval; the reader must find the needle itself.
- **Should fix (EXPECTATION):** `RET-MISS`, `RET-PART`, ASM.
- **Should hurt (EXPECTATION):** `BURIED` and `AGG` (lost in the middle; many distractors).
- **Predicted vs A72 (EXPECTATION):** lower overall; wins on ASM rows, losses on EPW rows.
- **Cost:** 1 read per question at ~115k input tokens.
- **Falsified if:** A01 wins are not ASM/RET rows, or its losses are not `BURIED`-type.
- **Observed:** 14/30, 5/7. Direction as expected; mechanism unchecked.

### 4 · A03 — full history + Chain-of-Note + JSON
- **Changes:** A01 plus a note per item and a JSON memory block (config `con: true`, `json: true`, parent A01). The s09 report calls it "full + Chain-of-Note".
- **Mechanism:** notes force the reader to look at every item, so buried lines surface; the paper reports CoN + JSON helps even with oracle retrieval.
- **Should fix (EXPECTATION):** `BURIED`, `AGG` vs A01.
- **Predicted:** better than A01, near A72.
- **Cost:** same calls as A01; many more output tokens.
- **Falsified if:** the notes mention the gold item as relevant and the final answer still ignores it (then the failure is aggregation, not search).
- **Observed:** 16/30, 6/6 vs A72; +2 vs A01. **Weak support**; 12 discordant rows hide two opposite effects.

### 5 · A04 — closed book
- **Changes:** no history.
- **Mechanism:** sanity floor; only `_abs` questions can be right.
- **Predicted:** ~0 except abstention rows.
- **Observed:** 1/30. **CONFIRMED** (sanity). The single correct row should be an `_abs` row or a guessable fact; s10 checks which.

---

## L1 · Retrieval depth and ranking

### 6 · A75 — k=10 sessions
- **Changes:** top-10 instead of top-5 sessions.
- **Mechanism:** more sessions → all-gold recall up (pool120 83.3 % → 95.0 %); context doubles to ~20k tokens.
- **Should fix (EXPECTATION):** ASM and `RET-PART` rows, mainly MS.
- **Should hurt (EXPECTATION):** `BURIED`, `AGG` (more distractors).
- **Predicted vs A72:** wins on ASM rows of MS; losses on EPW rows of single-session types. Net small.
- **Cost:** same calls; ~2× read tokens.
- **Falsified if:** A75 does not win the ASM rows where k=10 brings the missing gold in. Then more evidence does not help this reader.
- **Observed:** 14/30, 2/4. Net −2. **Suspected REFUTED**: the retrieval gain did not convert. s10 checks the ASM rows one by one.

### 7 · A47 — dense only
- **Changes:** remove BM25; fastembed bge-small alone.
- **Mechanism:** loses exact-word matches (names, numbers, rare words).
- **Should hurt (EXPECTATION):** questions with rare names or numbers (`RET-MISS`, `RET-PART`).
- **Predicted:** below A72.
- **Falsified if:** A47 losses are reading-type rows with identical evidence (then the loss is reader noise, not retrieval).
- **Observed:** 12/30, 1/5. Direction as expected; mechanism unchecked.

### 8 · A48 — cross-encoder rerank
- **Changes:** MS-MARCO MiniLM cross-encoder reranks the pool of 50; top-5.
- **Mechanism:** finer query–item matching. Pitfall in METHODS: trained on web QA, truncates at 512 tokens, so long chat sessions are judged on their head only.
- **Should fix (EXPECTATION):** `RET-PART` on IE questions.
- **Risk (EXPECTATION):** pushes out gold sessions whose evidence sits late in a long session.
- **Predicted:** small gain on IE; we did not predict a loss.
- **Falsified if:** losses are rows where rerank dropped a gold session that A72 had in its top-5.
- **Observed:** 12/30, 2/6. **Suspected REFUTED.** s10 checks whether the losses are context changes (gold dropped) or reader noise with the same gold.

### 9 · A50 — MMR diversity
- **Changes:** MMR (λ 0.7) over the pool instead of plain top-5.
- **Mechanism:** fewer near-duplicate sessions → more distinct sessions for MS.
- **Should fix (EXPECTATION):** `RET-PART` and ASM on MS.
- **Risk:** drops a second gold session that looks like the first (KU questions need both old and new values).
- **Predicted:** gain on MS; neutral elsewhere.
- **Falsified if:** MS ASM rows stay wrong with MMR, or losses are KU rows where the update session was cut.
- **Observed:** 13/30, 1/4. **Suspected REFUTED.**

### 10 · A73 — chronological order with date headers
- **Changes:** context sorted by date (not relevance), dates kept.
- **Mechanism:** helps "before/after" and "latest value" reasoning; loses the relevance cue of position.
- **Should fix (EXPECTATION):** `TEMP` order errors, `STALE`.
- **Predicted:** gain on TR and KU.
- **Falsified if:** TR/KU rows are not among the wins.
- **Observed:** 10/30, 1/7 (−6, 1 guard loss). **Suspected REFUTED.** One question: did the strongest session move from position 1 to the middle and get ignored (`BURIED`)?

---

## L2 · Unit granularity

### 11 · A82 — user-turn units, k=10
- **Changes:** index single user turns (both roles not included), retrieve 10 turns; the reader sees turns, not whole sessions.
- **Mechanism:** the context is much shorter and almost all signal. It is the closest deployable thing to "cleaning".
- **Should fix (EXPECTATION):** `BURIED`, part of `AGG` (evidence lines are side by side), single-session-user questions.
- **Should hurt (EXPECTATION):** single-session-assistant questions (the answer is in an assistant turn), and questions where the meaning needs the assistant reply.
- **Predicted vs A72:** gain on SSU and MS with short evidence; losses on SSA.
- **Cost:** same calls; small context.
- **Falsified if:** A82 wins are not `BURIED`/`AGG` rows, or its losses are not SSA or context-dependent rows.
- **Observed:** 18/30, 6/4. Ties the oracle. **Supports the "less noise helps" idea, unchecked.** This is the most important card to verify, because it points to the reader-side direction (cleaning, extraction).

### 12 · A81 — round units, k=10
- **Changes:** user turn + next assistant turn per item.
- **Mechanism:** LongMemEval found rounds better than sessions; keeps assistant replies.
- **Should fix (EXPECTATION):** same as A82 plus SSA.
- **Predicted:** at least as good as A82.
- **Falsified if:** A81 loses rows that A82 wins with the same gold turn retrieved. Then long assistant text re-introduces noise.
- **Observed:** 14/30, 4/6. **REFUTED on direction** vs our expectation (A81 < A82). s10 checks the rows where A82 and A81 disagree.

### 13 · A74 — session pieces (scoring only)
- **Changes:** a session is scored by its best ~400-token piece; the reader still sees whole sessions.
- **Mechanism:** better ranking of long sessions; context unchanged.
- **Should fix (EXPECTATION):** ASM where a long gold session ranked low.
- **Predicted:** small gain. A 0-call screen already showed all-gold 90.0 % vs A72 92.5 % on val40.
- **Falsified if:** wins are not ASM rows.
- **Observed:** 14/30, 5/7. Context changes did not help. 12 discordant rows with the same unit type → good noise probe.

---

## L4 · Query side

### 14 · A77 HyDE · A76 decomposition + k=10 · A78 multi-query
- **Changes:** one LLM call per question rewrites the query: a fake answer passage (A77), 1–4 sub-queries (A76, k=10), 3 paraphrases (A78). Fused by RRF.
- **Mechanism:** fixes word mismatch between question and stored text.
- **Should fix (EXPECTATION):** `RET-MISS`, `RET-PART`; A76 aims at MS counting (one sub-query per item).
- **Predicted:** small gains at best on S, because any-gold recall is already ~98 %.
- **Falsified if:** these arms win rows whose context did not change. Then the "win" is reader noise.
- **Observed:** A77 15/30 (4/5), A76 15/30 (5/6; +1 vs A75), A78 14/30 (1/3, 1 guard loss). **As predicted for S: no gain.** On legal, HyDE lifted R@4 15.5 → 45.9 but H1 reading stayed at 75 % (6/6). Same pattern: retrieval moves, answers do not.

---

## L5–L6 · Reader prompts and answer policies

### 15 · A62 — explicit temporal reasoning
- **Changes:** chronological order, `[YYYY-MM-DD]` headers, question date at top and end, prompt "list dated events, compute differences step by step, then ANSWER". Three factors change at once (order, dates, prompt).
- **Mechanism:** forces the reader to write the dates down before doing arithmetic.
- **Should fix (EXPECTATION):** `TEMP` on TR rows (13/30 of hard30 are TR).
- **Should hurt (EXPECTATION):** non-TR rows if the long reasoning breaks the answer format (`FORMAT`).
- **Predicted vs A72:** clear gain on TR; neutral elsewhere.
- **Falsified if:** TR rows with correct dates in the reasoning still end in a wrong answer, or TR wins are few.
- **Observed:** 17/30, 4/3. TR reasoning fired on 13/13 TR rows. **Weak.** s10 reads the reasoning text of all 13 TR rows: where does the chain break (wrong event picked, wrong date, wrong arithmetic, right answer lost after `ANSWER:`)?

### 16 · A63 — enumerate then count
- **Changes:** k=20, dedupe by session, prompt "list every matching item with session and date, remove duplicates, then count". Three factors change (k, dedupe, prompt).
- **Mechanism:** makes aggregation explicit, so missed and double-counted items show up.
- **Should fix (EXPECTATION):** `AGG` on MS rows.
- **Should hurt (EXPECTATION):** non-MS rows (prompt applied to all 30 rows; k=20 adds noise).
- **Predicted:** gain on MS; some loss elsewhere.
- **Falsified if:** the enumerated list is complete and the count is still wrong, or the list misses items that are in context.
- **Observed:** 11/30, 3/8, 1 guard loss; reasoning fired on 30/30. **Suspected REFUTED.** The lists in the raw output are direct evidence for `AGG` sub-types (missed item vs double count vs wrong scope). High-value card for the reader direction.

### 17 · A38 — chain of thought
- **Changes:** "think step by step, then ANSWER".
- **Mechanism:** more reasoning tokens; METHODS says it helps TR arithmetic.
- **Should fix (EXPECTATION):** `TEMP`, some `AGG`.
- **Predicted:** small gain.
- **Falsified if:** CoT rows reach the right answer in the reasoning but the parsed answer is wrong (`FORMAT`), or CoT talks itself into abstaining.
- **Observed:** 11/30, 1/6. **Suspected REFUTED.** Check `FORMAT` and `OVER-ABS` in the losses.

### 18 · A64 verbal-confidence gate · A41 RRF-score gate
- **Changes:** abstain if confidence < τ (A64: verbal, τ 0.4; A41: normalised RRF score, τ 0.55).
- **Mechanism:** turn wrong answers into abstentions.
- **Should fix (EXPECTATION):** `FALSE-ANS` on `_abs` rows.
- **Should hurt (EXPECTATION):** rows where the answer was right but confidence low (`OVER-ABS`).
- **Predicted:** small gain on ABS; small loss elsewhere.
- **Falsified if:** gates fire mostly on correct answers.
- **Observed:** A64 12/30 (1/5; 5/30 under 0.4); A41 10/30 (0/6; abstained 5/30). **REFUTED on direction:** both gates removed more right answers than wrong ones. s10 checks whether the 6 hard30 `_abs`-type rows were helped at all.

### 19 · A79 — self-consistency n=3 + abstain
- **Changes:** 3 samples (temperature 0.7); majority answer; abstain if agreement < 0.34.
- **Mechanism:** disagreement = uncertainty.
- **Should fix (EXPECTATION):** random reader slips, `FALSE-ANS`.
- **Predicted:** small gain; 3× read cost.
- **Falsified if:** losses are rows where 2 of 3 samples were right but normalisation split the votes (string mismatch), or the sampled answers are worse than the temperature-0 answer.
- **Observed:** 10/30, 0/6. **REFUTED.** Check vote normalisation first (`FORMAT`/infra) before calling it a reader effect.

### 20 · A80 — verification second read
- **Changes:** a second read checks the first answer against the context and may abstain.
- **Mechanism:** catches unsupported answers.
- **Should fix (EXPECTATION):** `FALSE-ANS`.
- **Predicted:** gain on ABS rows.
- **Falsified if:** the verifier rejects answers that the context supports (`OVER-ABS`).
- **Observed:** 9/30, 1/8. **REFUTED.** The verifier text explains its rejections; those quotes show what the model believes "supported" means.

---

## L2/L3 · Memory construction

### 21 · A59 — dated fact extraction, facts first
- **Changes:** at write time, the writer extracts dated facts in batches of 10 sessions; newest-wins rule marks older facts superseded; at read time facts are retrieved first (k=10) and raw text added below a score threshold.
- **Mechanism:** short, dated, standalone facts → easier counting, dating and update handling.
- **Should fix (EXPECTATION):** `AGG` (facts are listable), `TEMP` (dates attached), `STALE` (superseded tag).
- **Should hurt (EXPECTATION):** SSA and preference questions (exact wording lost); any fact the writer dropped (`WRITE-DROP`, a new code only this family can have).
- **Predicted vs A72:** gain on MS, TR, KU.
- **Cost:** 358 real calls on hard30 (≈10× A72).
- **Falsified if:** the A59 wins are not MS/TR/KU, or many A59 failures trace to a fact missing from `items/<qid>.jsonl` (writer loss) rather than reading.
- **Observed:** 17/30, 4/3. **Weak.** s10 checks the writer items for every A59 failure: is the gold fact stored? stored with the right date? marked superseded wrongly?

### 22 · A14 fact-augmented keys · A16 fact + date keys
- **Changes:** A14: key = round text + extracted facts; value = raw round. A16: key = fact + date; value = round; chrono order. Both batch 3, k=10.
- **Mechanism:** retrieval matches on clean facts but returns original text (LongMemEval's best indexing recipe). A16 adds date anchors for TR/KU.
- **Should fix (EXPECTATION):** `RET-PART` (A14); `TEMP`, `STALE` (A16).
- **Predicted on S (EXPECTATION):** little gain, because retrieval is near ceiling. Predicted on M: real gain, because retrieval gets hard.
- **Observed:** **NOT RUN.** Deferred in s09. s10 can still estimate how many A72 failures are in their target codes, which bounds their possible gain on S.

### 23 · A61 — two-layer summary tree
- **Changes:** layer 1 = one ≤ 80-token dated summary per session; layer 2 = period summaries over 8 sessions; retrieve top-2 periods → top-5 sessions → raw turns.
- **Mechanism:** coarse-to-fine search; good for long histories.
- **Should fix (EXPECTATION):** `RET-PART` on MS over many sessions (more useful on M).
- **Risk:** a summary drops the detail, so the right session is never opened.
- **Predicted on S:** neutral or slight loss.
- **Cost:** 218 real calls on hard30.
- **Falsified if:** losses are reading-type with the same gold sessions (then the tree is not the cause).
- **Observed:** 13/30, 3/6. Direction as predicted for S; cost high. s10 checks whether the losses come from summaries that omit the gold detail.

### 24 · A22 graph walk · A23 PPR · A18 CRUD · A19 validity intervals
- **Changes:** A22: entity–session graph from extracted facts, 1-hop walk adds up to 5 sessions. A23: personalised PageRank over the graph. A18: LLM ADD/UPDATE/DELETE/NOOP over a fact store. A19: A18 with valid-from/valid-to (no hard delete).
- **Mechanism:** A22/A23 connect sessions that mention the same entity (MS). A18/A19 keep the current value (KU) and, with A19, the history (TR).
- **Should fix (EXPECTATION):** `RET-PART` and `AGG` on entity-centred MS (A22/A23); `STALE` (A18/A19).
- **Risk:** entity-linking errors (A22/A23); wrong DELETE loses true facts (A18).
- **Predicted on S:** small; on M: larger.
- **Observed:** **NOT RUN.** Configs exist (`max_calls` 450 each). s10 counts A72/A02 failures coded `STALE` and entity-centred `AGG` to bound their value.

---

## Pre-analysis summary (EXPECTATION vs Observed, before s10)
| Expectation | Observed so far | Open question for s10 |
|---|---|---|
| Retrieval methods help (rerank, MMR, k=10, rewrites) | none beat A72 | Did context change on the discordant rows, or is it reader noise? |
| Oracle evidence ≈ solves most errors | +2 only | What are the A02 failures? |
| Less noise helps (turns) | A82 +2, A81 −2 | Do A82 wins come from shorter context? Why do rounds lose? |
| Explicit reasoning helps TR / MS (A62, A63, A38) | A62 +1, A63 −5, A38 −5 | Where in the reasoning chain does it break? |
| Abstention gates reduce false answers | all lost (−4 to −7) | Are wrong answers even low-confidence? |
| Dated facts help MS/TR/KU (A59) | +1 at 10× cost | Writer loss or reader loss? |
