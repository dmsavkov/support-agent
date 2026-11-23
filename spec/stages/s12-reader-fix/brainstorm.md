# Reader-methods brainstorm (not a spec)

Owner: Dmitry. Written 2026-11-21 (Europe/Moscow, UTC+3). 0 OpenRouter / LLM API calls. This is a broad inventory of *ideas*, mapped to the s10 error types, so a later stage can pick a short list. It is not a stage brief and it does not choose the next arms.

Sources actually opened: repo theory (`context/v2/METHODS-v0.2.md`, `context/v3/method-cards.md` on master, `spec/PROJECT.md`, `lme/prompts.py` on master, reader-arm YAMLs, `lme/route.py`); early theory (`/workspace/learning-guide/guide.html` and its PDF pool; METHODS catalogue); s10 short report on GitHub (`spec/stages/s10-error-analysis/errors-report.md`) and the independent validation (`/workspace/sa-guide/s10-validation/validation.md`); LongMemEval PDF (`2410.10813`) plus its HTML; arXiv/web pages for Chain-of-Note, Chain-of-Table, PAL, Program of Thoughts, R-Tuning, Self-Ask, least-to-most, TimeQA, TRAM, and the abstention survey PDF (`2407.18418`).

---

## 1. Top-line: the most promising idea families

The bottleneck on S is reading, not retrieval. A72 already puts some gold in context on almost every question (any-gold ~98% on pool120). The failures that remain, even with an oracle or a short context, are: illegal abstention, stopping after the first addend, messy date arithmetic, and sometimes using an old value after an update. Dmitry’s point is right: the packed context is genuinely hard (several dates, several addends, updates), so *structuring the context before answering* is a better bet than “the model should just try harder.”

These eight families are the ones I would take seriously. Order is “try first,” not a final ranking.

1. **Type-aware abstention rules (almost free).** The default reader prompt tells the model to abstain whenever “the records do not contain the answer.” LongMemEval has *zero* official abstention items among preference questions, so every preference abstention is a model error. A72’s hard30 score is also inflated because the batched judge accepted five illegal abstentions. A hard rule — abstain only on official `_abs` items, and never treat a preference question as unanswerable if any like/dislike cue is present — is the cheapest way to cut OVER-ABS. Risk: more OVER-ANS on the few true `_abs` questions (only 3 such rows were coded). Falsify on saved contexts, ~30–120 calls.

2. **Structure the packed context, then answer.** Build a working object from the sessions *before* the final answer: a dated event timeline, a list of every matching item with ids, a “current value / previous value” table, or a small fact table. This is what A62 already does in prose for dates (stable CONFIRMED) and what A63 tried for counting (REFUTED *as a global prompt*, with k=20 on every question). The mechanism still matches the errors: 17 of 20 AGG rows were stop-after-first-addend, with later amounts still in context. A stronger version does the listing as a required structured object (or even a real table), then a separate compose step. This is the family that best matches Dmitry’s “batch operations over the context.”

3. **Route the reader by question type.** The repo already has G-TEMPORAL, G-AGG, G-KU, G-PREF and a router (`lme/route.py`). A62 and A63 were tested *globally* (same prompt on all 30 hard questions), which is the wrong test for this idea. Oracle routing (A71) and rule routing (A53) ran only on debug8, both 5/8, inconclusive. If A62’s gain is real on temporal questions and A63’s list-then-count is harmful on non-count questions, routing is how you keep the gain and drop the harm. Cost: 0 extra calls with the rule classifier, +1 with an LLM classifier.

4. **Extract-then-reason, including the paper setup we never ran.** Chain-of-Note asks the model to write a note per item, then answer (Yu et al., 2023, arXiv 2311.09210). LongMemEval found CoN + JSON helps *oracle* reading by up to about 10 points (Wu et al., ICLR 2025). Our A03 tested CoN+JSON on the *full* ~115k-token history, not on oracle sessions, and was REFUTED. In the same paper, CoN on full S even *hurt* Llama-3.1-70B (0.334 → 0.286). So A03 does not refute the paper’s oracle finding. The missing cheap test is CoN+JSON (or a two-call extract-then-compose) on *saved A02 / A72 contexts*.

5. **Program or tool use for the arithmetic, after the facts are listed.** Once items and dates are extracted, do not let the model add $200+$100 or compute “how many months between May and November” in prose. Emit a tiny Python snippet or a date table and run it (PAL, Gao et al., 2023, arXiv 2211.10435; Program of Thoughts, Chen et al., arXiv 2211.12588). This targets the TEMP subtypes interval-arithmetic (11) and missed-subtraction (6), and AGG undercounts. Cost: still 1 reader call plus a free interpreter, or 2 if extract and code are separate. Needs Dmitry’s OK to run code in the harness.

6. **Read-time facts / latest-wins, without a full memory rewrite.** A59 (dated facts, newest-wins, facts first) was CONFIRMED on hard30 but with a fragile leave-one-out and ~10× write cost. A cheaper cousin does the same job *at read time* on the already retrieved sessions: extract dated facts from the packed context, mark superseded values, then answer. That is a 2-call reader method and can be replayed on saved contexts. It targets STALE (13 rows) and also helps AGG/TEMP. The write-time versions (A18/A19, not run) stay relevant for M.

7. **A redesigned check, not the A80/A64/A79 gates we already have.** Self-consistency, verbal confidence, retrieval-score gates, and the A80 verifier all *increased* abstention and lost to A72. The idea of a second look is not dead; the current gates are. A useful checker may only replace an answer with another answer supported by listed evidence, and may abstain only on `_abs` items. Anything that can turn a correct answer into “I don’t have enough information…” will probably fail again.

8. **A ceiling test with a stronger or “thinking” reader, same contexts.** If a reasoning model with low effort, or a stronger non-free model, still fails the same TEMP/AGG items on the same packed memory, the problem is the representation, not the model. If it sails through, we know how much of the gap is “this particular Nemotron reader.” Cost: 1 call per question, possibly more output tokens. Needs a decision on spend.

What I would *not* put near the top: raising k, lost-in-the-middle reordering, global CoT, global enumerate-then-count, and the current abstention gates. Those have already been tested, or the validation already cut them down.

---

## 2. Full idea inventory

Cost is *reader-side requests per question*, judge excluded. “Saved-context replay” means reuse the packed `<memory>` from `results/lme/<arm>/<ts>/prompts.md` and change only the instructions. That is the cheap falsification path.

### 2.1 Prompt rules

**R1. Remove or narrow the abstention sentence.**
- What: the default `INSTR_DIRECT_V1` (and almost every other template in `lme/prompts.py`) says: if the records do not contain the answer, reply exactly with the abstain text. Drop that clause, or allow it only when the question looks like an official `_abs` item (or when no concrete cue is present).
- Targets: OVER-ABS (85 rows; preference 27, multi-session 26, temporal 18).
- Exists?: the sentence is in the default template. No arm has tested “same context, no abstain clause.” A64/A41/A79/A80 add *more* abstention, not less.
- Cost: 1/q (replay).
- Risk: OVER-ANS on true `_abs` (rare in the coded data: 3 rows, one qid).
- Falsify: replay default vs no-clause vs “abstain only if `_abs`-shaped and no cue” on the ~25 OVER-ABS questions plus the official `_abs` items.

**R2. “If you found any matching item, you must answer.”**
- What: a positive rule, not only the removal of the negative one. If a number, date, name, or preference cue is in the notes, answering is mandatory.
- Targets: OVER-ABS, especially A63 cases where the model listed both numbers and then abstained.
- Exists?: new (prompt only).
- Cost: 1/q.
- Risk: forced answers on partial evidence (GOLD_PARTIAL rows). Exclude those from the reader-only score.
- Falsify: same replay as R1; count how often a listed item is followed by an abstention.

**R3. “Do not stop after the first number / first session.”**
- What: an explicit “keep scanning” rule aimed at the `includes_pos1` pattern (gold in position 1 *and* later addends). Validation found this, not classic lost-in-the-middle.
- Targets: AGG (17/20 undercount).
- Exists?: A63 is a stronger form of this; a one-line rule is weaker and untested.
- Cost: 1/q.
- Risk: low. May be too weak on its own (A63 already asked for a full list and still failed often).
- Falsify: replay on the AGG qids (`ef9cf60a`, `3a704032`, `67e0d0f2`, …). Compare list completeness, not only the final number.

**R4. A62-style date arithmetic, applied only where needed.**
- What: “list each dated event (header ISO date *and* in-text relative phrase), compute against `Current date`, then ANSWER.” Already in `INSTR_TEMPORAL_V1`.
- Targets: TEMP (event-order 13, interval arithmetic 11, missed subtraction 6).
- Exists?: A62, hard30 17/30, +1 vs A72, mechanism fired on 13/13 TR rows, verdict CONFIRMED and leave-one-out stable.
- Cost: 1/q, no extra call.
- Risk: on non-TR questions the long reasoning can wander (A62’s expected weak spot). That is why this belongs with routing (2.8).
- Falsify: already partly done. Next test: the A62 tail on *default* A72 packed memory (validation suggestion), and A62 only on TR vs on all questions.

**R5. “Latest dated mention wins” as a standalone rule.**
- What: `INSTR_KU_V1` already says this. Apply it on knowledge-update questions, or always as a default.
- Targets: STALE (13 rows).
- Exists?: prompt exists; routing would apply G-KU; A49/A59 do a related job in the store. Not isolated on hard30.
- Cost: 1/q.
- Risk: wrong if the “latest” mention is a plan or a hypothetical, not an update.
- Falsify: replay on the 6 STALE qids with and without the rule; check whether the chosen date is the later one.

**R6. Preference: infer likes/dislikes, never abstain just because the user asked for a recommendation.**
- What: `INSTR_PREF_V1` already asks for a personalised answer, but it still includes the abstain sentence. Rewrite it so a recommendation request is answerable from any preference cue.
- Targets: OVER-ABS on preference (27 rows); the two PREF “generic-not-personal” rows.
- Exists?: G-PREF prompt exists; never scored on hard30 as a routed branch.
- Cost: 1/q.
- Risk: generic advice when the cue is weak; still better than abstaining.
- Falsify: replay the preference OVER-ABS qids (`32260d93`, `d6233ab6`, …).

**R7. Ordinary chain-of-thought (“think step by step”).**
- What: `INSTR_COT_V1` / A38.
- Targets: intended TEMP and some AGG.
- Exists?: A38, 11/30, 1/6 vs A72, REFUTED (stable). CoT often talked itself into abstaining.
- Cost: 1/q.
- Risk: OVER-ABS, FORMAT (right reasoning, wrong `ANSWER:` line). Already observed.
- Falsify: already falsified *as a global default* on this reader. I would not rerun it alone.

### 2.2 Answerability / abstention gating

**A1. Separate “can this be answered?” from “what is the answer?”**
- What: first call (or first section) returns answerable / not, with a short evidence list; second call answers only if answerable. Official `_abs` items should be the only “not.”
- Targets: OVER-ABS and OVER-ANS, if the gate is type-aware.
- Exists?: not as a clean two-step. A80 is a *post-hoc* verifier that may replace the answer with the abstain text — and it did that too often (9/30, 1/8, NO SIGNAL / directionally worse).
- Cost: 2/q.
- Risk: a conservative gate recreates A80. The first step must be biased toward “answerable” whenever a cue exists.
- Falsify: on saved contexts, compare (a) current prompt, (b) two-step with a conservative gate, (c) two-step with the “cue ⇒ answerable” rule. Watch OVER-ANS on `_abs`.

**A2. Verbalized confidence + threshold (G-CALIB / A64).**
- What: model outputs `CONFIDENCE: 0–1`; abstain if below τ (A64 used 0.4).
- Targets: intended FALSE-ANS / OVER-ANS.
- Exists?: A64 12/30 (−4); 5/30 fell under 0.4. REFUTED on direction: the gate removed more right answers than wrong ones. NO SIGNAL under the strict s10 rule (too few target rows). Literature already warns that verbal confidence clusters high and is poorly calibrated (METHODS cites this; Geng et al. survey in the learning guide; “Can LLMs Express Their Uncertainty?”, arXiv 2306.13063, in the PDF pool).
- Cost: 1/q.
- Risk: OVER-ABS. Already observed.
- Falsify: already done. A risk–coverage *curve* on saved runs is still worth plotting at 0 calls, but I would not spend new calls on a new τ.

**A3. Retrieval-score threshold (G-SCORE / A41).**
- What: abstain if the top fused score is low (A41, τ 0.55).
- Targets: intended thin-evidence wrong answers.
- Exists?: A41 10/30 (−6), abstained 5/30, 0 wins. NO SIGNAL / directionally worse. Also a poor fit on S, where retrieval is already saturated.
- Cost: 0 extra (can be applied to saved scores).
- Risk: OVER-ABS. Already observed.
- Falsify: already done. On M it might become useful; not a reader fix for S.

**A4. Self-consistency as a confidence (G-SC / A79, A40).**
- What: 3 samples at temperature 0.7; majority vote; abstain if agreement < 0.34 (Wang et al., 2022, arXiv 2203.11171).
- Targets: intended random slips and FALSE-ANS.
- Exists?: A79 10/30, 0/6, NO SIGNAL / REFUTED as a package with the abstain rule.
- Cost: 3/q.
- Risk: string-normalization splits votes; sampling may be worse than temperature-0; the abstain-on-disagreement rule drives OVER-ABS.
- Falsify: already done as packaged. A cleaner test (only if we have leftover budget): majority *without* the abstain threshold, and a manual check that votes are not split by phrasing.

**A5. Training-time refusal (R-Tuning and similar).**
- What: fine-tune the model to say “I don’t know” when it does not know (Zhang/Diao et al., arXiv 2311.09677). The abstention survey (Wen et al., arXiv 2407.18418) reviews this family.
- Targets: OVER-ANS in general; not our OVER-ABS problem (we already abstain too much).
- Exists?: not in the repo. Out of scope unless Dmitry wants to train a reader.
- Cost: a training run, then 1/q.
- Risk: would likely *increase* OVER-ABS on this benchmark.
- Falsify: do not start here.

**A6. Conformal / semantic-entropy sets (training-free calibration).**
- What: abstain or return a set when uncertainty is high (learning-guide PDF pool: conformal LM, arXiv 2306.10193; semantic uncertainty, 2302.09664; semantic entropy probes, 2406.15927).
- Targets: OVER-ANS, not OVER-ABS.
- Exists?: G-RC risk–coverage evaluation is specified in METHODS; not used as a production gate beyond A64/A41.
- Cost: several samples per question (often 5–10).
- Risk: expensive; same bias toward more abstention.
- Falsify: only after a no-illegal-abstention prompt is in place, and only if we care about OVER-ANS on `_abs`. Not first.

### 2.3 Extract / notes-first

**E1. One-call Chain-of-Note (F-CON).**
- What: for each record, write `NOTE <id>: …`, then reason over the notes, then ANSWER (`INSTR_CON_V1`). One call. The original CoN paper trains this behaviour; we only prompt it.
- Targets: buried items, AGG (if notes list every addend), some TEMP. In the CoN paper, notes are also used to say “unknown” on irrelevant docs — that part is dangerous for us.
- Exists?: A03 = full history + CoN + JSON, 16/30, 6/6 vs A72, REFUTED. Config parent is A01 (`F-FULL`), not the oracle. A34 (CoN on retrieved hybrid) exists in configs; it is not on the s10 hard30 board.
- Cost: 1/q, more output tokens.
- Risk: notes say “relevant” and the answer still ignores them; notes encourage abstention; on very long context, CoN can hurt (LongMemEval, Llama-3.1-70B on full S).
- Falsify: (i) CoN+JSON on *saved A02 contexts* (the paper setup, never run); (ii) CoN on saved A72 top-5 contexts (what A34 was meant to be). About 30–60 calls.

**E2. Two-call extract-then-compose.**
- What: call 1, given the packed memory, must output only a structured list of facts/items/dates (and must not answer). Call 2 sees only that list plus the question and answers. This is CoN with a hard wall, so the composer cannot “forget” an item that was extracted.
- Targets: AGG, TEMP, STALE, OVER-ABS (if the composer is told that a non-empty list means “answer”).
- Exists?: F-COMPACT (A37) is a cousin, but it compresses context rather than extracting a fact list, and was not on the s10 board. New as a reader method.
- Cost: 2/q.
- Risk: the extractor drops an addend (new WRITE-DROP-like error at read time). Log both calls.
- Falsify: on hard30 AGG+TEMP+STALE qids; compare the extract list to gold addends *before* looking at the final answer. If the list is complete and the answer is wrong, the composer is the problem.

**E3. JSON memory block (F-JSON).**
- What: render items as `[{"id","date","text",…}]` so the model treats them as data. LongMemEval: JSON alone does *not* consistently beat natural language; JSON *with* CoN does, under oracle retrieval.
- Exists?: A03 bundled JSON with CoN and full history. A35 (JSON only, retrieved) exists in configs, not on the hard30 board.
- Cost: 0 extra (same call; more tokens).
- Risk: token overhead; escaping. Alone, likely weak (paper).
- Falsify: A02 contexts, 2×2: NL vs JSON, direct vs CoN. That is the paper’s Figure 6, on our reader. ~120 calls if done on all hard30; ~40 if done on a 10-question slice first.

### 2.4 Structuring context into tables, timelines, item lists

This is the family that best matches “the context is hard, so decompose it.”

**S1. Required item list, then count or sum (stronger A63).**
- What: the model must emit a markdown or JSON list `- item | session-id | date | amount`, then a program or a second step reduces it. Duplicates removed in code, not in the model’s head.
- Targets: AGG.
- Exists?: A63 is the prompt-only version, with k=20 and the prompt applied to *all* question types. 11/30, 3/8, REFUTED. Reasoning fired on 30/30, so we can see whether the list or the count broke. The next version should (a) run only on multi-session / count questions, (b) keep k reasonable, (c) reduce the list outside the model.
- Cost: 1/q, or 2/q if extract and reduce are split.
- Risk: global application already hurt non-MS questions. List may still miss later addends unless the format is enforced.
- Falsify: replay A63’s raw lists on the AGG qids (0 calls — the lists already exist); then a new routed + structured-list run on those qids only.

**S2. Timeline / dated event table (stronger A62).**
- What: build an explicit table `date | event | source id | raw phrase` including both the session header date and in-text “last month / two weeks ago,” resolved against the session date (METHODS already says to normalize relative dates in *code* for G-TEMPORAL). Then compute intervals from the table.
- Targets: TEMP, also STALE (the later row wins).
- Exists?: A62 does this in free prose and is CONFIRMED. Code-side date normalization and a required table are new.
- Cost: 1/q, or 1/q + free date parser.
- Risk: low if limited to TR questions. A packing bug remains: some A02 contexts use the wrong calendar day (validation H10). That is a packing fix, not a prompt.
- Falsify: parse A62 reasoning into events; where the table would have been complete, check that the arithmetic still failed (then a program helps) or the wrong event was chosen (then extraction is the problem).

**S3. Update table: fact | old value | new value | dates.**
- What: for each entity/attribute, list every mention in date order, mark the latest before `Current date` as current.
- Targets: STALE.
- Exists?: B-CONSOL / B-VALIDITY / G-KU at write or prompt level; a read-time table is new. A18/A19 (CRUD / validity) were not run.
- Cost: 1–2/q at read time.
- Risk: missing an update mention = still stale.
- Falsify: the 6 STALE qids, saved contexts.

**S4. Chain-of-Table style operations.**
- What: turn extracted rows into a small table, then apply explicit operations (filter rows, add a column, group, sort, sum) one at a time (Wang et al., 2024, arXiv 2401.04398). This is S1–S3 with a verb loop.
- Targets: AGG, TEMP (sort by date, difference), STALE (sort + last).
- Exists?: C-TABLE / A26 (“relational time-indexed fact table + query→SQL”) is in METHODS as an expensive *write* method and was not run. A read-time, over retrieved sessions only, is new and much cheaper.
- Cost: several LLM calls per question (one per operation) unless operations are done in Python after one extract call. Prefer the latter (see 2.6).
- Risk: overkill if a single list+sum already works; more calls, more format errors.
- Falsify: only after S1/S2 show that the list is complete but the reduction is wrong.

**S5. Dedup and unit normalisation in code.**
- What: after the list is built, merge “the same plant / the same course / $200 and 200 dollars” deterministically.
- Targets: AGG overcount (the minority of AGG rows; undercount is the main pattern).
- Exists?: A63 asks the model to remove duplicates; `dedupe_session: true` only drops duplicate sessions.
- Cost: 0 extra once a structured list exists.
- Risk: over-merging two real items.
- Falsify: inspect A63 lists for double counts vs missed items first (likely mostly misses).

### 2.5 Decomposition and per-session map-reduce

**D1. Question decomposition for retrieval (already tested on S).**
- What: split the question into sub-queries, retrieve, fuse (D-DECOMP, A30/A76). Self-Ask (Press et al., “Measuring and Narrowing the Compositionality Gap”) and least-to-most (Zhou et al., arXiv 2205.10625) are the literature forms.
- Targets: retrieval misses, some MS counts.
- Exists?: A76 15/30, NO SIGNAL; A30 is the earlier sibling. On S, any-gold is already ~98%, so this family has little room. It may matter on M.
- Cost: +1 query call, then 1 read.
- Risk: reader noise on unchanged context (the method-card falsifier).
- Falsify: already weak on S. Keep for M, not for a reader stage.

**D2. Map-reduce over retrieved sessions.**
- What: for each session in the packed context, a short call (or one batched call) extracts only what is relevant; a reduce call combines the per-session notes. This *is* extract-then-compose (E2) with a session-shaped map.
- Targets: AGG (forces a look at every session, including later addends), TEMP (per-session dates), OVER-ABS (reduce prompt forbids empty answers when any map output is non-empty).
- Exists?: new at read time. A59/A61 do a write-time cousin (facts or summaries built ahead of the question).
- Cost: 2/q if batched into one map call over all k sessions; k+1 if one call per session (too expensive for a first test: k=5 → 6/q, k=10 → 11/q).
- Risk: map drops the addend; reduce mis-adds. Must log map outputs.
- Falsify: batched 2-call version on hard30 AGG+TEMP, saved A72 contexts.

**D3. Self-Ask / least-to-most at *read* time (no new retrieval).**
- What: the model asks follow-ups (“which purchases are in context?”, “what is the date of each?”, “what is the sum?”) and answers them from the same packed memory, then composes.
- Targets: TEMP, AGG, Q-MISREAD.
- Exists?: new. Different from A30, which rewrites the *retriever* query.
- Cost: 1/q if done in one CoT-like block; several if each follow-up is a call.
- Risk: same as global CoT (A38 REFUTED) unless the follow-ups are a fixed template (list items → list dates → compute), not free-form.
- Falsify: a *fixed* three-question template vs free Self-Ask, on the same saved contexts. If free-form behaves like A38, drop it.

### 2.6 Program / tool use for arithmetic and dates

**P1. Program-of-Thought / PAL on the extracted list.**
- What: the model writes Python (or uses `datetime`) over the structured list; the interpreter returns the number or the date (Gao et al., arXiv 2211.10435; Chen et al., Program of Thoughts, arXiv 2211.12588).
- Targets: TEMP interval arithmetic and missed subtraction; AGG sums and counts.
- Exists?: not implemented. A26’s SQL table is the closest catalogue item, not run, and was imagined as a stored memory, not a reader tool.
- Cost: 1/q + free exec, or 2/q (extract, then code).
- Risk: code errors, unsafe exec (sandbox a tiny interpreter: no I/O, time limit). Wrong extraction still yields a wrong number, but a *reproducible* one.
- Falsify: take A62/A63 traces where the list/timeline is complete and the final number is wrong. If those exist, P1 should fix them with no new retrieval. Needs Dmitry’s OK to run model-written code.

**P2. Deterministic date normalisation in the packer, not the model.**
- What: METHODS already requires: never `datetime.now()`; resolve relative dates against the session date in code; ISO headers; recite `Current date`. Validation found dates are usually visible — but A02 sometimes packs the wrong calendar day.
- Targets: TEMP, and A02 as a fair TR probe.
- Exists?: mostly already in the packer; the A02 mismatch is a bug fix, 0 calls.
- Cost: 0.
- Risk: none if we only align with official LME dates.
- Falsify: already flagged in validation H10. Fix packing, then re-score A02 TR rows (reader replay only if the packed dates change).

### 2.7 Self-check / verify / vote

**V1. Verifier that may only *correct*, not freely abstain (redesigned A80).**
- What: second pass checks the draft against the listed evidence. It may change the number, pick a later date, or (only on `_abs` items) abstain. It may not replace a grounded answer with the abstain text.
- Targets: TEMP/AGG slips, STALE, OVER-ANS. Must *not* target OVER-ABS by abstaining more.
- Exists?: A80 (`INSTR_VERIFY_V1`) explicitly says: if the records do not support the draft, replace ANSWER with the abstain text. 9/30, 1/8. The instruction is the bug.
- Cost: 2/q.
- Risk: still over-edits. Start with a “may not abstain” variant.
- Falsify: replay A80’s own first-pass answers with a new verify prompt that forbids illegal abstention.

**V2. Self-consistency without an abstain threshold.**
- See A4. Worth considering only after R1, and only if leftover budget.

**V3. Independent critic that scores each addend “present / missing.”**
- What: given the question and the packed memory, a critic lists required slots (e.g. three plant-shop trips) and ticks them. The answerer is not allowed to finish until every slot is ticked or marked missing.
- Targets: AGG stop-after-first; TEMP missed subtraction (two dates must be ticked).
- Exists?: new.
- Cost: 2/q.
- Risk: the critic invents slots or misses one.
- Falsify: on AGG qids, compare critic ticks to gold addends.

### 2.8 Routing by question type

**T1. Rule router + per-type reader (A53, H-CLS-RULES + H-ROUTE).**
- What: regex/keyword rules on the question text pick a branch (METHODS §H): temporal → chrono + G-TEMPORAL; multi-session → k=20 + G-AGG; knowledge-update → newest first + G-KU; preference → user turns + G-PREF. Implemented in `lme/route.py`.
- Targets: all of TEMP, AGG, STALE, pref OVER-ABS, without paying the global-prompt tax that sank A63 and may have limited A62.
- Exists?: A52 (rules only, still G-DIRECT) and A53 (rules + route) ran debug8 only, both 5/8, “inconclusive,” never val40/hard30. This is the largest *untested* idea that is already built.
- Cost: 1/q, 0 extra calls. Changing k on the MS branch needs a new retrieval if we are not on saved k=20 contexts (A63 packs have k=20).
- Risk: misroute. METHODS already defines the protocol: A71 (oracle labels) first; keep a branch only if it beats the parent *on its own type*; then A53; report misroute cost.
- Falsify: (i) 0-call: score A62 only on TR rows and A63 only on MS/count rows, against A72 on the same rows — a synthetic oracle-route from existing runs. (ii) If that looks good, run A71 on hard30 (~34 calls including judge). (iii) Only then A53.

**T2. LLM classifier (A54) or gold-label bound (A71).**
- What: A71 uses the official question type (oracle, not deployable). A54 uses `CLASSIFY_V1` (+1 call), optionally only when rules are unsure.
- Exists?: both ran debug8 only, 5/8. A71 is the right upper bound for T1.
- Cost: A71 1/q; A54 2/q.
- Risk: A71 is not shippable; it only tells us whether routing *can* work.

**T3. Route by error mechanism, not only official type.**
- What: some official “preference” questions still need a date; some “temporal” questions need a count. A small rule over the *question text* (“how many,” “how long ago,” “recommend”) may beat the official tag.
- Exists?: new. The H-CLS-RULES patterns already go this way.
- Cost: 0 extra.
- Risk: more misroutes. Compare against A71.

### 2.9 Context ordering, formatting, dedup

**C1. Chronological order + date headers (A73, part of A62).**
- Exists?: A73 10/30, −6, REFUTED as a standalone. A62 adds the temporal prompt on top and wins. Order+dates without the reasoning prompt is not enough.
- Cost: 0 extra.
- Falsify: already done. Keep chrono for TR branches only.

**C2. Lost-in-the-middle edge placement (F-POSITION, A33).**
- What: put the best items at the start and end (Liu et al., arXiv 2307.03172).
- Exists?: in METHODS and configs. Validation H5: classic mid-context burial is *not* the pattern; the weak bucket is gold in position 1 plus later addends. A75 also shows that more context did not help.
- Cost: 0 extra.
- Risk: conflicts with chronological order, which TR needs.
- Falsify: already weakly refuted as the main lever. Do not spend calls here next.

**C3. Question recitation at the end (F-RECITE, default; A36 turns it off).**
- Exists?: default ON. A36 is an ablation, not on the s10 board.
- Cost: 0.
- Risk: low. I would leave the default on unless we are debugging FORMAT errors.

**C4. Compaction (F-COMPACT, A37).**
- What: +1 call to shrink retrieved items before reading.
- Exists?: config; not on s10. Risk is dropping an addend, which is exactly our AGG failure.
- Cost: +1/q.
- Falsify: only if context length becomes the issue (M, or k>>10). Not for S.

**C5. Turn / round units as a “shorter context” reader aid (A82, A81).**
- What: not a reader prompt, but it changes what the reader sees. A82 (user turns, k=10) MIXED, +2; some wins from shorter context, some losses from turn-snip (gold answer cut off). A81 (rounds) CONFIRMED in s10 but leave-one-out fragile.
- Cost: 1/q, new retrieval (not a pure replay).
- Risk: turn-snip ASM. Relevant, but it is unit design, not a reader method. Mentioned so we do not forget assembly bugs that *look* like reading errors (~12% of “GOLD_PRESENT” rows were partial).

### 2.10 Model choice and reasoning effort

**M1. Same prompt, stronger or “thinking” reader.**
- What: rerun A72 (and A02) packed contexts with a reasoning model at low effort, or a stronger non-free chat model.
- Targets: all reader categories; this is a ceiling / diagnosis, not a method we would ship without a cost decision.
- Exists?: current reader is `nemotron-3.5-super-vl:free`. No fair model swap on the s10 board.
- Cost: 1/q, possibly more output tokens and a different $ / latency profile.
- Risk: incomparable if the judge stays the same but the style changes; need the same strict abstention scoring.
- Falsify: 30 hard30 A72 contexts, one alternative model. If TEMP/AGG mostly disappear, representation work can be lighter. If they remain, structure/program work is mandatory. Needs Dmitry’s OK on spend.

**M2. Long-context reader on full S (A01) or on k=10 (A75).**
- Exists?: A01 MIXED 14/30; A75 REFUTED 14/30. Full S drops 30–60% vs oracle in LongMemEval, with or without CoN. Not a promising S lever.

### 2.11 Training-free calibration (other)

Covered under 2.2 (A2–A4, A6). The honest summary: calibration methods in the literature are built to *increase* abstention when unsure. Our dominant error is abstaining when the answer is sitting in context. After R1, a calibration layer can still help the small OVER-ANS tail. Before R1, it will make things worse. We already saw that with A64, A41, A79, A80.

### 2.12 Hybrid with memory construction (facts-first, and friends)

**H1. Read-time fact extraction from packed sessions (cheap A59).**
- What: see family 6 in the top-line. No pre-write over the whole history; extract from the k sessions already in context.
- Targets: STALE, AGG, TEMP.
- Exists?: A59 is the write-time version, 17/30, +1, CONFIRMED but leave-one-out fragile, 358 calls on hard30. The read-time cousin is new.
- Cost: 2/q on saved contexts.
- Risk: extractor drops facts that the raw text still contains (then we should fall back to raw, as A59’s facts-first already does).
- Falsify: compare extract completeness to gold on A59’s failures *and* on a fresh read-time extract of A72 contexts.

**H2. Write-time fact keys (A14, A16), CRUD / validity (A18, A19), graph (A22, A23), summary tree (A61).**
- What: these change the memory the reader sees. They are not reader prompts. On S, retrieval is already strong, so their upside is mostly “cleaner text for the reader” (facts, latest-wins). On M, retrieval upside grows.
- Exists?: A61 REFUTED on S (and had empty-stub assembly bugs). A14/A16/A18/A19/A22/A23 NOT RUN. s11 plans smokes and a retrieve-then-write variant.
- Cost: high at write time; not a saved-context replay, except the reader half if we keep packed outputs.
- Risk: writer drop, wrong DELETE, empty summaries.
- Falsify: belongs to s11 / a later memory stage, not the first reader replay. I list them so “facts-first” is not forgotten as a *combined* fix.

**H3. Delayed catalogue items (not forgotten, not first).**
- METHODS still lists A55 agentic retrieval, A57 verification (we now have A80), A58 DSPy/GEPA, A65–A67 experience memory, A68–A70 MemGPT tiers / layout sweep / reader cascade. None of these has a hard30 signal. A reader cascade (cheap reader, then a stronger one on failures) could be a later cost trade-off, after we have a prompt that does not abstain illegally.

---

## 3. Matrix: idea family × error category

Legend: **S** = strong, intended and well-matched; **w** = weak or indirect; **—** = no real link; **!** = may make this error *worse*.

| Idea | TEMP | AGG | OVER-ABS | STALE | ASM / partial gold | OVER-ANS | Q-MISREAD / PREF |
|---|---|---|---|---|---|---|---|
| R1/R2 no illegal abstention | w | w | **S** | — | — | **!** | **S** (pref) |
| R3 keep scanning | — | **S** | — | — | — | — | — |
| R4 / S2 A62 timeline | **S** | — | w | w | — | — | — |
| R5 / S3 latest-wins table | w | — | — | **S** | — | — | — |
| R6 preference prompt | — | — | **S** | — | — | — | **S** |
| R7 global CoT (A38) | w | w | **!** | — | — | — | w |
| A1 two-step answerability (cue-biased) | — | — | **S** | — | — | w | w |
| A2–A4, A80-style gates as built | — | — | **!** | — | — | w | — |
| E1 CoN on *oracle* context | w | w | **!** | w | — | w | — |
| E2 two-call extract→compose | **S** | **S** | w | **S** | — | — | w |
| E3 JSON alone | w | w | — | w | — | — | — |
| S1 structured list then reduce | — | **S** | — | — | — | — | — |
| S4 Chain-of-Table / Python reduce | **S** | **S** | — | w | — | — | — |
| D1 query decomposition | — | w | — | — | w (M) | — | — |
| D2 map-reduce over sessions | **S** | **S** | w | w | — | — | — |
| P1 program for dates/sums | **S** | **S** | — | — | — | — | — |
| P2 packer date fix | **S** | — | — | — | — | — | — |
| V1 verifier that cannot illegally abstain | w | w | — (must not) | w | — | **S** | — |
| V3 slot critic | w | **S** | — | — | — | — | w |
| T1/T2 type routing | **S** | **S** | **S** | **S** | w (k branch) | w | **S** |
| C2 lost-in-the-middle reorder | — | — | — | — | — | — | — |
| C5 shorter units (A82) | — | w | w | — | **!** turn-snip | — | — |
| M1 stronger / thinking reader | w–S | w–S | w | w | — | w | w |
| H1 read-time facts | w | **S** | — | **S** | — | — | **!** wording loss |
| H2 write-time memory (A59 etc.) | w | w | — | **S** | w (M) | — | **!** |

ASM in the strict sense (gold never packed) is *not* a reader problem. Always exclude `GOLD_PARTIAL` from a reader-only score.

---

## 4. What existing arms already tested, and what that actually tells us

Treat hard30 as a *screen* built from A72 errors (TR overweight, 13/30). One question is 3.3 points. A72 itself moved 10 → 16 on the same ids across commits, and after the judge correction is closer to ~11/30 on that run. Only a few verdicts are leave-one-out stable: **A02 CONFIRMED, A62 CONFIRMED, A75 REFUTED**, and a cluster of REFUTED/NO SIGNAL reader arms (A03, A38, A73, …). A59 and A81 were labelled CONFIRMED in s10 but flip if one question is dropped.

| Arm | Idea tested | hard30 vs A72 | What it really tells us |
|---|---|---|---|
| A72 | Default direct prompt, top-5 hybrid, relevance order | baseline (~16/30 judged, ~11/30 if illegal abstentions are wrong) | Retrieval is near a ceiling on S. Remaining errors are reading + some k-cuts + judge softness on abstention. |
| A02 | Oracle sessions, same direct prompt | 18/30, +2, CONFIRMED (stable) | Removing distractors helps a bit, mostly via ASM. It does *not* wipe TEMP/AGG/OVER-ABS. The reader ceiling is real. |
| A01 | Full history, direct prompt | 14/30, MIXED | More context does not lift this reader. |
| A03 | CoN+JSON on *full* history (not oracle) | 16/30, 0 net, REFUTED (stable) | CoN+JSON on a 115k-token history did not help *this* reader. It does **not** refute LongMemEval’s *oracle* CoN+JSON result (up to +10 on GPT-4o / Llama-70B in Figure 6). That setup was never run. |
| A62 | Temporal prompt + chrono + dates, on all questions | 17/30, +1, CONFIRMED (stable) | The only stable reader-prompt win. Mechanism fired on all TR rows. Next: apply it only on TR, and/or turn the prose into a real table + program. |
| A63 | List-then-count, k=20, on *all* questions | 11/30, −5, REFUTED (fragile → NO SIGNAL if one drop) | Global application failed. Lists exist and are the right evidence for a rerun that is (a) routed to count questions, (b) structured, (c) reduced in code. Do not throw the mechanism away. |
| A38 | Global CoT | 11/30, −5, REFUTED (stable) | “Think step by step” without structure tends to abstain or wander. |
| A64, A41 | Verbal / score abstention gates | 12/30 and 10/30, worse | Gates removed more right answers than wrong ones. |
| A79 | Self-consistency n=3 + abstain | 10/30, 0 wins | Package failed. Voting without the abstain rule is untested. |
| A80 | Second-pass verify that may abstain | 9/30, 1/8 | The verify *prompt* pushes OVER-ABS. A “cannot illegally abstain” rewrite is untested. |
| A73 | Chrono + dates, default prompt | 10/30, −6, REFUTED | Format without the A62 reasoning prompt is not enough. |
| A75 | k=10, same reader | 14/30, REFUTED (stable) | Extra sessions converted only 1 of 4 true depth cases; when the session arrived, the reader still failed twice. |
| A59 | Write-time dated facts, facts first | 17/30, +1, CONFIRMED but fragile | Cleaner, dated facts can help, at high write cost. Supports a cheap *read-time* extract on saved contexts. |
| A61 | Summary tree | 13/30, REFUTED | On S, costly and not helpful; also had stub-assembly bugs. |
| A76/A77/A78 | Decomp / HyDE / multi-query | ~14–15/30, NO SIGNAL or REFUTED | Query rewriting does not fix S reading errors. |
| A52/A53/A54/A71 | Rule / LLM / oracle routing | debug8 only, all 5/8 | **Not tested on a real set.** This is an already-built gap, not a negative result. |
| A34, A35, A37, A36, A26 | CoN on retrieved, JSON only, compact, recitation off, SQL table | not on the s10 hard30 board | Still open, but several are cheap to close on saved contexts. |

Careful with small n: a “win” of 3–4 questions is enough to flip a card and not enough to pick a production method. Use these results to *drop* clearly harmful packages (global CoT, current abstain gates, k=10 as a reader fix, full-history CoN) and to *shape* the next tests (routed A62, redesigned A63, oracle CoN, no-illegal-abstention).

---

## 5. Ideas that look good on paper but likely will not help (here, now)

- **Raising k, or lost-in-the-middle reordering.** A75 and validation H4/H5 already cut these as the next reader move. Later addends are missed even when they are not in the middle, and even when k=10 finally delivers a missing session.
- **Global CoT (A38) and global A63.** The mechanisms (reason about dates; list then count) are still good. Applying them to every question, with this abstention sentence still in the prompt, is what failed.
- **CoN on the full S history, on this reader.** Already tested (A03). The paper even shows CoN can *hurt* some models on full S. If we retry CoN, do it on short/oracle contexts, and strip the “unknown” reflex.
- **Verbal confidence, retrieval-score gates, A80 verify, A79 with an agreement threshold.** All of these add abstention. Our main problem is too much abstention, not too little. R-Tuning and other “teach the model to say I don’t know” training methods have the same mismatch.
- **Query rewriting as a reader fix on S.** Retrieval is already saturated. Save HyDE / decomp / multi-query for M.
- **Compaction (A37) on S.** We fail by dropping addends; a compressor is likely to drop more of them.
- **Classic position tricks and “maybe the dates are invisible.”** Dates are almost always present and parseable. A few packing mismatches should be fixed in code, not by a new prompt philosophy.

---

## 6. Open questions for Dmitry (and decisions I need)

Nothing here blocks s11 (M eval) if that is already running. A reader replay uses leftover or later-day requests and saved contexts.

Questions and decisions:

1. **Is running model-written Python (a sandboxed interpreter) allowed in the harness?** This unlocks P1 and the safe half of S4. If no, we stay with prompt-only reduce, which is weaker for interval arithmetic.
2. **May we spend calls on a stronger or reasoning reader, on the same 30 packed contexts, as a ceiling test?** If yes, which model and what cap.
3. **First replay wave: stay with the four prompt variants already proposed in the validation (~120 calls), or include structure/routing in wave 1?** My suggestion: keep wave 1 to the four prompt variants (no illegal abstention; list-all-then-compose; A62 tail; all three), *plus* a 0-call synthetic routing score from the existing A62/A63 runs. Add extract-then-compose, oracle CoN+JSON, and A71 only if wave 1 moves the stable board, or in the same week if leftover budget is clearly enough (another ~90–120 calls).
4. **How hard should the abstention rule be?** (a) never abstain unless the item is official `_abs`; (b) abstain only if there is no concrete cue; (c) keep a soft model choice but delete the default sentence. I would start with (a) for scoring and (b) for the prompt.
5. **For routing, do you accept A71 (gold question types) as an upper-bound run, knowing it is not deployable?** METHODS already says this is step 1. I think yes.
6. **Should packing-date mismatches (A02) be fixed in the s11 / reader work as a 0-call bug, before we treat A02 as a clean TR probe?** I think yes; it is not optional if we keep using A02 to study TEMP.
7. **Any idea above you want taken off the table, or any reader idea from your own notes that I missed?**

I do not need anything else to turn a chosen subset into a later stage brief. If you do not want to decide yet, the 0-call work can still go ahead: re-score abstentions with the `_abs`-only rule, parse A63 lists and A62 timelines for “list complete / arithmetic wrong,” and compute the synthetic routed scores.

---

## Appendix: literature I actually opened (short)

- **LongMemEval** (Wu et al., ICLR 2025, arXiv 2410.10813): reading is a real stage even with perfect retrieval; CoN + JSON helps *oracle* reading by up to ~10 points, and JSON alone is not reliable; time-aware query expansion helps TR *retrieval* (not reading) and needs a strong model to infer the time range; 15–19% of all items can be “retrieved yet wrong.” Full-S reading drops 30–60% vs oracle, with or without CoN; CoN on full S can hurt (Llama-3.1-70B 0.334 → 0.286).
- **Chain-of-Note** (Yu et al., 2023, arXiv 2311.09210): note per retrieved doc, then answer; also used to say “unknown” on noisy retrieval. We want the notes, not the extra “unknown.”
- **Chain-of-Table** (Wang et al., 2024, arXiv 2401.04398): explicit table operations as the reasoning chain.
- **PAL** (Gao et al., 2023, arXiv 2211.10435) and **Program of Thoughts** (Chen et al., arXiv 2211.12588): offload arithmetic to an interpreter.
- **Self-Ask** (Press et al., “Measuring and Narrowing the Compositionality Gap”) and **least-to-most** (Zhou et al., arXiv 2205.10625): decompose into follow-ups. Useful as a *fixed* read-time template, not as free-form CoT.
- **TimeQA** (Chen et al., arXiv 2108.06314) and **TRAM** (arxiv 2310.00835): temporal QA / temporal-reasoning benchmarks that motivate explicit timelines and date arithmetic. I did not rely on their trick lists beyond that.
- **R-Tuning** (arXiv 2311.09677) and **Know Your Limits** (Wen et al., arXiv 2407.18418): abstention by training or calibration. Poor match to OVER-ABS as our main error.
- **Selective classification / risk–coverage** (Geifman & El-Yaniv, arXiv 1705.08500), already in METHODS as G-RC.
- **Lost in the Middle** (Liu et al., arXiv 2307.03172), already in METHODS as F-POSITION; not the pattern we see.
- Yin et al. 2023 is what LongMemEval cites for JSON formatting (“Did You Read the Instructions?”, ACL 2023). I used LongMemEval’s *use* of JSON, not a separate reading of Yin.

Early project theory already had almost all of these families on the catalogue (METHODS v0.2 axes F and G, routing H, A26 tables, A34–A41, A62–A64, A71/A53). What is new since then is the s10 error picture: which of those ideas hit the real failures, which were tested in the wrong setting (global vs routed, full-history CoN vs oracle CoN), and which gates were harmful.
