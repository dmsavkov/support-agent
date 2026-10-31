# Legal retrieval methods — definitions, theory, failure classes
Owner: Dmitry Savkov. Written 2026-11-01 (Europe/Moscow, UTC+3). Companion to [`LEGAL-TRACK.md`](LEGAL-TRACK.md) (decisions) and `spec/stages/s07-legal-retrieval/brief.md` (stage contract). Concrete methods by pipeline step, each with mechanism, example, knobs, defaults, target failure class, expected effect, cost and verdict. Numbers are from the 2026-11-01 data field guide (0 calls). No implementation details: Cursor decides code and layout.

## Conclusion
- The biggest losses at baseline are **vocabulary gap** (43 % of CUAD questions share no content word with gold), **long-doc dilution** (MAUD recall@64 5.4 %) and **chunk boundaries** (only 37 % of gold fits one 500-char chunk). v1a attacks these at 0 calls: clause-aware chunks, section-path prefixes, doc-level routing, hybrid search, reranking, template expansion, cross-ref following.
- Russian adds **word-form mismatch** (3.0 forms per lemma; unstemmed BM25 loses 14 pt recall@64 on CUAD vs 7 pt in EN). Lemmas or stems are mandatory.
- **Precision** is ~1 % at k=64 by construction. Trimming and token budgets are needed before any reader.
- LLM methods (contextual prefixes, decomposition, HyDE, iterative retrieval, reading) are v1b, capped.
- **One factor at a time** against a fixed reference pipeline.

## Theory (short)
**Lexical vs dense on templated legal queries.** BM25 matches words. It wins on rare exact terms ("Superior Proposal", party names, "Section 7.3") and fails when the question and the clause use different words ("exceptions to competitive restrictions" vs "save that nothing … shall prevent you"). Dense embeddings match meaning, so they bridge synonyms. But templated queries look alike: every CUAD question about a contract embeds near every clause of every contract, and sibling templates ("licensee's" vs "licensor's affiliates") embed almost identically. So dense fails on precision between near-identical clauses, BM25 fails on vocabulary. Hybrid fusion plus a cross-encoder reranker uses both.

**Chunk boundaries and char-level recall.** The metric counts gold characters inside retrieved chunks. A fixed window cuts a clause in two; the top chunk then covers half the gold, and recall is half even if the "right place" was found. Small chunks raise precision but split clauses; big chunks keep clauses whole but cap precision (a 311-char gold in a 2,000-char chunk is at most ~16 % precision). Clause-aware chunks and "retrieve small, return the parent" address both.

**Precision vs recall.** Recall@k grows with k and chunk size; precision falls. For retrieval-only scoring both are reported; for a reader, extra text costs tokens and adds wrong candidates (sibling clauses). Report P and R at several k plus "fully covered" and tokens in context; pick the operating point per use.

**Russian morphology and BM25.** BM25 treats each surface form as a separate term. Russian inflects nouns for 6 cases and 2 numbers, verbs for person, gender, tense and aspect: "договор", "договора", "договору", "договором" are four different terms. Query and clause rarely share the same form, so term overlap drops. Lemmatisation (pymorphy3: "договора" → "договор") or stemming (Snowball: "договора" → "договор") merges them.

**Cross-reference structure.** Legal text is a graph: "subject to Section 7.3(d)(ii)" and defined terms ("Company Material Adverse Effect" defined once in Article I) carry meaning that the local chunk lacks. MAUD has ~498 cross-references and ~61 inline-defined terms per doc (median). A retriever that sees only the local chunk misses the exception or the definition. Following references in code is cheap and deterministic.

## Failure-class taxonomy (detected for free from gold spans and retrieved ranges)
| Class | Definition | Free detection rule |
|---|---|---|
| FC1 Wrong document | No retrieved chunk from the gold doc | gold doc ∉ docs of top-k |
| FC2 Right doc, wrong clause | Gold doc retrieved, gold chars covered = 0 | doc hit, recall = 0 |
| FC3 Sibling / near-duplicate clause | Top chunk is a similar clause (e.g. licensor vs licensee; repeated template) | top chunk text similarity to gold high (e.g. ≥ 0.8 token Jaccard) but no overlap; or sibling template present |
| FC4 Split across chunk boundary | Gold partly covered | 0 < gold coverage < 95 %, and gold span crosses a chunk boundary |
| FC5 Missed cross-reference | Gold chunk referenced ("Section X") by a retrieved chunk but not retrieved | a top-k chunk mentions the section id of an uncovered gold span |
| FC6 Missed definition | Gold is (or needs) a definition of a term in the query or retrieved text | uncovered gold sits in a definitions section or contains `"Term" means` |
| FC7 Russian word-form mismatch | EN query hits, RU same query misses | per-query EN recall − RU recall large; recovered by lemma/stem variant |
| FC8 Translation artefact | RU miss explained by translation | gold doc flagged short (45 docs), mixed-script tokens, or inconsistent template translation |
| FC9 Precision loss | Gold found but buried in text | recall high, tokens in context large / precision low |

Each run reports class counts per sub-benchmark and language. Classes are rule-assigned, then spot-checked by hand on debug16.

## Comparison rule (one factor at a time)
- Fix a **reference pipeline**: plain text, recursive chunks 500 chars, no prefix, BM25 with Snowball stems, top-k, no rerank (reproduces the field-guide baseline).
- Change **one** step per arm. Stack winners only after each wins alone on val80.
- Report recall@k and precision@k at k ∈ {1, 4, 16, 64}, fully covered, tokens, per sub and language; class counts vs reference.
- confirm200 is touched only for the final 1–3 winners.

---

## A. Parsing and cleaning
**A1 Plain text with offset map (reference).** Read the file as is; any normalisation keeps a map back to raw character offsets, because the metric is on raw text. *Example:* collapse "  \n  " to one space but remember the raw positions. Knobs: none. Failure: precondition for all. Cost 0. **v1a, reference.**

**A2 Structure-aware parse (clause tree).** Detect headings and numbering by rules ("ARTICLE IX", "9.3", "(b)", "(ii)"; RU "Статья 5", "1.", "а)") and build a tree; every span gets a section path "Article IX › 9.3 › (b)". Knobs: rule set (headings only vs headings + numbering). Default: headings + numbering. Failure: FC2, FC4, FC5, FC6. Expected: enables B3/C1/F1; MAUD (median 42 heading lines, 2,005 lines per doc) gains most. Cost 0. **v1a.** Source: [Docling](https://arxiv.org/abs/2408.09869) (PDF layout; here text rules suffice).

**A3 Cleaning.** Remove page numbers, repeated headers/footers, "[signature page …]" lines; fix glued words ("safeguardPersonal") and broken lines. Knobs: on/off per rule. Default: off in reference, one rule at a time. Failure: FC9, FC3. Expected: small; repeated MAUD lines are short. Cost 0. **v1a, low priority.**

## B. Chunking
**B1 Fixed token/char windows.** Cut every N chars with overlap O. Knobs: N ∈ {250, 500, 1000, 2000}, O ∈ {0, 20 %}. Default: 500, 0 (reference). Failure: shows FC4 vs FC9 tradeoff. Expected: field guide: gold fits one chunk 37 % at 500, 60 % at 1,000, 77 % at 2,000. Cost 0. **v1a.**

**B2 Recursive split (RCTS).** Split on paragraph, then line, then sentence, then word until ≤ N. Knobs: N ∈ {500, 1000}. Failure: FC4. Expected: LegalBench-RAG paper found RCTS beat fixed-size. Cost 0. **v1a.** Source: [LegalBench-RAG](https://arxiv.org/abs/2408.10343).

**B3 Clause / section chunks.** One chunk per leaf of the A2 tree; long leaves split by B2; heading kept in the chunk. *Example:* MAUD gold "9.3 Termination by the Company." stays with its body. Knobs: max size {1000, 2000}. Failure: FC4, FC2. Expected: largest gain on MAUD and CUAD. Cost 0. **v1a, high priority.**

**B4 Sentence chunks.** One or a few sentences per chunk (chonkie sentence chunker). Knobs: sentences per chunk {1, 3}. Failure: FC9. Expected: higher precision, lower recall on long clauses (MAUD p90 gold 1,653 chars). Cost 0. **v1a.**

**B5 Small-to-big (parent return).** Index small chunks (sentences), return the parent clause (or a window) for scoring. Knobs: parent = clause vs ±1 neighbour. Failure: FC4 with good precision ranking. Cost 0. **v1a.**

**B6 Semantic chunking.** Split where embedding similarity between neighbouring sentences drops. Knobs: threshold {default, stricter}. Failure: FC4. Expected: unclear on templated legal text; test once. Cost 0 (local embedder). **v1a, one arm.**

**B7 Late chunking.** Embed the whole doc (long-context embedder), then pool token vectors per chunk, so each chunk vector carries document context. Knobs: model window; doc split for MAUD (up to ~250k tokens). Failure: FC2, FC6 (context lost in isolated chunks). Expected: limited by embedder window; MAUD exceeds it. Cost 0. **v1a if a long-context model is available in chonkie/fastembed; else v2.** Source: [Late Chunking](https://arxiv.org/abs/2409.04701).

## C. Index-time enrichment
**C1 Title + section-path prefix (0 calls).** Prepend "Doc: Tiffany–LVMH Merger Agreement › Article IX Termination › 9.3" to each chunk before indexing. Knobs: title only / path only / both. Default: both. Failure: FC1, FC2 (the "Consider <doc>" part names the doc). Expected: big on the shared-corpus "All" setting (35 % recall@64 vs per-source). Cost 0. **v1a, high priority.**

**C2 LLM contextual prefix.** One LLM call per chunk writes 1–2 sentences situating it in the doc; prepend before BM25 and embedding. Knobs: model, prefix length. Failure: FC2, FC6, vocabulary gap. Cost ~1 call/chunk, cached once per corpus (restrict to debug16/val80 docs). **v1b, only if C1 leaves a gap.** Source: [Contextual Retrieval (Anthropic)](https://www.anthropic.com/news/contextual-retrieval).

**C3 Defined-term table.** Extract `"Term" means …` / `“Term” shall mean` (RU "означает", "под … понимается") into a table term → definition span. Used by E2 and F1. Failure: FC6. Expected: MAUD ~61 terms/doc; MAUD questions "What is the Definition of 'Knowledge'" (146 in full) hit directly. Cost 0. **v1a.**

**C4 Cross-reference graph.** Resolve "Section 7.3(d)(ii)", "paragraph 13.2" to tree nodes; store edges. Used by F1. Failure: FC5. Cost 0. **v1a.**

## D. Indexing and retrieval
**D1 BM25 (reference).** bm25s, k1 1.5, b 0.75, lower-case `\w+`, Snowball stems (EN). Knobs: k1, b fixed; tokeniser variant only. Failure: reference. Expected: reproduce field guide recall@64 (CUAD 48.1, MAUD 5.4, ContractNLI 65.0, PrivacyQA 48.2, All 35.0). Cost 0. **v1a.**

**D2 Russian BM25 variants.** Raw forms vs Snowball stems vs pymorphy3 lemmas; Latin tokens kept as-is (6.6 % of RU words). *Example:* "договора" → stem "договор", lemma "договор"; "использованного" → lemma "использовать". Failure: FC7. Expected: stems +14 pt recall@64 on CUAD vs raw (field guide: 24.6 → 38.4); lemmas ≈ stems (5,579 lemmas vs 5,537 stems). Cost 0. **v1a.** Source: [pymorphy3](https://pypi.org/project/pymorphy3/), [Snowball Russian](https://snowballstem.org/algorithms/russian/stemmer.html).

**D3 Dense retrieval.** fastembed `bge-small-en-v1.5` (EN) and `multilingual-e5-large` (EN+RU; uses "query:"/"passage:" prefixes); also `paraphrase-multilingual-mpnet-base-v2` as a smaller multilingual check. BGE-M3 not listed on fastembed's model page (checked 2026-11-01). Knobs: model. Failure: vocabulary gap (43 % zero-overlap CUAD). Expected: up on CUAD/PrivacyQA, risk of FC3. Cost 0. **v1a.** Source: [bge-small](https://huggingface.co/BAAI/bge-small-en-v1.5), [multilingual-e5-large](https://huggingface.co/intfloat/multilingual-e5-large).

**D4 Hybrid with RRF.** Merge BM25 and dense ranks: score = Σ 1/(60 + rank). Knobs: RRF k {60}; weighted vs plain. Failure: vocabulary gap + exact terms. Expected: ≥ best single. Cost 0. **v1a.** Source: Cormack et al., "Reciprocal Rank Fusion…", SIGIR 2009 (link not verified; host returned errors).

**D5 Cross-encoder rerank.** Rescore top-50 with `ms-marco-MiniLM-L-6-v2` (EN) or `jina-reranker-v2-base-multilingual` (EN+RU). Knobs: candidates {50, 100}. Failure: FC3, FC2. Expected: precision gain; note LegalBench-RAG paper reports a general reranker hurt — test, do not assume. Cost 0. **v1a.** Source: [MiniLM cross-encoder](https://huggingface.co/cross-encoder/ms-marco-MiniLM-L-6-v2), [jina reranker v2](https://huggingface.co/jinaai/jina-reranker-v2-base-multilingual).

**D6 Doc-level routing first.** Split the query at ";": the "Consider <doc>" part selects the document (BM25 on titles/first page, or file name + parties), the question part searches only inside it. Knobs: top docs {1, 3}. Failure: FC1. Expected: large in shared-corpus setting; 0 queries have gold in more than one doc. Cost 0. **v1a, high priority.**

**D7 Qdrant / metadata filter.** Same as D6 via payload filter. Verdict: optional; Cursor decides when filtering helps. **v1a optional.**

## E. Query handling
**E1 Raw query (reference).**

**E2 Template / defined-term expansion (0 calls).** Only 52 distinct contract questions (CUAD + ContractNLI) and 19 MAUD. Write per-template expansions once ("exceptions to competitive restrictions" → "save that", "nothing … shall prevent", "provided that"); add defined terms from C3 that appear in the query. Knobs: hand list vs C3 only. Failure: vocabulary gap, FC6. Expected: attacks the 43 % zero-overlap CUAD. Risk: overfit — keep held-out templates (split templates, report seen vs unseen). Cost 0. **v1a.**

**E3 Query decomposition (LLM).** LLM splits a question into sub-questions ("Fiduciary Termination Right triggers" → "termination by the Company", "Superior Proposal", "Alternative Acquisition Agreement"); retrieve each; merge (G). Failure: multi-snippet gold (MAUD 45 % multi-snippet), FC5. Cost ~1 call/question. **v1b.**

**E4 HyDE.** LLM drafts a hypothetical clause answering the question; embed and search with it. Failure: vocabulary gap. Cost ~1 call/question. **v1b.** Source: [HyDE](https://arxiv.org/abs/2212.10496).

**E5 Step-back query.** Ask a more general question first. **v2.** Source: [Step-back](https://arxiv.org/abs/2310.06117).

## F. Multi-step retrieval
**F1 Reference and definition following (code, 0 calls).** From top hits, follow C4 edges ("Section 7.3(d)(ii)") and C3 terms to add linked spans. Knobs: hops {1, 2}; max added spans {2, 4}. Failure: FC5, FC6. Expected: MAUD gains; ContractNLI ~0 (median 0 cross-refs). Cost 0. **v1a.**

**F2 Iterative retrieve-read-retrieve (LLM).** LLM reads top hits, names what is missing, issues 1–2 follow-up searches. Failure: FC5, multi-snippet. Cost 1–2 calls/question. **v1b.** Source: [Agentic RAG survey](https://arxiv.org/abs/2501.09136).

**F3 Parallel sub-queries merged.** Run E2/E3 variants in parallel; fuse by RRF. Cost 0 with E2, ~1 call with E3. **v1a (E2), v1b (E3).**

**F4 Hierarchical / RAPTOR / GraphRAG.** Summary trees or entity graphs. **v2.** Source: [RAPTOR](https://arxiv.org/abs/2401.18059), [GraphRAG](https://arxiv.org/abs/2404.16130).

## G. Context assembly and selection
**G1 Top-k (reference).** k ∈ {1, 4, 16, 64}.

**G2 Token budget.** Fill up to B tokens in rank order. Knobs: B ∈ {500, 1000, 2000, 4000}. Failure: FC9. Cost 0. **v1a.**

**G3 MMR + near-duplicate removal.** Pick next chunk by λ·relevance − (1−λ)·max similarity to chosen ones; drop chunks with ≥ 0.9 similarity to a chosen one. Watch siblings: licensee vs licensor clauses are similar but distinct; dedup must not drop the gold sibling. Knobs: λ ∈ {0.5, 0.7}. Failure: FC3, FC9. Cost 0. **v1a.** Source: [Carbonell & Goldstein, MMR (1998)](https://www.cs.cmu.edu/~jgc/publication/The_Use_MMR_Diversity_Based_LTMIR_1998.pdf).

**G4 Trimming to the answer passage.** Inside each chunk, keep only the best sentences (cross-encoder or BM25 per sentence). Failure: FC9. Expected: precision up; recall risk on long gold. Cost 0. **v1a.**

## H. Reading and answer (phase 2, v1b)
**H1 Answer with cited spans + "not found".** Reader answers and cites exact spans (char ranges or quoted text located in the doc); says "not found" when absent. Scored: cited spans vs gold (same char metric), answer by batched judge from s06 on debug16/val80. Failure: grounding, abstention. Cost reader 1/question + batched judge. **v1b.** Source: [ALCE](https://arxiv.org/abs/2305.14627).

**H2 Corrective / self-check (CRAG, Self-RAG).** **v2.**

**H3 Vision retrieval for scans (ColPali).** **v2.** Source: [ColPali](https://arxiv.org/abs/2407.01449).

## Links (checked 2026-11-01)
[LegalBench-RAG](https://arxiv.org/abs/2408.10343) · [Contextual Retrieval](https://www.anthropic.com/news/contextual-retrieval) · [Late Chunking](https://arxiv.org/abs/2409.04701) · [RAPTOR](https://arxiv.org/abs/2401.18059) · [GraphRAG](https://arxiv.org/abs/2404.16130) · [ColPali](https://arxiv.org/abs/2407.01449) · [HyDE](https://arxiv.org/abs/2212.10496) · [Step-back](https://arxiv.org/abs/2310.06117) · [ALCE](https://arxiv.org/abs/2305.14627) · [Docling](https://arxiv.org/abs/2408.09869) · [MMR](https://www.cs.cmu.edu/~jgc/publication/The_Use_MMR_Diversity_Based_LTMIR_1998.pdf) · [chonkie](https://github.com/chonkie-inc/chonkie) · [bm25s](https://github.com/xhluca/bm25s) · [fastembed models](https://qdrant.github.io/fastembed/examples/Supported_Models/) · [pymorphy3](https://pypi.org/project/pymorphy3/) · [Snowball RU](https://snowballstem.org/algorithms/russian/stemmer.html) · [jina reranker v2](https://huggingface.co/jinaai/jina-reranker-v2-base-multilingual) · [MiniLM cross-encoder](https://huggingface.co/cross-encoder/ms-marco-MiniLM-L-6-v2) · [multilingual-e5-large](https://huggingface.co/intfloat/multilingual-e5-large) · [bge-small-en-v1.5](https://huggingface.co/BAAI/bge-small-en-v1.5)
