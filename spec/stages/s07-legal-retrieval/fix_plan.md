# fix_plan — s07-legal-retrieval

Deviations from `plan.md` (recorded before acting) and audit issue verdicts (CONFIRMED / REFUTED + evidence).
Where this file and `plan.md` disagree, this file wins.

## Open items
- [done] Prep and unit tests. `checks/prep.json`: SHA256 ok, 0 span mismatches, 544/544 Russian passages located, 8 duplicate passages, 45 short docs, grid-fit 0.3757 / 0.583 / 0.7674. Splits written.
- [open] Gate is outside ±1 on four cells. Reference definition is unchanged. See D2. Wave-1 BM25, D3, and D4 are scored on val80 (`checks/wave1.md`, `checks/dense.md`). Audits are the remaining v1a step. v1b is not started.
- [done] Prefix probe. `checks/dense-prefix.json`: one query and one passage, dim 1024, prefix not doubled, cosine 0.7455, 0 LLM calls. D3/D4 val80 scoring started after that.

## Deviations
| ID | Date | What | Why / evidence | Status |
|---|---|---|---|---|
| D1 | 2026-11-01 | `legal/*.py` was started before `plan.md` and `fix_plan.md` existed. | Process miss. The approved design was only in the chat. This plan freezes that design; the modules already on disk follow it (`legal/arms.py`, `legal/metric.py`, `legal/load.py`, `legal/pipeline.py`, and the chunk/tokenize/corpus helpers). No further behaviour change until it is recorded here first. | done |
| D2 | 2026-11-01 | The plan says stop and do not start wave-1 when mini recall@64 is outside ±1. Four cells are outside. The reference stays fixed-500 / overlap 0 / bm25s Lucene / `\w+` / Snowball. Wave-1 BM25 arms still run on that written reference. | `checks/gate.json` (run `results/legal/gate/20261031_232452`, 0 LLM calls). EN: PrivacyQA 48.30 (48.2), ContractNLI 65.11 (65.0), MAUD 4.74 (5.4), All 34.38 (35.0) inside ±1; CUAD 45.79 vs 48.1 (2.31 outside). RU Snowball, short docs dropped: ContractNLI 56.42 vs 54.9, CUAD 35.23 vs 38.4. RU raw: ContractNLI 46.77 (47.2) inside; CUAD 23.12 vs 24.6. Precision@64 is 0.17–1.58, so the metric is not double-counting. Probes that were not adopted: `method=robertson` ContractNLI 63.17; bm25s stopword tokenizer 66.56; recursive-500 CUAD 41.29 (further away); overlap 100 CUAD 48.36 but that changes the written reference; single-document CUAD 88.4. The user asked to finish the build rather than wait on a retune. | done |
| D3 | 2026-11-01 | fastembed 0.7's `query_embed` / `passage_embed` for `intfloat/multilingual-e5-large` do not add `query: ` / `passage: `. `legal/dense.py` adds each prefix once. A string that already starts with the prefix is left as-is. | The model card in `fastembed/text/pooled_embedding.py` says prefixes are necessary. `OnnxTextEmbedding.query_embed` only forwards the raw string. Doubling would happen if both layers added it. Recorded before the wrapper change. Probe: `checks/dense-prefix.json` (dim 1024, doubled false). val80 scores: `checks/dense.md`. | done |

## Audit verdicts
(none yet)

## Approvals
| ID | Date | What | Why / evidence | Status |
|---|---|---|---|---|
| AP1 | 2026-11-01 | Chat approval of the prep design: rename to `s07-legal-retrieval`, link fixes, wave-1 registry, reference = fixed 500 / bm25s / Snowball, union metric. | User message 2026-11-01 02:02 Europe/Moscow. | done |
| AP2 | 2026-11-01 | Start commit `db323e6db1851dc8ddc45a5a9766fbfc8ee1d6c4` | Commit that adds `plan.md`. | done |

## SPEC-CHANGE
| ID | Date | What | Why / evidence | Status |
|---|---|---|---|---|
| SC1 | 2026-11-01 | Brief and orchestration links retargeted to `context/01_b/LEGAL-TRACK.md` and `LEGAL-METHODS.md`. Stage folder renamed from `s07-legalbench`. | The relative links resolved under `spec/stages/`, where those files are not. `legalbench` is a different benchmark. Approved in the same message as AP1. | done |
| SC2 | 2026-11-01 | `spec/stages/s06-performance/brief.md` link retargeted to `context/v2/CHEAP-EVAL.md`. | Same class of broken relative link. User asked for this fix in that message. s06 has no fix_plan yet; the edit is only the URL. | done |
