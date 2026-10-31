# Robustness and generalisation — LongMemEval project

Owner: Dmitry Savkov. Written 2026-10-31 (UTC+3). Persistent record of the chat discussion. No paths, code or schemas here: the coding agent decides those (see `s05-robustness/brief.md`).

## Conclusion
- Robustness is a **separate dimension**: a "stability bench" of test-set variants. Any architecture runs against any variant. You pick the variants per case with named suites (e.g. `quick`, `robust`, `transfer`).
- There are **two different claims**, and we test both:
  - **Mutations** of LongMemEval-S are a controlled ablation: same users, same questions, one change, so the cause of any drop is known.
  - **Other datasets** (LongMemEval-M, LoCoMo, later HaluMem) test generalisation: everything changes at once, so a drop means "does not transfer", but not why.
- Five mutations: distractors, evidence deletion, date shift, turn/format noise, question paraphrase (D12). All are rule-based with fixed seeds. Labels are known by construction. They make no LLM calls.
- Default test flow: **FakeLLM, then EVREC, then one real canary** per bench or mutation. val40 / val100 runs come later, only when you ask.
- **Caching is the top-priority rule.** One shared cache keyed by content, never by dataset name. Reports show hit rates. The audit fails on a low hit rate.
- Reports reuse the existing generator and add a **stability matrix** view.

## Verdict summary
| # | Option | Verdict | Reason |
|---|---|---|---|
| 1 | Stability bench as a separate dimension, selectable suites | Recommended now | Any arm can run on any test set. No copies of results. |
| 2 | Distractor injection, simple-safe version | Recommended now | Cheap. Tests whether retrieval resists similar but wrong sessions. |
| 3 | Same-attribute ("clever") distractors | Discarded for now | Can create a new valid or contradicting answer. That breaks the label. |
| 4 | Evidence deletion → abstention | Recommended now | Tests calibrated abstention with known labels. |
| 5 | Date shift | Recommended now | Tests whether temporal reasoning uses real dates or memorised ones. |
| 6 | Turn/format noise (levels 1–2; level 3 optional) | Recommended now | Tests sensitivity to messy real chat. Evidence stays frozen. |
| 7 | D12 question paraphrase | Recommended now | Cheap. Router and query rewrite may overfit LongMemEval wording. |
| 8 | "Contradicted" evidence condition (MemTrace style) | Later | Needs careful knowledge-update or false-premise injection. |
| 9 | LongMemEval-M | Recommended now (small ladder) | Same questions, larger haystack: a clean "does it scale" test. |
| 10 | LoCoMo | Recommended now (small ladder) | Public, small, different format: a true transfer test. |
| 11 | HaluMem | Later | Separate small transfer check. Not a substitute for mutations. |
| 12 | LoCoMo sample of 40 total | Discarded | About 8 per category: too few. Use 100 total. |
| 13 | debug8 for robustness claims | Discarded | n=8 cannot show a drop. |
| 14 | New auditor agent file | Discarded | Reuse audit-base with stage instructions. |

## Theory (short)
- **Ablation vs generalisation.** An ablation changes one factor and holds the rest fixed, so a score change is caused by that factor. A generalisation test changes the data source. It answers "does it still work?" but confounds many factors (format, users, question style, judge behaviour). The two answer different questions, so neither replaces the other.
- **Distribution shift.** A method tuned on one benchmark can learn its surface patterns (question templates, date ranges, clean turns). Shift tests move one surface factor while the meaning stays. A drop shows reliance on that surface.
- **Why controlled perturbations.** They are cheap, deterministic, and labelled by construction. No new annotation is needed. They run on the same IDs, so paired tests (McNemar) apply, and they have more power than unpaired comparisons across datasets.
- **Abstention and calibration.** A memory system must say "not mentioned" when the evidence is absent. Evidence deletion makes such cases from answerable ones, so the gold label is certain. A good system abstains on these items and still answers the clean ones.
- **Evidence recall vs evidence use.** Failure has two sources: the evidence never reached the reader (retrieval), or it reached the reader and was not used (reading/reasoning). EVREC measures the first. Accuracy given that the evidence was retrieved measures the second. MemTrace reports that evidence use is the main bottleneck.

## 1. Stability bench (separate dimension)
- **WHAT.** A set of named test-set variants (clean S, each mutation, M, LoCoMo) in one shared format. Architectures and variants are independent. Named suites choose what runs: e.g. `quick` (date shift + deletion, free EVREC screen), `robust` (all five mutations), `transfer` (M + LoCoMo).
- **WHY.** You want to take any method and run it against the bench without changing the method. Results stay in one place, tagged by bench, so the stability view is a view, not a copy.
- **HOW.** Adapters convert other datasets once into the shared format. Mutation scripts read one variant and write another, so they also work on LoCoMo for free. Each variant records its source, rule, seed and item IDs.

## 2. Two claims: mutations vs other datasets
- **WHAT.** Mutations = robustness ablation of our own system. Other datasets = transfer.
- **WHY.** With a mutation, the report can say "distractors cost X points". With another dataset, it can only say "drops Y points on LoCoMo". Even distractors on HaluMem test a different thing than distractors on val40.
- **HOW.** Run both. Report them in separate columns.

## 3. Mutations of LongMemEval-S
All mutations: deterministic, fixed seed, labels known by construction, no LLM calls, never edit the original files, regenerate by rule (never hand-patch items), log per item what changed.

### 3.1 Distractor injection
- **WHAT.** Insert sessions from other questions/users into the haystack.
- **WHY.** Tests whether retrieval and reading resist plausible but irrelevant content.
- **HOW.** Choose candidates that are lexically similar to the question (BM25). Insert them at random positions, with timestamps inside the haystack range. For temporal questions, never between the gold sessions. Safety: reject candidates that contain the gold answer string or a near number/date. Reject sources of the same type and attribute, which could create a contradicting or new valid answer. Run EVREC after. **Verdict:** simple-safe version now (unrelated-attribute sessions of other users + answer-string filter, ~50 lines). Clever same-attribute distractors are discarded for now.

### 3.2 Evidence deletion → abstention
- **WHAT.** Remove the gold evidence sessions. The label becomes "not mentioned".
- **WHY.** Tests calibrated abstention with a certain label.
- **HOW.** Remove all gold evidence sessions. Search the rest of the history for the answer string. If found, drop the item. Expected EVREC = 0 by construction.

### 3.3 Date shift
- **WHAT.** Move all dates by the same seeded offset.
- **WHY.** Tests whether temporal reasoning computes from the given dates, not from memorised ones.
- **HOW.** Shift session dates and the question date (metadata, mechanical). Find in-text dates with regex + a date parser (catches about 90 %). In evidence and answers: shift absolute dates. Skip or flag items with relative, weekday, season or holiday mentions. Leave in-text dates outside the evidence alone. Recompute absolute answers. Expected EVREC: unchanged.

### 3.4 Turn/format noise
- **WHAT.** Make the chat messier without changing its content.
- **WHY.** Real chat has typos, split messages and filler. Methods tuned on clean turns may break.
- **HOW.** Evidence sessions are frozen: never split, merged or given filler. Level 1 (non-frozen): casing, whitespace, punctuation, about 2 % typos. Level 2 (non-frozen): split long turns, merge short neighbours, insert 1–3 filler turns per session. Optional level 3: format-only noise on evidence, but never on the sentence with the answer. Session order and timestamps stay the same. Expected EVREC: a small drop only.

### 3.5 D12 question phrasing
- **WHAT.** 2–3 paraphrases per question (formal/casual, reordered clauses, synonyms, indirect such as "remind me what…"). Same meaning and answer.
- **WHY.** The router (D5, mainly the rule classifier) and step-back / query rewrite were tuned on LongMemEval wording. They may overfit its templates.
- **HOW.** Only the question text changes. Architectures do not change. Memory writing does not depend on the question, so the shared write cache reuses it; cost is about reader + judge + routing/rewrite calls. The Cursor coding agent writes the paraphrases itself (no OpenRouter calls). Rules: no answer hints, not near-copies, real variety. You review about 10.

### 3.6 Later: contradicted evidence
- **WHAT.** Inject a knowledge update or false premise that contradicts the evidence.
- **WHY.** MemTrace shows safe abstention does not imply correcting a false premise.
- **Verdict:** later. Labels need more care.

## 4. Generalisation datasets

### 4.1 LongMemEval-M
- **WHAT.** Same benchmark, much larger haystacks: about 500 sessions (~1.5M tokens) per question vs about 50 in S.
- **WHY.** Reusing the S question IDs gives a clean "does it scale" test: only haystack size changes.
- **HOW.** The Hugging Face dataset `xiaowu0162/longmemeval` contains `longmemeval_s`, `longmemeval_m` and `longmemeval_oracle` (verified). **Not yet verified:** that M has the same question IDs as S, and that the gold evidence sessions are in the M haystacks. Check both first. Costs: retrieval-only arms (D1) keep about the same call count but need heavy local CPU embedding (cache it). Memory-writing arms (D3) need about 10× write calls, so run them only for the winner or on a small set.

### 4.2 LoCoMo
- **WHAT.** 10 very long two-person conversations, 1,986 questions. Verified by downloading the official `data/locomo10.json` from GitHub.
- **Format (verified).** `speaker_a` / `speaker_b`; `session_N` with `session_N_date_time` (e.g. "1:56 pm on 8 May, 2023"); turns `{speaker, dia_id "D1:3", text}` (some turns also carry image fields: `img_url`, `blip_caption`); QA `{question, answer, evidence [dia_ids], category}`. Counts: cat 4 = 841, cat 5 = 446, cat 2 = 321, cat 1 = 282, cat 3 = 96.
- **Category mapping.** The file has no names. The official evaluation code and two GitHub issues (#6, #29) confirm: **1 multi-hop, 2 temporal, 3 open-domain, 4 single-hop, 5 adversarial.** Note: the paper's prose list uses a different order (1 single-hop, 2 multi-hop, …). Use the code mapping and state it in reports.
- **Adversarial (cat 5).** No `answer` field, only `adversarial_answer` (the bait). Map to abstention ("not mentioned"). The official scorer also counts cat 5 correct when the output says "no information available" or "not mentioned".
- **Leak risk (R1).** `session_summary`, `event_summary` and `observation` are pre-built by the authors. Never feed them to methods.
- **WHY.** A different format, people and question style: a real transfer test. Small and public, no key.
- **HOW.** A thin adapter (about 80 lines) maps it to the harness format: each question becomes an item whose haystack is its conversation; evidence turn IDs map to session IDs (EVREC works at session level; keep turn IDs for a finer EVREC later); question date = date of the last session; the speaker role mapping is chosen once and logged. Memory writing is cached once per conversation (about 200 questions share a history), so D3 is cheap here. Judge: reuse our prompt; spot-check about 20 verdicts, because gold answers are short and some are messy.
- **Hugging Face copies** are community uploads (`adymaharana/locomo`, `mteb/LoCoMo`, `CodyTonn/LoCoMo`, `Percena/locomo-mc10` multiple-choice). The GitHub file is the source of truth.

### 4.3 HaluMem
- **WHAT.** A benchmark for hallucination in agent memory systems (arXiv 2511.03506).
- **Verdict:** later, as a separate small transfer check (e.g. 40 items). New format, adapter, maybe judge. Not a substitute for mutations.

### 4.4 MemTrace (reference, not a dataset to run now)
- **WHAT.** Benchmark with the knowledge point (one typed user fact) as the unit. It probes each fact by memory age × question type (current, earlier, trajectory) × evidence condition (present, missing, contradicted by false premise). 13 memory-system configurations tested.
- **Finding (confirmed from the arXiv abstract).** Evidence use, not retrieval, is the main bottleneck: when systems fail, the evidence was retrievable 10× more often than missing.
- **User-supplied, not confirmed from the abstract:** built on HaluMem-Medium, 835 knowledge points, 15,422 rows.
- **Takeaway.** Report per arm both EVREC (retrieval) and accuracy given evidence retrieved (evidence use).

## 5. Sample ladders
Fixed ID lists and seeds. Small sets first; larger sets contain the smaller ones where possible (fills the cache).
| Bench | smoke | debug | val (later) |
|---|---|---|---|
| LoCoMo | smoke3: 3 questions, one conversation, mixed categories | debug10: 1 per conversation, all categories covered | val100: 10 per conversation, stratified by category, ≥ ~15 per category |
| LongMemEval-M | m_smoke3 = S smoke3 IDs | m_debug8 = S debug8 IDs | m_val40 = S val40 IDs |
| S mutations | smoke3 | debug8 | val40 |
- 40 total for LoCoMo was rejected: about 4 per conversation is fine overall, but about 8 per category is too few, and cat 3 has only 96 in total.
- For per-category LoCoMo claims, run all 1,986 with EVREC (free).

## 6. Test workflow
| Level | Calls | Purpose | Default |
|---|---|---|---|
| FakeLLM | 0 | Files load, pipeline runs end to end | Yes |
| EVREC (renamed oracle-proxy) | 0 | Evidence recall at context; main free signal; never cited as accuracy | Yes |
| One real canary per bench/mutation | ~2–20 | Real reader behaves sanely; baseline architecture only | Yes |
| val40 / val100 | ~40–100 × calls/Q | The only level cited, as drop vs clean | Later, on request |
- debug8 is skipped for claims: at n=8 it cannot show a drop.
- Expected EVREC: distractors and noise drop a little; date shift unchanged; deletion = 0.

## 7. Caching (top priority)
- One shared cache for everything, keyed by content (session text + model + prompt version), never by dataset name or path. An unchanged session in a mutated copy reuses its embedding, summary and memory-write results.
- Memory writing cached per chat history, not per question (LoCoMo: once per conversation; M: reuse the S sessions it contains).
- Embeddings and indexes cached locally, mainly for M.
- Reader and judge cached by prompt + context hash: reruns are free.
- Every report shows cache hit rate and new vs cached calls. The audit fails on an unexpectedly low hit rate (e.g. noise re-running memory writing for frozen evidence sessions).
- Run order fills the cache: clean before mutations; small before large.

## 8. Reports
- Reuse the existing generator and HTML style. Add one view.
- **Stability matrix:** rows = architectures, columns = bench variants, cell = score and drop vs clean, with McNemar verdict. For EVREC (free) and accuracy (real).
- **Extra column:** accuracy given evidence retrieved (evidence use).
- **Per-bench detail:** the existing per-run report, filtered to that bench.

## 9. Self-audit by the coding agent
- Reuse audit-base and the audit-experiment-results / audit-trajectory pattern with stage-specific instructions. No new agent file.
- When: after the LoCoMo adapter, after LongMemEval-M, after each finished mutation, and a final audit.
- Plus: the agent self-reviews 5 random items per mutation (original vs mutated, one verdict per item) and makes an HTML diff page for your review.

## Links (all checked 2026-10-31, HTTP 200)
- LongMemEval paper: https://arxiv.org/abs/2410.10813
- LongMemEval code: https://github.com/xiaowu0162/LongMemEval
- LongMemEval data (S, M, oracle): https://huggingface.co/datasets/xiaowu0162/longmemeval
- LoCoMo paper: https://arxiv.org/abs/2402.17753
- LoCoMo code and data: https://github.com/snap-research/locomo
- LoCoMo project page: https://snap-research.github.io/locomo/
- LoCoMo category mapping issues: https://github.com/snap-research/locomo/issues/6 and https://github.com/snap-research/locomo/issues/29
- LoCoMo community HF copy (author upload, likely): https://huggingface.co/datasets/adymaharana/locomo
- HaluMem paper: https://arxiv.org/abs/2511.03506
- HaluMem code: https://github.com/MemTensor/HaluMem
- MemTrace paper: https://arxiv.org/abs/2606.17328
