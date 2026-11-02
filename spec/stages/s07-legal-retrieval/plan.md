# plan — s07-legal-retrieval

Frozen as the design of the prep. The start sha is an Approvals row in `fix_plan.md` once this file is committed. Later changes go there, not here.
Goal, Vision, acceptance rules, expected values, done test: [`brief.md`](brief.md). Agents: [`orchestration.md`](orchestration.md). Decisions: [`LEGAL-TRACK.md`](../../../context/01_b/LEGAL-TRACK.md). Methods: [`LEGAL-METHODS.md`](../../../context/01_b/LEGAL-METHODS.md).

## Conclusion
- The track is a new package, `legal/`. It may import `lme`. Nothing under `lme/`, `analysis/`, or `main.py` imports `legal`.
- The reference is fixed 500-character windows, overlap 0, bm25s (k1 1.5, b 0.75, Lucene), lowercase `\w+`, Snowball, no stopwords. Recursive 500 is arm B2, not the reference.
- Reported precision and recall use the union of retrieved spans. A second function mirrors the official LegalBench-RAG loop, which double-counts overlapping chunks. They must agree on a non-overlapping known case.
- v1a arms are one factor against that reference. Wave 1 is the set below. Wave 2 is registered and held. v1b is not in this prep.
- The index for a scored split is the mini documents of the sources in play. The split only chooses which queries are scored. val80 does not shrink the corpus.

## Layout
| Path | Role |
|---|---|
| `legal/` | Track package. Adapters, metric, chunks, bm25, arms, runner. |
| `data/legal/en/` | `awinml/legalbench-rag`. Gitignored. Checksums in that tree's `SHA256SUMS`. |
| `data/legal/ru/` | `thethomasmore/legalbench-rag-bilingual_v1_public`. Gitignored. |
| `spec/stages/s07-legal-retrieval/splits/` | Frozen id lists. Ids only, no corpus text. |
| `spec/stages/s07-legal-retrieval/checks/` | Prep counts, licence note, gate summary. No passage text. |
| `results/legal/<arm>/<lang>/<timestamp>/` | Metrics and span-only predictions. Whitelisted in `.gitignore`. |
| `scripts/download_legal.py` | Re-download both mirrors into `data/legal/`. |
| `lme/retrieve.py` `rrf` | The only main-track function the hybrid arm calls. |
| `lme/llm.py` | Not used in v1a. v1b later, with `setting=legal` and `cache/llm/legal/`. |

English documents are read from `data/legal/en/corpus`. Russian documents are read from `data/legal/ru/corpus/ru`. The bilingual English corpus is not the scoring corpus.

## What is reused
- `lme.retrieve.rrf` for D4 only.
- The fastembed `query_embed` / `passage_embed` pattern for D3/D4. Those methods apply the model prefix. Legal text is passed raw, with no second `query:` / `passage:` prefix. Cache dir `cache/legal/emb/`. `lme/emb.py` is not modified.
- v1b, later: `lme.llm` and the shared day counter `results/lme/_budget/budget_day.json`. v1a does not touch that file. Every v1a manifest has `llm_calls: 0`.

Left on the main track: `ItemIndex.bm25` (k1 1.2, ASCII tokens), `lme.metrics`, `lme.data`, `main.py`, `configs/`, `sets/`, `results/lme/`. chonkie is not a dependency. Qdrant is not used.

## Data and ids
- Official mini sample, copied from `legalbenchrag/benchmark.py`: if a source has more than 194 tests, sort by `random.seed(first_snippet_file_path)` then `random.random()`, keep 194. PrivacyQA has 194 tests, so its mini is the file order. Expected document counts: privacy_qa 7, contractnli 18, maud 18, cuad 29 (72).
- Documents are read as UTF-8 text mode. The BOM stays. `\r\n` becomes `\n`. A gold span's slice must equal the `answer` field.
- Query id: the bilingual UUID when the English row matches an official test (query text, then span-set overlap). Otherwise `{source}:{index:04d}` in the full benchmark file. English and Russian share the UUID. The one official CUAD test that is absent from the bilingual file is not in the mini sample.
- Russian spans: `str.find` of the translated passage. If it occurs more than once, keep the start whose relative position is closest to the English span's relative position, and log it. Zero hits on a mini passage fails prep.
- Path lookup, in order: exact relative path, NFC, NFD, URL-decoded, then `%2F` turned into extra slashes collapsed back with `_` under the source directory. That last rule is the one renamed Russian file (`helpjuice_production%2F…`). `LECLANCHÉ` is the NFC/NFD pair.
- A Russian document is short when its character length is below the paired English document. The field guide's count is 45 of 557. Headline Russian numbers exclude those documents and the run also reports the unfiltered number.
- Licence note, including the card contradiction (Apache-2.0 / "MIT" vs upstream CC BY 4.0; annotator `translation-haiku-v1` ×3737 and `translation-claude-code-v1` ×1281 vs the card's GPT-4o), lives in `checks/licences.md`. No corpus file is committed.

## Splits
Seed 42. Per source, sort the mini ids, `Random(42).shuffle`, then take contiguous disjoint slices: smoke4 = 1, debug16 = 4, val80 = 20, confirm200 = 50. Stored lists are sorted. Russian runs are the CUAD and ContractNLI ids of the same lists (2 / 8 / 40 / 100). Files are written once. If a file exists, prep checks it against `derive()` and does not rewrite it.
CUAD template holdout: the question text after the first `;`, ~20% held out with `Random(42)`, stored in `splits/cuad_templates_heldout.json`. It is not used to score the reference. It is the seen/unseen cut for E2.

## Metric
Half-open character spans. Per file, retrieved spans are merged before the intersection is counted. Gold lengths are summed as published (official gold does not overlap). Precision = overlap / merged retrieved chars. Recall = overlap / gold chars. Fully covered = recall ≥ 0.95. Tokens = cl100k_base over the chunk strings in rank order (overlapping text counts twice, because both strings would enter a prompt).
`official_char_scores` is the published loop: each retrieved span adds its own overlap, so recall can exceed 1. Reports use the union numbers. A4's known case is a hand-built non-overlapping example where the two functions match, plus an overlapping example where only the official function double-counts.
k ∈ {1, 4, 16, 64} is a slice of one ranked list, not four indexes.
A fixed 500-character grid on the mini snippets contains about 37% of gold spans, 1000 about 60%, 2000 about 77%. Prep records the measured rates. A large miss means the windowing is wrong.

## Failure classes
Primary label on the k=64 union score, first match:
1. FC1 — gold document not among the retrieved documents.
2. FC3 — recall is 0 and token Jaccard of the top chunk vs the gold text is ≥ 0.8.
3. FC5 — a retrieved chunk mentions a section id that still sits in an uncovered gold span (`Section N`, `N.N`, `Статья`, `Раздел`, `Пункт`).
4. FC6 — recall is under 0.95 and the gold text matches a definition pattern (`"Term" means`, `shall mean`, `означает`, `под … понимается`).
5. FC2 — recall is 0 and none of the above.
6. FC4 — 0 < recall < 0.95 and a gold span is not contained in any single indexed chunk.
7. `partial` — 0 < recall < 0.95 and none of the above.
8. `ok` — recall ≥ 0.95.

FC8 (`short_doc`) and FC9 (recall ≥ 0.95 and precision < 0.05) are flags. FC9 is not the primary label: at k=64 and 500-character chunks, precision is about 1% on almost every hit. FC7 is computed only when an English row and a Russian row for the same id are compared. It is not a label of one run.
Class counts, plus two or three query ids per class, go in the run summary. The summary does not copy passage text.

## Arms
One field differs from the parent. `legal.arms.validate_arms` rejects anything else. `chunk` is one field: kind, size, and overlap travel together, so B3-2000 (clause, max 2000) is one change against fixed-500.

| Id | The one change | Status | Scope |
|---|---|---|---|
| reference | — | ready | EN and RU |
| B1-1000, B1-2000 | fixed window 1000 or 2000 | ready | both |
| B2-500 | recursive, max 500 | ready | both |
| B3-2000 | clause/section, max 2000 | ready | both |
| C1-path | title and section path prefixed on the index text; spans stay raw | ready | both |
| D6-route | BM25 on title + first 2000 chars picks one document; the full query is searched only there | ready | both |
| D6-short | Same route as D6-route; chunk query is only the text after `;` | ready | both |
| D6-doc1 | Historical name for D6-short | held | both |
| D2-raw, D2-lemma | Russian tokenizer: surface forms, or pymorphy3 lemmas; Latin tokens stay as-is | ready | RU |
| D3-e5 | `intfloat/multilingual-e5-large` via fastembed | ready, not in the gate | both |
| D4-rrf | RRF (k=60) of reference BM25 and D3 | ready, not in the gate | both |
| D5-minilm, E2-template, F1-xref, G3-mmr, B4-sent, B5-parent, B6-semantic, G2-budget, G4-trim | wave 2 | ready | both (D5 EN-only); justified by reference EN shared-index FC counts |

Held arms are not imported into a run. Late chunking, Qdrant stay out of this prep. v1b methods live in `legal/v1b.py` (FakeLLM → EVREC/proxy → VL canary). Mid-v1b hold lifted after s06 Ultra@8 (AP5); gated scoring is `legal/v1b_score.py` on the D6-short stack (D11).

## Gate
`python -m legal.prep` then `python -m legal.run --gate`.
The gate scores the mini queries. Per source, the index is that source's mini documents. `all` is one index over every mini document, then the mean over all 776 queries (not the mean of the four source means).
Stop, and do not start wave-1 scoring, when recall@64 is outside ±1 point of:

| | CUAD | MAUD | ContractNLI | PrivacyQA | All |
|---|---|---|---|---|---|
| EN reference | 48.1 | 5.4 | 65.0 | 48.2 | 35.0 |
| RU Snowball | 38.4 | — | 54.9 | — | — |
| RU raw | 24.6 | — | 47.2 | — | — |

Russian headline figures drop short documents. The unfiltered figure is stored beside them.
If the specified tokenizer misses, the runner may write a diagnostic of the bm25s defaults (stopwords, `\b\w\w+\b`) and of `method=robertson`. It does not adopt one. Adoption is a `fix_plan.md` row written before the reference definition changes.

## Commands
```
python scripts/download_legal.py
python -m legal.prep
python -m legal.run --gate
python -m legal.run --arm B1-1000 --split val80 --lang en
```
`--arm` refuses a held arm and refuses any arm whose `status` is not `ready`. Wave-1 BM25 arms run only after the gate is inside tolerance. D3 and D4 wait on a prefix probe recorded in `checks/dense-prefix.json` (one query and one passage, prefixes not doubled). That probe is not part of the gate.

## Steps
1. Download both mirrors under `data/legal/`. Verify `SHA256SUMS` for the English tree.
2. `legal.prep`: span = answer for every official snippet; Russian mini passages located; short-doc count; duplicate log; write splits if absent; grid-fit rates; `checks/prep.json`; `checks/licences.md`.
3. Unit tests with no corpus: metric, chunks, arm factor check, import boundary, path resolver, split derivation.
4. Gate. Stop if outside the table above.
5. Class counts on the reference at val80. Record which wave-1 arm targets the largest class. That order is the run order.
6. Wave-1 BM25 arms on val80, one at a time. D3/D4 only after the prefix probe.
7. Audits as in `orchestration.md`. Not part of prep.

## Tests
| Test | Acceptance |
|---|---|
| `tests/test_legal_metric.py` | Union counts an overlap once; official function matches the hand case and double-counts the overlap case; partial coverage is partial. |
| `tests/test_legal_chunk.py` | Fixed 500/0 windows; recursive keeps a short paragraph whole; a heading becomes a clause span. |
| `tests/test_legal_arms.py` | Every non-reference arm changes exactly its declared factor. Held arms are not `ready`. |
| `tests/test_legal_boundary.py` | AST walk: `lme/`, `analysis/`, `main.py` do not import `legal`. |
| `tests/test_legal_paths.py` | `%2F` → `_`, NFC/NFD, and `%20` resolve in a temp corpus. |
| `tests/test_legal_splits.py` | Committed lists match `derive(mini, 42)`, are disjoint, and have the per-source sizes. |
| data-gated tests | Skip when `data/legal/en` is absent. When present: mini document counts, span mismatches = 0, Russian mini locate rate = 1. |
