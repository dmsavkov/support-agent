# methods — s14-closeout

**Stage path:** `spec/stages/s14-closeout/`. Reference for `brief.md`. One entry per method or check. Each entry says: what it is, how it works in plain words, why we run it (which failure or finding, with evidence), phase, calls estimate **including judge calls**, metrics, decision rule, status, readers. Exact prompts, schemas and commands are `plan.md`.

## Conclusion
- 54 entries: 12 validity checks (0 calls), 5 reader/reasoning arms, 5 saturation arms, 8 extraction methods, 1 write-time test, 8 query methods, 5 agent arms, 1 chained-reading arm, 1 headline rerun, 2 low-priority replays, 6 exclusions with reasons. Nothing from the extraction and query inventory is dropped.
- Rough total, incl. judge calls, summing the entries below: Phase 1 ~1,700–2,800 · Phase 2 ~700–850 · Phase 3 ~3,500–4,500 · Phase 4 ~1,050 · Phase 5 ~350–700 · Phase 6 ~1,500–2,000 → **~9,000–12,000 requests ≈ 10–13 quota days** at 900/day. This is about 3× the ~3,000–4,000 said in chat, because two readers, judge calls, and per-question M haystacks multiply cost. Cursor re-estimates per phase before Phase 1 (brief standing rule).
- If Dmitry wants it shorter, cut in this order: R4 "high" level; G1b; Q6 methods that fail the screen; X3 on M; the second reader on Phase 3 methods that NEM already refutes clearly; S3 1M point.
- s13's unrun queue maps here: H1 (read-time fact extraction) → X1/X6; S4 Chain-of-Table → X2 + code counting; R5 latest-wins → X7. R6 (preference prompt) is not carried; Q4/Q5 target preference from the retrieval side.

## 0. Conventions used in every entry

**Readers.** `NEM` = `nvidia/nemotron-3.5-super-vl:free` (default). `ERN` = `baidu/ernie-5.5-flash-preview:free`. Judge = Ultra free, `_abs`-only rule. No backup for ERN: if it disappears, ERN arms become PAUSED (`orchestration.md#ernie-halt`).

**Cost unit.** A one-call reader arm costs about **1.8 requests per question** (reader + judge, s13 lesson). Multi-call arms: `calls/q = extract/query/agent calls + reader + 1 judge`. Estimates below are per reader unless "×2 readers" is written. Smoke3 + debug8 add ~20–40 calls per new arm.

**Standard cost set (`STD-COST`)** — every entry reports it next to accuracy (brief standing rule):
tokens in/out per call and per question · `reasoning_tokens` (raw usage) · calls per question by role (reader, judge, extract, query, agent step, writer) · reader context size (tokens) · latency per call (p50/p95) and wall time per arm · `finish_reason` distribution and cap hits · parse-failure rate · fallback rate · position on the Pareto view (accuracy vs tokens/q, accuracy vs calls/q).

**Standard accuracy set (`STD-ACC`)** — correct, wrong, OVER-ABS, OVER-ANS on `_abs`, `_abs` correct; ALL-gold / PARTIAL / ABSENT split; per question type; paired W/L vs the named baseline with exact sign test; median answer length vs gold and count > 3× gold.

**Labels.** confirmed / directional / refuted, as in `brief.md#acceptance-rules` A6. "Pass to reader" thresholds for screens are permissive on purpose (quota is free).

**Paper map.** F1 = reading not finding · F2 = prompt fixes do not survive confirmation · F3 = stronger reader removes most failures · F4 = M packing + write-time cost · TV = threats to validity · NEG = negative-results section.

---

## 1. Validity checks (Phase 0, 0 LLM calls)

### V1 — Findings ledger
- **What:** one table of every run cited anywhere: arch, set, judge rule, set status (clean / selected / contaminated), `real_calls`, validity flag, cost.
- **Why:** numbers from s02–s13 live in many reports and under two judge rules; the paper needs one source. **Paper:** all sections.
- **Rule:** any `real_calls=0` run (A59-pre, A61-pre, A74 debug8, others found) is excluded from accuracy tables. **Status:** run.

### V2 — Judge-rule ledger
- **What:** for every accuracy number, tag old rule vs `_abs`-only rule.
- **Why:** old rule inflated scores (A72 hard30 16/30 → 11/30 under `_abs`-only; A72-M 36/61 real vs 31/61 replay). **Paper:** TV. **Status:** run.

### V3 — Invalid and relabel marks
- **What:** A59/A61 (incl. `-pre`) accuracy marked INVALID, cost kept. fresh40, TEMP val40 and union61-based TEMP results relabelled "selected/contaminated". D-TIME marked INVALID (forced 28-day window ending at question date).
- **Why:** A59-pre 26 parse failures + 17 truncations in 74 writer calls; A61-pre 5 parse failures; fresh40 was inside pool120. **Paper:** TV, F4 (cost). **Status:** run.

### V4 — Logging upgrade
- **What:** every call logs raw usage (incl. `reasoning_tokens`), model id and provider returned, `finish_reason`, latency, cache hit, `real_call`. Extraction logs full inputs and outputs. Query methods log the plan and a fallback flag. Agents log each step.
- **Why:** three silent holes: reasoning never verified; extract I/O not auditable (D2); query JSON failures silently became the raw question. Also needed for `STD-COST`. **Paper:** TV. **Status:** run, gate for all scored calls.

### V5 — Historical fallback count
- **What:** from existing logs, count how often DECOMP / MULTI / D-TIME (and others) fell back to the raw question. If not recoverable, say so.
- **Rule:** fallback ≥ 25% → old result INVALID; 10–25% → "partially run"; < 10% → keep with note. **Paper:** TV, NEG. **Status:** run.

### V6 — Truncation audit
- **What:** measure, in the embedder's own tokenizer, how many index units exceed 512 tokens (bge-small, MiniLM) for each arm (A74 400-word pieces ≈ 500–550 tokens; session units 2–3k tokens).
- **Why:** dense and reranker arms may have scored only the first part of each unit, which would fake saturation. **Rule:** large share truncated → S4 (2d) is mandatory before any saturation claim. **Paper:** TV, F1. **Status:** run.

### V7 — D2 offline prompt rebuild
- **What:** rebuild the extract prompts for the 5 all-NONE qids (`720133ac, gpt4_98f46fc6, 32260d93, e4e14d04, gpt4_21adecb5`) from saved packs; confirm session text is non-empty and matches the gold session.
- **Why:** gold ids were present in all 5 (alignment check), but empty text would also give 3-token NONEs. **Rule:** any empty → harness bug, D2 result INVALID. **Paper:** TV. **Status:** run.

### V8 — D2 rename
- **What:** rename D2 run label: it ran on A75 retrieved packs (`context_run` = A75 union61), not oracle. **Status:** run.

### V9 — Per-type and `_abs` reports
- **What:** regenerate per-type and `_abs` tables for all valid runs under the `_abs`-only rule. **Paper:** F1–F4 baselines. **Status:** run.

### V10 — fresh-v2 build
- **What:** ~60–80 S+M questions, leak-guard clean (incl. fresh_v1 ban, `_abs` twins), stratified by type, ≥12 `_abs`; frozen A72-S, A72-M, A75-M, oracle packs. Retrieval only, 0 LLM calls.
- **Why:** fresh_v1 is retired; every headline needs a clean set. **Paper:** all headlines. **Status:** run.

### V11 — Judge packet
- **What:** 50 items stratified by type, arm and judge verdict; blinded (no arm names); rated independently; agreement with judge reported.
- **Why:** s13 blind rater disagreed with the judge on 16.7% of discordant arm-rows (`66f24dbb`, `80ec1f4f_abs`). **Rule:** disagreement > 20% → judge is a primary threat. **Paper:** TV. **Status:** run (0 OpenRouter calls if rated by a subagent/human).

### V12 — Context-limit check
- **What:** read context limits of NEM and ERN from the OpenRouter model list (metadata, not a completion).
- **Why:** sets max batch size for X5, G1b chunk size, C1 chunk size, the 1M noise point. **Status:** run.

---

## 2. Reader and reasoning arms

### R1 — CUR baseline (both readers)
- **What:** the current direct reader prompt on frozen packs.
- **Mechanism:** one call, pack + question → answer.
- **Why:** paired baseline for every delta; NEM-vs-ERN on the same packs is the core of F3.
- **Phase:** 1 (ERN and NEM on fresh-v2 packs), 6 (replicates). **Readers:** NEM, ERN.
- **Calls:** fresh-v2 ~70 q × 3 packs (A72-S or A72-M, A75-M) ≈ 1.8 × ~105 rows ≈ 190 per reader → **~380**.
- **Metrics:** `STD-ACC`, `STD-COST`.
- **Decision rule:** ERN vs NEM paired on ALL-gold rows. Confirmed per A6 → F3 supported. Net ≤ +2 on S (A72) → F3 **refuted on S** (pre-registered: "stronger reader gains ≤ 2 points"). **Status:** run.

### R2 — ERN reader cores on known packs (diagnostic)
- **What:** CUR with ERN on A72-M, A75-M (union61) and oracle-gold hard30.
- **Why:** links ERN to all prior NEM numbers. Oracle-gold hard30 (NEM 18/30) tests "failures are capacity": if ERN ≤ ~22/30, the problem is data/questions, not the reader. A75 vs A72 under ERN tests "M retrieval not saturated, NEM was choking": supported if the A75−A72 gap grows under ERN.
- **Phase:** 1. **Readers:** ERN (NEM rows exist; rerun NEM CUR once on the same packs as noise control).
- **Calls:** union61 × 2 packs × 1.8 ≈ 220; hard30 oracle ≈ 54 → **~275** (+ ~110 NEM rerun if needed).
- **Metrics:** `STD-ACC`, `STD-COST`. **Rule:** hard30 never a headline; labels "diagnostic". **Status:** run.

### R3 — Reasoning probe
- **What:** 2–4 calls with OpenRouter `reasoning` on (NEM 1–2, ERN 1–2) on debug items.
- **Mechanism:** check raw usage for `reasoning_tokens > 0`, and check the code did not silently retry without reasoning.
- **Why:** reasoning was sent but never verified; outputs were 150–210 tokens (which on OpenRouter usually include reasoning); the code retries without reasoning on rejection. The val40 tie says nothing yet.
- **Phase:** 1 (first). **Calls:** **2–4** (approved). **Metrics:** reasoning tokens, `finish_reason`, latency.
- **Rule:** tokens > 0 for a model → R4 for that model; 0 → record "reasoning not exercised", skip R4. **Status:** run.

### R4 — Reasoning ablation (conditional)
- **What:** reasoning off / low / high at fixed model, same prompt.
- **Why:** clean test of thinking capacity at fixed size; also explains OVER-ABS. The s12 19/23 result on OVER-ABS items is likely selection + regression to the mean (cue prompt alone reached 12/23).
- **Phase:** 1 (only if R3 shows tokens). **Sets:** fresh-v2 (headline) + 23 OVER-ABS items (diagnostic).
- **Calls:** (~70 + 23) × 3 levels × 1.8 ≈ **~500 per model**; high level costs more tokens, not more calls.
- **Metrics:** `STD-ACC` (esp. `_abs` behaviour), `STD-COST` with reasoning tokens per level.
- **Rule:** low or high vs off: confirmed per A6 → "reasoning helps"; else refuted. Cut "high" first if budget is short. **Status:** run if R3 passes.

### R5 — Residual labelling (Cursor)
- **What:** every question ERN still fails (dev sets, R2 and later arms) gets one label: ambiguous question · contradiction / stale fact in history · gold error · plain reading error despite clear evidence · over-abstention · over-answer. Existing failure tags are reused where they map.
- **Why:** answers "data problem vs capacity" for F3. If most residuals are the first three, a smarter model will not fix them.
- **Phase:** 1 (after R2), updated after later ERN arms. **Calls:** 0 OpenRouter (Cursor's own work); Dmitry spot-checks ~10.
- **Metrics:** label counts by type; agreement with Dmitry's 10. **Rule:** Dmitry disagrees on > 3/10 → relabel with a sharper guide. **Status:** run.

---

## 3. Saturation arms (Finding 1, Finding 4)

### S1 — Recall curves (2a)
- **What:** for every retrieval method, recall at k = 1…50 with three measures: (a) **all-evidence recall** (all evidence sessions found — what multi-session needs); (b) **gold-in-final-pack** after the token budget; (c) **evidence-turn recall**. Split by question type, S and M.
- **Why:** "a gold session somewhere in top-k" hides multi-session misses and packing loss. On M, A75 recall@10 0.865 but ALL-gold packs only 42/60. **Phase:** 0. **Calls:** 0.
- **Metrics:** curves; packed tokens per k. **Rule:** curve flat from k to 2k for a type → candidate saturation, to be tested by S2. **Status:** run (after V6).

### S2 — Oracle at the same k (2b + 2c)
- **What:** build a pack of all gold sessions plus top-ranked distractors up to the same k / token budget as the method; compare accuracy with the method at that k.
- **Mechanism:** same reader, same budget; only retrieval quality differs.
- **Why:** the decisive saturation test. Method ≈ oracle → saturated at that k; oracle clearly better → room for retrieval.
- **Phase:** 1 (ERN side), 2 (NEM side). **Readers:** NEM and ERN (2c: a strong reader may reopen a gap NEM hides).
- **Sets:** fresh-v2 S at k=5; fresh-v2 M at k=5 and k=10 (A72, A75); union61 M as dev.
- **Calls:** ~70 q × ~2 k values × 1.8 ≈ 250 per reader for oracle packs (method rows reuse R1) → **~500**.
- **Metrics:** `STD-ACC` per type, `STD-COST`.
- **Rule (per set, k, type):** oracle − method ≤ noise floor → **saturated** (F1 confirmed there); oracle − method > noise floor with p < 0.10 → **not saturated**. Report per type; multi-session and temporal may differ from single-session. **Status:** run.

### S3 — Noise curve (merged with S2)
- **What:** gold fixed; add distractors to reach +30k, +100k tokens, and optionally ~1M (if V12 allows).
- **Why:** does context length hurt? If ERN stays flat while NEM drops, length mainly hurts weak readers (F1/F3).
- **Phase:** 2 (ERN points in Phase 1 if Ernie window is at risk). **Readers:** NEM, ERN.
- **Calls:** M fresh-v2 ~35 q × 2–3 points × 1.8 ≈ 125–190 per reader → **~250–380** (1M point only if ≤ 40 calls).
- **Metrics:** accuracy vs reader context tokens; `STD-COST` (latency grows with context).
- **Rule:** slope from oracle to +100k ≤ noise floor → "length does not hurt this reader". **Status:** run.

### S4 — Dense / reranker rerun on chunked units (2d)
- **What:** if V6 confirms truncation, re-index dense and reranker arms on units that fit 512 tokens (chunk, then score per session by max or sum), redo S1 curves, then read the best pack.
- **Why:** saturation may be an artifact of truncated embeddings (A48 rerank and A74 added +2–4.5 pts recall but lost 2 accuracy on M).
- **Phase:** 2. **Calls:** retrieval 0; reader on ~35 M q × 2 arms × 1.8 ≈ **~130** (NEM; ERN if available).
- **Metrics:** S1 measures + `STD-ACC`, `STD-COST`.
- **Rule:** recall gain ≥ +3 pts all-evidence at the same k → reader run; accuracy gain confirmed per A6 → old saturation claim downgraded. **Status:** run if V6 confirms truncation; else excluded with V6 evidence.

### S5 — Many questions, one context
- **What:** one context holding gold sessions for N questions plus noise; ask all N in one call (N = 3–5).
- **Why:** efficiency lever (fewer reader calls per question) and an interference test for long contexts.
- **Phase:** 2. **Readers:** NEM, ERN. **Calls:** ~20 q → ~5 reader calls + 20 judge ≈ **~30 per reader**.
- **Metrics:** accuracy vs one-question-per-call on the same items; reader calls/q; tokens/q.
- **Rule:** accuracy within noise of single-question at ≤ 1/3 the calls → "batching questions is safe" (efficiency note in paper). **Status:** run.

---

## 4. Extraction methods (Finding 4, NEG) — all kept, each separate

Shared facts: E2 lost to TEMP 24/42 vs 31/42 (2W/9L, p=0.065); 6 of its 9 losses were lossy notes (kept "40 dozen eggs" without price; "$60" without quantity; join date without meetup date); two summed old and new values on update questions. D2 scored 1/12 vs TEMP 7/12; 5 all-NONE with gold present. **Mechanism:** the small model misses relevant facts per session (recall), not JSON. Every extraction entry logs **extraction recall vs gold evidence** (share of gold evidence turns that appear as a quoted fact) in addition to `STD-COST`.

Screening: dev sets (union61 A75-M packs, D2 deep set, S pool120-minus-hard30). Winners go to Phase 6 on fresh-v2.

### X1 — Recall-first, question-conditioned extraction (D2 fixed)
- **What:** per packed session (or batch, see X5), extract every possibly relevant fact for the question. Each fact needs a **verbatim quote + date + session id**. NONE allowed only if no quote at all can be given.
- **Mechanism:** forcing a quote turns "is this relevant?" into "copy the lines that mention X", which small models do better; dates let code order facts.
- **Why:** D2's all-NONE and "missed the 3rd plant / 5th class / old shoe location" are one session wrongly returning NONE.
- **Phase:** 1 (ERN extractor), 3 (NEM). **Readers:** extractor NEM and ERN; composer = same model as extractor plus one cross cell.
- **Calls:** per-session on 20 q: (10 + 1 + 1) × 20 ≈ **240 per model**; batched variants see X5.
- **Metrics:** extraction recall, empty-output rate, quote-validity rate (quote found verbatim in session), `STD-ACC`, `STD-COST`.
- **Rule:** recall ≥ 0.8 and accuracy ≥ TEMP − noise floor → pass to Phase 6; recall < 0.6 with NEM → stop NEM variants beyond screen. **Status:** run.

### X2 — One row per item (count and update questions)
- **What:** for counting and update questions, the extractor must output one row per item or per value (item, value, date, quote), never a summary.
- **Mechanism:** rows make missing members visible; code counts and sums.
- **Why:** lossy multi-item notes and dropped old/new values in E2.
- **Phase:** 3 (NEM), 1 or 3 (ERN). **Calls:** same as X1 on the count/update subset (~20 q) → **~240 per model**.
- **Metrics:** row recall vs gold items; double-count rate; `STD-ACC` on count/update types; `STD-COST`.
- **Rule:** count/update accuracy vs TEMP confirmed per A6 on those types → keep. **Status:** run.

### X3 — Type-conditioned schema at write time
- **What:** a write-time extractor with a fixed generic schema: preferences, dated events, plans, possessions, changed opinions. Facts are stored and retrieved next to raw sessions.
- **Mechanism:** a schema tells the model what to look for, which may raise recall vs free-form summaries.
- **Why:** the only write-time variant with a clear hypothesis. **Disclose:** mildly tuned to the benchmark's question types.
- **Phase:** 3. **Calls:** with batching at 50–100k tokens/call: S ≈ 2–3 write calls/q; M ≈ 15–30 write calls/q. S 30 q ≈ (3 + 1.8) × 30 ≈ 145; M 10 q ≈ (25 + 1.8) × 10 ≈ 270 → **~400 per model**.
- **Metrics:** write calls/q, parse-failure and truncation rate (must be ~0 to be valid), fact recall vs gold, `STD-ACC`, `STD-COST`.
- **Rule:** parse failures > 2% → INVALID, fix before scoring; accuracy gain confirmed and cost ≤ 3× A72 → keep; tie at > 3× → F4 evidence (cost without gain). **Status:** run.

### X4 — Topic-conditioned extraction
- **What:** derive a topic area from the question (rules or one cheap call; never the dataset label), then extract only facts within that topic from the pack.
- **Mechanism:** a narrower target than the full question; may recall more facts that the question words do not literally match.
- **Phase:** 3. **Calls:** +1 topic call; extraction batched (X5 best setting) → ~4–5/q × 30 ≈ **~150 per model**.
- **Metrics:** extraction recall, off-topic fact rate, `STD-ACC`, `STD-COST`.
- **Rule:** recall ≥ X1 at fewer tokens → keep; else refuted. **Status:** run.

### X5 — Session batching variable (1 / 5 / whole pack per call)
- **What:** run the X1 extractor with 1 session, 5 sessions, or the whole pack per call; on M full histories, 50–100k-token batches.
- **Mechanism:** batching cuts calls 5–10× (M: ~500 calls/q → ~15). Seeing several sessions together may expose updates across sessions; more text per call may lower recall.
- **Why:** Dmitry's capacity lever; must be measured, not assumed.
- **Phase:** 3 (NEM), 1 or 3 (ERN). **Calls:** per 20 q: batch-5 (2 + 1 + 1) ≈ 80; whole-pack (1 + 1 + 1) ≈ 60; per-session from X1 → **~140 per model** extra.
- **Metrics:** extraction recall per batch size; calls/q; tokens/q; `STD-ACC`.
- **Rule:** pick the largest batch whose recall is within 0.05 of per-session; report the recall-vs-batch curve as a finding. **Status:** run.

### X6 — E2 rerun with the fixed extractor
- **What:** E2 (extract notes, then compose with the TEMP prompt) with X1 (+X2 for count/update) as the extract step.
- **Why:** E2 lost on compression (missing operand). A fixed extractor tests whether extract-then-compose can match single-call reading.
- **Phase:** 1 (ERN), 3 (NEM). **Sets:** A75-M ALL-gold 42 (dev) → fresh-v2 M if it passes.
- **Calls:** batched extract (1–2) + compose + judge ≈ 3.5/q × 42 ≈ **~150 per model**.
- **Metrics:** extraction recall, operand-loss count (hand/auto check on losses), `STD-ACC`, `STD-COST`.
- **Rule:** gap to TEMP closes under ERN but not NEM → "extraction loss is a weak-model effect" (directional/confirmed per A6). **Status:** run.

### X7 — Latest-value marking
- **What:** on top of X2 rows, deterministic code groups rows by entity, orders by date, marks the latest value and flags superseded ones; the composer sees the marks.
- **Mechanism:** code, not the model, resolves "which value is current".
- **Why:** stale-fact / knowledge-update errors; E2 summed old and new values twice.
- **Phase:** 3. **Calls:** same as X2 (0 extra) — replay the composer on marked rows: ~1.8 × 20 ≈ **~40 per model**.
- **Metrics:** update-type accuracy; stale-answer count; `STD-COST`.
- **Rule:** stale answers fall with no new over-answers → keep. **Status:** run.

### X8 — Ernie as extractor for every X method
- **What:** each of X1–X7 also runs with ERN as extractor (and composer), where ERN is available.
- **Why:** separates "extraction is a bad idea" from "the small model cannot extract". Ties directly to F3/F4.
- **Phase:** 1 for X1, X6 (highest value); X2–X5, X7 in Phase 3 while ERN lasts.
- **Calls:** included in each X entry ("per model"). **Rule:** as each X entry, compared NEM vs ERN. **Status:** run; PAUSED if ERN disappears.

---

## 5. Write-time memory

### W1 — A61 (summary tree) on debug8 with ERN as writer
- **What:** A61-pre two-layer summary tree, writer = ERN, reader unchanged.
- **Why:** the only cheap test of "write-time is brittle on a free model" vs "brittle, period". A61-pre had 5 parse failures with NEM; A61 cost 218 calls on hard30 (6.4× A72).
- **Phase:** 1. **Calls:** **~50–60** (A61-pre debug8 ~50 + judge).
- **Metrics:** parse failures, truncations, empty-stub count, write calls/q, `STD-ACC`, `STD-COST`.
- **Rule:** 0 parse failures and accuracy ≥ A72 on debug8 → "brittleness was the model" (directional only; n=8); else F4 stands. No scale-up in s14. **Status:** run; PAUSED if ERN disappears.

---

## 6. Query methods (Finding 1, NEG) — all kept, each separate

Shared screen: generate the query (≈1 call/q, no judge), run retrieval, compute S1 measures vs the baseline at the same k. **Pass to reader** if any of: all-evidence recall +2 questions over baseline; gold-in-final-pack +2; any question type +2. Permissive on purpose. Every query entry logs the **plan, fallback flag and fallback rate**; fallback rows are reported separately and never counted as the method.

### Q1 — Templates by question type (predicted type)
- **What:** predict the type with rules or one cheap call (**never the dataset label**), then apply fixed templates: update → entity + "now / changed / moved / switched"; multi-session → "every time I … / each …"; temporal → extract a date range; preference → "I like / prefer / usually".
- **Mechanism:** fixed templates avoid free-form JSON, so no fallback problem.
- **Why:** least brittle way to target the query; addresses missed updates and missed list members.
- **Phase:** 3. **Calls:** screen ~1/q × 61 ≈ 60; reader if pass ≈ 1.8 × 61 ≈ 110 per reader → **~170–280**.
- **Metrics:** type-prediction accuracy (vs dataset label, offline only), S1 measures, `STD-ACC`, `STD-COST`. **Rule:** screen pass → reader; confirmed per A6 → Phase 6. **Status:** run.

### Q2 — HyDE in the user's own voice, by type
- **What:** generate 2–3 short first-person lines in the shape the evidence would have ("I bought…", "I moved to…"), typed by predicted type; embed and retrieve.
- **Mechanism:** memory is the user's own statements; a hypothetical statement matches them better than the question.
- **Risk:** invented details pull wrong sessions → keep lines short and generic.
- **Phase:** 3. **Calls:** as Q1 → **~170–280**. **Metrics:** as Q1 + hallucinated-entity rate in generated lines. **Rule:** as Q1. **Status:** run.

### Q3 — Entity sweep (BM25)
- **What:** extract the main entity (rules/NER or one cheap call); BM25 over all sessions mentioning it; add the hits, ordered by date, within the token budget.
- **Mechanism:** finds every mention, including later updates and extra list members.
- **Why:** "missed the 3rd plant" and "missed the update" failures. 0 calls after the entity step.
- **Phase:** 3. **Calls:** screen 0–60; reader ≈ 110 per reader → **~110–280**.
- **Metrics:** S1 measures, sessions added per q, tokens added, `STD-ACC`, `STD-COST`. **Rule:** as Q1. **Status:** run.

### Q4 — Profile pack (standing queries, always added)
- **What:** a fixed set of pre-encoded standing queries (likes, dislikes, habits, constraints, possessions); their top results form a small pack (≤ ~1.5k tokens) added to every question's context.
- **Why:** preference is the weakest type; D2 missed personalization cues twice. **Risk:** noise for other types; low expectations.
- **Phase:** 3. **Calls:** 0 for queries; reader ≈ 1.8 × 61 ≈ **~110 per reader**.
- **Metrics:** preference-type accuracy and non-preference regression, tokens added, `STD-COST`.
- **Rule:** preference gain with no non-preference loss beyond noise → keep; else refuted. **Status:** run.

### Q5 — Standing queries chosen by predicted type
- **What:** Q4, but the standing set varies by predicted type (Dmitry's "slightly varying" idea).
- **Phase:** 3. **Calls:** ~1/q type step + reader → **~170**. **Metrics/rule:** as Q4, compared with Q4. **Status:** run.

### Q6 — Old query methods rerun (DECOMP, MULTI, REWRITE, STEPBACK)
- **What:** the existing methods, rerun after V4 logging; fallback rows tracked and reported.
- **Why:** "query methods do not help" may be "query methods did not run". Paused, not dropped.
- **Phase:** 3. **Calls:** 4 methods × (screen 60 + reader 110 if pass) → **~250–700 per reader**.
- **Metrics:** fallback rate, plan validity, S1 measures, `STD-ACC`, `STD-COST`.
- **Rule:** fallback > 10% after fix → fix parser and rerun once; then as Q1. **Status:** run.

### Q7 — D-TIME with a real date window
- **What:** extract the date range from the question (relative to the question date: "last month", "before my trip"), filter retrieval to that range, with a fall-through when the range is empty.
- **Why:** old D-TIME forced a 28-day window ending at the question date → wrong for older events. This is "time-aware memory" from the LongMemEval paper.
- **Phase:** 3. **Calls:** ~1/q + reader → **~170 per reader** on temporal-heavy subset.
- **Metrics:** range-extraction validity, empty-range rate, S1 on temporal type, `STD-ACC`, `STD-COST`. **Rule:** as Q1 on temporal type. **Status:** run.

### Q8 — Query generation with ERN
- **What:** the best two query-generating methods (from Q1, Q2, Q5, Q6, Q7 screens) with ERN as query writer.
- **Why:** separates "query rewriting is useless" from "the small model writes bad queries".
- **Phase:** 1 if ERN window is short (use Q1/Q2 as default picks), else 3. **Calls:** ~60 screen + ~110 reader per method → **~340**.
- **Metrics/rule:** as source method, NEM-written vs ERN-written. **Status:** run; PAUSED if ERN disappears.

---

## 7. Agentic retrieval (Finding 1, NEG)

Shared controller rules (code, not prompt): the agent must call `answer(text, evidence_session_ids)`; hard cap 6 steps, at the cap it must answer; for update and temporal questions (predicted type), `answer` is refused until one `later_mentions(main_entity)` call was made. Failure buckets logged per question: **stopped too early · looped on the same sessions · evidence not in opened sessions · found evidence but answered wrong** (finding vs reading split). Sets: M (~30 q from union61 dev; winners to fresh-v2). Check V12 context limits first.

### G0 — Random-browse control
- **What:** only tool `open_session(id)`; no search, no map. **Why:** the floor. **Phase:** 4. **Calls:** 10 q × (≤6 + 1 judge) ≈ **~70**. **Metrics:** buckets, steps/q, `STD-ACC`, `STD-COST`. **Rule:** any later G arm must beat G0 clearly, or agents are refuted. **Status:** run.

### G1a — Keyword picking, deterministic vocabulary
- **What:** per session, TF-IDF top terms + named entities (0 calls). The LLM picks relevant keywords from that vocabulary; code fetches matching sessions; reader answers.
- **Why:** tests whether an LLM chooses better queries than the question text. **Phase:** 4. **Calls:** ~3/q × 30 ≈ **~90**. **Metrics:** keyword precision vs gold sessions, S1 measures, `STD-ACC`, `STD-COST`. **Rule:** recall ≥ A72 + 2 questions → reader verdict per A6. **Status:** run.

### G1b — Keyword picking, LLM keywords batched (50–100k tokens/call)
- **What:** as G1a, but keywords per session come from an LLM reading many sessions per call.
- **Why:** Dmitry's batching lever applied to keyword maps. M ≈ 15–30 calls/q.
- **Phase:** 4. **Calls:** 10 q × ~25 ≈ **~250**. **Metrics:** as G1a + keyword-extraction calls/q. **Rule:** beats G1a at the same reader → keep; else note cost. **Status:** run.

### G2 — Map first (timeline index)
- **What:** one line per session (date, top keywords, entities), 0 calls to build. The agent reads the whole map first, then opens sessions by id or date range.
- **Why:** keeps the big picture; goes at opinion-change failures (a topic comes back later). **Phase:** 4. **Calls:** 30 × (≤6 + 1) ≈ **~210**. **Metrics:** buckets, map tokens, `STD-ACC`, `STD-COST`. **Rule:** vs A72/A75 CUR on same q per A6. **Status:** run.

### G3 — Retrieve then expand
- **What:** start from A72 top-k; tools `later_mentions(entity)`, `neighbors(session)`, `search(keywords, date_range)`.
- **Why:** cheapest fix for "a later fact was missed"; competes directly with simply raising k (compare with A75 at matched tokens). **Phase:** 4. **Readers:** NEM and ERN (a weak model failing at tool use is itself a finding).
- **Calls:** 30 × 7 × 2 readers ≈ **~420**. **Metrics:** buckets, tool-call mix, `STD-ACC`, `STD-COST`. **Rule:** beats A75 at matched reader tokens per A6 → keep. **Status:** run; ERN cell PAUSED if ERN disappears.

---

## 8. Chained reading

### C1 — Map-reduce over the full M history ("Chain of Agents", Zhang et al. 2024)
- **What:** split the full M history into ~100k-token chunks in date order; each call reads one chunk + question + notes so far, outputs relevant notes with dates and quotes (reuses the X1 prompt); a final call answers from the notes only.
- **Why:** the no-retrieval baseline on M: never misses gold because of ranking, so it tests finding vs reading directly; carrying notes in date order handles opinion changes. Risk: notes compound mistakes; cost.
- **Phase:** 5. **Readers:** NEM (ERN if available and context allows). **Calls:** ~20 q × (~15 chunks + 1 + 1) ≈ **~340 per reader**.
- **Metrics:** notes recall vs gold evidence, note length growth, `STD-ACC`, `STD-COST`.
- **Rule:** accuracy ≥ A75 TEMP-level on the same q → "reading full history works at N× cost" (Pareto point); below A72 → refuted. **Status:** run.

---

## 9. Headline rerun

### HL1 — Phase 6 headline rerun ×2 on fresh-v2
- **What:** each headline arm twice on fresh-v2: CUR (NEM), best retrieval, A75, TEMP, ERN CUR, and any Phase 3–5 winners.
- **Why:** noise control; F2 needs clean confirmation; labels need replication (A6).
- **Calls:** ~6–8 arms × ~70 q × 2 × 1.8 ≈ **~1,500–2,000** (multi-call winners more). **Metrics:** `STD-ACC`, `STD-COST`, flips between replicates. **Rule:** A6. **Status:** run.

---

## 10. Kept, low priority (0-call replays where possible)

### L1 — Near-duplicate dedupe
- **What:** remove near-duplicate passages from packs; same budget refilled with next-ranked sessions. **Why:** frees budget on M packing. **Calls:** reader only, ~110 per reader on union61. **Metrics:** tokens freed, gold-in-pack change, `STD-ACC`, `STD-COST`. **Rule:** gold-in-pack +2 → reader; else stop. **Status:** kept-low.

### L2 — Edge-position ordering
- **What:** put top-ranked sessions at the start and end of the pack ("lost in the middle"). Code exists. **Calls:** ~110 per reader. **Metrics:** as L1. **Rule:** per A6. **Status:** kept-low.

---

## 11. Excluded (with reasons)

| Method | Reason |
|---|---|
| Chronological reordering (A73) | Lost: 10/30 vs A72 16/30 on hard30 (1W/7L, same rule). Relevance-first order wins. |
| Query methods as currently built | Fallback not logged; D-TIME window bug. Replaced by Q6 and Q7 after the fix. |
| Write-time memory beyond W1 | 6–10× cost (A59 358, A61 218 calls on hard30), broken writers, no shown gain. X3 is the one write-time schema test. |
| Structured fact-table agent | Overlaps X2 + X7; new tool layer; deferred. |
| Full 500-question runs | Quota; not needed for Findings 1–4. |
| Held-out 110 | Never touched. |
