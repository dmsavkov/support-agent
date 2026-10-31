# Messy-documents legal retrieval track — LongMemEval repo
Owner: Dmitry Savkov. Written 2026-11-01 (Europe/Moscow, UTC+3). Persistent record of the chat discussion on the new legal-documents track (31 Oct – 1 Nov 2026). It records decisions and reasons. Method definitions and theory live in [`LEGAL-METHODS.md`](LEGAL-METHODS.md). Paths, layout, CLI and schemas live in the stage plan (`spec/stages/s07-legal-retrieval/plan.md`, drafted by the coding agent). Numbers come from the data field guide built 2026-11-01 from the downloaded files (0 LLM calls); unconfirmed items are marked.

## Conclusion
- **Goal: exploration and personal skill.** A calibrated mental model of which choices at each pipeline step work on real messy legal documents, in English and Russian, and **why**. Not a leaderboard, not the university report. Every method is tied to the failure class it targets.
- **Same loop as the main track, effort shifts.** Document preparation dominates; the query side becomes reasoning; correctness is stricter (exact spans; precision matters as much as recall). Memory is about time; documents are about structure and references.
- **Learning method: practice first, then failure-driven research.** Baseline → classify errors → each failure class becomes a question → 1–2 strong methods from papers → test on own data and own failure cases → record why. Error classes are the centre of each stage.
- **Data v1:** LegalBench-RAG mini split (776 queries, 72 docs) **plus** the Russian bilingual copy, which covers **only CUAD and ContractNLI** (verified). v2: RusLawOD, maybe FinanceBench, advanced methods picked by v1 failures.
- **v1a is retrieval-only at 0 LLM calls**; v1b adds a small capped LLM budget (tens to a few hundred calls across v1).
- **Same repo, independent track, one-way dependency** on the frozen core; main-track tests must pass unchanged. Runs in parallel with s06 cheap-eval.
- **Stage name: `s07-legal-retrieval`** in the normal `spec/stages/` list (repo convention: one numbered stage list; s06 is cheap-eval).

## Verdict summary
| # | Option | Verdict | Reason |
|---|---|---|---|
| 1 | Messy legal documents as the new track | Chosen | New data shape, new skills (parsing, structure, spans); retrieval gold allows 0-call iteration. |
| 2 | Goal = calibrated mental model, not leaderboard | Chosen | User intent: skill and understanding. |
| 3 | Failure-driven targeted research | Chosen | Methods become answers to failure classes, not a list. |
| 4 | LegalBench-RAG mini split first | Chosen | Char-span gold, 4 sources, 194 queries each, published baselines. |
| 5 | Russian bilingual copy in v1 | Chosen | Same gold, one extra run shows the language effect. |
| 6 | Russian set as quality benchmark | Discarded | Machine-translated, unreviewed; a pipeline and morphology test only. |
| 7 | RusLawOD | Later (v2) | Real Russian law, versions; no questions, so a small question set must be built. |
| 8 | FinanceBench | Later (v2, maybe) | Tables and calculations; other skill. |
| 9 | Noisy / conflicting KB track | Folded (v2) | Versions and conflicts = a mutation axis of messy docs. |
| 10 | CLINC150 / BANKING77 | Discarded | Intent classification; small skill gain. |
| 11 | MuSiQue as a track | Discarded | Clean Wikipedia; multi-hop learned inside docs instead. |
| 12 | LongMemEval-V2 | Later | 25M–115M-token haystacks; too heavy now. |
| 13 | tau2-bench / agentic tasks | Later | Different skill; big setup. |
| 14 | Uncertainty deep-dive | Partly folded | Cheap parts ("not found", thresholds) inside answering; full study later. |
| 15 | Agentic memory (procedural, multi-agent) | Later, separate stage | Deep if framed as memory policies over task sequences. |
| 16 | Splits smoke4 / debug16 / val80 / confirm200 | Chosen | Larger than LongMemEval's; retrieval costs 0 calls. |
| 17 | Official char-level P/R@k + "fully covered" + tokens | Chosen | Official metric plus an honest per-query signal. |
| 18 | v1a 0 calls; v1b capped LLM | Chosen | Retrieval must be sound before calls. |
| 19 | 0-call section-title prefixes before LLM prefixes | Chosen | Free first. |
| 20 | Same repo, one-way dependency | Chosen | Reuse core; guard = main-track tests unchanged. |
| 21 | Separate repo | Discarded | Loses core reuse (cache, judge, ladder, audits). |
| 22 | Pin chonkie, fastembed, bm25s, pymorphy3 + Snowball, jina/MiniLM rerankers | Chosen | Covers the comparisons wanted. |
| 23 | Qdrant by default | Discarded | In-memory NumPy is simpler at this scale; Qdrant optional when filtering helps. |
| 24 | Separate track folder outside `spec/stages/` | Discarded | Repo rule `spec.mdc` has one `stages/sNN-<name>/` list; auditors expect it. |

## Theory (short)
**Same loop, different weight.** Both tracks run build corpus → prepare → retrieve → assemble → read → judge. In LongMemEval the sessions were short, clean turns; chunking was trivial and time was the hard part. In legal documents the structure is the signal: sections, clause numbering, defined terms and "see Section X" references decide where the answer is.

**Why the task is hard (field guide).** Median doc ~10k tokens (MAUD ~84k); median gold 311 chars, under 1 % of the doc. All queries are templated ("Consider <doc>; <question>"); CUAD has 35 distinct questions. 43 % of CUAD questions share no content word with the gold. Only 37 % of gold spans fit one fixed 500-char chunk, 77 % fit 2,000. A median MAUD doc has ~498 cross-references. Russian has 3.0 forms per lemma vs 1.6 in English.

**Strict correctness.** The official metric counts characters: recall = gold characters covered by retrieved chunks; precision = gold characters ÷ retrieved characters. Extra text is not harmless; it costs tokens and misleads the reader.

**Practice before theory.** Reading papers first gives a list without priorities. Running a baseline and classifying its errors shows which failures cost most; research then answers real questions. Comparing to published baselines separates implementation bugs from method limits.

## 1. Mental model: what changes from the main track
- **WHAT.** (a) Preparation dominates: structure parsing, section paths, definitions, cross-reference graph. (b) The query side becomes reasoning: expansion with defined terms, synonyms and Russian forms; multi-step retrieve → follow refs → retrieve; parallel sub-queries. (c) Correctness is stricter: exact span; precision as important as recall.
- **WHY.** User asked to calibrate the model "nothing changed much". Correct in loop, wrong in where effort goes.
- **HOW.** Carry over as-is: caching, ladder, failure classification, judge batching (s06), reports, low-level BM25/fastembed/rerank code. New: adapters, span metric, parsers, chunkers, failure taxonomy.

## 2. Learning method
- **WHAT.** Baseline → classify errors → failure class becomes a question → 1–2 strong methods from papers → test on own data including own failure cases → record why.
- **WHY.** Builds a calibrated model, not a method list. Keeps stages small.
- **HOW.** Baselines are references; advanced methods are the experiment. One factor at a time. Compare to published LegalBench-RAG numbers to tell a bug from a method limit.

## 3. Data
### 3.1 LegalBench-RAG (v1, primary)
- **WHAT.** 6,889 queries over 714 docs (paper abstract says 6,858); sources CUAD, MAUD, ContractNLI, PrivacyQA. Mini split: 194 queries per source, 776 queries, 72 docs (verified).
- **HOW.** Official Dropbox timed out; data from HF mirror `awinml/legalbench-rag`, verified by its SHA256SUMS and the 6,889 query count. Licences: LegalBench-RAG MIT, PrivacyQA MIT, CUAD and ContractNLI CC BY 4.0, MAUD not stated. **No redistribution of data.**

### 3.2 Russian bilingual copy (v1)
- **WHAT.** `thethomasmore/legalbench-rag-bilingual_v1_public`: 5,018 queries (CUAD 4,041, ContractNLI 977), 557 RU docs; same passages as EN. **MAUD and PrivacyQA are absent.** All 194 mini queries of CUAD and of ContractNLI have RU pairs (field guide ran them).
- **WHY.** Same gold, so one extra run isolates the language effect.
- **HOW.**
  - No RU char offsets. The adapter locates each gold passage text in the RU doc: found verbatim in 100 % of 7,622 passages. EN offsets on RU docs hit 0 %. 8 of 544 mini passages occur more than once in their doc: needs a rule (default: pick the occurrence nearest the EN relative position; log it).
  - 45 of 557 RU docs are shorter than EN (Russian is normally ~7 % longer): possibly partial translations. Rule: flag; exclude from RU scores after spot-check (default).
  - ~6.6 % of RU words are Latin script (party names, defined terms); 485 mixed-script tokens. Index both scripts.
  - The card says GPT-4o; the records' annotator field says `translation-haiku-v1` ×3,737 and `translation-claude-code-v1` ×1,281. Record the contradiction.
  - Card says Apache-2.0 and calls CUAD/ContractNLI "MIT"; upstream is CC BY 4.0. Licence unclear: no redistribution.
  - One RU file renamed (`/` → `_`); 196 records with URL-encoded paths.
- **Verdict:** pipeline and morphology test, not a quality benchmark.

### 3.3 v2 and later
RusLawOD (`irlspbru/RusLawOD`, real Russian acts; versions and amendment chains; no questions → build a small set), maybe FinanceBench (tables, calculations), version/conflict variants (Noisy/conflicting KB folded here), tables, scanned pages (ColPali), GraphRAG/RAPTOR, later the self-improving loop. Agentic memory: separate later stage.

## 4. Splits
- **WHAT.** Stratified by sub-benchmark, fixed seed, frozen disjoint ID lists, same IDs for EN and RU: **smoke4** (1 per sub, code check only), **debug16** (4 per sub), **val80** (20 per sub, main comparison), **confirm200** (50 per sub, held out, winners only).
- **WHY.** Larger than LongMemEval's (8/40) because retrieval is 0 calls.
- **HOW.** Needs 75 queries per sub; mini has 194 per sub, so it fits. The RU run uses the CUAD and ContractNLI part of each split (smoke 2, debug 8, val 40, confirm 100), since RU lacks MAUD and PrivacyQA.

## 5. Metric
- Official char-level precision and recall@k: intersection of the union of retrieved char ranges with gold ranges; partial coverage counts partially.
- Plus **fully covered** per query (≥ 95 % of gold chars retrieved) as the honest signal, and **tokens in context**.
- Retrieval metrics decide which methods go to the reading test.

## 6. Calls and phases
- **v1a:** retrieval only, 0 LLM calls; the whole ladder is free.
- **v1b:** small capped budget (tens to a few hundred calls across v1): contextual chunk prefixes (~1 call/chunk, cached once per corpus), query decomposition and HyDE (~1/question), iterative retrieval (1–2/question), phase-2 reading check (reader + batched judge from s06) on debug16/val80.
- Chunk context starts with 0-call section-title prefixes; LLM-written prefixes are v1b.
- Test flow: smoke gate for code validity → debug → val; any LLM method: FakeLLM → proxy → one real canary.

## 7. Baselines observed (field guide, 0 calls)
BM25, 500-char chunks, Snowball stems, recall@64: CUAD 48 %, MAUD 5.4 %, ContractNLI 65 %, PrivacyQA 48 %, all mini (one shared corpus) 35 %; precision ~1 % or below by construction. RU stemmed: CUAD 38 %, ContractNLI 55 %; RU unstemmed: CUAD 25 %, ContractNLI 47 %. The paper's embedding setups report overall recall@64 ~62–76 %, MAUD ~28 % (from the earlier research note; believed, not re-checked).

## 8. Repo and stack
- Same repo, independent track. The track imports the frozen core (cache, LLM client, judge, ladder, reports, audits); the core never imports the track. Own adapters, methods, sets, results area and spec folder. Guard: main-track tests pass unchanged after every change. Layout left to Cursor.
- Stack pinned: chonkie (token, sentence, recursive, semantic, late chunkers), fastembed (`bge-small-en-v1.5`, `multilingual-e5-large`; BGE-M3 not listed on fastembed's supported-models page checked 2026-11-01), bm25s, pymorphy3 + Snowball for Russian, `jina-reranker-v2-base-multilingual` and MiniLM cross-encoder. In-memory NumPy index by default; Qdrant (local/embedded) only when metadata filtering helps — Cursor decides.

## Open questions
- RU duplicate-occurrence rule: default nearest to the EN relative position.
- RU short docs (45): default flag and exclude from RU scores; report both.
- Published-baseline comparison: default re-read paper tables before v1a ends and log mismatch causes.
- v1b call cap: default 300 calls across v1, within the daily rule.

## Links (checked 2026-11-01)
- Data: [LegalBench-RAG paper](https://arxiv.org/abs/2408.10343) · [official repo](https://github.com/zeroentropy-ai/legalbenchrag) · [HF mirror awinml/legalbench-rag](https://huggingface.co/datasets/awinml/legalbench-rag) · [Bilingual RU copy](https://huggingface.co/datasets/thethomasmore/legalbench-rag-bilingual_v1_public) · [RusLawOD](https://huggingface.co/datasets/irlspbru/RusLawOD) · [RusLawOD code](https://github.com/irlcode/ruslawod) · [FinanceBench](https://arxiv.org/abs/2311.11944)
- Later directions: [LongMemEval-V2](https://arxiv.org/abs/2605.12493) · [tau2-bench](https://arxiv.org/abs/2506.07982) · [MuSiQue](https://arxiv.org/abs/2108.00573) · [ConflictBank](https://arxiv.org/abs/2408.12076)
- Stack: [chonkie](https://github.com/chonkie-inc/chonkie) · [fastembed supported models](https://qdrant.github.io/fastembed/examples/Supported_Models/) · [bm25s](https://github.com/xhluca/bm25s) · [pymorphy3](https://pypi.org/project/pymorphy3/) · [Snowball Russian stemmer](https://snowballstem.org/algorithms/russian/stemmer.html) · [qdrant-client](https://github.com/qdrant/qdrant-client)
