# Results inventory: methods × sets × metrics

Normalized summary inventory generated from repo artifacts. **Not** a replacement for raw traces.

## Files
- `analysis/results_inventory/methods.csv` — method catalog (N methods)
- `analysis/results_inventory/sets.csv` — evaluation set/context catalog (K sets)
- `analysis/results_inventory/evaluations.csv` — flat comparison, unique key `(method_id, set_id, mode)` (sparse N×K×modes)
- `analysis/results_inventory/evaluations_real.csv` — same schema, filtered to `mode=real` only
- `analysis/results_inventory/inventory.md` — this file

## Important caveats / data quality notes
- Primary execution source: `results/**/manifest.json` + `metrics.json` (698 LME manifests, 387 legal metric files found by scan). `results/lme/registry.jsonl` has 198 rows and is debug8-only/incomplete; it is **not** authoritative. All 92 registry (arch,set,mode) keys are covered by manifest-based evaluation cells, but 3 registry run dirs have no manifest/metrics on disk (`results/lme/A42/20261028_215036`, `20261028_223217`, `20261029_152711`).
- Evaluation key is `(method_id, set_id, mode)`. Each row is a **cell summary**: `n_runs`, `selected_run_id`, and `selection_rule` show the representative run. Per-run differences are in `extra_metrics_json` ranges and `all_run_ids`/evidence paths; for exact per-run metrics read the run's `metrics.json`.
- Curated deltas/verdicts come from `spec/EXPERIMENTS.md` where mapped; mapping is best-effort and may be incomplete. Unmapped rows still have measured evidence.
- `proxy/fake/replay/canary/screen/invalid/superseded` rows are not equivalent to confirmed real wins. `validation_role` is inferred from names and should be treated as a guide.
- LME primary metric = accuracy; legal primary metric = recall@64(all) unless noted; EVREC != accuracy. Empty `primary_value` usually means proxy/EVREC/no scored accuracy.

## Method catalog

| method_id | track | method_kind | family | how_it_works | config_path |
|---|---|---|---|---|---|
| A01 | lme | A_arch | F-FULL | Full S history beats closed book; may lag oracle A02. \| context=F-FULL, answer… | configs/archs/A01.yaml |
| A02 | lme | A_arch | F-ORACLE | Oracle reading ceiling. Most of 8 yes; abstention refused. \| context=F-ORACLE,… | configs/archs/A02.yaml |
| A03 | lme | A_arch | F-FULL | CoN+JSON on full S helps MS/TR vs A01. \| context=F-FULL, answer=G-DIRECT, con=… | configs/archs/A03.yaml |
| A04 | lme | A_arch | F-NONE | Closed book near chance; abstention may still fire. \| context=F-NONE, answer=G… | configs/archs/A04.yaml |
| A05 | lme | A_arch | F-RETRIEVE | BM25 session retrieval beats closed book. \| context=F-RETRIEVE, unit=A-SESSION… | configs/archs/A05.yaml |
| A06 | lme | A_arch | F-RETRIEVE | Dense session retrieval beats closed book. \| context=F-RETRIEVE, unit=A-SESSIO… | configs/archs/A06.yaml |
| A07 | lme | A_arch | F-RETRIEVE | Hybrid RRF beats BM25 or dense alone. \| context=F-RETRIEVE, unit=A-SESSION, wr… | configs/archs/A07.yaml |
| A08 | lme | A_arch | F-RETRIEVE | Rerank improves precision over hybrid. \| context=F-RETRIEVE, unit=A-SESSION, w… | configs/archs/A08.yaml |
| A09 | lme | A_arch | F-RETRIEVE | k=10 widens the hybrid pool versus A07 k=5. \| context=F-RETRIEVE, unit=A-SESSI… | configs/archs/A09.yaml |
| A10 | lme | A_arch | F-RETRIEVE | MMR helps MS by diversifying sessions. \| context=F-RETRIEVE, unit=A-SESSION, w… | configs/archs/A10.yaml |
| A11 | lme | A_arch | F-RETRIEVE | Round unit beats session on hybrid. \| context=F-RETRIEVE, unit=A-ROUND, write=… | configs/archs/A11.yaml |
| A12 | lme | A_arch | F-RETRIEVE | User-turn unit helps SSU, may hurt SSA. \| context=F-RETRIEVE, unit=A-TURN, wri… | configs/archs/A12.yaml |
| A13 | lme | A_arch | F-RETRIEVE | Summaries lose IE detail; may help MS overview. \| context=F-RETRIEVE, unit=A-S… | configs/archs/A13.yaml |
| A14 | lme | A_arch | F-RETRIEVE | Fact-augmented keys improve recall. \| context=F-RETRIEVE, unit=A-FACTKEY, writ… | configs/archs/A14.yaml |
| A15 | lme | A_arch | F-RETRIEVE | Facts-only hurts wording-sensitive IE. \| context=F-RETRIEVE, unit=A-FACT, writ… | configs/archs/A15.yaml |
| A16 | lme | A_arch | F-RETRIEVE | Date in key helps TR/KU. \| context=F-RETRIEVE, unit=A-KVTIME, write=B-EXTRACT,… | configs/archs/A16.yaml |
| A17 | lme | A_arch | F-RETRIEVE | Dates-on store-all rounds aid KU/TR. \| context=F-RETRIEVE, unit=A-ROUND, write… | configs/archs/A17.yaml |
| A18 | lme | A_arch | F-RETRIEVE | CRUD helps KU; risk of bad deletes. \| context=F-RETRIEVE, unit=A-FACT, write=B… | configs/archs/A18.yaml |
| A18-pre | lme | A_variant | F-RETRIEVE | Question-aware retrieve-then-write — CRUD memory over hybrid top-P≈50 sessions … | configs/archs/A18-pre.yaml |
| A19 | lme | A_arch | F-RETRIEVE | Validity intervals keep superseded facts. \| context=F-RETRIEVE, unit=A-FACT, w… | configs/archs/A19.yaml |
| A20 | lme | A_arch | F-RETRIEVE | Batched extract is the affordable fact baseline. \| context=F-RETRIEVE, unit=A-… | configs/archs/A20.yaml |
| A21 | lme | A_arch | F-RETRIEVE | Reflection adds notes; may help MS. \| context=F-RETRIEVE, unit=A-FACT, write=B… | configs/archs/A21.yaml |
| A22 | lme | A_arch | F-RETRIEVE | 1-hop entity walk on C-GRAPH improves MS aggregation (v0.2 real walk). \| conte… | configs/archs/A22.yaml |
| A23 | lme | A_arch | F-RETRIEVE | PPR over graph helps multi-hop MS. \| context=F-RETRIEVE, unit=A-FACT, write=B-… | configs/archs/A23.yaml |
| A24 | lme | A_arch | F-RETRIEVE | Tree summaries (session leaves + level-1 summaries) help long histories. \| con… | configs/archs/A24.yaml |
| A25 | lme | A_arch | F-RETRIEVE | Core+archival tiers help preferences. \| context=F-RETRIEVE, unit=A-ROUND, writ… | configs/archs/A25.yaml |
| A26 | lme | A_arch | F-RETRIEVE | SQL-over-facts helps TR date filters. \| context=F-RETRIEVE, unit=A-KVTIME, wri… | configs/archs/A26.yaml |
| A27 | lme | A_arch | F-RETRIEVE | Rewrite lifts vague questions. \| context=F-RETRIEVE, unit=A-SESSION, write=B-S… | configs/archs/A27.yaml |
| A28 | lme | A_arch | F-RETRIEVE | Time filter helps TR. \| context=F-RETRIEVE, unit=A-SESSION, write=B-STOREALL, … | configs/archs/A28.yaml |
| A29 | lme | A_arch | F-RETRIEVE | HyDE helps paraphrase gaps. \| context=F-RETRIEVE, unit=A-SESSION, write=B-STOR… | configs/archs/A29.yaml |
| A30 | lme | A_arch | F-RETRIEVE | Decomposition helps MS counting. \| context=F-RETRIEVE, unit=A-SESSION, write=B… | configs/archs/A30.yaml |
| A31 | lme | A_arch | F-RETRIEVE | Multi-query + RRF lifts recall. \| context=F-RETRIEVE, unit=A-SESSION, write=B-… | configs/archs/A31.yaml |
| A32 | lme | A_arch | F-RETRIEVE | Chrono vs relevance order matters for KU/TR. \| context=F-RETRIEVE, unit=A-SESS… | configs/archs/A32.yaml |
| A33 | lme | A_arch | F-RETRIEVE | Edge positioning mitigates lost-in-the-middle. \| context=F-RETRIEVE, unit=A-SE… | configs/archs/A33.yaml |
| A34 | lme | A_arch | F-RETRIEVE | Chain-of-Note helps MS/TR reading. \| context=F-RETRIEVE, unit=A-SESSION, write… | configs/archs/A34.yaml |
| A35 | lme | A_arch | F-RETRIEVE | JSON memory helps structured facts. \| context=F-RETRIEVE, unit=A-SESSION, writ… | configs/archs/A35.yaml |
| A36 | lme | A_arch | F-RETRIEVE | Question-first (no question-last recite) vs A07 default. \| context=F-RETRIEVE,… | configs/archs/A36.yaml |
| A37 | lme | A_arch | F-RETRIEVE | Compaction may drop evidence; measure survival. \| context=F-RETRIEVE, unit=A-S… | configs/archs/A37.yaml |
| A38 | lme | A_arch | F-RETRIEVE | CoT helps TR date arithmetic. \| context=F-RETRIEVE, unit=A-SESSION, write=B-ST… | configs/archs/A38.yaml |
| A39 | lme | A_arch | F-RETRIEVE | Verbal confidence abstain improves risk-coverage. \| context=F-RETRIEVE, unit=A… | configs/archs/A39.yaml |
| A40 | lme | A_arch | F-RETRIEVE | Self-consistency n=3; debug8 only. \| context=F-RETRIEVE, unit=A-SESSION, write… | configs/archs/A40.yaml |
| A41 | lme | A_arch | F-RETRIEVE | Retrieval-score abstain is free and calibrated later. \| context=F-RETRIEVE, un… | configs/archs/A41.yaml |
| A42 | lme | A_arch | F-RETRIEVE | Full cheap recipe: factkey+hybrid+rerank+time+CoN. \| context=F-RETRIEVE, unit=… | configs/archs/A42.yaml |
| A43 | lme | A_arch | F-RETRIEVE | A42 + validity CRUD. \| context=F-RETRIEVE, unit=A-FACTKEY, write=B-CRUD, store… | configs/archs/A43.yaml |
| A44 | lme | A_arch | F-RETRIEVE | Full system with verbal abstain. \| context=F-RETRIEVE, unit=A-FACTKEY, write=B… | configs/archs/A44.yaml |
| A45 | lme | A_arch | F-RETRIEVE | Cheap-write full system on S (catalogue M deferred). \| context=F-RETRIEVE, uni… | configs/archs/A45.yaml |
| A46 | lme | A_arch | F-RETRIEVE | Graph + rewrite + abstain. \| context=F-RETRIEVE, unit=A-FACT, write=B-EXTRACT,… | configs/archs/A46.yaml |
| A47 | lme | A_arch | F-RETRIEVE | Real bge-small dense beats the hash256 stand-in on evidence recall. \| context=… | configs/archs/A47.yaml |
| A48 | lme | A_arch | F-RETRIEVE | Cross-encoder rerank on A72 improves evidence recall at context. \| context=F-R… | configs/archs/A48.yaml |
| A49 | lme | A_arch | F-RETRIEVE | Chrono order + date tags on real hybrid help temporal / KU questions. \| contex… | configs/archs/A49.yaml |
| A50 | lme | A_arch | F-RETRIEVE | MMR + token budget on real hybrid helps multi-session without drowning the read… | configs/archs/A50.yaml |
| A51 | lme | A_arch | F-RETRIEVE | Compacting assembled sessions (similarity) keeps evidence, drops fluff. \| cont… | configs/archs/A51.yaml |
| A52 | lme | A_arch | F-RETRIEVE | Rule classifier labels question type from text alone (0 calls). \| context=F-RE… | configs/archs/A52.yaml |
| A53 | lme | A_arch | F-RETRIEVE | H-CLS-RULES + H-ROUTE predicted-label routing (D5 step 2). \| context=F-RETRIEV… | configs/archs/A53.yaml |
| A54 | lme | A_arch | F-RETRIEVE | H-CLS-LLM (+1 call/Q) predicted-label routing when rules are not enough. \| con… | configs/archs/A54.yaml |
| A56 | lme | A_arch | F-RETRIEVE | D-STEPBACK (+1 call/Q) fused with the raw question via E-RRF. \| context=F-RETR… | configs/archs/A56.yaml |
| A59 | lme | A_arch | F-RETRIEVE | Dated B-EXTRACT+B-BATCH(N=10)+B-CONSOL+B-FACTSFIRST into hybrid (A7 free-ultra … | configs/archs/A59.yaml |
| A59-pre | lme | A_variant | F-RETRIEVE | Question-aware retrieve-then-write — dated fact ladder over hybrid top-P≈50 ses… | configs/archs/A59-pre.yaml |
| A60 | lme | A_arch | F-RETRIEVE | A59 + B-VALIDITY stored intervals on consolidated facts (canary skipped by user… | configs/archs/A60.yaml |
| A61 | lme | A_arch | F-RETRIEVE | C-TREE v0.2 2-layer (L1 session + L2 period fanout=8, top-down retrieve). \| co… | configs/archs/A61.yaml |
| A61-pre | lme | A_variant | F-RETRIEVE | Question-aware retrieve-then-write — two-layer tree over hybrid top-P≈50 sessio… | configs/archs/A61-pre.yaml |
| A62 | lme | A_arch | F-RETRIEVE | Explicit temporal prompting helps TR questions on real hybrid. \| context=F-RET… | configs/archs/A62.yaml |
| A63 | lme | A_arch | F-RETRIEVE | Enumerate-then-count helps multi-session aggregation on real hybrid. \| context… | configs/archs/A63.yaml |
| A64 | lme | A_arch | F-RETRIEVE | Calibrated verbal abstention reduces wrong answers on thin evidence. \| context… | configs/archs/A64.yaml |
| A64-retrieval | lme | A_variant | retrieval_variant |  |  |
| A71 | lme | A_arch | F-RETRIEVE | Oracle routing upper bound — branches only if they beat parent on their type. \… | configs/archs/A71.yaml |
| A72 | lme | A_arch | F-RETRIEVE | Real hybrid (in-repo Okapi BM25 + fastembed bge-small, RRF k=60) is the s04 ret… | configs/archs/A72.yaml |
| A72B | lme | A_arch | F-RETRIEVE | BM25-only EVREC screen for s05 variants (no dense download). \| context=F-RETRI… | configs/archs/A72B.yaml |
| A72__s06_smoke3 | lme | A_variant | F-RETRIEVE | Real hybrid (in-repo Okapi BM25 + fastembed bge-small, RRF k=60) is the s04 ret… | configs/archs/A72__s06_smoke3.yaml |
| A73 | lme | A_arch | F-RETRIEVE | Chronological reader order with date headers kept (s08 stage-1 register only). … | configs/archs/A73.yaml |
| A74 | lme | A_arch | F-RETRIEVE | Session score = best ~400-token piece; reader still sees whole sessions. \| con… | configs/archs/A74.yaml |
| A75 | lme | A_arch | F-RETRIEVE | k=10 lifts all-gold recall vs A72 k=5 on hard30. \| context=F-RETRIEVE, unit=A-… | configs/archs/A75.yaml |
| A76 | lme | A_arch | F-RETRIEVE | Decomposition with k=10 helps MS counting on hard30. \| context=F-RETRIEVE, uni… | configs/archs/A76.yaml |
| A77 | lme | A_arch | F-RETRIEVE | HyDE with real dense backend helps paraphrase gaps on hard30. \| context=F-RETR… | configs/archs/A77.yaml |
| A78 | lme | A_arch | F-RETRIEVE | Multi-query + RRF with real dense lifts recall on hard30. \| context=F-RETRIEVE… | configs/archs/A78.yaml |
| A79 | lme | A_arch | F-RETRIEVE | Self-consistency n=3 with real dense reduces thin-evidence errors. \| context=F… | configs/archs/A79.yaml |
| A80 | lme | A_arch | F-RETRIEVE | Second-pass verification abstains on unsupported answers (ABS errors). \| conte… | configs/archs/A80.yaml |
| A81 | lme | A_arch | F-RETRIEVE | Round unit with real hybrid (fastembed) on hard30; A11 lacked dense_backend. \|… | configs/archs/A81.yaml |
| A82 | lme | A_arch | F-RETRIEVE | Turn unit with real hybrid (fastembed) on hard30; A12 lacked dense_backend. \| … | configs/archs/A82.yaml |
| B1-1000 | legal | legal_arm | legal_retrieval_or_v1b | Legal arm B1-1000 |  |
| B1-2000 | legal | legal_arm | legal_retrieval_or_v1b | Legal arm B1-2000 |  |
| B2-500 | legal | legal_arm | legal_retrieval_or_v1b | Legal arm B2-500 |  |
| B3-2000 | legal | legal_arm | legal_retrieval_or_v1b | Legal arm B3-2000 |  |
| B3-2000-twinB-fb | legal | legal_arm | legal_retrieval_or_v1b | Legal arm B3-2000-twinB-fb |  |
| B4-sent | legal | legal_arm | legal_retrieval_or_v1b | Legal arm B4-sent |  |
| B4-sent-twinB-fb | legal | legal_arm | legal_retrieval_or_v1b | Legal arm B4-sent-twinB-fb |  |
| B5-parent | legal | legal_arm | legal_retrieval_or_v1b | Legal arm B5-parent |  |
| B5-parent-twinB-fb | legal | legal_arm | legal_retrieval_or_v1b | Legal arm B5-parent-twinB-fb |  |
| B6-semantic | legal | legal_arm | legal_retrieval_or_v1b | Legal arm B6-semantic |  |
| C1-path | legal | legal_arm | legal_retrieval_or_v1b | Legal arm C1-path |  |
| C1-path-twinB | legal | legal_arm | legal_retrieval_or_v1b | Legal arm C1-path-twinB |  |
| D2-lemma | legal | legal_arm | legal_retrieval_or_v1b | Legal arm D2-lemma |  |
| D2-raw | legal | legal_arm | legal_retrieval_or_v1b | Legal arm D2-raw |  |
| D3-e5 | legal | legal_arm | legal_retrieval_or_v1b | Legal arm D3-e5 |  |
| D3-e5-twinB-fb | legal | legal_arm | legal_retrieval_or_v1b | Legal arm D3-e5-twinB-fb |  |
| D4-rrf | legal | legal_arm | legal_retrieval_or_v1b | Legal arm D4-rrf |  |
| D4-rrf-twinB-fb | legal | legal_arm | legal_retrieval_or_v1b | Legal arm D4-rrf-twinB-fb |  |
| D5-minilm | legal | legal_arm | legal_retrieval_or_v1b | Legal arm D5-minilm |  |
| D5-minilm-twinB-fb | legal | legal_arm | legal_retrieval_or_v1b | Legal arm D5-minilm-twinB-fb |  |
| D6-doc1 | legal | legal_arm | legal_retrieval_or_v1b | Legal arm D6-doc1 |  |
| D6-route | legal | legal_arm | legal_retrieval_or_v1b | Legal arm D6-route |  |
| D6-route-twinB | legal | legal_arm | legal_retrieval_or_v1b | Legal arm D6-route-twinB |  |
| D6-route-twinB-fb | legal | legal_arm | legal_retrieval_or_v1b | Legal arm D6-route-twinB-fb |  |
| D6-short | legal | legal_arm | legal_retrieval_or_v1b | Legal arm D6-short |  |
| D6-short-twinB | legal | legal_arm | legal_retrieval_or_v1b | Legal arm D6-short-twinB |  |
| D6-short-twinB-fb | legal | legal_arm | legal_retrieval_or_v1b | Legal arm D6-short-twinB-fb |  |
| E2-template | legal | legal_arm | legal_retrieval_or_v1b | Legal arm E2-template |  |
| E2-template-twinB-fb | legal | legal_arm | legal_retrieval_or_v1b | Legal arm E2-template-twinB-fb |  |
| F1-xref | legal | legal_arm | legal_retrieval_or_v1b | Legal arm F1-xref |  |
| F1-xref-twinB-fb | legal | legal_arm | legal_retrieval_or_v1b | Legal arm F1-xref-twinB-fb |  |
| G2-budget | legal | legal_arm | legal_retrieval_or_v1b | Legal arm G2-budget |  |
| G3-mmr | legal | legal_arm | legal_retrieval_or_v1b | Legal arm G3-mmr |  |
| G3-mmr-twinB-fb | legal | legal_arm | legal_retrieval_or_v1b | Legal arm G3-mmr-twinB-fb |  |
| G4-trim | legal | legal_arm | legal_retrieval_or_v1b | Legal arm G4-trim |  |
| HyDE-D6-short-twinB-fb | legal | legal_arm | legal_retrieval_or_v1b | Legal arm HyDE-D6-short-twinB-fb |  |
| HyDE-E2-template-twinB-fb | legal | legal_arm | legal_retrieval_or_v1b | Legal arm HyDE-E2-template-twinB-fb |  |
| HyDE-F1-xref-twinB-fb | legal | legal_arm | legal_retrieval_or_v1b | Legal arm HyDE-F1-xref-twinB-fb |  |
| HyDE-G3-mmr-twinB-fb | legal | legal_arm | legal_retrieval_or_v1b | Legal arm HyDE-G3-mmr-twinB-fb |  |
| S12-A53 | lme | S12_arm | reader_replay |  |  |
| S12-A71 | lme | S12_arm | reader_replay |  |  |
| S12-COMB | lme | S12_arm | reader_replay |  |  |
| S12-CON | lme | S12_arm | reader_replay |  |  |
| S12-CUE | lme | S12_arm | reader_replay |  |  |
| S12-CUR | lme | S12_arm | reader_replay |  |  |
| S12-ENUM | lme | S12_arm | reader_replay |  |  |
| S12-HARD | lme | S12_arm | reader_replay |  |  |
| S12-JSON | lme | S12_arm | reader_replay |  |  |
| S12-REASON-CUE | lme | S12_arm | reader_replay |  |  |
| S12-REASON-CUR | lme | S12_arm | reader_replay |  |  |
| S12-TEMP | lme | S12_arm | reader_replay |  |  |
| S13-COMB | lme | S13_arm | reader_replay |  |  |
| S13-CON | lme | S13_arm | reader_replay |  |  |
| S13-CUR-RERUN | lme | S13_arm | reader_replay |  |  |
| S13-CUR-RERUN-2 | lme | S13_arm | reader_replay |  |  |
| S13-D2 | lme | S13_arm | reader_replay |  |  |
| S13-E2 | lme | S13_arm | reader_replay |  |  |
| S13-REASON-CUE | lme | S13_arm | reader_replay |  |  |
| S13-SCRATCH-ONLY | lme | S13_arm | reader_replay |  |  |
| S13-SCRATCH-SOFT | lme | S13_arm | reader_replay |  |  |
| S13-TEMP | lme | S13_arm | reader_replay |  |  |
| S13-TEMP-2 | lme | S13_arm | reader_replay |  |  |
| S13-TEMP-WORDS-ONLY | lme | S13_arm | reader_replay |  |  |
| S14-ERN-CUR | lme | LME_other |  |  |  |
| S14-ERN-CURb1 | lme | LME_other |  |  |  |
| S14-ERN-CURgold | lme | LME_other |  |  |  |
| S14-ERN-CURp1 | lme | LME_other |  |  |  |
| S14-ERN-TEMP | lme | LME_other |  |  |  |
| S14-ERN-TEMPp6hl1 | lme | LME_other |  |  |  |
| S14-G0-NEM | lme | LME_other |  |  |  |
| S14-G3-NEM | lme | LME_other |  |  |  |
| S14-NEM-CUR | lme | LME_other |  |  |  |
| S14-NEM-CURb1 | lme | LME_other |  |  |  |
| S14-NEM-CURb2 | lme | LME_other |  |  |  |
| S14-NEM-CURgold | lme | LME_other |  |  |  |
| S14-NEM-CURp1 | lme | LME_other |  |  |  |
| S14-NEM-CURp2 | lme | LME_other |  |  |  |
| S14-NEM-CURp2b | lme | LME_other |  |  |  |
| S14-NEM-CURp6 | lme | LME_other |  |  |  |
| S14-NEM-CURp6dist | lme | LME_other |  |  |  |
| S14-NEM-CURp6r4 | lme | LME_other |  |  |  |
| S14-NEM-CURr4high | lme | LME_other |  |  |  |
| S14-NEM-CURr4low | lme | LME_other |  |  |  |
| S14-NEM-CURr4low50 | lme | LME_other |  |  |  |
| S14-NEM-FREECOTp3 | lme | LME_other |  |  |  |
| S14-NEM-FREECOTp3c | lme | LME_other |  |  |  |
| S14-NEM-SCRATCHb3 | lme | LME_other |  |  |  |
| S14-NEM-SCRATCHp3c | lme | LME_other |  |  |  |
| S14-NEM-TEMP | lme | LME_other |  |  |  |
| S14-NEM-TEMPb2 | lme | LME_other |  |  |  |
| S14-NEM-TEMPb3 | lme | LME_other |  |  |  |
| S14-NEM-TEMPp1 | lme | LME_other |  |  |  |
| S14-NEM-TEMPp6hl1 | lme | LME_other |  |  |  |
| S14-NEM-TEMPp6tr4 | lme | LME_other |  |  |  |
| S14-NEM-WORDSb3 | lme | LME_other |  |  |  |
| S14-PACK-A72-M | lme | A_variant | F-RETRIEVE | s14 0-call pack arch (A72 methods on fresh_v2). No LLM is ever called to build … | configs/archs/S14-PACK-A72-M.yaml |
| S14-PACK-A72-S | lme | A_variant | F-RETRIEVE | s14 0-call pack arch (A72 methods on fresh_v2). No LLM is ever called to build … | configs/archs/S14-PACK-A72-S.yaml |
| S14-PACK-A75-M | lme | A_variant | F-RETRIEVE | s14 0-call pack arch (A75 methods on fresh_v2). No LLM is ever called to build … | configs/archs/S14-PACK-A75-M.yaml |
| S14-R3-probe | lme | LME_other |  |  |  |
| S14-READ-ERN | lme | A_variant | F-RETRIEVE | s14 reader-only arm config for baidu/ernie-5.5-flash-preview:free. Reader and w… | configs/archs/S14-READ-ERN.yaml |
| S14-READ-NEM | lme | A_variant | F-RETRIEVE | s14 reader-only arm config for nvidia/nemotron-3.5-super-vl:free. Reader and wr… | configs/archs/S14-READ-NEM.yaml |
| S14-X1-NOTES-ERN | lme | LME_other |  |  |  |
| S14-X2-NOTES-ERN | lme | LME_other |  |  |  |
| S15-PACK-A72-M-gold_fill | lme | LME_other |  |  |  |
| S15-PACK-NOCTX | lme | LME_other |  |  |  |
| S16-PACK-a72-chrono | lme | LME_other |  |  |  |
| S16-PACK-dose0-hard | lme | LME_other |  |  |  |
| S16-PACK-dose0-random | lme | LME_other |  |  |  |
| S16-PACK-dose10-hard | lme | LME_other |  |  |  |
| S16-PACK-dose10-random | lme | LME_other |  |  |  |
| S16-PACK-dose2-random | lme | LME_other |  |  |  |
| S16-PACK-dose20-random | lme | LME_other |  |  |  |
| S16-PACK-dose5-random | lme | LME_other |  |  |  |
| S16-PACK-pres-chrono-hard | lme | LME_other |  |  |  |
| S16-PACK-pres-chrono-random | lme | LME_other |  |  |  |
| S16-PACK-pres-first-hard | lme | LME_other |  |  |  |
| S16-PACK-pres-first-random | lme | LME_other |  |  |  |
| S16-PACK-pres-last-hard | lme | LME_other |  |  |  |
| S16-PACK-pres-last-random | lme | LME_other |  |  |  |
| S16-PACK-pres-shuffled-hard | lme | LME_other |  |  |  |
| S16-PACK-pres-shuffled-random | lme | LME_other |  |  |  |
| reference | legal | legal_arm | legal_retrieval_or_v1b | Legal arm reference |  |
| v1b/C2-context | legal | legal_arm | legal_retrieval_or_v1b | Legal arm v1b/C2-context |  |
| v1b/E3-decomp | legal | legal_arm | legal_retrieval_or_v1b | Legal arm v1b/E3-decomp |  |
| v1b/E4-hyde | legal | legal_arm | legal_retrieval_or_v1b | Legal arm v1b/E4-hyde |  |
| v1b/F2-iter | legal | legal_arm | legal_retrieval_or_v1b | Legal arm v1b/F2-iter |  |
| v1b/H1-read | legal | legal_arm | legal_retrieval_or_v1b | Legal arm v1b/H1-read |  |

## Set/context catalog

| set_id | track | setting | lang | validation_role | n_items | definition_path |
|---|---|---|---|---|---|---|
| legal:en:confirm200 | legal | legal | en | confirm | 200 |  |
| legal:en:debug16 | legal | legal | en | diagnostic | 16 |  |
| legal:en:legal-hard40 | legal | legal | en | diagnostic | 40 |  |
| legal:en:legal-hard40-B1-2000 | legal | legal | en | diagnostic |  |  |
| legal:en:legal-hard40-E4-hyde | legal | legal | en | diagnostic |  |  |
| legal:en:legal-hard40-base | legal | legal | en | diagnostic |  |  |
| legal:en:legal-route-miss9 | legal | legal | en | diagnostic | 9 |  |
| legal:en:smoke4 | legal | legal | en | dev_smoke | 4 |  |
| legal:en:val80 | legal | legal | en | screen | 80 |  |
| legal:ru:confirm200 | legal | legal | ru | confirm | 98 |  |
| legal:ru:debug16 | legal | legal | ru | diagnostic | 8 |  |
| legal:ru:smoke4 | legal | legal | ru | dev_smoke | 2 |  |
| legal:ru:val80 | legal | legal | ru | screen | 40 |  |
| lme:confirm150 | lme |  |  | confirm | 150 | sets/confirm150.json |
| lme:d12_debug8 | lme |  |  | dev_debug | 8 | sets/d12_debug8.json |
| lme:d12_smoke3 | lme |  |  | dev_smoke | 3 | sets/d12_smoke3.json |
| lme:date_shift_debug8 | lme |  |  | dev_debug | 4 | sets/date_shift_debug8.json |
| lme:date_shift_smoke3 | lme |  |  | dev_smoke | 2 | sets/date_shift_smoke3.json |
| lme:debug8 | lme |  |  | dev_debug | 8 | sets/debug8.json |
| lme:deep_gold_a75 | lme | s |  | special | 3 |  |
| lme:deletion_debug8 | lme |  |  | dev_debug | 4 | sets/deletion_debug8.json |
| lme:deletion_smoke3 | lme |  |  | dev_smoke | 3 | sets/deletion_smoke3.json |
| lme:dev_debug8_pack | lme |  |  | dev_debug | 3 |  |
| lme:dev_x30 | lme |  |  | eval |  |  |
| lme:dev_x30_temp_ref | lme |  |  | eval | 30 |  |
| lme:dev_x30_x1_notes | lme |  |  | eval | 30 |  |
| lme:dev_x30_x2_notes | lme |  |  | eval | 30 |  |
| lme:distractors_debug8 | lme |  |  | dev_debug | 8 | sets/distractors_debug8.json |
| lme:distractors_smoke3 | lme |  |  | dev_smoke | 3 | sets/distractors_smoke3.json |
| lme:fresh40 | lme | s |  | special | 40 |  |
| lme:fresh_v1 | lme | s |  | special | 40 |  |
| lme:fresh_v2_m | lme | m |  | eval |  |  |
| lme:fresh_v2_m_A72 | lme |  |  | m_eval | 35 |  |
| lme:fresh_v2_m_A72_oracle | lme |  |  | m_eval | 35 |  |
| lme:fresh_v2_m_A72_temp | lme |  |  | m_eval | 35 |  |
| lme:fresh_v2_m_A72_tempr4low | lme |  |  | m_eval | 35 |  |
| lme:fresh_v2_m_A75 | lme |  |  | m_eval | 35 |  |
| lme:fresh_v2_m_A75_oracle | lme |  |  | m_eval | 35 |  |
| lme:fresh_v2_m_A75_r4low | lme |  |  | m_eval | 35 |  |
| lme:fresh_v2_m_A75_temp | lme |  |  | m_eval | 35 |  |
| lme:fresh_v2_m_A75_tempr4low | lme |  |  | m_eval | 35 |  |
| lme:fresh_v2_noise40_m | lme | m |  | robustness |  |  |
| lme:fresh_v2_noise40_m_n100k | lme |  |  | robustness | 20 |  |
| lme:fresh_v2_noise40_m_n30k | lme |  |  | robustness | 20 |  |
| lme:fresh_v2_noise40_m_n30k_rand | lme |  |  | robustness | 15 |  |
| lme:fresh_v2_noise40_s | lme | s |  | robustness |  |  |
| lme:fresh_v2_noise40_s_n100k | lme |  |  | robustness | 20 |  |
| lme:fresh_v2_noise40_s_n100k_smoke | lme |  |  | dev_smoke | 1 |  |
| lme:fresh_v2_noise40_s_n30k | lme |  |  | robustness | 20 |  |
| lme:fresh_v2_noise40_s_n30k_rand | lme |  |  | robustness | 20 |  |
| lme:fresh_v2_s | lme | s |  | eval |  |  |
| lme:fresh_v2_s_A72 | lme |  |  | eval | 35 |  |
| lme:fresh_v2_s_A72_oracle | lme |  |  | eval | 35 |  |
| lme:fresh_v2_s_A72_temp | lme |  |  | eval | 35 |  |
| lme:fresh_v2_s_A72_tempr4low | lme |  |  | eval | 35 |  |
| lme:full500 | lme |  |  | final | 500 | sets/full500.json |
| lme:hard30 | lme | m |  | screen | 30 |  |
| lme:hard30_oracle_A72 | lme |  |  | screen | 30 |  |
| lme:hard30_oracle_A72_r4low | lme |  |  | screen | 30 |  |
| lme:lme-hard30 | lme |  |  | screen | 30 | sets/lme-hard30.json |
| lme:lme-hard30.meta | lme |  |  | screen |  | sets/lme-hard30.meta.json |
| lme:locomo_debug10 | lme |  |  | dev_debug | 10 | sets/locomo_debug10.json |
| lme:locomo_full | lme |  |  | transfer | 1982 | sets/locomo_full.json |
| lme:locomo_smoke3 | lme |  |  | dev_smoke | 3 | sets/locomo_smoke3.json |
| lme:locomo_val100 | lme |  |  | transfer | 100 | sets/locomo_val100.json |
| lme:m_debug8 | lme |  |  | dev_debug | 8 | sets/m_debug8.json |
| lme:m_hard30 | lme |  |  | screen | 30 | sets/m_hard30.json |
| lme:m_smoke1 | lme |  |  | dev_smoke | 1 | sets/m_smoke1.json |
| lme:m_smoke3 | lme |  |  | dev_smoke | 3 | sets/m_smoke3.json |
| lme:m_union61 | lme |  |  | m_eval | 61 | sets/m_union61.json |
| lme:m_union61_a75 | lme | s |  | special | 60 |  |
| lme:m_union61_a82 | lme | s |  | special | 61 |  |
| lme:m_val40 | lme |  |  | screen | 40 | sets/m_val40.json |
| lme:mini | lme | s |  | dev_debug | 29 |  |
| lme:noise_debug8 | lme |  |  | dev_debug | 8 | sets/noise_debug8.json |
| lme:noise_smoke3 | lme |  |  | dev_smoke | 3 | sets/noise_smoke3.json |
| lme:pool120 | lme | s |  | screen | 120 |  |
| lme:s08_pool120 | lme |  |  | screen | 120 | sets/s08_pool120.json |
| lme:smoke3 | lme |  |  | dev_smoke | 3 | sets/smoke3.json |
| lme:union61 | lme | m |  | eval |  |  |
| lme:union61_A72 | lme |  |  | eval | 61 |  |
| lme:union61_A72_gold_fill | lme | m |  | eval | 61 |  |
| lme:union61_A72_r4low | lme |  |  | eval | 61 |  |
| lme:union61_A75 | lme |  |  | eval | 61 |  |
| lme:union61_A75_gold | lme |  |  | eval | 61 |  |
| lme:union61_A75_pack2x | lme |  |  | eval | 61 |  |
| lme:union61_A75_pack4x | lme |  |  | eval | 61 |  |
| lme:union61_A75_q3 | lme |  |  | eval | 61 |  |
| lme:union61_A75_r4high | lme |  |  | eval | 61 |  |
| lme:union61_A75_r4low | lme |  |  | eval | 61 |  |
| lme:union61_A75_r4low50 | lme |  |  | eval | 50 |  |
| lme:union61_A75_temp | lme |  |  | eval | 61 |  |
| lme:union61_a72_chrono | lme | m |  | eval | 61 |  |
| lme:union61_dose0_hard | lme | m |  | eval | 61 |  |
| lme:union61_dose0_random | lme | m |  | eval | 61 |  |
| lme:union61_dose10_hard | lme | m |  | eval | 61 |  |
| lme:union61_dose10_random | lme | m |  | eval | 61 |  |
| lme:union61_dose20_random | lme | m |  | eval | 61 |  |
| lme:union61_dose2_random | lme | m |  | eval | 61 |  |
| lme:union61_dose5_random | lme | m |  | eval | 61 |  |
| lme:union61_g0_full30__rep1 | lme |  |  | eval | 30 |  |
| lme:union61_g0_lim5__rep1 | lme |  |  | eval | 5 |  |
| lme:union61_g0_lim5fix__rep3 | lme |  |  | eval | 5 |  |
| lme:union61_g0_lim5n__rep2 | lme |  |  | eval | 5 |  |
| lme:union61_g3_full30_tail__rep1 | lme |  |  | eval | 6 |  |
| lme:union61_g3_lim15b__rep1 | lme |  |  | eval | 15 |  |
| lme:union61_g3_lim5__rep1 | lme |  |  | eval | 5 |  |
| lme:union61_noctx | lme | m |  | eval | 61 |  |
| lme:union61_pres_chrono_hard | lme | m |  | eval | 61 |  |
| lme:union61_pres_chrono_random | lme | m |  | eval | 61 |  |
| lme:union61_pres_first_hard | lme | m |  | eval | 61 |  |
| lme:union61_pres_first_random | lme | m |  | eval | 61 |  |
| lme:union61_pres_last_hard | lme | m |  | eval | 61 |  |
| lme:union61_pres_last_random | lme | m |  | eval | 61 |  |
| lme:union61_pres_shuffled_hard | lme | m |  | eval | 61 |  |
| lme:union61_pres_shuffled_random | lme | m |  | eval | 61 |  |
| lme:unknown | lme |  |  | unknown | 30 |  |
| lme:val40 | lme |  |  | screen | 40 | sets/val40.json |

## Flat comparison (all evaluations)

| method_id | set_id | mode | validation_role | n_runs | n_scored | primary_metric | primary_value | delta_vs_baseline | verdict | caveats | evidence |
|---|---|---|---|---|---|---|---|---|---|---|---|
| B1-1000 | legal:en:legal-hard40 | eval | diagnostic | 1 | 40 | recall_at_64 | 42.332 |  |  |  | results/legal/B1-1000/en/legal-hard40/20261105_162957/… |
| B1-1000 | legal:en:legal-route-miss9 | eval | diagnostic | 1 | 9 | recall_at_64 | 64.221 |  |  |  | results/legal/B1-1000/en/legal-route-miss9/20261105_16… |
| B1-1000 | legal:en:val80 | eval | screen | 2 | 80 | recall_at_64 | 52.503 |  |  |  | results/legal/B1-1000/en/val80/20261105_162027/metrics… |
| B1-1000 | legal:ru:val80 | eval | screen | 1 | 39 | recall_at_64 | 64.752 |  |  |  | results/legal/B1-1000/ru/val80/20261031_233547/metrics… |
| B1-2000 | legal:en:confirm200 | eval | confirm | 1 | 200 | recall_at_64 | 64.171 | — | Keep (caveats); ≤3 stack TBD | A17 five-arm / two-round stretch → human | results/legal/B1-2000/en/confirm200/20261101_163434/me… |
| B1-2000 | legal:en:debug16 | eval | diagnostic | 1 | 16 | recall_at_64 | 56.624 | — | Keep (caveats); ≤3 stack TBD | A17 five-arm / two-round stretch → human | results/legal/B1-2000/en/debug16/20261101_161655/metri… |
| B1-2000 | legal:en:legal-hard40 | eval | diagnostic | 1 | 40 | recall_at_64 | 64.524 |  |  |  | results/legal/B1-2000/en/legal-hard40/20261105_163019/… |
| B1-2000 | legal:en:legal-route-miss9 | eval | diagnostic | 1 | 9 | recall_at_64 | 64.221 |  |  |  | results/legal/B1-2000/en/legal-route-miss9/20261105_16… |
| B1-2000 | legal:en:val80 | eval | screen | 2 | 80 | recall_at_64 | 67.557 |  |  |  | results/legal/B1-2000/en/val80/20261105_162058/metrics… |
| B1-2000 | legal:ru:confirm200 | eval | confirm | 1 | 98 | recall_at_64 | 78.120 | — | Keep (caveats); ≤3 stack TBD | A17 five-arm / two-round stretch → human | results/legal/B1-2000/ru/confirm200/20261101_163442/me… |
| B1-2000 | legal:ru:debug16 | eval | diagnostic | 1 | 8 | recall_at_64 | 53.817 | — | Keep (caveats); ≤3 stack TBD | A17 five-arm / two-round stretch → human | results/legal/B1-2000/ru/debug16/20261101_161814/metri… |
| B1-2000 | legal:ru:val80 | eval | screen | 1 | 39 | recall_at_64 | 75.075 |  |  |  | results/legal/B1-2000/ru/val80/20261031_233552/metrics… |
| B2-500 | legal:en:legal-hard40 | eval | diagnostic | 1 | 40 | recall_at_64 | 16.526 |  |  |  | results/legal/B2-500/en/legal-hard40/20261105_163103/m… |
| B2-500 | legal:en:legal-route-miss9 | eval | diagnostic | 1 | 9 | recall_at_64 | 28.476 |  |  |  | results/legal/B2-500/en/legal-route-miss9/20261105_163… |
| B2-500 | legal:en:val80 | eval | screen | 2 | 80 | recall_at_64 | 29.377 |  |  |  | results/legal/B2-500/en/val80/20261105_162159/metrics.… |
| B2-500 | legal:ru:val80 | eval | screen | 1 | 39 | recall_at_64 | 42.142 |  |  |  | results/legal/B2-500/ru/val80/20261031_233557/metrics.… |
| B3-2000 | legal:en:legal-hard40 | eval | diagnostic | 1 | 40 | recall_at_64 | 57.728 |  |  |  | results/legal/B3-2000/en/legal-hard40/20261105_163041/… |
| B3-2000 | legal:en:legal-route-miss9 | eval | diagnostic | 1 | 9 | recall_at_64 | 58.349 |  |  |  | results/legal/B3-2000/en/legal-route-miss9/20261105_16… |
| B3-2000 | legal:en:val80 | eval | screen | 2 | 80 | recall_at_64 | 60.715 |  |  |  | results/legal/B3-2000/en/val80/20261105_162128/metrics… |
| B3-2000 | legal:ru:val80 | eval | screen | 1 | 39 | recall_at_64 | 71.755 |  |  |  | results/legal/B3-2000/ru/val80/20261031_233537/metrics… |
| B3-2000-twinB-fb | legal:en:legal-hard40 | eval | diagnostic | 1 | 40 | recall_at_64 | 88.074 |  |  |  | results/legal/B3-2000-twinB-fb/en/legal-hard40/2026110… |
| B3-2000-twinB-fb | legal:en:legal-route-miss9 | eval | diagnostic | 1 | 9 | recall_at_64 | 44.144 |  |  |  | results/legal/B3-2000-twinB-fb/en/legal-route-miss9/20… |
| B3-2000-twinB-fb | legal:en:val80 | eval | screen | 1 | 80 | recall_at_64 | 89.150 |  |  |  | results/legal/B3-2000-twinB-fb/en/val80/20261107_13263… |
| B4-sent | legal:en:confirm200 | eval | confirm | 1 | 200 | recall_at_64 | 39.371 |  |  |  | results/legal/B4-sent/en/confirm200/20261101_205421/me… |
| B4-sent | legal:en:val80 | eval | screen | 1 | 80 | recall_at_64 | 39.144 |  |  |  | results/legal/B4-sent/en/val80/20261101_202926/metrics… |
| B4-sent | legal:ru:confirm200 | eval | confirm | 1 | 98 | recall_at_64 | 64.999 |  |  |  | results/legal/B4-sent/ru/confirm200/20261101_205428/me… |
| B4-sent | legal:ru:val80 | eval | screen | 1 | 39 | recall_at_64 | 67.163 |  |  |  | results/legal/B4-sent/ru/val80/20261101_205141/metrics… |
| B4-sent-twinB-fb | legal:en:legal-hard40 | eval | diagnostic | 1 | 40 | recall_at_64 | 80.628 |  |  |  | results/legal/B4-sent-twinB-fb/en/legal-hard40/2026110… |
| B4-sent-twinB-fb | legal:en:legal-route-miss9 | eval | diagnostic | 1 | 9 | recall_at_64 | 42.609 |  |  |  | results/legal/B4-sent-twinB-fb/en/legal-route-miss9/20… |
| B4-sent-twinB-fb | legal:en:val80 | eval | screen | 1 | 80 | recall_at_64 | 85.002 |  |  |  | results/legal/B4-sent-twinB-fb/en/val80/20261107_13270… |
| B5-parent | legal:en:confirm200 | eval | confirm | 1 | 200 | recall_at_64 | 48.918 |  |  |  | results/legal/B5-parent/en/confirm200/20261101_205343/… |
| B5-parent | legal:en:val80 | eval | screen | 1 | 80 | recall_at_64 | 54.044 |  |  |  | results/legal/B5-parent/en/val80/20261101_202958/metri… |
| B5-parent | legal:ru:confirm200 | eval | confirm | 1 | 98 | recall_at_64 | 63.503 |  |  |  | results/legal/B5-parent/ru/confirm200/20261101_205350/… |
| B5-parent | legal:ru:val80 | eval | screen | 1 | 39 | recall_at_64 | 56.130 |  |  |  | results/legal/B5-parent/ru/val80/20261101_205146/metri… |
| B5-parent-twinB-fb | legal:en:legal-hard40 | eval | diagnostic | 1 | 40 | recall_at_64 | 86.859 |  |  |  | results/legal/B5-parent-twinB-fb/en/legal-hard40/20261… |
| B5-parent-twinB-fb | legal:en:legal-route-miss9 | eval | diagnostic | 1 | 9 | recall_at_64 | 22.222 |  |  |  | results/legal/B5-parent-twinB-fb/en/legal-route-miss9/… |
| B5-parent-twinB-fb | legal:en:val80 | eval | screen | 1 | 80 | recall_at_64 | 84.410 |  |  |  | results/legal/B5-parent-twinB-fb/en/val80/20261107_132… |
| B6-semantic | legal:en:val80 | eval | screen | 1 | 80 | recall_at_64 | 25.890 |  |  |  | results/legal/B6-semantic/en/val80/20261101_205136/met… |
| B6-semantic | legal:ru:val80 | eval | screen | 1 | 39 | recall_at_64 | 37.959 |  |  |  | results/legal/B6-semantic/ru/val80/20261101_205237/met… |
| C1-path | legal:en:legal-hard40 | eval | diagnostic | 1 | 40 | recall_at_64 | 46.813 |  |  |  | results/legal/C1-path/en/legal-hard40/20261105_163451/… |
| C1-path | legal:en:legal-route-miss9 | eval | diagnostic | 1 | 9 | recall_at_64 | 76.695 |  |  |  | results/legal/C1-path/en/legal-route-miss9/20261105_16… |
| C1-path | legal:en:val80 | eval | screen | 2 | 80 | recall_at_64 | 62.023 |  |  |  | results/legal/C1-path/en/val80/20261105_162714/metrics… |
| C1-path | legal:ru:val80 | eval | screen | 1 | 39 | recall_at_64 | 57.538 |  |  |  | results/legal/C1-path/ru/val80/20261031_233542/metrics… |
| C1-path-twinB | legal:en:legal-hard40 | eval | diagnostic | 1 | 40 | recall_at_64 | 27.837 |  |  |  | results/legal/C1-path-twinB/en/legal-hard40/20261105_1… |
| C1-path-twinB | legal:en:legal-route-miss9 | eval | diagnostic | 1 | 9 | recall_at_64 | 32.479 |  |  |  | results/legal/C1-path-twinB/en/legal-route-miss9/20261… |
| C1-path-twinB | legal:en:val80 | eval | screen | 1 | 80 | recall_at_64 | 36.108 |  |  |  | results/legal/C1-path-twinB/en/val80/20261105_162234/m… |
| D2-lemma | legal:ru:val80 | eval | screen | 1 | 39 | recall_at_64 | 48.250 |  |  |  | results/legal/D2-lemma/ru/val80/20261031_233623/metric… |
| D2-raw | legal:ru:val80 | eval | screen | 1 | 39 | recall_at_64 | 35.106 |  |  |  | results/legal/D2-raw/ru/val80/20261031_233602/metrics.… |
| D3-e5 | legal:en:val80 | eval | screen | 1 | 80 | recall_at_64 | 50.467 |  |  |  | results/legal/D3-e5/en/val80/20261101_002234/metrics.j… |
| D3-e5 | legal:ru:val80 | eval | screen | 1 | 39 | recall_at_64 | 64.427 |  |  |  | results/legal/D3-e5/ru/val80/20261101_003126/metrics.j… |
| D3-e5-twinB-fb | legal:en:legal-hard40 | eval | diagnostic | 1 | 40 | recall_at_64 | 74.241 |  |  |  | results/legal/D3-e5-twinB-fb/en/legal-hard40/20261108_… |
| D3-e5-twinB-fb | legal:en:legal-route-miss9 | eval | diagnostic | 1 | 9 | recall_at_64 | 17.840 |  |  |  | results/legal/D3-e5-twinB-fb/en/legal-route-miss9/2026… |
| D4-rrf | legal:en:val80 | eval | screen | 1 | 80 | recall_at_64 | 49.926 |  |  |  | results/legal/D4-rrf/en/val80/20261101_002304/metrics.… |
| D4-rrf | legal:ru:val80 | eval | screen | 1 | 39 | recall_at_64 | 60.513 |  |  |  | results/legal/D4-rrf/ru/val80/20261101_003130/metrics.… |
| D4-rrf-twinB-fb | legal:en:legal-hard40 | eval | diagnostic | 1 | 40 | recall_at_64 | 72.260 |  |  |  | results/legal/D4-rrf-twinB-fb/en/legal-hard40/20261108… |
| D4-rrf-twinB-fb | legal:en:legal-route-miss9 | eval | diagnostic | 1 | 9 | recall_at_64 | 17.840 |  |  |  | results/legal/D4-rrf-twinB-fb/en/legal-route-miss9/202… |
| D5-minilm | legal:en:val80 | eval | screen | 2 | 80 | recall_at_64 | 36.909 |  |  |  | results/legal/D5-minilm/en/val80/20261101_212325/metri… |
| D5-minilm-twinB-fb | legal:en:legal-hard40 | eval | diagnostic | 1 | 40 | recall_at_64 | 73.733 |  |  |  | results/legal/D5-minilm-twinB-fb/en/legal-hard40/20261… |
| D5-minilm-twinB-fb | legal:en:legal-route-miss9 | eval | diagnostic | 1 | 9 | recall_at_64 | 21.368 |  |  |  | results/legal/D5-minilm-twinB-fb/en/legal-route-miss9/… |
| D5-minilm-twinB-fb | legal:en:val80 | eval | screen | 1 | 80 | recall_at_64 | 81.371 |  |  |  | results/legal/D5-minilm-twinB-fb/en/val80/20261107_133… |
| D6-doc1 | legal:en:val80 | eval | screen | 1 | 80 | recall_at_64 | 86.512 |  |  |  | results/legal/D6-doc1/en/val80/20261031_233528/metrics… |
| D6-doc1 | legal:ru:val80 | eval | screen | 1 | 39 | recall_at_64 | 91.247 |  |  |  | results/legal/D6-doc1/ru/val80/20261031_233601/metrics… |
| D6-route | legal:en:confirm200 | eval | confirm | 1 | 200 | recall_at_64 | 80.085 |  |  |  | results/legal/D6-route/en/confirm200/20261101_163355/m… |
| D6-route | legal:en:debug16 | eval | diagnostic | 1 | 16 | recall_at_64 | 64.501 |  |  |  | results/legal/D6-route/en/debug16/20261101_161728/metr… |
| D6-route | legal:en:legal-hard40 | eval | diagnostic | 1 | 40 | recall_at_64 | 68.915 |  |  |  | results/legal/D6-route/en/legal-hard40/20261105_163534… |
| D6-route | legal:en:legal-route-miss9 | eval | diagnostic | 1 | 9 | recall_at_64 | 88.889 |  |  |  | results/legal/D6-route/en/legal-route-miss9/20261105_1… |
| D6-route | legal:en:val80 | eval | screen | 2 | 80 | recall_at_64 | 82.823 | vs reference | Keep (caveats) | Dual-index `all` ≠ source mean | results/legal/D6-route/en/val80/20261105_162815/metric… |
| D6-route | legal:ru:confirm200 | eval | confirm | 1 | 98 | recall_at_64 | 87.899 |  |  |  | results/legal/D6-route/ru/confirm200/20261101_163400/m… |
| D6-route | legal:ru:debug16 | eval | diagnostic | 1 | 8 | recall_at_64 | 86.546 |  |  |  | results/legal/D6-route/ru/debug16/20261101_161819/metr… |
| D6-route | legal:ru:val80 | eval | screen | 1 | 39 | recall_at_64 | 94.993 | vs reference | Keep (caveats) | Dual-index `all` ≠ source mean | results/legal/D6-route/ru/val80/20261101_161918/metric… |
| D6-route-twinB | legal:en:legal-hard40 | eval | diagnostic | 1 | 40 | recall_at_64 | 68.915 |  |  |  | results/legal/D6-route-twinB/en/legal-hard40/20261105_… |
| D6-route-twinB | legal:en:legal-route-miss9 | eval | diagnostic | 1 | 9 | recall_at_64 | 0.000 |  |  |  | results/legal/D6-route-twinB/en/legal-route-miss9/2026… |
| D6-route-twinB | legal:en:val80 | eval | screen | 1 | 80 | recall_at_64 | 72.823 |  |  |  | results/legal/D6-route-twinB/en/val80/20261105_162334/… |
| D6-route-twinB-fb | legal:en:legal-hard40 | eval | diagnostic | 1 | 40 | recall_at_64 | 59.342 |  |  |  | results/legal/D6-route-twinB-fb/en/legal-hard40/202611… |
| D6-route-twinB-fb | legal:en:legal-route-miss9 | eval | diagnostic | 1 | 9 | recall_at_64 | 21.368 |  |  |  | results/legal/D6-route-twinB-fb/en/legal-route-miss9/2… |
| D6-route-twinB-fb | legal:en:smoke4 | eval | dev_smoke | 1 | 4 | recall_at_64 | 65.240 |  |  |  | results/legal/D6-route-twinB-fb/en/smoke4/20261105_152… |
| D6-route-twinB-fb | legal:en:val80 | eval | screen | 1 | 80 | recall_at_64 | 74.868 |  |  |  | results/legal/D6-route-twinB-fb/en/val80/20261105_1625… |
| D6-short | legal:en:confirm200 | eval | confirm | 1 | 200 | recall_at_64 | 85.045 | — | Keep (caveats); ≤3 stack TBD | A17 five-arm / two-round stretch → human | results/legal/D6-short/en/confirm200/20261101_163317/m… |
| D6-short | legal:en:debug16 | eval | diagnostic | 1 | 16 | recall_at_64 | 75.031 | vs D6-short | Keep (caveats) | then AP6 (b) confirm | results/legal/D6-short/en/debug16/20261101_161802/metr… |
| D6-short | legal:en:legal-hard40 | eval | diagnostic | 1 | 40 | recall_at_64 | 76.293 |  |  |  | results/legal/D6-short/en/legal-hard40/20261105_163618… |
| D6-short | legal:en:legal-route-miss9 | eval | diagnostic | 1 | 9 | recall_at_64 | 88.889 |  |  |  | results/legal/D6-short/en/legal-route-miss9/20261105_1… |
| D6-short | legal:en:smoke4 | eval | dev_smoke | 1 | 4 | recall_at_64 | 90.240 | vs D6-short | Keep (caveats) | then AP6 (b) confirm | results/legal/D6-short/en/smoke4/20261101_214703/metri… |
| D6-short | legal:en:val80 | eval | screen | 2 | 80 | recall_at_64 | 86.512 | vs D6-short | Keep (caveats) | then AP6 (b) confirm | results/legal/D6-short/en/val80/20261105_162914/metric… |
| D6-short | legal:ru:confirm200 | eval | confirm | 1 | 98 | recall_at_64 | 90.092 | — | Keep (caveats); ≤3 stack TBD | A17 five-arm / two-round stretch → human | results/legal/D6-short/ru/confirm200/20261101_163323/m… |
| D6-short | legal:ru:debug16 | eval | diagnostic | 1 | 8 | recall_at_64 | 86.387 | vs D6-short | Keep (caveats) | then AP6 (b) confirm | results/legal/D6-short/ru/debug16/20261101_161824/metr… |
| D6-short | legal:ru:smoke4 | eval | dev_smoke | 1 | 2 | recall_at_64 | 50.000 | vs D6-short | Keep (caveats) | then AP6 (b) confirm | results/legal/D6-short/ru/smoke4/20261101_214708/metri… |
| D6-short | legal:ru:val80 | eval | screen | 1 | 39 | recall_at_64 | 91.247 | vs D6-short | Keep (caveats) | then AP6 (b) confirm | results/legal/D6-short/ru/val80/20261101_161955/metric… |
| D6-short-twinB | legal:en:legal-hard40 | eval | diagnostic | 1 | 40 | recall_at_64 | 76.293 |  |  |  | results/legal/D6-short-twinB/en/legal-hard40/20261105_… |
| D6-short-twinB | legal:en:legal-route-miss9 | eval | diagnostic | 1 | 9 | recall_at_64 | 0.000 |  |  |  | results/legal/D6-short-twinB/en/legal-route-miss9/2026… |
| D6-short-twinB | legal:en:val80 | eval | screen | 1 | 80 | recall_at_64 | 76.512 |  |  |  | results/legal/D6-short-twinB/en/val80/20261105_162434/… |
| D6-short-twinB-fb | legal:en:legal-hard40 | eval | diagnostic | 2 | 40 | recall_at_64 | 67.531 |  |  |  | results/legal/D6-short-twinB-fb/en/legal-hard40/202611… |
| D6-short-twinB-fb | legal:en:legal-route-miss9 | eval | diagnostic | 2 | 9 | recall_at_64 | 17.840 |  |  |  | results/legal/D6-short-twinB-fb/en/legal-route-miss9/2… |
| D6-short-twinB-fb | legal:en:smoke4 | eval | dev_smoke | 1 | 4 | recall_at_64 | 90.240 |  |  |  | results/legal/D6-short-twinB-fb/en/smoke4/20261105_152… |
| D6-short-twinB-fb | legal:en:val80 | eval | screen | 3 | 80 | recall_at_64 | 78.519 |  |  |  | results/legal/D6-short-twinB-fb/en/val80/20261107_1326… |
| E2-template | legal:en:val80 | eval | screen | 1 | 80 | recall_at_64 | 13.683 |  |  |  | results/legal/E2-template/en/val80/20261101_203028/met… |
| E2-template | legal:ru:val80 | eval | screen | 1 | 39 | recall_at_64 | 30.320 |  |  |  | results/legal/E2-template/ru/val80/20261101_205150/met… |
| E2-template-twinB-fb | legal:en:legal-hard40 | eval | diagnostic | 1 | 40 | recall_at_64 | 59.342 |  |  |  | results/legal/E2-template-twinB-fb/en/legal-hard40/202… |
| E2-template-twinB-fb | legal:en:legal-route-miss9 | eval | diagnostic | 1 | 9 | recall_at_64 | 21.368 |  |  |  | results/legal/E2-template-twinB-fb/en/legal-route-miss… |
| E2-template-twinB-fb | legal:en:val80 | eval | screen | 1 | 80 | recall_at_64 | 74.868 |  |  |  | results/legal/E2-template-twinB-fb/en/val80/20261107_1… |
| F1-xref | legal:en:val80 | eval | screen | 2 | 80 | recall_at_64 | 33.003 |  |  |  | results/legal/F1-xref/en/val80/20261101_212358/metrics… |
| F1-xref | legal:ru:val80 | eval | screen | 2 | 39 | recall_at_64 | 48.012 |  |  |  | results/legal/F1-xref/ru/val80/20261101_212403/metrics… |
| F1-xref-twinB-fb | legal:en:legal-hard40 | eval | diagnostic | 1 | 40 | recall_at_64 | 67.531 |  |  |  | results/legal/F1-xref-twinB-fb/en/legal-hard40/2026110… |
| F1-xref-twinB-fb | legal:en:legal-route-miss9 | eval | diagnostic | 1 | 9 | recall_at_64 | 17.840 |  |  |  | results/legal/F1-xref-twinB-fb/en/legal-route-miss9/20… |
| F1-xref-twinB-fb | legal:en:val80 | eval | screen | 1 | 80 | recall_at_64 | 78.519 |  |  |  | results/legal/F1-xref-twinB-fb/en/val80/20261107_13285… |
| G2-budget | legal:en:val80 | eval | screen | 1 | 80 | recall_at_64 | 23.541 |  |  |  | results/legal/G2-budget/en/val80/20261101_203129/metri… |
| G2-budget | legal:ru:val80 | eval | screen | 1 | 39 | recall_at_64 | 22.947 |  |  |  | results/legal/G2-budget/ru/val80/20261101_205158/metri… |
| G3-mmr | legal:en:val80 | eval | screen | 1 | 80 | recall_at_64 | 30.116 |  |  |  | results/legal/G3-mmr/en/val80/20261101_204827/metrics.… |
| G3-mmr | legal:ru:val80 | eval | screen | 1 | 39 | recall_at_64 | 48.012 |  |  |  | results/legal/G3-mmr/ru/val80/20261101_205224/metrics.… |
| G3-mmr-twinB-fb | legal:en:legal-hard40 | eval | diagnostic | 1 | 40 | recall_at_64 | 65.900 |  |  |  | results/legal/G3-mmr-twinB-fb/en/legal-hard40/20261107… |
| G3-mmr-twinB-fb | legal:en:legal-route-miss9 | eval | diagnostic | 1 | 9 | recall_at_64 | 21.037 |  |  |  | results/legal/G3-mmr-twinB-fb/en/legal-route-miss9/202… |
| G3-mmr-twinB-fb | legal:en:val80 | eval | screen | 1 | 80 | recall_at_64 | 77.704 |  |  |  | results/legal/G3-mmr-twinB-fb/en/val80/20261107_132825… |
| G4-trim | legal:en:val80 | eval | screen | 1 | 80 | recall_at_64 | 21.173 |  |  |  | results/legal/G4-trim/en/val80/20261101_204908/metrics… |
| G4-trim | legal:ru:val80 | eval | screen | 1 | 39 | recall_at_64 | 32.628 |  |  |  | results/legal/G4-trim/ru/val80/20261101_205232/metrics… |
| HyDE-D6-short-twinB-fb | legal:en:legal-hard40 | eval | diagnostic | 1 | 40 | recall_at_64 | 88.638 |  |  |  | results/legal/HyDE-D6-short-twinB-fb/en/legal-hard40/2… |
| HyDE-E2-template-twinB-fb | legal:en:legal-hard40 | eval | diagnostic | 1 | 40 | recall_at_64 | 87.782 |  |  |  | results/legal/HyDE-E2-template-twinB-fb/en/legal-hard4… |
| HyDE-F1-xref-twinB-fb | legal:en:legal-hard40 | eval | diagnostic | 1 | 40 | recall_at_64 | 88.996 |  |  |  | results/legal/HyDE-F1-xref-twinB-fb/en/legal-hard40/20… |
| HyDE-G3-mmr-twinB-fb | legal:en:legal-hard40 | eval | diagnostic | 1 | 40 | recall_at_64 | 87.853 |  |  |  | results/legal/HyDE-G3-mmr-twinB-fb/en/legal-hard40/202… |
| reference | legal:en:confirm200 | eval | confirm | 1 | 200 | recall_at_64 | 34.415 |  |  |  | results/legal/reference/en/confirm200/20261101_163514/… |
| reference | legal:en:debug16 | eval | diagnostic | 1 | 16 | recall_at_64 | 27.822 |  |  |  | results/legal/reference/en/debug16/20261101_161622/met… |
| reference | legal:en:legal-hard40 | eval | diagnostic | 1 | 40 | recall_at_64 | 23.540 |  |  |  | results/legal/reference/en/legal-hard40/20261105_16293… |
| reference | legal:en:legal-route-miss9 | eval | diagnostic | 1 | 9 | recall_at_64 | 32.479 |  |  |  | results/legal/reference/en/legal-route-miss9/20261105_… |
| reference | legal:en:smoke4 | eval | dev_smoke | 1 | 4 | recall_at_64 | 35.681 |  |  |  | results/legal/reference/en/smoke4/20261031_234116/metr… |
| reference | legal:en:val80 | eval | screen | 2 | 80 | recall_at_64 | 33.532 |  |  |  | results/legal/reference/en/val80/20261105_161956/metri… |
| reference | legal:ru:confirm200 | eval | confirm | 1 | 98 | recall_at_64 | 46.235 |  |  |  | results/legal/reference/ru/confirm200/20261101_163519/… |
| reference | legal:ru:debug16 | eval | diagnostic | 1 | 8 | recall_at_64 | 17.910 |  |  |  | results/legal/reference/ru/debug16/20261101_161810/met… |
| reference | legal:ru:smoke4 | eval | dev_smoke | 1 | 2 | recall_at_64 | 50.000 |  |  |  | results/legal/reference/ru/smoke4/20261031_234120/metr… |
| reference | legal:ru:val80 | eval | screen | 1 | 39 | recall_at_64 | 48.012 |  |  |  | results/legal/reference/ru/val80/20261031_233532/metri… |
| v1b/C2-context | legal:en:debug16 | eval | diagnostic | 1 | 16 | recall_at_64 | 75.031 |  |  |  | results/legal/v1b/C2-context/en/debug16/20261102_00213… |
| v1b/C2-context | legal:en:smoke4 | eval | dev_smoke | 3 | 4 | recall_at_64 | 90.240 |  |  |  | results/legal/v1b/C2-context/en/smoke4/20261102_000847… |
| v1b/E3-decomp | legal:en:debug16 | eval | diagnostic | 1 | 16 | recall_at_64 | 73.028 |  |  |  | results/legal/v1b/E3-decomp/en/debug16/20261102_003404… |
| v1b/E3-decomp | legal:en:legal-hard40 | eval | diagnostic | 1 | 40 | recall_at_64 | 72.133 |  |  |  | results/legal/v1b/E3-decomp/en/legal-hard40/20261107_1… |
| v1b/E3-decomp | legal:en:smoke4 | eval | dev_smoke | 3 | 4 | recall_at_64 | 75.000 |  |  |  | results/legal/v1b/E3-decomp/en/smoke4/20261102_001201/… |
| v1b/E4-hyde | legal:en:confirm200 | eval | confirm | 1 | 200 | recall_at_64 | 89.546 |  |  |  | results/legal/v1b/E4-hyde/en/confirm200/20261102_10453… |
| v1b/E4-hyde | legal:en:debug16 | eval | diagnostic | 1 | 16 | recall_at_64 | 85.917 |  |  |  | results/legal/v1b/E4-hyde/en/debug16/20261102_003840/m… |
| v1b/E4-hyde | legal:en:legal-hard40 | eval | diagnostic | 1 | 40 | recall_at_64 | 92.196 |  |  |  | results/legal/v1b/E4-hyde/en/legal-hard40/20261106_154… |
| v1b/E4-hyde | legal:en:smoke4 | eval | dev_smoke | 3 | 4 | recall_at_64 | 75.000 |  |  |  | results/legal/v1b/E4-hyde/en/smoke4/20261102_001320/me… |
| v1b/E4-hyde | legal:en:val80 | eval | screen | 1 | 80 | recall_at_64 | 93.312 |  |  |  | results/legal/v1b/E4-hyde/en/val80/20261102_011214/met… |
| v1b/E4-hyde | legal:ru:val80 | eval | screen | 1 | 40 | recall_at_64 | 90.031 |  |  |  | results/legal/v1b/E4-hyde/ru/val80/20261102_015742/met… |
| v1b/F2-iter | legal:en:confirm200 | eval | confirm | 1 | 200 | recall_at_64 | 85.170 |  |  |  | results/legal/v1b/F2-iter/en/confirm200/20261102_12265… |
| v1b/F2-iter | legal:en:debug16 | eval | diagnostic | 1 | 16 | recall_at_64 | 78.262 |  |  |  | results/legal/v1b/F2-iter/en/debug16/20261102_004659/m… |
| v1b/F2-iter | legal:en:legal-hard40 | eval | diagnostic | 1 | 40 | recall_at_64 | 78.214 |  |  |  | results/legal/v1b/F2-iter/en/legal-hard40/20261107_152… |
| v1b/F2-iter | legal:en:smoke4 | eval | dev_smoke | 3 | 4 | recall_at_64 | 100.000 |  |  |  | results/legal/v1b/F2-iter/en/smoke4/20261102_001536/me… |
| v1b/F2-iter | legal:en:val80 | eval | screen | 1 | 80 | recall_at_64 | 87.537 |  |  |  | results/legal/v1b/F2-iter/en/val80/20261102_015342/met… |
| v1b/F2-iter | legal:ru:val80 | eval | screen | 1 | 40 | recall_at_64 | 94.410 |  |  |  | results/legal/v1b/F2-iter/ru/val80/20261102_020108/met… |
| v1b/H1-read | legal:en:debug16 | eval | diagnostic | 1 |  | recall_at_64 |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/legal/v1b/H1-read/en/debug16/20261102_004840/m… |
| v1b/H1-read | legal:en:legal-hard40-B1-2000 | eval | diagnostic | 1 |  | recall_at_64 |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/legal/v1b/H1-read/en/legal-hard40-B1-2000/2026… |
| v1b/H1-read | legal:en:legal-hard40-E4-hyde | eval | diagnostic | 1 |  | recall_at_64 |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/legal/v1b/H1-read/en/legal-hard40-E4-hyde/2026… |
| v1b/H1-read | legal:en:legal-hard40-base | eval | diagnostic | 1 |  | recall_at_64 |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/legal/v1b/H1-read/en/legal-hard40-base/2026110… |
| v1b/H1-read | legal:en:smoke4 | eval | dev_smoke | 3 |  | recall_at_64 |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/legal/v1b/H1-read/en/smoke4/20261102_001617/me… |
| A01 | lme:debug8 | fake | dev_debug | 2 | 8 | accuracy | 1.000 | vs A01 | Keep (caveats) | A03 CoN+JSON both live; +1/8 on truncated `a89d7624` —… | results/lme/A01/20261029_152449 |
| A01 | lme:debug8 | real | dev_debug | 2 | 8 | accuracy | 0.625 | vs A01 | Keep (caveats) | A03 CoN+JSON both live; +1/8 on truncated `a89d7624` —… | results/lme/A01/20261029_160137 |
| A01 | lme:lme-hard30 | real | screen | 1 | 30 | accuracy | 0.467 |  |  |  | results/lme/A01/20261107_105746 |
| A02 | lme:debug8 | fake | dev_debug | 3 | 8 | accuracy | 1.000 | — | Note | A02=0.625 in G1-v2 is **oracle** setting, not S; do no… | results/lme/A02/20261029_152450 |
| A02 | lme:debug8 | real | dev_debug | 3 | 8 | accuracy | 0.625 | — | Note | A02=0.625 in G1-v2 is **oracle** setting, not S; do no… | results/lme/A02/20261029_160450 |
| A02 | lme:lme-hard30 | real | screen | 1 | 30 | accuracy | 0.600 |  |  |  | results/lme/A02/20261107_110429 |
| A03 | lme:debug8 | fake | dev_debug | 3 | 1 | accuracy | 1.000 | vs A01 | Keep (caveats) | CoN+JSON attributable; truncated flip on `a89d7624` | results/lme/A03/20261030_101058 |
| A03 | lme:debug8 | real | dev_debug | 4 | 8 | accuracy | 0.750 | vs A01 | Keep (caveats) | CoN+JSON attributable; truncated flip on `a89d7624` | results/lme/A03/20261030_101354 |
| A03 | lme:lme-hard30 | real | screen | 1 | 30 | accuracy | 0.533 |  |  |  | results/lme/A03/20261107_110717 |
| A04 | lme:debug8 | fake | dev_debug | 2 | 8 | accuracy | 1.000 | vs A01 | Keep (caveats) | A03 CoN+JSON both live; +1/8 on truncated `a89d7624` —… | results/lme/A04/20261029_152456 |
| A04 | lme:debug8 | real | dev_debug | 2 | 8 | accuracy | 0.125 | vs A01 | Keep (caveats) | A03 CoN+JSON both live; +1/8 on truncated `a89d7624` —… | results/lme/A04/20261029_160056 |
| A04 | lme:lme-hard30 | real | screen | 1 | 30 | accuracy | 0.033 |  |  |  | results/lme/A04/20261107_111405 |
| A05 | lme:debug8 | fake | dev_debug | 3 | 8 | accuracy | 1.000 |  |  |  | results/lme/A05/20261030_211809 |
| A05 | lme:debug8 | proxy | dev_debug | 1 | 8 | accuracy | 0.875 |  |  |  | results/lme/A05/20261030_211838 |
| A05 | lme:debug8 | real | dev_debug | 2 | 8 | accuracy | 0.625 |  |  |  | results/lme/A05/20261029_160526 |
| A05 | lme:m_debug8 | fake | dev_debug | 1 | 8 | accuracy | 1.000 |  |  |  | results/lme/A05__m_debug8/20261122_001203 |
| A05 | lme:m_debug8 | real | dev_debug | 1 | 8 | accuracy | 0.625 |  |  |  | results/lme/A05__m_debug8/20261122_001511 |
| A05 | lme:m_smoke3 | fake | dev_smoke | 1 | 3 | accuracy | 1.000 |  |  |  | results/lme/A05__m_smoke3/20261122_001159 |
| A05 | lme:m_smoke3 | real | dev_smoke | 1 | 3 | accuracy | 0.667 |  |  |  | results/lme/A05__m_smoke3/20261122_001429 |
| A05 | lme:m_union61 | fake | m_eval | 1 | 61 | accuracy | 1.000 |  |  |  | results/lme/A05__m_union61/20261122_010218 |
| A05 | lme:m_union61 | real | m_eval | 1 | 61 | accuracy | 0.574 |  |  |  | results/lme/A05__m_union61/20261122_014329 |
| A06 | lme:debug8 | fake | dev_debug | 3 | 8 | accuracy | 1.000 |  |  | proxies=["dense=hash256"] | results/lme/A06/20261030_211814 |
| A06 | lme:debug8 | proxy | dev_debug | 1 | 8 | accuracy | 0.500 |  |  | proxies=["dense=hash256"] | results/lme/A06/20261030_211843 |
| A06 | lme:debug8 | real | dev_debug | 2 | 8 | accuracy | 0.500 |  |  | proxies=["dense=hash256"] | results/lme/A06/20261029_160559 |
| A07 | lme:debug8 | fake | dev_debug | 3 | 8 | accuracy | 1.000 | vs A07 | Keep (caveats) | A38 CoT prompt null; A39 verbal conf live; A40 SC dive… | results/lme/A07/20261030_211818 |
| A07 | lme:debug8 | proxy | dev_debug | 1 | 8 | accuracy | 0.750 | vs A07 | Keep (caveats) | A38 CoT prompt null; A39 verbal conf live; A40 SC dive… | results/lme/A07/20261030_211847 |
| A07 | lme:debug8 | real | dev_debug | 2 | 8 | accuracy | 0.625 | vs A07 | Keep (caveats) | A38 CoT prompt null; A39 verbal conf live; A40 SC dive… | results/lme/A07/20261029_160637 |
| A08 | lme:debug8 | fake | dev_debug | 3 | 8 | accuracy | 1.000 |  |  | proxies=["dense=hash256", "rerank=overlap"] | results/lme/A08/20261030_211822 |
| A08 | lme:debug8 | proxy | dev_debug | 1 | 8 | accuracy | 0.750 |  |  | proxies=["dense=hash256", "rerank=overlap"] | results/lme/A08/20261030_211852 |
| A08 | lme:debug8 | real | dev_debug | 2 | 8 | accuracy | 0.625 |  |  | proxies=["dense=hash256", "rerank=overlap"] | results/lme/A08/20261029_160805 |
| A09 | lme:debug8 | fake | dev_debug | 2 | 8 | accuracy | 1.000 |  |  | proxies=["dense=hash256"] | results/lme/A09/20261029_152515 |
| A09 | lme:debug8 | real | dev_debug | 2 | 8 | accuracy | 0.750 |  |  | proxies=["dense=hash256"] | results/lme/A09/20261029_160841 |
| A10 | lme:debug8 | fake | dev_debug | 2 | 8 | accuracy | 1.000 |  |  | proxies=["dense=hash256"] | results/lme/A10/20261029_152518 |
| A10 | lme:debug8 | real | dev_debug | 2 | 8 | accuracy | 0.625 |  |  | proxies=["dense=hash256"] | results/lme/A10/20261029_160934 |
| A11 | lme:debug8 | fake | dev_debug | 2 | 8 | accuracy | 1.000 |  |  | proxies=["dense=hash256"] | results/lme/A11/20261029_152523 |
| A11 | lme:debug8 | real | dev_debug | 2 | 8 | accuracy | 0.625 |  |  | proxies=["dense=hash256"] | results/lme/A11/20261029_161017 |
| A12 | lme:debug8 | fake | dev_debug | 2 | 8 | accuracy | 1.000 |  |  | proxies=["dense=hash256"] | results/lme/A12/20261029_152527 |
| A12 | lme:debug8 | real | dev_debug | 2 | 8 | accuracy | 0.375 |  |  | proxies=["dense=hash256"] | results/lme/A12/20261029_161057 |
| A13 | lme:debug8 | fake | dev_debug | 3 | 1 | accuracy | 1.000 |  |  | proxies=["dense=hash256"] | results/lme/A13/20261030_133811 |
| A13 | lme:debug8 | real | dev_debug | 4 | 1 | accuracy | 0.000 |  |  | proxies=["dense=hash256"] | results/lme/A13/20261030_134013 |
| A14 | lme:debug8 | fake | dev_debug | 3 | 1 | accuracy | 1.000 |  |  | proxies=["dense=hash256"] | results/lme/A14/20261030_133814 |
| A14 | lme:debug8 | real | dev_debug | 4 | 1 | accuracy | 1.000 |  |  | proxies=["dense=hash256"] | results/lme/A14/20261030_134239 |
| A15 | lme:debug8 | fake | dev_debug | 3 | 1 | accuracy | 1.000 |  |  | proxies=["dense=hash256"] | results/lme/A15/20261030_133818 |
| A15 | lme:debug8 | real | dev_debug | 6 | 1 | accuracy | 1.000 |  |  | proxies=["dense=hash256"] | results/lme/A15/20261030_134246 |
| A16 | lme:debug8 | fake | dev_debug | 3 | 1 | accuracy | 1.000 |  |  | proxies=["dense=hash256"] | results/lme/A16/20261030_133821 |
| A16 | lme:debug8 | real | dev_debug | 4 | 1 | accuracy | 1.000 |  |  | proxies=["dense=hash256"] | results/lme/A16/20261030_134251 |
| A17 | lme:debug8 | fake | dev_debug | 2 | 8 | accuracy | 1.000 |  |  | proxies=["dense=hash256"] | results/lme/A17/20261029_152543 |
| A17 | lme:debug8 | real | dev_debug | 2 | 8 | accuracy | 0.625 |  |  | proxies=["dense=hash256"] | results/lme/A17/20261029_161158 |
| A18 | lme:debug8 | fake | dev_debug | 2 | 8 | accuracy | 1.000 |  |  | proxies=["dense=hash256"] | results/lme/A18/20261029_152547 |
| A18 | lme:debug8 | real | dev_debug | 8 | 1 | accuracy | 0.000 |  |  | proxies=["dense=hash256"] | results/lme/A18/20261030_163623 |
| A18-pre | lme:m_smoke1 | fake | dev_smoke | 1 | 1 | accuracy | 1.000 |  |  |  | results/lme/A18-pre__m_smoke1/20261121_173537 |
| A18-pre | lme:m_smoke1 | real | dev_smoke | 1 | 1 | accuracy | 1.000 |  |  |  | results/lme/A18-pre__m_smoke1/20261121_193556 |
| A19 | lme:debug8 | fake | dev_debug | 2 | 8 | accuracy | 1.000 |  |  | proxies=["dense=hash256"] | results/lme/A19/20261029_152550 |
| A19 | lme:debug8 | real | dev_debug | 6 | 1 | accuracy | 0.000 |  |  | proxies=["dense=hash256"] | results/lme/A19/20261030_164240 |
| A20 | lme:debug8 | fake | dev_debug | 3 | 1 | accuracy | 1.000 |  |  | proxies=["dense=hash256"] | results/lme/A20/20261030_133824 |
| A20 | lme:debug8 | real | dev_debug | 4 | 1 | accuracy | 1.000 |  |  | proxies=["dense=hash256"] | results/lme/A20/20261030_134259 |
| A21 | lme:debug8 | fake | dev_debug | 2 | 8 | accuracy | 1.000 |  |  | proxies=["dense=hash256"] | results/lme/A21/20261029_152557 |
| A21 | lme:debug8 | real | dev_debug | 4 | 1 | accuracy | 1.000 |  |  | proxies=["dense=hash256"] | results/lme/A21/20261030_154406 |
| A22 | lme:debug8 | fake | dev_debug | 3 | 8 | accuracy | 1.000 | vs stand-ins | Screen only | Not accuracy; phase-1 audit pending before human stop | results/lme/A22/20261030_211948 |
| A22 | lme:debug8 | proxy | dev_debug | 1 | 8 | accuracy | 0.375 | vs stand-ins | Screen only | Not accuracy; phase-1 audit pending before human stop | results/lme/A22/20261030_211953 |
| A22 | lme:debug8 | real | dev_debug | 6 | 1 | accuracy | 0.000 | vs stand-ins | Screen only | Not accuracy; phase-1 audit pending before human stop … | results/lme/A22/20261030_154419 |
| A22 | lme:m_smoke1 | fake | dev_smoke | 1 | 1 | accuracy | 1.000 |  |  |  | results/lme/A22__m_smoke1/20261121_173537 |
| A23 | lme:debug8 | fake | dev_debug | 2 | 8 | accuracy | 1.000 |  |  | proxies=["graph=no-walk"] | results/lme/A23/20261029_152603 |
| A23 | lme:debug8 | real | dev_debug | 4 | 1 | accuracy | 1.000 |  |  | proxies=["graph=no-walk"] | results/lme/A23/20261030_154425 |
| A24 | lme:debug8 | fake | dev_debug | 5 | 1 | accuracy | 1.000 |  |  | proxies=["dense=hash256"] | results/lme/A24/20261030_133828 |
| A24 | lme:debug8 | real | dev_debug | 2 | 1 | accuracy | 1.000 |  |  | proxies=["dense=hash256"] | results/lme/A24/20261030_134306 |
| A25 | lme:debug8 | fake | dev_debug | 2 | 8 | accuracy | 1.000 | — | Keep (caveats) | Supersedes NOT TRUSTWORTHY on s02-G3-units for PROXY l… | results/lme/A25/20261029_152610 |
| A25 | lme:debug8 | real | dev_debug | 2 | 8 | accuracy | 0.625 | — | Keep (caveats) | Supersedes NOT TRUSTWORTHY on s02-G3-units for PROXY l… | results/lme/A25/20261029_161249 |
| A26 | lme:debug8 | fake | dev_debug | 2 | 8 | accuracy | 1.000 | — | Done | A43 needed `batch: true` | results/lme/A26/20261029_152614 |
| A26 | lme:debug8 | real | dev_debug | 4 | 1 | accuracy | 1.000 | — | Done | A43 needed `batch: true` | results/lme/A26/20261030_154433 |
| A27 | lme:debug8 | fake | dev_debug | 2 | 8 | accuracy | 1.000 | vs A07 | Keep (caveats) | A28 ≠A07 on 2/8; A27 answers≡A07 retrieval≠; A29 hyde_… | results/lme/A27/20261029_152617 |
| A27 | lme:debug8 | real | dev_debug | 2 | 8 | accuracy | 0.625 | vs A07 | Keep (caveats) | A28 ≠A07 on 2/8; A27 answers≡A07 retrieval≠; A29 hyde_… | results/lme/A27/20261029_161337 |
| A28 | lme:debug8 | fake | dev_debug | 2 | 8 | accuracy | 1.000 | vs A07 | Keep (caveats) | empty `370a8ff4`; moved `26bdc477`; no TR lift claim; … | results/lme/A28/20261029_152620 |
| A28 | lme:debug8 | real | dev_debug | 9 | 8 | accuracy | 0.625 | vs A07 | Keep (caveats) | empty `370a8ff4`; moved `26bdc477`; no TR lift claim; … | results/lme/A28/20261030_101258 |
| A29 | lme:debug8 | fake | dev_debug | 2 | 8 | accuracy | 1.000 | vs A07 | Keep (caveats) | A28 ≠A07 on 2/8; A27 answers≡A07 retrieval≠; A29 hyde_… | results/lme/A29/20261029_152624 |
| A29 | lme:debug8 | real | dev_debug | 2 | 8 | accuracy | 0.750 | vs A07 | Keep (caveats) | A28 ≠A07 on 2/8; A27 answers≡A07 retrieval≠; A29 hyde_… | results/lme/A29/20261029_161609 |
| A30 | lme:debug8 | fake | dev_debug | 2 | 8 | accuracy | 1.000 |  |  | proxies=["dense=hash256"] | results/lme/A30/20261029_152628 |
| A30 | lme:debug8 | real | dev_debug | 2 | 8 | accuracy | 0.750 |  |  | proxies=["dense=hash256"] | results/lme/A30/20261029_161720 |
| A30 | lme:m_debug8 | fake | dev_debug | 1 | 8 | accuracy | 1.000 |  |  |  | results/lme/A30__m_debug8/20261122_004914 |
| A30 | lme:m_debug8 | real | dev_debug | 1 | 8 | accuracy | 0.625 |  |  |  | results/lme/A30__m_debug8/20261122_010028 |
| A30 | lme:m_smoke3 | fake | dev_smoke | 1 | 3 | accuracy | 1.000 |  |  |  | results/lme/A30__m_smoke3/20261122_004912 |
| A30 | lme:m_smoke3 | real | dev_smoke | 1 | 3 | accuracy | 0.667 |  |  |  | results/lme/A30__m_smoke3/20261122_005946 |
| A30 | lme:m_union61 | fake | m_eval | 1 | 61 | accuracy | 1.000 |  |  |  | results/lme/A30__m_union61/20261122_020521 |
| A30 | lme:m_union61 | real | m_eval | 1 | 61 | accuracy | 0.492 |  |  |  | results/lme/A30__m_union61/20261122_022725 |
| A30 | lme:val40 | real | screen | 2 | 40 | accuracy | 0.775 | +0.050 vs PROXY; 0 vs A72 | Keep (caveats) | proxies=[]; net vs A72: help gpt4_9a159967 (United), h… | results/lme/A30/20261101_203129 |
| A31 | lme:debug8 | fake | dev_debug | 2 | 8 | accuracy | 1.000 | vs A07 | Keep (caveats) | A28 ≠A07 on 2/8; A27 answers≡A07 retrieval≠; A29 hyde_… | results/lme/A31/20261029_152631 |
| A31 | lme:debug8 | real | dev_debug | 2 | 8 | accuracy | 0.750 | vs A07 | Keep (caveats) | A28 ≠A07 on 2/8; A27 answers≡A07 retrieval≠; A29 hyde_… | results/lme/A31/20261029_161830 |
| A32 | lme:debug8 | fake | dev_debug | 2 | 8 | accuracy | 1.000 | vs A07 | Keep (caveats) | A35 JSON live null answers; A33=k10+position compound;… | results/lme/A32/20261029_152635 |
| A32 | lme:debug8 | real | dev_debug | 2 | 8 | accuracy | 0.625 | vs A07 | Keep (caveats) | A35 JSON live null answers; A33=k10+position compound;… | results/lme/A32/20261029_161959 |
| A33 | lme:debug8 | fake | dev_debug | 2 | 8 | accuracy | 1.000 | vs A07 | Keep (caveats) | A35 JSON live null answers; A33=k10+position compound;… | results/lme/A33/20261029_152639 |
| A33 | lme:debug8 | real | dev_debug | 2 | 8 | accuracy | 0.750 | vs A07 | Keep (caveats) | A35 JSON live null answers; A33=k10+position compound;… | results/lme/A33/20261029_162110 |
| A34 | lme:debug8 | fake | dev_debug | 2 | 8 | accuracy | 1.000 | vs A07 | Keep (caveats) | A35 JSON live null answers; A33=k10+position compound;… | results/lme/A34/20261029_152642 |
| A34 | lme:debug8 | real | dev_debug | 3 | 8 | accuracy | 0.500 | vs A07 | Keep (caveats) | A35 JSON live null answers; A33=k10+position compound;… | results/lme/A34/20261030_103617 |
| A35 | lme:debug8 | fake | dev_debug | 2 | 8 | accuracy | 1.000 |  |  | proxies=["dense=hash256"] | results/lme/A35/20261029_152646 |
| A35 | lme:debug8 | real | dev_debug | 3 | 8 | accuracy | 0.625 |  |  | proxies=["dense=hash256"] | results/lme/A35/20261030_103723 |
| A36 | lme:debug8 | fake | dev_debug | 2 | 8 | accuracy | 1.000 |  |  | proxies=["dense=hash256"] | results/lme/A36/20261029_152649 |
| A36 | lme:debug8 | real | dev_debug | 3 | 8 | accuracy | 0.625 |  |  | proxies=["dense=hash256"] | results/lme/A36/20261030_103748 |
| A37 | lme:debug8 | fake | dev_debug | 2 | 8 | accuracy | 1.000 | vs A07 | Keep (caveats) | A35 JSON live null answers; A33=k10+position compound;… | results/lme/A37/20261029_152653 |
| A37 | lme:debug8 | real | dev_debug | 4 | 8 | accuracy | 0.625 | vs A07 | Keep (caveats) | A35 JSON live null answers; A33=k10+position compound;… | results/lme/A37/20261030_103839 |
| A38 | lme:debug8 | fake | dev_debug | 2 | 8 | accuracy | 1.000 | vs A07 | Keep (caveats) | A38 CoT prompt null; A39 verbal conf live; A40 SC dive… | results/lme/A38/20261029_152657 |
| A38 | lme:debug8 | real | dev_debug | 3 | 8 | accuracy | 0.625 | vs A07 | Keep (caveats) | A38 CoT prompt null; A39 verbal conf live; A40 SC dive… | results/lme/A38/20261030_120641 |
| A38 | lme:lme-hard30 | real | screen | 1 | 30 | accuracy | 0.367 |  |  |  | results/lme/A38/20261105_154246 |
| A38 | lme:smoke3 | fake | dev_smoke | 2 | 3 | accuracy | 1.000 |  |  |  | results/lme/A38/20261105_152317 |
| A39 | lme:debug8 | fake | dev_debug | 2 | 8 | accuracy | 1.000 |  |  | proxies=["dense=hash256"] | results/lme/A39/20261029_152700 |
| A39 | lme:debug8 | real | dev_debug | 3 | 8 | accuracy | 0.625 |  |  | proxies=["dense=hash256"] | results/lme/A39/20261030_120742 |
| A40 | lme:debug8 | fake | dev_debug | 2 | 8 | accuracy | 1.000 |  |  | proxies=["dense=hash256"] | results/lme/A40/20261029_152704 |
| A40 | lme:debug8 | real | dev_debug | 5 | 8 | accuracy | 0.625 |  |  | proxies=["dense=hash256"] | results/lme/A40/20261030_120835 |
| A41 | lme:debug8 | fake | dev_debug | 2 | 8 | accuracy | 1.000 | vs A07 | Keep (caveats) | A38 CoT prompt null; A39 verbal conf live; A40 SC dive… | results/lme/A41/20261029_152707 |
| A41 | lme:debug8 | real | dev_debug | 4 | 8 | accuracy | 0.625 | vs A07 | Keep (caveats) | A38 CoT prompt null; A39 verbal conf live; A40 SC dive… | results/lme/A41/20261030_120937 |
| A41 | lme:lme-hard30 | real | screen | 1 | 30 | accuracy | 0.333 |  |  |  | results/lme/A41/20261105_154631 |
| A41 | lme:smoke3 | fake | dev_smoke | 2 | 3 | accuracy | 1.000 |  |  |  | results/lme/A41/20261105_152320 |
| A42 | lme:debug8 | fake | dev_debug | 2 | 8 | accuracy | 1.000 |  |  | proxies=["dense=hash256", "rerank=overlap"] | results/lme/_orphan/A42/20261029_152711 |
| A42 | lme:debug8 | real | dev_debug | 2 | 1 | accuracy | 1.000 |  |  | proxies=["dense=hash256", "rerank=overlap"] | results/lme/A42/20261030_154800 |
| A43 | lme:debug8 | fake | dev_debug | 2 | 8 | accuracy | 1.000 | — | Done | A43 needed `batch: true` \| proxies=["dense=hash256", … | results/lme/A43/20261029_152715 |
| A43 | lme:debug8 | real | dev_debug | 7 | 1 | accuracy | 1.000 | — | Done | A43 needed `batch: true` \| proxies=["dense=hash256", … | results/lme/A43/20261030_164305 |
| A44 | lme:debug8 | fake | dev_debug | 2 | 8 | accuracy | 1.000 | — | Done | A43 needed `batch: true` \| proxies=["dense=hash256", … | results/lme/A44/20261029_152718 |
| A44 | lme:debug8 | real | dev_debug | 6 | 1 | accuracy | 1.000 | — | Done | A43 needed `batch: true` \| proxies=["dense=hash256", … | results/lme/A44/20261030_164318 |
| A45 | lme:debug8 | fake | dev_debug | 2 | 8 | accuracy | 1.000 |  |  | proxies=["dense=hash256", "rerank=overlap"] | results/lme/A45/20261029_152721 |
| A45 | lme:debug8 | real | dev_debug | 2 | 1 | accuracy | 1.000 |  |  | proxies=["dense=hash256", "rerank=overlap"] | results/lme/A45/20261030_155106 |
| A46 | lme:debug8 | fake | dev_debug | 2 | 8 | accuracy | 1.000 | vs closed book | Promising / mixed | n=8 smoke only \| proxies=["graph=no-walk"] | results/lme/A46/20261029_152725 |
| A46 | lme:debug8 | real | dev_debug | 2 | 1 | accuracy | 0.000 | vs closed book | Promising / mixed | n=8 smoke only \| proxies=["graph=no-walk"] | results/lme/A46/20261030_155117 |
| A47 | lme:debug8 | fake | dev_debug | 2 | 8 | accuracy | 1.000 | 0 vs each other | Screen only (WITH CAVEATS) | No ranking; EVREC cannot falsify D4 answers; A62 TR tr… | results/lme/A47/20261030_211728 |
| A47 | lme:debug8 | proxy | dev_debug | 3 | 8 | accuracy |  | 0 vs each other | Screen only (WITH CAVEATS) | No ranking; EVREC cannot falsify D4 answers; A62 TR tr… | results/lme/A47/20261030_213303 |
| A47 | lme:debug8 | real | dev_debug | 7 | 8 | accuracy | 0.750 | 0 vs each other | Screen only (WITH CAVEATS) | No ranking; EVREC cannot falsify D4 answers; A62 TR tr… | results/lme/A47/20261030_231155 |
| A47 | lme:lme-hard30 | real | screen | 1 | 30 | accuracy | 0.400 |  |  |  | results/lme/A47/20261106_102151 |
| A47 | lme:m_debug8 | fake | dev_debug | 1 | 8 | accuracy | 1.000 |  |  |  | results/lme/A47__m_debug8/20261122_001212 |
| A47 | lme:m_debug8 | real | dev_debug | 1 | 8 | accuracy | 0.625 |  |  |  | results/lme/A47__m_debug8/20261122_001734 |
| A47 | lme:m_smoke3 | fake | dev_smoke | 1 | 3 | accuracy | 1.000 |  |  |  | results/lme/A47__m_smoke3/20261122_001211 |
| A47 | lme:m_smoke3 | real | dev_smoke | 1 | 3 | accuracy | 0.667 |  |  |  | results/lme/A47__m_smoke3/20261122_001659 |
| A47 | lme:m_union61 | fake | m_eval | 1 | 61 | accuracy | 1.000 |  |  |  | results/lme/A47__m_union61/20261122_010334 |
| A47 | lme:m_union61 | real | m_eval | 1 | 61 | accuracy | 0.574 |  |  |  | results/lme/A47__m_union61/20261122_014924 |
| A47 | lme:smoke3 | fake | dev_smoke | 1 | 3 | accuracy | 1.000 |  |  |  | results/lme/A47/20261105_152328 |
| A47 | lme:val40 | real | screen | 1 | 40 | accuracy | 0.750 | vs A72 | Keep (caveats) | TRUSTWORTHY WITH CAVEATS; A30 PROXY dense=hash256 (not… | results/lme/A47/20261101_163701 |
| A48 | lme:debug8 | fake | dev_debug | 1 | 8 | accuracy | 1.000 | vs stand-ins | Screen only | Not accuracy; phase-1 audit pending before human stop | results/lme/A48/20261030_211737 |
| A48 | lme:debug8 | proxy | dev_debug | 1 | 8 | accuracy | 0.875 | vs stand-ins | Screen only | Not accuracy; phase-1 audit pending before human stop | results/lme/A48/20261030_211903 |
| A48 | lme:debug8 | real | dev_debug | 2 | 8 | accuracy | 0.625 | vs stand-ins | Screen only | Not accuracy; phase-1 audit pending before human stop | results/lme/A48/20261101_103258 |
| A48 | lme:lme-hard30 | real | screen | 1 | 30 | accuracy | 0.400 |  |  |  | results/lme/A48/20261107_111629 |
| A48 | lme:m_debug8 | fake | dev_debug | 1 | 8 | accuracy | 1.000 |  |  |  | results/lme/A48__m_debug8/20261122_001904 |
| A48 | lme:m_debug8 | real | dev_debug | 1 | 8 | accuracy | 0.500 |  |  |  | results/lme/A48__m_debug8/20261122_005143 |
| A48 | lme:m_smoke3 | fake | dev_smoke | 1 | 3 | accuracy | 1.000 |  |  |  | results/lme/A48__m_smoke3/20261122_001854 |
| A48 | lme:m_smoke3 | real | dev_smoke | 1 | 3 | accuracy | 0.333 |  |  |  | results/lme/A48__m_smoke3/20261122_005116 |
| A48 | lme:m_union61 | fake | m_eval | 1 | 61 | accuracy | 1.000 |  |  |  | results/lme/A48__m_union61/20261122_010412 |
| A48 | lme:m_union61 | real | m_eval | 1 | 61 | accuracy | 0.557 |  |  |  | results/lme/A48__m_union61/20261122_015530 |
| A49 | lme:debug8 | fake | dev_debug | 1 | 8 | accuracy | 1.000 |  |  |  | results/lme/A49/20261030_211758 |
| A49 | lme:debug8 | proxy | dev_debug | 1 | 8 | accuracy | 0.875 |  |  |  | results/lme/A49/20261030_211923 |
| A49 | lme:debug8 | real | dev_debug | 2 | 8 | accuracy | 0.625 |  |  |  | results/lme/A49/20261101_103354 |
| A50 | lme:debug8 | fake | dev_debug | 1 | 8 | accuracy | 1.000 | vs A72 36/61 | Keep (caveats); pre dead this window | day spend 710; trajectory pending | results/lme/A50/20261030_211802 |
| A50 | lme:debug8 | proxy | dev_debug | 1 | 8 | accuracy | 0.875 | vs A72 36/61 | Keep (caveats); pre dead this window | day spend 710; trajectory pending | results/lme/A50/20261030_211926 |
| A50 | lme:debug8 | real | dev_debug | 2 | 8 | accuracy | 0.625 | vs A72 36/61 | Keep (caveats); pre dead this window | day spend 710; trajectory pending | results/lme/A50/20261101_103516 |
| A50 | lme:lme-hard30 | real | screen | 1 | 30 | accuracy | 0.433 |  |  |  | results/lme/A50/20261107_111944 |
| A50 | lme:m_debug8 | fake | dev_debug | 1 | 8 | accuracy | 1.000 | vs A72 36/61 | Keep (caveats); pre dead this window | day spend 710; trajectory pending | results/lme/A50__m_debug8/20261122_043110 |
| A50 | lme:m_debug8 | real | dev_debug | 1 | 8 | accuracy | 0.625 | vs A72 36/61 | Keep (caveats); pre dead this window | day spend 710; trajectory pending | results/lme/A50__m_debug8/20261123_031422 |
| A50 | lme:m_smoke3 | fake | dev_smoke | 1 | 3 | accuracy | 1.000 |  |  |  | results/lme/A50__m_smoke3/20261122_043108 |
| A50 | lme:m_smoke3 | real | dev_smoke | 1 | 3 | accuracy | 0.667 |  |  |  | results/lme/A50__m_smoke3/20261123_031310 |
| A50 | lme:m_union61 | fake | m_eval | 1 | 61 | accuracy | 1.000 | vs A72 36/61 | Keep (caveats); pre dead this window | day spend 710; trajectory pending | results/lme/A50__m_union61/20261122_043141 |
| A50 | lme:m_union61 | real | m_eval | 1 | 61 | accuracy | 0.508 | vs A72 36/61 | Keep (caveats); pre dead this window | day spend 710; trajectory pending | results/lme/A50__m_union61/20261123_031538 |
| A51 | lme:debug8 | fake | dev_debug | 1 | 8 | accuracy | 1.000 | vs stand-ins | Screen only | Not accuracy; phase-1 audit pending before human stop | results/lme/A51/20261030_211806 |
| A51 | lme:debug8 | proxy | dev_debug | 1 | 8 | accuracy | 0.875 | vs stand-ins | Screen only | Not accuracy; phase-1 audit pending before human stop | results/lme/A51/20261030_211930 |
| A51 | lme:debug8 | real | dev_debug | 2 | 8 | accuracy | 0.625 | vs stand-ins | Screen only | Not accuracy; phase-1 audit pending before human stop | results/lme/A51/20261101_103913 |
| A52 | lme:debug8 | fake | dev_debug | 1 | 8 | accuracy | 1.000 |  |  |  | results/lme/A52/20261030_213239 |
| A52 | lme:debug8 | proxy | dev_debug | 1 | 8 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/A52/20261030_213255 |
| A52 | lme:debug8 | real | dev_debug | 2 | 8 | accuracy | 0.625 |  |  |  | results/lme/A52/20261101_104033 |
| A53 | lme:debug8 | fake | dev_debug | 1 | 8 | accuracy | 1.000 |  |  |  | results/lme/A53/20261031_102319 |
| A53 | lme:debug8 | proxy | dev_debug | 1 | 8 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/A53/20261031_102630 |
| A53 | lme:debug8 | real | dev_debug | 2 | 8 | accuracy | 0.625 |  |  |  | results/lme/A53/20261101_104607 |
| A54 | lme:debug8 | fake | dev_debug | 1 | 8 | accuracy | 1.000 |  |  |  | results/lme/A54/20261031_102322 |
| A54 | lme:debug8 | proxy | dev_debug | 1 | 8 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/A54/20261031_102634 |
| A54 | lme:debug8 | real | dev_debug | 2 | 8 | accuracy | 0.625 |  |  |  | results/lme/A54/20261101_104136 |
| A56 | lme:debug8 | fake | dev_debug | 1 | 8 | accuracy | 1.000 |  |  |  | results/lme/A56/20261031_102326 |
| A56 | lme:debug8 | proxy | dev_debug | 1 | 8 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/A56/20261031_102637 |
| A56 | lme:debug8 | real | dev_debug | 2 | 8 | accuracy | 0.625 |  |  |  | results/lme/A56/20261101_104331 |
| A59 | lme:d12_smoke3 | fake | dev_smoke | 1 | 1 | accuracy | 1.000 | 0 vs clean | Keep (caveats) | TRUSTWORTHY WITH CAVEATS; A72 Gemma 26b; A59 lightning… | results/lme/A59__d12_smoke3/20261031_161735 |
| A59 | lme:d12_smoke3 | real | dev_smoke | 1 | 1 | accuracy | 1.000 | 0 vs clean | Keep (caveats) | TRUSTWORTHY WITH CAVEATS; A72 Gemma 26b; A59 lightning… | results/lme/A59__d12_smoke3/20261031_172224 |
| A59 | lme:debug8 | fake | dev_debug | 2 | 8 | accuracy | 1.000 | vs A72 36/61 | Keep (caveats); pre dead this window | day spend 710; trajectory pending | results/lme/A59/20261031_102619 |
| A59 | lme:debug8 | proxy | dev_debug | 3 | 8 | accuracy |  | vs A72 36/61 | Keep (caveats); pre dead this window | day spend 710; trajectory pending \| primary metric un… | results/lme/A59/20261031_102644 |
| A59 | lme:debug8 | real | dev_debug | 6 | 1 | accuracy | 1.000 | vs A72 36/61 | Keep (caveats); pre dead this window | day spend 710; trajectory pending | results/lme/A59/20261031_103547 |
| A59 | lme:distractors_smoke3 | fake | dev_smoke | 1 | 1 | accuracy | 1.000 |  |  |  | results/lme/A59__distractors_smoke3/20261031_135904 |
| A59 | lme:distractors_smoke3 | real | dev_smoke | 1 | 1 | accuracy | 1.000 |  |  |  | results/lme/A59__distractors_smoke3/20261031_135904_b |
| A59 | lme:lme-hard30 | real | screen | 1 | 30 | accuracy | 0.567 |  |  |  | results/lme/A59/20261106_103913 |
| A59 | lme:m_smoke1 | fake | dev_smoke | 1 | 1 | accuracy | 1.000 |  |  |  | results/lme/A59__m_smoke1/20261121_173237 |
| A59 | lme:m_smoke1 | real | dev_smoke | 2 | 0 | accuracy | 0.000 |  |  |  | results/lme/A59__m_smoke1/20261121_190752 |
| A59 | lme:noise_smoke3 | fake | dev_smoke | 1 | 1 | accuracy | 1.000 | 0 vs clean | Keep (caveats) | TRUSTWORTHY WITH CAVEATS; A59 write-cache batch miss D5 | results/lme/A59__noise_smoke3/20261031_124404 |
| A59 | lme:noise_smoke3 | real | dev_smoke | 1 | 1 | accuracy | 1.000 | 0 vs clean | Keep (caveats) | TRUSTWORTHY WITH CAVEATS; A59 write-cache batch miss D5 | results/lme/A59__noise_smoke3/20261031_124504 |
| A59 | lme:noise_smoke3 | replay | dev_smoke | 1 | 0 | accuracy | 0.000 | 0 vs clean | Keep (caveats) | TRUSTWORTHY WITH CAVEATS; A59 write-cache batch miss D5 | results/lme/A59__noise_smoke3/20261031_125308 |
| A59 | lme:smoke3 | fake | dev_smoke | 3 | 3 | accuracy | 1.000 | 0 vs clean | Keep (caveats) | TRUSTWORTHY WITH CAVEATS; A72 Gemma 26b; A59 lightning… | results/lme/A59/20261105_152335 |
| A59 | lme:smoke3 | real | dev_smoke | 1 | 1 | accuracy | 1.000 | 0 vs clean | Keep (caveats) | TRUSTWORTHY WITH CAVEATS; A72 Gemma 26b; A59 lightning… | results/lme/A59__clean_smoke3/20261031_135218_b |
| A59-pre | lme:m_debug8 | fake | dev_debug | 1 | 8 | accuracy | 1.000 | vs A72 36/61 | Keep (caveats); pre dead this window | day spend 710; trajectory pending | results/lme/A59-pre__m_debug8/20261122_043133 |
| A59-pre | lme:m_debug8 | real | dev_debug | 1 | 8 | accuracy | 0.625 | vs A72 36/61 | Keep (caveats); pre dead this window | day spend 710; trajectory pending | results/lme/A59-pre__m_debug8/20261123_013357 |
| A59-pre | lme:m_smoke1 | fake | dev_smoke | 1 | 1 | accuracy | 1.000 |  |  |  | results/lme/A59-pre__m_smoke1/20261121_193000 |
| A59-pre | lme:m_smoke1 | real | dev_smoke | 1 | 1 | accuracy | 1.000 |  |  |  | results/lme/A59-pre__m_smoke1/20261121_193011 |
| A60 | lme:debug8 | fake | dev_debug | 1 | 8 | accuracy | 1.000 |  |  |  | results/lme/A60/20261031_102330 |
| A60 | lme:debug8 | proxy | dev_debug | 1 | 8 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/A60/20261031_102641 |
| A60 | lme:debug8 | real | dev_debug | 1 | 8 | accuracy | 0.375 |  |  |  | results/lme/A60/20261101_104808 |
| A61 | lme:debug8 | fake | dev_debug | 3 | 8 | accuracy | 1.000 | vs A72 36/61 | Keep (caveats); pre dead this window | day spend 710; trajectory pending | results/lme/A61/20261031_114235 |
| A61 | lme:debug8 | proxy | dev_debug | 3 | 8 | accuracy |  | vs A72 36/61 | Keep (caveats); pre dead this window | day spend 710; trajectory pending \| primary metric un… | results/lme/A61/20261031_114240 |
| A61 | lme:debug8 | real | dev_debug | 3 | 1 | accuracy | 0.000 | vs A72 36/61 | Keep (caveats); pre dead this window | day spend 710; trajectory pending | results/lme/A61/20261031_104404 |
| A61 | lme:lme-hard30 | real | screen | 1 | 30 | accuracy | 0.433 |  |  |  | results/lme/A61/20261107_114847 |
| A61 | lme:m_smoke1 | fake | dev_smoke | 1 | 1 | accuracy | 1.000 |  |  |  | results/lme/A61__m_smoke1/20261121_173234 |
| A61 | lme:m_smoke1 | real | dev_smoke | 1 | 1 | accuracy | 1.000 |  |  |  | results/lme/A61__m_smoke1/20261121_173551 |
| A61-pre | lme:m_debug8 | fake | dev_debug | 1 | 8 | accuracy | 1.000 | vs A72 36/61 | Keep (caveats); pre dead this window | day spend 710; trajectory pending | results/lme/A61-pre__m_debug8/20261122_043128 |
| A61-pre | lme:m_debug8 | real | dev_debug | 1 | 8 | accuracy | 0.625 | vs A72 36/61 | Keep (caveats); pre dead this window | day spend 710; trajectory pending | results/lme/A61-pre__m_debug8/20261123_005807 |
| A62 | lme:debug8 | fake | dev_debug | 1 | 8 | accuracy | 1.000 | 0 vs each other | Screen only (WITH CAVEATS) | No ranking; EVREC cannot falsify D4 answers; A62 TR tr… | results/lme/A62/20261030_213214 |
| A62 | lme:debug8 | proxy | dev_debug | 1 | 8 | accuracy |  | 0 vs each other | Screen only (WITH CAVEATS) | No ranking; EVREC cannot falsify D4 answers; A62 TR tr… | results/lme/A62/20261030_213243 |
| A62 | lme:debug8 | real | dev_debug | 4 | 1 | accuracy | 1.000 | 0 vs each other | Screen only (WITH CAVEATS) | No ranking; EVREC cannot falsify D4 answers; A62 TR tr… | results/lme/A62/20261031_103344 |
| A62 | lme:lme-hard30 | real | screen | 1 | 30 | accuracy | 0.567 |  |  |  | results/lme/A62/20261105_153352 |
| A62 | lme:m_debug8 | fake | dev_debug | 1 | 8 | accuracy | 1.000 |  |  |  | results/lme/A62__m_debug8/20261122_004900 |
| A62 | lme:m_debug8 | real | dev_debug | 1 | 8 | accuracy | 0.625 |  |  |  | results/lme/A62__m_debug8/20261122_005459 |
| A62 | lme:m_smoke3 | fake | dev_smoke | 1 | 3 | accuracy | 1.000 |  |  |  | results/lme/A62__m_smoke3/20261122_004858 |
| A62 | lme:m_smoke3 | real | dev_smoke | 1 | 3 | accuracy | 0.667 |  |  |  | results/lme/A62__m_smoke3/20261122_005434 |
| A62 | lme:m_union61 | fake | m_eval | 1 | 61 | accuracy | 1.000 |  |  |  | results/lme/A62__m_union61/20261122_020319 |
| A62 | lme:m_union61 | real | m_eval | 1 | 61 | accuracy | 0.607 |  |  |  | results/lme/A62__m_union61/20261122_020710 |
| A62 | lme:smoke3 | fake | dev_smoke | 2 | 3 | accuracy | 1.000 |  |  |  | results/lme/A62/20261105_152309 |
| A62 | lme:val40 | real | screen | 1 | 40 | accuracy | 0.725 | vs A72 | Keep (caveats) | TRUSTWORTHY WITH CAVEATS; A30 PROXY dense=hash256 (not… | results/lme/A62/20261101_164100 |
| A63 | lme:debug8 | fake | dev_debug | 1 | 8 | accuracy | 1.000 |  |  |  | results/lme/A63/20261030_213217 |
| A63 | lme:debug8 | proxy | dev_debug | 1 | 8 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/A63/20261030_213247 |
| A63 | lme:debug8 | real | dev_debug | 2 | 1 | accuracy | 1.000 |  |  |  | results/lme/A63/20261031_103353 |
| A63 | lme:lme-hard30 | real | screen | 1 | 30 | accuracy | 0.367 |  |  |  | results/lme/A63/20261105_153805 |
| A63 | lme:m_debug8 | fake | dev_debug | 1 | 8 | accuracy | 1.000 |  |  |  | results/lme/A63__m_debug8/20261122_004905 |
| A63 | lme:m_debug8 | real | dev_debug | 1 | 8 | accuracy | 0.500 |  |  |  | results/lme/A63__m_debug8/20261122_005643 |
| A63 | lme:m_smoke3 | fake | dev_smoke | 1 | 3 | accuracy | 1.000 |  |  |  | results/lme/A63__m_smoke3/20261122_004903 |
| A63 | lme:m_smoke3 | real | dev_smoke | 1 | 3 | accuracy | 0.333 |  |  |  | results/lme/A63__m_smoke3/20261122_005609 |
| A63 | lme:m_union61 | fake | m_eval | 1 | 61 | accuracy | 1.000 |  |  |  | results/lme/A63__m_union61/20261122_020359 |
| A63 | lme:m_union61 | real | m_eval | 1 | 61 | accuracy | 0.426 |  |  |  | results/lme/A63__m_union61/20261122_021325 |
| A63 | lme:smoke3 | fake | dev_smoke | 1 | 3 | accuracy | 1.000 |  |  |  | results/lme/A63/20261105_152313 |
| A63 | lme:val40 | real | screen | 1 | 40 | accuracy | 0.625 | vs A72 | Keep (caveats) | TRUSTWORTHY WITH CAVEATS; A30 PROXY dense=hash256 (not… | results/lme/A63/20261101_165218 |
| A64 | lme:debug8 | fake | dev_debug | 1 | 8 | accuracy | 1.000 |  |  |  | results/lme/A64/20261030_213221 |
| A64 | lme:debug8 | proxy | dev_debug | 1 | 8 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/A64/20261030_213251 |
| A64 | lme:debug8 | real | dev_debug | 2 | 1 | accuracy | 1.000 |  |  |  | results/lme/A64/20261031_103510 |
| A64 | lme:lme-hard30 | real | screen | 1 | 30 | accuracy | 0.400 |  |  |  | results/lme/A64/20261105_155056 |
| A64 | lme:m_debug8 | fake | dev_debug | 1 | 8 | accuracy | 1.000 |  |  |  | results/lme/A64__m_debug8/20261122_004909 |
| A64 | lme:m_debug8 | real | dev_debug | 1 | 8 | accuracy | 0.625 |  |  |  | results/lme/A64__m_debug8/20261122_005831 |
| A64 | lme:m_smoke3 | fake | dev_smoke | 1 | 3 | accuracy | 1.000 |  |  |  | results/lme/A64__m_smoke3/20261122_004908 |
| A64 | lme:m_smoke3 | real | dev_smoke | 1 | 3 | accuracy | 0.667 |  |  |  | results/lme/A64__m_smoke3/20261122_005805 |
| A64 | lme:m_union61 | fake | m_eval | 1 | 61 | accuracy | 1.000 |  |  |  | results/lme/A64__m_union61/20261122_020440 |
| A64 | lme:m_union61 | real | m_eval | 1 | 61 | accuracy | 0.590 |  |  |  | results/lme/A64__m_union61/20261122_022126 |
| A64 | lme:smoke3 | fake | dev_smoke | 2 | 3 | accuracy | 1.000 |  |  |  | results/lme/A64/20261105_152324 |
| A64 | lme:val40 | real | screen | 1 | 40 | accuracy | 0.750 | vs A72 | Keep (caveats) | TRUSTWORTHY WITH CAVEATS; A30 PROXY dense=hash256 (not… | results/lme/A64/20261101_164715 |
| A64-retrieval | lme:unknown | unknown | unknown | 1 | 30 | accuracy | 0.400 |  |  |  | results/lme/A64-retrieval/20261105_161145 |
| A71 | lme:debug8 | fake | dev_debug | 1 | 8 | accuracy | 1.000 |  |  |  | results/lme/A71/20261030_213312 |
| A71 | lme:debug8 | proxy | dev_debug | 1 | 8 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/A71/20261030_213323 |
| A71 | lme:debug8 | real | dev_debug | 2 | 8 | accuracy | 0.625 |  |  |  | results/lme/A71/20261101_104458 |
| A72 | lme:d12_smoke3 | fake | dev_smoke | 2 | 1 | accuracy | 1.000 | 0 vs clean | Keep (caveats) | TRUSTWORTHY WITH CAVEATS; A72 Gemma 26b; A59 lightning… | results/lme/A72__d12_smoke3/20261031_134539 |
| A72 | lme:d12_smoke3 | real | dev_smoke | 2 | 1 | accuracy | 1.000 | 0 vs clean | Keep (caveats) | TRUSTWORTHY WITH CAVEATS; A72 Gemma 26b; A59 lightning… | results/lme/A72__d12_smoke3/20261031_134540 |
| A72 | lme:date_shift_smoke3 | fake | dev_smoke | 1 | 1 | accuracy | 1.000 | 0 vs clean-kept | Keep (caveats) | TRUSTWORTHY WITH CAVEATS; drop>25% — no full-split cla… | results/lme/A72__date_shift_smoke3/20261031_125308 |
| A72 | lme:date_shift_smoke3 | real | dev_smoke | 1 | 1 | accuracy | 1.000 | 0 vs clean-kept | Keep (caveats) | TRUSTWORTHY WITH CAVEATS; drop>25% — no full-split cla… | results/lme/A72__date_shift_smoke3/20261031_125309 |
| A72 | lme:debug8 | fake | dev_debug | 5 | 1 | accuracy | 1.000 | 0 | Keep (caveats) | TRUSTWORTHY WITH CAVEATS; canary judge Gemma 31B | results/lme/A72/20261128_115751 |
| A72 | lme:debug8 | proxy | dev_debug | 2 | 8 | accuracy |  | 0 | Keep (caveats) | TRUSTWORTHY WITH CAVEATS; canary judge Gemma 31B \| pr… | results/lme/A72/20261030_213259 |
| A72 | lme:debug8 | real | dev_debug | 5 | 8 | accuracy | 0.750 | 0 | Keep (caveats) | TRUSTWORTHY WITH CAVEATS; canary judge Gemma 31B | results/lme/A72/20261101_103141 |
| A72 | lme:deletion_smoke3 | fake | dev_smoke | 1 | 1 | accuracy | 1.000 | −1.0 vs clean | Keep (caveats) | TRUSTWORTHY WITH CAVEATS; harness failure_class fixed … | results/lme/A72__deletion_smoke3/20261031_123754 |
| A72 | lme:deletion_smoke3 | real | dev_smoke | 1 | 1 | accuracy | 1.000 | −1.0 vs clean | Keep (caveats) | TRUSTWORTHY WITH CAVEATS; harness failure_class fixed … | results/lme/A72__deletion_smoke3/20261031_123755 |
| A72 | lme:distractors_smoke3 | fake | dev_smoke | 1 | 1 | accuracy | 1.000 | 0 vs clean | Keep (caveats) | TRUSTWORTHY WITH CAVEATS; A59 clean+distractors canari… | results/lme/A72__distractors_smoke3/20261031_124022 |
| A72 | lme:distractors_smoke3 | real | dev_smoke | 1 | 1 | accuracy | 1.000 | 0 vs clean | Keep (caveats) | TRUSTWORTHY WITH CAVEATS; A59 clean+distractors canari… | results/lme/A72__distractors_smoke3/20261031_124023 |
| A72 | lme:fresh_v1 | real | special | 2 | 40 | accuracy | 0.775 | TEMP vs CUR on primary +2 (3/1, p=0.62) and … | **Inconclusive; frozen rule 1 = NO (not supp… | `_abs` over-answered CUR 0/0, TEMP 1/2, SCRATCH-ONLY 1… | results/lme/A72/20261128_104257 |
| A72 | lme:lme-hard30 | real | screen | 2 | 30 | accuracy | 0.533 |  |  |  | results/lme/A72/20261106_100918 |
| A72 | lme:locomo_smoke3 | fake | dev_smoke | 1 | 1 | accuracy | 1.000 | N/A (transfer) | Keep (caveats) | TRUSTWORTHY WITH CAVEATS; canary judge lightning after… | results/lme/A72__locomo_smoke3/20261031_160514 |
| A72 | lme:locomo_smoke3 | real | dev_smoke | 1 | 1 | accuracy | 1.000 | N/A (transfer) | Keep (caveats) | TRUSTWORTHY WITH CAVEATS; canary judge lightning after… | results/lme/A72__locomo_smoke3/20261031_171749 |
| A72 | lme:m_debug8 | fake | dev_debug | 1 | 8 | accuracy | 1.000 |  |  |  | results/lme/A72__m_debug8/20261121_171035 |
| A72 | lme:m_debug8 | real | dev_debug | 1 | 8 | accuracy | 0.625 |  |  |  | results/lme/A72__m_debug8/20261121_172859 |
| A72 | lme:m_smoke3 | fake | dev_smoke | 2 | 3 | accuracy | 1.000 | 0 | Keep (caveats) | TRUSTWORTHY WITH CAVEATS; canary judge Gemma 31B | results/lme/A72__m_smoke3/20261121_165021 |
| A72 | lme:m_smoke3 | real | dev_smoke | 2 | 3 | accuracy | 0.667 | 0 | Keep (caveats) | TRUSTWORTHY WITH CAVEATS; canary judge Gemma 31B | results/lme/A72__m_smoke3/20261121_170905 |
| A72 | lme:m_union61 | fake | m_eval | 1 | 61 | accuracy | 1.000 | ERN-NEM paired by qid: +7 (8/1, p 0.039) A72… | diagnostic only (selected on NEM failures, d… | supersedes s14-R2; "not reader-limited" withdrawn, R5 … | results/lme/A72__m_union61/20261121_200859 |
| A72 | lme:m_union61 | real | m_eval | 1 | 61 | accuracy | 0.590 | ERN-NEM paired by qid: +7 (8/1, p 0.039) A72… | diagnostic only (selected on NEM failures, d… | supersedes s14-R2; "not reader-limited" withdrawn, R5 … | results/lme/A72__m_union61/20261121_204850 |
| A72 | lme:noise_smoke3 | fake | dev_smoke | 1 | 1 | accuracy | 1.000 | 0 vs clean | Keep (caveats) | TRUSTWORTHY WITH CAVEATS; A59 write-cache batch miss D5 | results/lme/A72__noise_smoke3/20261031_123906 |
| A72 | lme:noise_smoke3 | real | dev_smoke | 1 | 1 | accuracy | 1.000 | 0 vs clean | Keep (caveats) | TRUSTWORTHY WITH CAVEATS; A59 write-cache batch miss D5 | results/lme/A72__noise_smoke3/20261031_123911 |
| A72 | lme:s08_pool120 | real | screen | 1 | 120 | accuracy | 0.592 |  |  |  | results/lme/A72/20261105_131455 |
| A72 | lme:smoke3 | fake | dev_smoke | 4 | 3 | accuracy | 1.000 | N/A (transfer) | Keep (caveats) | TRUSTWORTHY WITH CAVEATS; canary judge lightning after… | results/lme/A72/20261105_124338 |
| A72 | lme:smoke3 | real | dev_smoke | 1 | 1 | accuracy | 1.000 | N/A (transfer) | Keep (caveats) | TRUSTWORTHY WITH CAVEATS; canary judge lightning after… | results/lme/A72__clean_smoke3/20261031_123745 |
| A72 | lme:val40 | real | screen | 3 | 40 | accuracy | 0.750 | TEMP vs CUR on primary +2 (3/1, p=0.62) and … | **Inconclusive; frozen rule 1 = NO (not supp… | `_abs` over-answered CUR 0/0, TEMP 1/2, SCRATCH-ONLY 1… | results/lme/A72/20261105_134602 |
| A72B | lme:d12_debug8 | fake | dev_debug | 1 | 8 | accuracy | 1.000 |  |  |  | results/lme/A72B__d12_debug8/20261031_123500 |
| A72B | lme:d12_debug8 | proxy | dev_debug | 2 | 8 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/A72B__d12_debug8/20261031_141457 |
| A72B | lme:d12_smoke3 | fake | dev_smoke | 2 | 3 | accuracy | 1.000 |  |  |  | results/lme/A72B__d12_smoke3/20261031_132804 |
| A72B | lme:d12_smoke3 | proxy | dev_smoke | 2 | 3 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/A72B__d12_smoke3/20261031_132805 |
| A72B | lme:date_shift_debug8 | fake | dev_debug | 1 | 4 | accuracy | 1.000 |  |  |  | results/lme/A72B__date_shift_debug8/20261031_123456 |
| A72B | lme:date_shift_debug8 | proxy | dev_debug | 1 | 4 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/A72B__date_shift_debug8/20261031_123457 |
| A72B | lme:date_shift_smoke3 | fake | dev_smoke | 1 | 2 | accuracy | 1.000 |  |  |  | results/lme/A72B__date_shift_smoke3/20261031_123445 |
| A72B | lme:date_shift_smoke3 | proxy | dev_smoke | 1 | 2 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/A72B__date_shift_smoke3/20261031_123446 |
| A72B | lme:debug8 | fake | dev_debug | 1 | 8 | accuracy | 1.000 |  |  |  | results/lme/A72B__clean_debug8/20261031_123449 |
| A72B | lme:debug8 | proxy | dev_debug | 1 | 8 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/A72B__clean_debug8/20261031_123451 |
| A72B | lme:deletion_debug8 | fake | dev_debug | 1 | 4 | accuracy | 1.000 |  |  |  | results/lme/A72B__deletion_debug8/20261031_123452 |
| A72B | lme:deletion_debug8 | proxy | dev_debug | 1 | 4 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/A72B__deletion_debug8/20261031_123453 |
| A72B | lme:deletion_smoke3 | fake | dev_smoke | 1 | 3 | accuracy | 1.000 |  |  |  | results/lme/A72B__deletion_smoke3/20261031_123442 |
| A72B | lme:deletion_smoke3 | proxy | dev_smoke | 1 | 3 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/A72B__deletion_smoke3/20261031_123443 |
| A72B | lme:distractors_debug8 | fake | dev_debug | 1 | 8 | accuracy | 1.000 |  |  |  | results/lme/A72B__distractors_debug8/20261031_123453 |
| A72B | lme:distractors_debug8 | proxy | dev_debug | 1 | 8 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/A72B__distractors_debug8/20261031_123455 |
| A72B | lme:distractors_smoke3 | fake | dev_smoke | 1 | 3 | accuracy | 1.000 |  |  |  | results/lme/A72B__distractors_smoke3/20261031_123444 |
| A72B | lme:distractors_smoke3 | proxy | dev_smoke | 1 | 3 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/A72B__distractors_smoke3/20261031_123444_b |
| A72B | lme:locomo_debug10 | fake | dev_debug | 2 | 10 | accuracy | 1.000 |  |  |  | results/lme/A72B__locomo_debug10/20261031_133449 |
| A72B | lme:locomo_debug10 | proxy | dev_debug | 2 | 7 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/A72B__locomo_debug10/20261031_133453 |
| A72B | lme:locomo_full | fake | transfer | 1 | 1986 | accuracy | 1.000 |  |  |  | results/lme/A72B__locomo_full/20261031_131219 |
| A72B | lme:locomo_full | proxy | transfer | 2 | 1536 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/A72B__locomo_full/20261031_133555 |
| A72B | lme:locomo_smoke3 | fake | dev_smoke | 2 | 3 | accuracy | 1.000 | N/A (transfer) | Keep (caveats) | TRUSTWORTHY WITH CAVEATS; canary judge lightning after… | results/lme/A72B__locomo_smoke3/20261031_133442 |
| A72B | lme:locomo_smoke3 | proxy | dev_smoke | 2 | 3 | accuracy |  | N/A (transfer) | Keep (caveats) | TRUSTWORTHY WITH CAVEATS; canary judge lightning after… | results/lme/A72B__locomo_smoke3/20261031_133446 |
| A72B | lme:locomo_val100 | fake | transfer | 1 | 100 | accuracy | 1.000 |  |  |  | results/lme/A72B__locomo_val100/20261031_125800 |
| A72B | lme:locomo_val100 | proxy | transfer | 2 | 80 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/A72B__locomo_val100/20261031_133502 |
| A72B | lme:m_debug8 | fake | dev_debug | 1 | 8 | accuracy | 1.000 |  |  |  | results/lme/A72B__m_debug8/20261031_123705 |
| A72B | lme:m_debug8 | proxy | dev_debug | 1 | 8 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/A72B__m_debug8/20261031_123713 |
| A72B | lme:m_smoke3 | fake | dev_smoke | 1 | 3 | accuracy | 1.000 |  |  |  | results/lme/A72B__m_smoke3/20261031_123550 |
| A72B | lme:m_smoke3 | proxy | dev_smoke | 1 | 3 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/A72B__m_smoke3/20261031_123553 |
| A72B | lme:noise_debug8 | fake | dev_debug | 1 | 8 | accuracy | 1.000 |  |  |  | results/lme/A72B__noise_debug8/20261031_123458 |
| A72B | lme:noise_debug8 | proxy | dev_debug | 1 | 8 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/A72B__noise_debug8/20261031_123459 |
| A72B | lme:noise_smoke3 | fake | dev_smoke | 1 | 3 | accuracy | 1.000 |  |  |  | results/lme/A72B__noise_smoke3/20261031_123446 |
| A72B | lme:noise_smoke3 | proxy | dev_smoke | 1 | 3 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/A72B__noise_smoke3/20261031_123447 |
| A72B | lme:smoke3 | fake | dev_smoke | 2 | 3 | accuracy | 1.000 | N/A (transfer) | Keep (caveats) | TRUSTWORTHY WITH CAVEATS; canary judge lightning after… | results/lme/A72B__clean_smoke3/20261031_123441 |
| A72B | lme:smoke3 | proxy | dev_smoke | 2 | 3 | accuracy |  | N/A (transfer) | Keep (caveats) | TRUSTWORTHY WITH CAVEATS; canary judge lightning after… | results/lme/A72B__clean_smoke3/20261031_123441_b |
| A73 | lme:lme-hard30 | real | screen | 1 | 30 | accuracy | 0.333 |  |  |  | results/lme/A73/20261106_103556 |
| A73 | lme:smoke3 | fake | dev_smoke | 2 | 3 | accuracy | 1.000 |  |  |  | results/lme/A73/20261105_152331 |
| A74 | lme:lme-hard30 | real | screen | 1 | 30 | accuracy | 0.467 |  |  |  | results/lme/A74/20261107_114548 |
| A74 | lme:m_debug8 | fake | dev_debug | 1 | 8 | accuracy | 1.000 | vs A72 36/61 | Keep (caveats); pre dead this window | day spend 710; trajectory pending | results/lme/A74__m_debug8/20261122_003046 |
| A74 | lme:m_debug8 | real | dev_debug | 1 | 8 | accuracy | 0.625 | vs A72 36/61 | Keep (caveats); pre dead this window | day spend 710; trajectory pending | results/lme/A74__m_debug8/20261122_005321 |
| A74 | lme:m_smoke3 | fake | dev_smoke | 1 | 3 | accuracy | 1.000 |  |  |  | results/lme/A74__m_smoke3/20261122_001919 |
| A74 | lme:m_smoke3 | real | dev_smoke | 1 | 3 | accuracy | 0.667 |  |  |  | results/lme/A74__m_smoke3/20261122_005255 |
| A74 | lme:m_union61 | fake | m_eval | 1 | 61 | accuracy | 1.000 | vs A72 36/61 | Keep (caveats); pre dead this window | day spend 710; trajectory pending | results/lme/A74__m_union61/20261122_023747 |
| A74 | lme:m_union61 | real | m_eval | 1 | 61 | accuracy | 0.557 | vs A72 36/61 | Keep (caveats); pre dead this window | day spend 710; trajectory pending | results/lme/A74__m_union61/20261123_004209 |
| A74 | lme:smoke3 | fake | dev_smoke | 1 | 3 | accuracy | 1.000 |  |  |  | results/lme/A74/20261105_124348 |
| A75 | lme:lme-hard30 | real | screen | 2 | 30 | accuracy | 0.467 |  |  |  | results/lme/A75/20261106_101245 |
| A75 | lme:m_debug8 | fake | dev_debug | 1 | 8 | accuracy | 1.000 |  |  |  | results/lme/A75__m_debug8/20261121_194928 |
| A75 | lme:m_debug8 | real | dev_debug | 1 | 8 | accuracy | 0.625 |  |  |  | results/lme/A75__m_debug8/20261121_204533 |
| A75 | lme:m_smoke3 | fake | dev_smoke | 1 | 3 | accuracy | 1.000 |  |  |  | results/lme/A75__m_smoke3/20261121_194926 |
| A75 | lme:m_smoke3 | real | dev_smoke | 1 | 3 | accuracy | 0.667 |  |  |  | results/lme/A75__m_smoke3/20261121_204453 |
| A75 | lme:m_union61 | fake | m_eval | 1 | 61 | accuracy | 1.000 | ERN-NEM paired by qid: +7 (8/1, p 0.039) A72… | diagnostic only (selected on NEM failures, d… | supersedes s14-R2; "not reader-limited" withdrawn, R5 … | results/lme/A75__m_union61/20261121_205530 |
| A75 | lme:m_union61 | real | m_eval | 1 | 61 | accuracy | 0.541 | ERN-NEM paired by qid: +7 (8/1, p 0.039) A72… | diagnostic only (selected on NEM failures, d… | supersedes s14-R2; "not reader-limited" withdrawn, R5 … | results/lme/A75__m_union61/20261121_224720 |
| A75 | lme:smoke3 | fake | dev_smoke | 1 | 3 | accuracy | 1.000 |  |  |  | results/lme/A75/20261105_152245 |
| A76 | lme:lme-hard30 | real | screen | 2 | 30 | accuracy | 0.500 |  |  |  | results/lme/A76/20261106_101612 |
| A76 | lme:m_debug8 | fake | dev_debug | 1 | 8 | accuracy | 1.000 | vs A72 36/61 | Keep (caveats); pre dead this window | day spend 710; trajectory pending | results/lme/A76__m_debug8/20261122_043120 |
| A76 | lme:m_debug8 | real | dev_debug | 1 | 8 | accuracy | 0.625 | vs A72 36/61 | Keep (caveats); pre dead this window | day spend 710; trajectory pending | results/lme/A76__m_debug8/20261123_035938 |
| A76 | lme:m_smoke3 | fake | dev_smoke | 1 | 3 | accuracy | 1.000 |  |  |  | results/lme/A76__m_smoke3/20261122_043119 |
| A76 | lme:m_smoke3 | real | dev_smoke | 1 | 3 | accuracy | 0.667 |  |  |  | results/lme/A76__m_smoke3/20261123_035910 |
| A76 | lme:m_union61 | fake | m_eval | 1 | 61 | accuracy | 1.000 | vs A72 36/61 | Keep (caveats); pre dead this window | day spend 710; trajectory pending | results/lme/A76__m_union61/20261122_043228 |
| A76 | lme:m_union61 | real | m_eval | 1 | 61 | accuracy | 0.492 | vs A72 36/61 | Keep (caveats); pre dead this window | day spend 710; trajectory pending | results/lme/A76__m_union61/20261123_051941 |
| A76 | lme:smoke3 | fake | dev_smoke | 1 | 3 | accuracy | 1.000 |  |  |  | results/lme/A76/20261105_152249 |
| A77 | lme:lme-hard30 | real | screen | 2 | 30 | accuracy | 0.500 |  |  |  | results/lme/A77/20261106_102511 |
| A77 | lme:smoke3 | fake | dev_smoke | 1 | 3 | accuracy | 1.000 |  |  |  | results/lme/A77/20261105_152253 |
| A78 | lme:lme-hard30 | real | screen | 2 | 30 | accuracy | 0.467 |  |  |  | results/lme/A78/20261106_103027 |
| A78 | lme:m_debug8 | fake | dev_debug | 1 | 8 | accuracy | 1.000 | vs A72 36/61 | Keep (caveats); pre dead this window | day spend 710; trajectory pending | results/lme/A78__m_debug8/20261122_043115 |
| A78 | lme:m_debug8 | real | dev_debug | 1 | 8 | accuracy | 0.625 | vs A72 36/61 | Keep (caveats); pre dead this window | day spend 710; trajectory pending | results/lme/A78__m_debug8/20261123_032536 |
| A78 | lme:m_smoke3 | fake | dev_smoke | 1 | 3 | accuracy | 1.000 |  |  |  | results/lme/A78__m_smoke3/20261122_043113 |
| A78 | lme:m_smoke3 | real | dev_smoke | 1 | 3 | accuracy | 0.667 |  |  |  | results/lme/A78__m_smoke3/20261123_032457 |
| A78 | lme:m_union61 | fake | m_eval | 1 | 61 | accuracy | 1.000 | vs A72 36/61 | Keep (caveats); pre dead this window | day spend 710; trajectory pending | results/lme/A78__m_union61/20261122_043202 |
| A78 | lme:m_union61 | real | m_eval | 1 | 61 | accuracy | 0.525 | vs A72 36/61 | Keep (caveats); pre dead this window | day spend 710; trajectory pending | results/lme/A78__m_union61/20261123_032719 |
| A78 | lme:smoke3 | fake | dev_smoke | 1 | 3 | accuracy | 1.000 |  |  |  | results/lme/A78/20261105_152257 |
| A79 | lme:lme-hard30 | real | screen | 2 | 30 | accuracy | 0.333 |  |  |  | results/lme/A79/20261105_160149 |
| A79 | lme:smoke3 | fake | dev_smoke | 1 | 3 | accuracy | 1.000 |  |  |  | results/lme/A79/20261105_152301 |
| A80 | lme:lme-hard30 | real | screen | 2 | 30 | accuracy | 0.300 |  |  |  | results/lme/A80/20261105_155453 |
| A80 | lme:smoke3 | fake | dev_smoke | 1 | 3 | accuracy | 1.000 |  |  |  | results/lme/A80/20261105_152305 |
| A81 | lme:lme-hard30 | real | screen | 1 | 30 | accuracy | 0.467 |  |  |  | results/lme/A81/20261107_113423 |
| A81 | lme:m_debug8 | fake | dev_debug | 1 | 8 | accuracy | 1.000 |  |  |  | results/lme/A81__m_debug8/20261121_195513 |
| A81 | lme:m_debug8 | real | dev_debug | 1 | 8 | accuracy | 0.625 |  |  |  | results/lme/A81__m_debug8/20261121_204720 |
| A81 | lme:m_smoke3 | fake | dev_smoke | 1 | 3 | accuracy | 1.000 |  |  |  | results/lme/A81__m_smoke3/20261121_194931 |
| A81 | lme:m_smoke3 | real | dev_smoke | 1 | 3 | accuracy | 0.667 |  |  |  | results/lme/A81__m_smoke3/20261121_204653 |
| A81 | lme:m_union61 | fake | m_eval | 1 | 61 | accuracy | 1.000 |  |  |  | results/lme/A81__m_union61/20261121_205552 |
| A81 | lme:m_union61 | real | m_eval | 1 | 61 | accuracy | 0.557 |  |  |  | results/lme/A81__m_union61/20261121_225445 |
| A81 | lme:smoke3 | fake | dev_smoke | 1 | 3 | accuracy | 1.000 |  |  |  | results/lme/A81/20261107_113321 |
| A82 | lme:lme-hard30 | real | screen | 1 | 30 | accuracy | 0.600 |  |  |  | results/lme/A82/20261107_113702 |
| A82 | lme:m_debug8 | fake | dev_debug | 1 | 8 | accuracy | 1.000 |  |  |  | results/lme/A82__m_debug8/20261121_171044 |
| A82 | lme:m_debug8 | real | dev_debug | 1 | 8 | accuracy | 0.500 |  |  |  | results/lme/A82__m_debug8/20261121_173024 |
| A82 | lme:m_smoke3 | fake | dev_smoke | 1 | 3 | accuracy | 1.000 |  |  |  | results/lme/A82__m_smoke3/20261121_165034 |
| A82 | lme:m_smoke3 | real | dev_smoke | 1 | 3 | accuracy | 0.667 |  |  |  | results/lme/A82__m_smoke3/20261121_170944 |
| A82 | lme:m_union61 | fake | m_eval | 1 | 61 | accuracy | 1.000 |  |  |  | results/lme/A82__m_union61/20261121_230135 |
| A82 | lme:m_union61 | real | m_eval | 1 | 61 | accuracy | 0.574 |  |  |  | results/lme/A82__m_union61/20261122_000607 |
| A82 | lme:smoke3 | fake | dev_smoke | 1 | 3 | accuracy | 1.000 |  |  |  | results/lme/A82/20261107_113325 |
| S12-A53 | lme:hard30 | replay | screen | 1 | 30 | accuracy | 0.500 | +2 | Optional later | Not in ≤3 survivors | results/lme/S12-A53__hard30/20261124_020711 |
| S12-A71 | lme:debug8 | replay | dev_debug | 1 | 8 | accuracy | 0.625 |  |  |  | results/lme/S12-A71__debug8/20261124_003419 |
| S12-A71 | lme:hard30 | replay | screen | 1 | 30 | accuracy | 0.500 | +2 | ORACLE only | Not deployable | results/lme/S12-A71__hard30/20261124_020102 |
| S12-A71 | lme:smoke3 | fake | dev_smoke | 1 | 1 | accuracy | 1.000 |  |  |  | results/lme/S12-A71__smoke3/20261123_232044 |
| S12-COMB | lme:debug8 | replay | dev_debug | 1 | 8 | accuracy | 0.625 |  |  |  | results/lme/S12-COMB__debug8/20261124_001926 |
| S12-COMB | lme:hard30 | replay | screen | 1 | 30 | accuracy | 0.533 | +3 strict | Promising (dominated) | Worse than TEMP by 3 strict | results/lme/S12-COMB__hard30/20261124_014607 |
| S12-COMB | lme:pool120 | replay | screen | 1 | 120 | accuracy | 0.708 | +14 [6,23] | Keep (dominated) | Skip as 3rd independent | results/lme/S12-COMB__pool120/20261125_033318 |
| S12-COMB | lme:smoke3 | replay | dev_smoke | 1 | 3 | accuracy | 0.667 |  |  |  | results/lme/S12-COMB__smoke3/20261124_000447 |
| S12-CON | lme:debug8 | replay | dev_debug | 1 | 8 | accuracy | 0.625 |  |  |  | results/lme/S12-CON__debug8/20261124_002147 |
| S12-CON | lme:hard30 | replay | screen | 1 | 30 | accuracy | 0.633 | +4 strict | Promising | → pool120 | results/lme/S12-CON__hard30/20261124_015550 |
| S12-CON | lme:pool120 | replay | screen | 1 | 120 | accuracy | 0.717 | +16 [7,25] | Promising | Second carry | results/lme/S12-CON__pool120/20261125_014517 |
| S12-CON | lme:smoke3 | replay | dev_smoke | 1 | 3 | accuracy | 1.000 |  |  |  | results/lme/S12-CON__smoke3/20261124_000533 |
| S12-CUE | lme:debug8 | replay | dev_debug | 1 | 8 | accuracy | 0.625 |  |  |  | results/lme/S12-CUE__debug8/20261124_001112 |
| S12-CUE | lme:hard30 | replay | screen | 1 | 30 | accuracy | 0.467 |  |  |  | results/lme/S12-CUE__hard30/20261124_010821 |
| S12-CUE | lme:mini | replay | dev_debug | 1 | 29 | accuracy | 0.586 | +5 correct vs CUR | Keep (caveats) | OPEN5 winner; HARD falsifier fired | results/lme/S12-CUE__mini/20261124_003656 |
| S12-CUE | lme:smoke3 | fake | dev_smoke | 1 | 3 | accuracy | 1.000 |  |  |  | results/lme/S12-CUE__smoke3/20261123_232110 |
| S12-CUE | lme:smoke3 | replay | dev_smoke | 1 | 3 | accuracy | 0.667 |  |  |  | results/lme/S12-CUE__smoke3/20261124_000244 |
| S12-CUR | lme:debug8 | replay | dev_debug | 1 | 8 | accuracy | 0.625 |  |  |  | results/lme/S12-CUR__debug8/20261124_001042 |
| S12-CUR | lme:mini | replay | dev_debug | 1 | 29 | accuracy | 0.414 |  |  |  | results/lme/S12-CUR__mini/20261124_003621 |
| S12-CUR | lme:pool120 | replay | screen | 1 | 120 | accuracy | 0.575 | vs old 71 | Baseline | Arm comparison baseline | results/lme/S12-CUR__pool120/20261125_001427 |
| S12-CUR | lme:smoke3 | fake | dev_smoke | 1 | 3 | accuracy | 0.667 |  |  |  | results/lme/S12-CUR__smoke3/20261123_232043 |
| S12-CUR | lme:smoke3 | replay | dev_smoke | 1 | 3 | accuracy | 0.667 |  |  |  | results/lme/S12-CUR__smoke3/20261124_000233 |
| S12-ENUM | lme:debug8 | replay | dev_debug | 1 | 8 | accuracy | 0.250 |  |  |  | results/lme/S12-ENUM__debug8/20261124_001636 |
| S12-ENUM | lme:hard30 | replay | screen | 1 | 30 | accuracy | 0.333 | −2 | Dead |  | results/lme/S12-ENUM__hard30/20261124_011243 |
| S12-ENUM | lme:smoke3 | replay | dev_smoke | 1 | 3 | accuracy | 0.333 |  |  |  | results/lme/S12-ENUM__smoke3/20261124_000417 |
| S12-HARD | lme:debug8 | replay | dev_debug | 1 | 8 | accuracy | 0.625 |  |  |  | results/lme/S12-HARD__debug8/20261124_001223 |
| S12-HARD | lme:mini | replay | dev_debug | 1 | 29 | accuracy | 0.414 |  |  |  | results/lme/S12-HARD__mini/20261124_004038 |
| S12-HARD | lme:smoke3 | replay | dev_smoke | 1 | 3 | accuracy | 0.667 |  |  |  | results/lme/S12-HARD__smoke3/20261124_000319 |
| S12-JSON | lme:debug8 | replay | dev_debug | 1 | 8 | accuracy | 0.250 |  |  |  | results/lme/S12-JSON__debug8/20261124_002050 |
| S12-JSON | lme:hard30 | replay | screen | 1 | 30 | accuracy | 0.200 | −5 | Dead | parse_fail 0; accuracy dead | results/lme/S12-JSON__hard30/20261124_015128 |
| S12-JSON | lme:smoke3 | fake | dev_smoke | 1 | 1 | accuracy | 0.000 |  |  |  | results/lme/S12-JSON__smoke3/20261123_232044 |
| S12-JSON | lme:smoke3 | replay | dev_smoke | 1 | 3 | accuracy | 0.000 |  |  |  | results/lme/S12-JSON__smoke3/20261124_000517 |
| S12-REASON-CUE | lme:debug8 | replay | dev_debug | 1 | 8 | accuracy | 0.625 |  |  |  | results/lme/S12-REASON-CUE__debug8/20261124_001504 |
| S12-REASON-CUE | lme:mini | replay | dev_debug | 1 | 29 | accuracy | 0.862 |  |  |  | results/lme/S12-REASON-CUE__mini/20261124_004943 |
| S12-REASON-CUR | lme:debug8 | replay | dev_debug | 1 | 8 | accuracy | 0.625 |  |  |  | results/lme/S12-REASON-CUR__debug8/20261124_001328 |
| S12-REASON-CUR | lme:mini | replay | dev_debug | 1 | 29 | accuracy | 0.724 |  |  |  | results/lme/S12-REASON-CUR__mini/20261124_004358 |
| S12-REASON-CUR | lme:smoke3 | replay | dev_smoke | 1 | 3 | accuracy | 0.667 |  |  |  | results/lme/S12-REASON-CUR__smoke3/20261124_000346 |
| S12-TEMP | lme:debug8 | replay | dev_debug | 1 | 8 | accuracy | 0.625 |  |  |  | results/lme/S12-TEMP__debug8/20261124_001801 |
| S12-TEMP | lme:hard30 | replay | screen | 1 | 30 | accuracy | 0.700 | +6 strict vs A72 10/22 | Promising | Screen only | results/lme/S12-TEMP__hard30/20261124_011731 |
| S12-TEMP | lme:pool120 | replay | screen | 1 | 120 | accuracy | 0.767 | **+21 [13,29]** | **Winner** | Primary carry to val40 | results/lme/S12-TEMP__pool120/20261125_002144 |
| S13-COMB | lme:debug8 | replay | dev_debug | 1 | 8 | accuracy | 0.625 |  |  |  | results/lme/S13-COMB__debug8/20261126_004055 |
| S13-COMB | lme:val40 | replay | screen | 1 | 40 | accuracy | 0.750 | +2/2 (net 0) | Dead (dominated) | loses 2 overlap rows by abstaining | results/lme/S13-COMB__val40/20261126_022152 |
| S13-CON | lme:debug8 | replay | dev_debug | 1 | 8 | accuracy | 0.875 |  |  |  | results/lme/S13-CON__debug8/20261126_003849 |
| S13-CON | lme:val40 | replay | screen | 1 | 40 | accuracy | 0.800 | +3/1 (net +2) | Promising | second by net | results/lme/S13-CON__val40/20261126_021229 |
| S13-CUR-RERUN | lme:debug8 | replay | dev_debug | 2 | 8 | accuracy | 0.625 |  |  |  | results/lme/S13-CUR-RERUN__debug8/20261128_002016 |
| S13-CUR-RERUN | lme:fresh40 | replay | special | 1 | 40 | accuracy | 0.900 | +3 (3/0, p=0.25); +2 (2/0, p=0.50) without d… | **Promising (weak), replication only.** NOT … | 0 OVER-ABS; 202 calls (smoke3 12, debug8 30, fresh40 1… | results/lme/S13-CUR-RERUN__fresh40/20261128_002231 |
| S13-CUR-RERUN | lme:fresh_v1 | replay | special | 1 | 40 | accuracy | 0.750 |  |  |  | results/lme/S13-CUR-RERUN__fresh_v1/20261128_105053 |
| S13-CUR-RERUN | lme:m_union61 | replay | m_eval | 1 | 61 | accuracy | 0.508 | ERN-NEM paired by qid: +7 (8/1, p 0.039) A72… | diagnostic only (selected on NEM failures, d… | supersedes s14-R2; "not reader-limited" withdrawn, R5 … | results/lme/S13-CUR-RERUN__m_union61/20261126_025249 |
| S13-CUR-RERUN | lme:m_union61_a75 | replay | special | 1 | 60 | accuracy | 0.517 | ERN-NEM paired by qid: +7 (8/1, p 0.039) A72… | diagnostic only (selected on NEM failures, d… | supersedes s14-R2; "not reader-limited" withdrawn, R5 … | results/lme/S13-CUR-RERUN__m_union61_a75/20261127_0007… |
| S13-CUR-RERUN | lme:m_union61_a82 | replay | special | 1 | 61 | accuracy | 0.557 |  |  |  | results/lme/S13-CUR-RERUN__m_union61_a82/20261127_0039… |
| S13-CUR-RERUN | lme:smoke3 | replay | dev_smoke | 2 | 3 | accuracy | 0.667 |  |  |  | results/lme/S13-CUR-RERUN__smoke3/20261128_001920 |
| S13-CUR-RERUN | lme:val40 | replay | screen | 1 | 40 | accuracy | 0.750 | baseline | Baseline | equals saved A72 text on 38/40 | results/lme/S13-CUR-RERUN__val40/20261126_005159 |
| S13-CUR-RERUN-2 | lme:fresh_v1 | replay | special | 1 | 40 | accuracy | 0.750 |  |  |  | results/lme/S13-CUR-RERUN-2__fresh_v1/20261128_111516 |
| S13-D2 | lme:debug8 | replay | dev_debug | 1 | 4 | accuracy | 0.250 |  |  |  | results/lme/S13-D2__debug8/20261127_000556 |
| S13-D2 | lme:deep_gold_a75 | replay | special | 2 | 12 | accuracy | 0.083 | D2 vs CUR -2 (0/2) | **Failed as implemented** (extractor under-r… | 3 of 12 seen in smoke; n=12 no sign-test claim | results/lme/S13-D2__deep_gold_a75/20261127_020146 |
| S13-E2 | lme:debug8 | replay | dev_debug | 1 | 8 | accuracy | 0.625 |  |  |  | results/lme/S13-E2__debug8/20261127_000402 |
| S13-E2 | lme:deep_gold_a75 | replay | special | 2 | 3 | accuracy | 0.333 |  |  |  | results/lme/S13-E2__deep_gold_a75/20261126_035510 |
| S13-E2 | lme:m_union61_a75 | replay | special | 1 | 60 | accuracy | 0.550 | vs CUR 0 (5/5, p=1.0); vs TEMP -7 (p=0.065) | **Marginal** (no gain over CUR; worse than T… | 18 abstentions (TEMP 12); 2 extractions hit 1200-token… | results/lme/S13-E2__m_union61_a75/20261127_014051 |
| S13-REASON-CUE | lme:debug8 | replay | dev_debug | 1 | 8 | accuracy | 0.625 |  |  |  | results/lme/S13-REASON-CUE__debug8/20261126_003620 |
| S13-REASON-CUE | lme:smoke3 | replay | dev_smoke | 1 | 3 | accuracy | 0.667 |  |  |  | results/lme/S13-REASON-CUE__smoke3/20261126_001659 |
| S13-REASON-CUE | lme:val40 | replay | screen | 1 | 40 | accuracy | 0.775 | +2/1 (net +1) | Keep (weak) | 1 truncation (a89d7624), wrong in all arms | results/lme/S13-REASON-CUE__val40/20261126_014134 |
| S13-SCRATCH-ONLY | lme:debug8 | replay | dev_debug | 1 | 8 | accuracy | 0.625 |  |  |  | results/lme/S13-SCRATCH-ONLY__debug8/20261128_104825 |
| S13-SCRATCH-ONLY | lme:fresh_v1 | replay | special | 1 | 40 | accuracy | 0.800 |  |  |  | results/lme/S13-SCRATCH-ONLY__fresh_v1/20261128_110236 |
| S13-SCRATCH-ONLY | lme:smoke3 | replay | dev_smoke | 1 | 3 | accuracy | 0.667 |  |  |  | results/lme/S13-SCRATCH-ONLY__smoke3/20261128_104728 |
| S13-SCRATCH-SOFT | lme:debug8 | replay | dev_debug | 1 | 8 | accuracy | 0.625 |  |  |  | results/lme/S13-SCRATCH-SOFT__debug8/20261126_002954 |
| S13-SCRATCH-SOFT | lme:smoke3 | replay | dev_smoke | 1 | 3 | accuracy | 0.667 |  |  |  | results/lme/S13-SCRATCH-SOFT__smoke3/20261126_001541 |
| S13-SCRATCH-SOFT | lme:val40 | replay | screen | 1 | 40 | accuracy | 0.775 | +2/1 (net +1) | Keep (weak) | longest answers, smallest gain: scratchpad alone does … | results/lme/S13-SCRATCH-SOFT__val40/20261126_012137 |
| S13-TEMP | lme:debug8 | replay | dev_debug | 2 | 8 | accuracy | 0.625 |  |  |  | results/lme/S13-TEMP__debug8/20261128_002120 |
| S13-TEMP | lme:fresh40 | replay | special | 1 | 40 | accuracy | 0.975 | +3 (3/0, p=0.25); +2 (2/0, p=0.50) without d… | **Promising (weak), replication only.** NOT … | 0 OVER-ABS; 202 calls (smoke3 12, debug8 30, fresh40 1… | results/lme/S13-TEMP__fresh40/20261128_002835 |
| S13-TEMP | lme:fresh_v1 | replay | special | 1 | 40 | accuracy | 0.775 |  |  |  | results/lme/S13-TEMP__fresh_v1/20261128_105613 |
| S13-TEMP | lme:m_union61 | replay | m_eval | 1 | 61 | accuracy | 0.541 | +3 (6/3, p=0.51); all-n +2 (7/5); OVER-ABS 4… | Directional only (inside reader noise: fresh… | median answer/gold length 2.0 vs 1.0; ASM 19 vs 17 | results/lme/S13-TEMP__m_union61/20261126_030455 |
| S13-TEMP | lme:m_union61_a75 | replay | special | 1 | 60 | accuracy | 0.650 | +7 (9/2, p=0.065); all-n +8 (10/2) | **Promising** (not Winner): no selection-cle… | temporal +4 of +7; 1 blind disagreement (a89d7624, jud… | results/lme/S13-TEMP__m_union61_a75/20261127_001710 |
| S13-TEMP | lme:m_union61_a82 | replay | special | 1 | 61 | accuracy | 0.623 | +4 (4/0, p=0.125); all-n +4 | **Promising (weak)**: 3 of 4 wins also on A7… | inside A82 noise is small but the win count is only 4 | results/lme/S13-TEMP__m_union61_a82/20261127_012315 |
| S13-TEMP | lme:smoke3 | replay | dev_smoke | 2 | 3 | accuracy | 0.667 |  |  |  | results/lme/S13-TEMP__smoke3/20261128_001946 |
| S13-TEMP | lme:val40 | replay | screen | 1 | 40 | accuracy | 0.850 | +4/0 (p=0.125); clean +3/0 | **Promising** (frozen-rule top arm) | 2 of 4 wins shared by all arms; cause not isolated | results/lme/S13-TEMP__val40/20261126_010412 |
| S13-TEMP-2 | lme:fresh_v1 | replay | special | 1 | 40 | accuracy | 0.725 |  |  |  | results/lme/S13-TEMP-2__fresh_v1/20261128_112058 |
| S13-TEMP-WORDS-ONLY | lme:debug8 | replay | dev_debug | 1 | 8 | accuracy | 0.625 |  |  |  | results/lme/S13-TEMP-WORDS-ONLY__debug8/20261128_104939 |
| S13-TEMP-WORDS-ONLY | lme:fresh_v1 | replay | special | 1 | 40 | accuracy | 0.800 |  |  |  | results/lme/S13-TEMP-WORDS-ONLY__fresh_v1/20261128_110… |
| S13-TEMP-WORDS-ONLY | lme:smoke3 | replay | dev_smoke | 1 | 3 | accuracy | 0.667 |  |  |  | results/lme/S13-TEMP-WORDS-ONLY__smoke3/20261128_104757 |
| S14-ERN-CUR | lme:dev_debug8_pack | real | dev_debug | 2 | 8 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-ERN-CUR__dev_debug8_pack__rep1/2026113… |
| S14-ERN-CUR | lme:fresh_v2_m_A72 | real | m_eval | 2 | 35 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-ERN-CUR__fresh_v2_m_A72__rep2/20261130… |
| S14-ERN-CUR | lme:fresh_v2_m_A72_oracle | real | m_eval | 1 | 35 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-ERN-CUR__fresh_v2_m_A72_oracle__rep1/2… |
| S14-ERN-CUR | lme:fresh_v2_m_A75 | real | m_eval | 2 | 35 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-ERN-CUR__fresh_v2_m_A75__rep2/20261130… |
| S14-ERN-CUR | lme:fresh_v2_m_A75_oracle | real | m_eval | 1 | 35 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-ERN-CUR__fresh_v2_m_A75_oracle__rep1/2… |
| S14-ERN-CUR | lme:fresh_v2_noise40_m_n100k | real | robustness | 1 | 20 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-ERN-CUR__fresh_v2_noise40_m_n100k__rep… |
| S14-ERN-CUR | lme:fresh_v2_noise40_m_n30k | real | robustness | 1 | 20 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-ERN-CUR__fresh_v2_noise40_m_n30k__rep1… |
| S14-ERN-CUR | lme:fresh_v2_noise40_s_n100k | real | robustness | 1 | 20 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-ERN-CUR__fresh_v2_noise40_s_n100k__rep… |
| S14-ERN-CUR | lme:fresh_v2_noise40_s_n100k_smoke | real | dev_smoke | 1 | 1 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-ERN-CUR__fresh_v2_noise40_s_n100k_smok… |
| S14-ERN-CUR | lme:fresh_v2_noise40_s_n30k | real | robustness | 1 | 20 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-ERN-CUR__fresh_v2_noise40_s_n30k__rep1… |
| S14-ERN-CUR | lme:fresh_v2_s_A72 | real | eval | 2 | 35 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-ERN-CUR__fresh_v2_s_A72__rep2/20261130… |
| S14-ERN-CUR | lme:fresh_v2_s_A72_oracle | real | eval | 1 | 35 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-ERN-CUR__fresh_v2_s_A72_oracle__rep1/2… |
| S14-ERN-CUR | lme:hard30_oracle_A72 | real | screen | 1 | 30 | accuracy |  | ERN-NEM paired by qid: +7 (8/1, p 0.039) A72… | diagnostic only (selected on NEM failures, d… | supersedes s14-R2; "not reader-limited" withdrawn, R5 … | results/lme/S14-ERN-CUR__hard30_oracle_A72__rep1/20261… |
| S14-ERN-CUR | lme:union61_A72 | real | eval | 1 | 61 | accuracy |  | ERN-NEM paired by qid: +7 (8/1, p 0.039) A72… | diagnostic only (selected on NEM failures, d… | supersedes s14-R2; "not reader-limited" withdrawn, R5 … | results/lme/S14-ERN-CUR__union61_A72__rep1/20261201_09… |
| S14-ERN-CUR | lme:union61_A75 | real | eval | 1 | 61 | accuracy |  | ERN-NEM paired by qid: +7 (8/1, p 0.039) A72… | diagnostic only (selected on NEM failures, d… | supersedes s14-R2; "not reader-limited" withdrawn, R5 … | results/lme/S14-ERN-CUR__union61_A75__rep1/20261201_10… |
| S14-ERN-CUR | lme:union61_A75_q3 | real | eval | 1 | 61 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-ERN-CUR__union61_A75_q3__rep1/20261203… |
| S14-ERN-CURb1 | lme:union61_noctx | real | eval | 1 | 0 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-ERN-CURb1__union61_noctx__rep1/2026121… |
| S14-ERN-CURgold | lme:union61_A75_gold | real | eval | 1 | 61 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-ERN-CURgold__union61_A75_gold__rep1/20… |
| S14-ERN-CURp1 | lme:union61_A75_pack2x | real | eval | 1 | 61 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-ERN-CURp1__union61_A75_pack2x__rep1/20… |
| S14-ERN-CURp1 | lme:union61_A75_pack4x | real | eval | 1 | 61 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-ERN-CURp1__union61_A75_pack4x__rep1/20… |
| S14-ERN-TEMP | lme:dev_x30_temp_ref | real | eval | 1 | 30 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-ERN-TEMP__dev_x30_temp_ref__rep1/20261… |
| S14-ERN-TEMP | lme:dev_x30_x1_notes | real | eval | 1 | 30 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-ERN-TEMP__dev_x30_x1_notes__rep1/20261… |
| S14-ERN-TEMP | lme:dev_x30_x2_notes | real | eval | 2 | 30 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-ERN-TEMP__dev_x30_x2_notes__rep2/20261… |
| S14-ERN-TEMPp6hl1 | lme:fresh_v2_m_A72_temp | real | m_eval | 2 | 35 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-ERN-TEMPp6hl1__fresh_v2_m_A72_temp__re… |
| S14-ERN-TEMPp6hl1 | lme:fresh_v2_m_A75_temp | real | m_eval | 2 | 35 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-ERN-TEMPp6hl1__fresh_v2_m_A75_temp__re… |
| S14-ERN-TEMPp6hl1 | lme:fresh_v2_s_A72_temp | real | eval | 2 | 35 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-ERN-TEMPp6hl1__fresh_v2_s_A72_temp__re… |
| S14-G0-NEM | lme:union61_g0_full30__rep1 | unknown | eval | 1 | 30 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-G0-NEM__union61_g0_full30__rep1/202612… |
| S14-G0-NEM | lme:union61_g0_lim5__rep1 | unknown | eval | 1 | 5 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-G0-NEM__union61_g0_lim5__rep1/20261203… |
| S14-G0-NEM | lme:union61_g0_lim5fix__rep3 | unknown | eval | 1 | 5 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-G0-NEM__union61_g0_lim5fix__rep3/20261… |
| S14-G0-NEM | lme:union61_g0_lim5n__rep2 | unknown | eval | 1 | 5 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-G0-NEM__union61_g0_lim5n__rep2/2026120… |
| S14-G3-NEM | lme:union61_g3_full30_tail__rep1 | unknown | eval | 1 | 6 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-G3-NEM__union61_g3_full30_tail__rep1/2… |
| S14-G3-NEM | lme:union61_g3_lim15b__rep1 | unknown | eval | 1 | 15 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-G3-NEM__union61_g3_lim15b__rep1/202612… |
| S14-G3-NEM | lme:union61_g3_lim5__rep1 | unknown | eval | 1 | 5 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-G3-NEM__union61_g3_lim5__rep1/20261204… |
| S14-NEM-CUR | lme:dev_debug8_pack | real | dev_debug | 2 | 8 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CUR__dev_debug8_pack__rep1/2026113… |
| S14-NEM-CUR | lme:fresh_v2_m_A72 | real | m_eval | 1 | 35 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CUR__fresh_v2_m_A72__rep1/20261130… |
| S14-NEM-CUR | lme:fresh_v2_m_A72_oracle | real | m_eval | 1 | 35 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CUR__fresh_v2_m_A72_oracle__rep1/2… |
| S14-NEM-CUR | lme:fresh_v2_m_A75 | real | m_eval | 1 | 35 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CUR__fresh_v2_m_A75__rep1/20261130… |
| S14-NEM-CUR | lme:fresh_v2_m_A75_oracle | real | m_eval | 1 | 35 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CUR__fresh_v2_m_A75_oracle__rep1/2… |
| S14-NEM-CUR | lme:fresh_v2_noise40_m_n100k | real | robustness | 1 | 20 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CUR__fresh_v2_noise40_m_n100k__rep… |
| S14-NEM-CUR | lme:fresh_v2_noise40_m_n30k | real | robustness | 1 | 20 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CUR__fresh_v2_noise40_m_n30k__rep1… |
| S14-NEM-CUR | lme:fresh_v2_noise40_s_n100k | real | robustness | 1 | 20 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CUR__fresh_v2_noise40_s_n100k__rep… |
| S14-NEM-CUR | lme:fresh_v2_noise40_s_n100k_smoke | real | dev_smoke | 1 | 1 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CUR__fresh_v2_noise40_s_n100k_smok… |
| S14-NEM-CUR | lme:fresh_v2_noise40_s_n30k | real | robustness | 1 | 20 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CUR__fresh_v2_noise40_s_n30k__rep1… |
| S14-NEM-CUR | lme:fresh_v2_s_A72 | real | eval | 1 | 35 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CUR__fresh_v2_s_A72__rep1/20261130… |
| S14-NEM-CUR | lme:fresh_v2_s_A72_oracle | real | eval | 1 | 35 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CUR__fresh_v2_s_A72_oracle__rep1/2… |
| S14-NEM-CUR | lme:hard30_oracle_A72 | real | screen | 1 | 30 | accuracy |  | ERN-NEM paired by qid: +7 (8/1, p 0.039) A72… | diagnostic only (selected on NEM failures, d… | supersedes s14-R2; "not reader-limited" withdrawn, R5 … | results/lme/S14-NEM-CUR__hard30_oracle_A72__rep1/20261… |
| S14-NEM-CUR | lme:hard30_oracle_A72_r4low | real | screen | 1 | 30 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CUR__hard30_oracle_A72_r4low__rep1… |
| S14-NEM-CUR | lme:union61_A72 | real | eval | 1 | 61 | accuracy |  | ERN-NEM paired by qid: +7 (8/1, p 0.039) A72… | diagnostic only (selected on NEM failures, d… | supersedes s14-R2; "not reader-limited" withdrawn, R5 … | results/lme/S14-NEM-CUR__union61_A72__rep1/20261202_20… |
| S14-NEM-CUR | lme:union61_A75 | real | eval | 2 | 61 | accuracy |  | ERN-NEM paired by qid: +7 (8/1, p 0.039) A72… | diagnostic only (selected on NEM failures, d… | supersedes s14-R2; "not reader-limited" withdrawn, R5 … | results/lme/S14-NEM-CUR__union61_A75__rep2/20261217_01… |
| S14-NEM-CUR | lme:union61_A75_q3 | real | eval | 1 | 61 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CUR__union61_A75_q3__rep1/20261202… |
| S14-NEM-CURb1 | lme:union61_noctx | real | eval | 1 | 61 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CURb1__union61_noctx__rep1/2026121… |
| S14-NEM-CURb2 | lme:union61_A72_gold_fill | real | eval | 2 | 61 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CURb2__union61_A72_gold_fill__rep2… |
| S14-NEM-CURgold | lme:union61_A75_gold | real | eval | 1 | 61 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CURgold__union61_A75_gold__rep1/20… |
| S14-NEM-CURp1 | lme:union61_a72_chrono | real | eval | 2 | 61 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CURp1__union61_a72_chrono__rep2/20… |
| S14-NEM-CURp1 | lme:union61_pres_chrono_hard | real | eval | 2 | 61 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CURp1__union61_pres_chrono_hard__r… |
| S14-NEM-CURp1 | lme:union61_pres_chrono_random | real | eval | 2 | 61 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CURp1__union61_pres_chrono_random_… |
| S14-NEM-CURp1 | lme:union61_pres_first_hard | real | eval | 2 | 61 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CURp1__union61_pres_first_hard__re… |
| S14-NEM-CURp1 | lme:union61_pres_first_random | real | eval | 2 | 61 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CURp1__union61_pres_first_random__… |
| S14-NEM-CURp1 | lme:union61_pres_last_hard | real | eval | 2 | 61 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CURp1__union61_pres_last_hard__rep… |
| S14-NEM-CURp1 | lme:union61_pres_last_random | real | eval | 2 | 61 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CURp1__union61_pres_last_random__r… |
| S14-NEM-CURp1 | lme:union61_pres_shuffled_hard | real | eval | 2 | 61 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CURp1__union61_pres_shuffled_hard_… |
| S14-NEM-CURp1 | lme:union61_pres_shuffled_random | real | eval | 2 | 61 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CURp1__union61_pres_shuffled_rando… |
| S14-NEM-CURp2 | lme:union61_dose0_hard | real | eval | 2 | 61 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CURp2__union61_dose0_hard__rep2/20… |
| S14-NEM-CURp2 | lme:union61_dose0_random | real | eval | 2 | 61 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CURp2__union61_dose0_random__rep2/… |
| S14-NEM-CURp2 | lme:union61_dose10_hard | real | eval | 2 | 61 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CURp2__union61_dose10_hard__rep2/2… |
| S14-NEM-CURp2 | lme:union61_dose10_random | real | eval | 2 | 61 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CURp2__union61_dose10_random__rep2… |
| S14-NEM-CURp2 | lme:union61_dose20_random | real | eval | 2 | 61 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CURp2__union61_dose20_random__rep2… |
| S14-NEM-CURp2 | lme:union61_dose2_random | real | eval | 2 | 61 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CURp2__union61_dose2_random__rep2/… |
| S14-NEM-CURp2 | lme:union61_dose5_random | real | eval | 2 | 61 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CURp2__union61_dose5_random__rep2/… |
| S14-NEM-CURp2b | lme:union61_dose10_hard | real | eval | 2 | 61 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CURp2b__union61_dose10_hard__rep2/… |
| S14-NEM-CURp2b | lme:union61_dose10_random | real | eval | 2 | 61 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CURp2b__union61_dose10_random__rep… |
| S14-NEM-CURp2b | lme:union61_dose20_random | real | eval | 2 | 61 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CURp2b__union61_dose20_random__rep… |
| S14-NEM-CURp2b | lme:union61_dose5_random | real | eval | 2 | 61 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CURp2b__union61_dose5_random__rep2… |
| S14-NEM-CURp6 | lme:fresh_v2_m_A72 | real | m_eval | 1 | 35 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CURp6__fresh_v2_m_A72__rep2/202612… |
| S14-NEM-CURp6 | lme:fresh_v2_m_A75 | real | m_eval | 1 | 35 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CURp6__fresh_v2_m_A75__rep2/202612… |
| S14-NEM-CURp6 | lme:fresh_v2_s_A72 | real | eval | 1 | 35 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CURp6__fresh_v2_s_A72__rep2/202612… |
| S14-NEM-CURp6dist | lme:fresh_v2_noise40_m_n30k_rand | real | robustness | 1 | 15 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CURp6dist__fresh_v2_noise40_m_n30k… |
| S14-NEM-CURp6dist | lme:fresh_v2_noise40_s_n30k_rand | real | robustness | 1 | 20 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CURp6dist__fresh_v2_noise40_s_n30k… |
| S14-NEM-CURp6r4 | lme:fresh_v2_m_A75_r4low | real | m_eval | 1 | 35 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CURp6r4__fresh_v2_m_A75_r4low__rep… |
| S14-NEM-CURr4high | lme:union61_A75_r4high | real | eval | 1 | 61 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CURr4high__union61_A75_r4high__rep… |
| S14-NEM-CURr4low | lme:union61_A72_r4low | real | eval | 1 | 61 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CURr4low__union61_A72_r4low__rep1/… |
| S14-NEM-CURr4low | lme:union61_A75_r4low | real | eval | 2 | 61 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CURr4low__union61_A75_r4low__rep2/… |
| S14-NEM-CURr4low50 | lme:union61_A75_r4low50 | real | eval | 1 | 50 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-CURr4low50__union61_A75_r4low50__r… |
| S14-NEM-FREECOTp3 | lme:union61_A72 | real | eval | 2 | 61 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-FREECOTp3__union61_A72__rep2/20261… |
| S14-NEM-FREECOTp3c | lme:fresh_v2_m_A72 | real | m_eval | 2 | 35 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-FREECOTp3c__fresh_v2_m_A72__rep2/2… |
| S14-NEM-FREECOTp3c | lme:fresh_v2_s_A72 | real | eval | 2 | 35 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-FREECOTp3c__fresh_v2_s_A72__rep2/2… |
| S14-NEM-SCRATCHb3 | lme:union61_A72 | real | eval | 2 | 61 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-SCRATCHb3__union61_A72__rep2/20261… |
| S14-NEM-SCRATCHp3c | lme:fresh_v2_m_A72 | real | m_eval | 2 | 35 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-SCRATCHp3c__fresh_v2_m_A72__rep2/2… |
| S14-NEM-SCRATCHp3c | lme:fresh_v2_s_A72 | real | eval | 2 | 35 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-SCRATCHp3c__fresh_v2_s_A72__rep2/2… |
| S14-NEM-TEMP | lme:union61_A75_temp | real | eval | 1 | 61 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-TEMP__union61_A75_temp__rep1/20261… |
| S14-NEM-TEMPb2 | lme:union61_A72_gold_fill | real | eval | 2 | 61 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-TEMPb2__union61_A72_gold_fill__rep… |
| S14-NEM-TEMPb3 | lme:union61_A72 | real | eval | 2 | 61 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-TEMPb3__union61_A72__rep2/20261211… |
| S14-NEM-TEMPp1 | lme:union61_a72_chrono | real | eval | 2 | 61 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-TEMPp1__union61_a72_chrono__rep2/2… |
| S14-NEM-TEMPp1 | lme:union61_pres_chrono_random | real | eval | 2 | 61 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-TEMPp1__union61_pres_chrono_random… |
| S14-NEM-TEMPp1 | lme:union61_pres_first_random | real | eval | 2 | 61 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-TEMPp1__union61_pres_first_random_… |
| S14-NEM-TEMPp6hl1 | lme:fresh_v2_m_A72_temp | real | m_eval | 2 | 35 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-TEMPp6hl1__fresh_v2_m_A72_temp__re… |
| S14-NEM-TEMPp6hl1 | lme:fresh_v2_m_A75_temp | real | m_eval | 2 | 35 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-TEMPp6hl1__fresh_v2_m_A75_temp__re… |
| S14-NEM-TEMPp6hl1 | lme:fresh_v2_s_A72_temp | real | eval | 2 | 35 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-TEMPp6hl1__fresh_v2_s_A72_temp__re… |
| S14-NEM-TEMPp6tr4 | lme:fresh_v2_m_A72_tempr4low | real | m_eval | 1 | 35 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-TEMPp6tr4__fresh_v2_m_A72_tempr4lo… |
| S14-NEM-TEMPp6tr4 | lme:fresh_v2_m_A75_tempr4low | real | m_eval | 1 | 35 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-TEMPp6tr4__fresh_v2_m_A75_tempr4lo… |
| S14-NEM-TEMPp6tr4 | lme:fresh_v2_s_A72_tempr4low | real | eval | 1 | 35 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-TEMPp6tr4__fresh_v2_s_A72_tempr4lo… |
| S14-NEM-WORDSb3 | lme:union61_A72 | real | eval | 2 | 61 | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-NEM-WORDSb3__union61_A72__rep2/2026121… |
| S14-PACK-A72-M | lme:fresh_v2_m | pack-only | eval | 2 |  | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-PACK-A72-M__fresh_v2_m-oracle/20261130… |
| S14-PACK-A72-M | lme:fresh_v2_noise40_m | pack-only | robustness | 3 |  | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-PACK-A72-M__fresh_v2_noise40_m-noise30… |
| S14-PACK-A72-M | lme:hard30 | pack-only | screen | 1 |  | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-PACK-A72-M__hard30-oracle/20261201_094… |
| S14-PACK-A72-M | lme:union61 | pack-only | eval | 1 |  | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-PACK-A72-M__union61/20261201_094458 |
| S14-PACK-A72-S | lme:fresh_v2_noise40_s | pack-only | robustness | 3 |  | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-PACK-A72-S__fresh_v2_noise40_s-noise30… |
| S14-PACK-A72-S | lme:fresh_v2_s | pack-only | eval | 2 |  | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-PACK-A72-S__fresh_v2_s-oracle/20261130… |
| S14-PACK-A75-M | lme:fresh_v2_m | pack-only | eval | 2 |  | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-PACK-A75-M__fresh_v2_m-oracle/20261130… |
| S14-PACK-A75-M | lme:union61 | pack-only | eval | 5 |  | accuracy |  | A75-M Q3 vs Q0+3: ALL +3, ANY +2; A72-M Q3 v… | Q3 to reader (queued Day 3); Q1 and Q7 not | session-level recall, not evidence-turn recall; Q7 par… | results/lme/S14-PACK-A75-M__union61-pack4x/20261206_19… |
| S14-R3-probe | lme:unknown | real | unknown | 3 |  | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-R3-probe/20261202_201525 |
| S14-X1-NOTES-ERN | lme:dev_x30 | pack-only | eval | 1 |  | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-X1-NOTES-ERN__dev_x30__rep1/20261202_0… |
| S14-X2-NOTES-ERN | lme:dev_x30 | pack-only | eval | 1 |  | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S14-X2-NOTES-ERN__dev_x30__rep1/20261204_0… |
| S15-PACK-A72-M-gold_fill | lme:union61_A72_gold_fill | pack-only | eval | 2 |  | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S15-PACK-A72-M__union61_A72_gold_fill/2026… |
| S15-PACK-NOCTX | lme:union61_noctx | pack-only | eval | 1 |  | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S15-PACK-NOCTX__union61_noctx/20261210_230… |
| S16-PACK-a72-chrono | lme:union61_a72_chrono | pack-only | eval | 2 |  | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S16-PACK-A72-M__union61_a72_chrono/2026121… |
| S16-PACK-dose0-hard | lme:union61_dose0_hard | pack-only | eval | 3 |  | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S16-PACK-A72-M__union61_dose0_hard/2026121… |
| S16-PACK-dose0-random | lme:union61_dose0_random | pack-only | eval | 3 |  | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S16-PACK-A72-M__union61_dose0_random/20261… |
| S16-PACK-dose10-hard | lme:union61_dose10_hard | pack-only | eval | 3 |  | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S16-PACK-A72-M__union61_dose10_hard/202612… |
| S16-PACK-dose10-random | lme:union61_dose10_random | pack-only | eval | 3 |  | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S16-PACK-A72-M__union61_dose10_random/2026… |
| S16-PACK-dose2-random | lme:union61_dose2_random | pack-only | eval | 3 |  | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S16-PACK-A72-M__union61_dose2_random/20261… |
| S16-PACK-dose20-random | lme:union61_dose20_random | pack-only | eval | 3 |  | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S16-PACK-A72-M__union61_dose20_random/2026… |
| S16-PACK-dose5-random | lme:union61_dose5_random | pack-only | eval | 3 |  | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S16-PACK-A72-M__union61_dose5_random/20261… |
| S16-PACK-pres-chrono-hard | lme:union61_pres_chrono_hard | pack-only | eval | 2 |  | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S16-PACK-A72-M__union61_pres_chrono_hard/2… |
| S16-PACK-pres-chrono-random | lme:union61_pres_chrono_random | pack-only | eval | 2 |  | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S16-PACK-A72-M__union61_pres_chrono_random… |
| S16-PACK-pres-first-hard | lme:union61_pres_first_hard | pack-only | eval | 2 |  | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S16-PACK-A72-M__union61_pres_first_hard/20… |
| S16-PACK-pres-first-random | lme:union61_pres_first_random | pack-only | eval | 2 |  | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S16-PACK-A72-M__union61_pres_first_random/… |
| S16-PACK-pres-last-hard | lme:union61_pres_last_hard | pack-only | eval | 2 |  | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S16-PACK-A72-M__union61_pres_last_hard/202… |
| S16-PACK-pres-last-random | lme:union61_pres_last_random | pack-only | eval | 2 |  | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S16-PACK-A72-M__union61_pres_last_random/2… |
| S16-PACK-pres-shuffled-hard | lme:union61_pres_shuffled_hard | pack-only | eval | 2 |  | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S16-PACK-A72-M__union61_pres_shuffled_hard… |
| S16-PACK-pres-shuffled-random | lme:union61_pres_shuffled_random | pack-only | eval | 2 |  | accuracy |  |  |  | primary metric unavailable (proxy/EVREC/no scored accu… | results/lme/S16-PACK-A72-M__union61_pres_shuffled_rand… |

## LME matrix (preferred real/replay over proxy/fake where available)

| method \ set | d12_debug8 | d12_smoke3 | date_shift_debug8 | date_shift_smoke3 | debug8 | deep_gold_a75 | deletion_debug8 | deletion_smoke3 | dev_debug8_pack | dev_x30 | dev_x30_temp_ref | dev_x30_x1_notes | dev_x30_x2_notes | distractors_debug8 | distractors_smoke3 | fresh40 | fresh_v1 | fresh_v2_m |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A01 |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A02 |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A03 |  |  |  |  | 0.75 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A04 |  |  |  |  | 0.12 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A05 |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A06 |  |  |  |  | 0.50 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A07 |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A08 |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A09 |  |  |  |  | 0.75 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A10 |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A11 |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A12 |  |  |  |  | 0.38 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A13 |  |  |  |  | 0.00 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A14 |  |  |  |  | 1.00 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A15 |  |  |  |  | 1.00 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A16 |  |  |  |  | 1.00 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A17 |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A18 |  |  |  |  | 0.00 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A18-pre |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A19 |  |  |  |  | 0.00 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A20 |  |  |  |  | 1.00 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A21 |  |  |  |  | 1.00 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A22 |  |  |  |  | 0.00 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A23 |  |  |  |  | 1.00 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A24 |  |  |  |  | 1.00 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A25 |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A26 |  |  |  |  | 1.00 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A27 |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A28 |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A29 |  |  |  |  | 0.75 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A30 |  |  |  |  | 0.75 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A31 |  |  |  |  | 0.75 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A32 |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A33 |  |  |  |  | 0.75 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A34 |  |  |  |  | 0.50 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A35 |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A36 |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A37 |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A38 |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A39 |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A40 |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A41 |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A42 |  |  |  |  | 1.00 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A43 |  |  |  |  | 1.00 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A44 |  |  |  |  | 1.00 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A45 |  |  |  |  | 1.00 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A46 |  |  |  |  | 0.00 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A47 |  |  |  |  | 0.75 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A48 |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A49 |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A50 |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A51 |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A52 |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A53 |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A54 |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A56 |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A59 |  | 1.00 |  |  | 1.00 |  |  |  |  |  |  |  |  |  | 1.00 |  |  |  |
| A59-pre |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A60 |  |  |  |  | 0.38 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A61 |  |  |  |  | 0.00 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A61-pre |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A62 |  |  |  |  | 1.00 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A63 |  |  |  |  | 1.00 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A64 |  |  |  |  | 1.00 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A64-retrieval |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A71 |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A72 |  | 1.00 |  | 1.00 | 0.75 |  |  | 1.00 |  |  |  |  |  |  | 1.00 |  | 0.78 |  |
| A72B | proxy | proxy | proxy | proxy | proxy |  | proxy | proxy |  |  |  |  |  | proxy | proxy |  |  |  |
| A73 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A74 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A75 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A76 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A77 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A78 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A79 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A80 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A81 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A82 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S12-A53 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S12-A71 |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S12-COMB |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S12-CON |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S12-CUE |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S12-CUR |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S12-ENUM |  |  |  |  | 0.25 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S12-HARD |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S12-JSON |  |  |  |  | 0.25 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S12-REASON-CUE |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S12-REASON-CUR |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S12-TEMP |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S13-COMB |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S13-CON |  |  |  |  | 0.88 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S13-CUR-RERUN |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  | 0.90 | 0.75 |  |
| S13-CUR-RERUN-2 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 0.75 |  |
| S13-D2 |  |  |  |  | 0.25 | 0.08 |  |  |  |  |  |  |  |  |  |  |  |  |
| S13-E2 |  |  |  |  | 0.62 | 0.33 |  |  |  |  |  |  |  |  |  |  |  |  |
| S13-REASON-CUE |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S13-SCRATCH-ONLY |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  |  | 0.80 |  |
| S13-SCRATCH-SOFT |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S13-TEMP |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  | 0.97 | 0.78 |  |
| S13-TEMP-2 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 0.72 |  |
| S13-TEMP-WORDS-ONLY |  |  |  |  | 0.62 |  |  |  |  |  |  |  |  |  |  |  | 0.80 |  |
| S14-ERN-CUR |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S14-ERN-CURb1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S14-ERN-CURgold |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S14-ERN-CURp1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S14-ERN-TEMP |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S14-ERN-TEMPp6hl1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S14-G0-NEM |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S14-G3-NEM |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S14-NEM-CUR |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S14-NEM-CURb1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S14-NEM-CURb2 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S14-NEM-CURgold |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S14-NEM-CURp1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S14-NEM-CURp2 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S14-NEM-CURp2b |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S14-NEM-CURp6 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S14-NEM-CURp6dist |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S14-NEM-CURp6r4 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S14-NEM-CURr4high |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S14-NEM-CURr4low |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S14-NEM-CURr4low50 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S14-NEM-FREECOTp3 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S14-NEM-FREECOTp3c |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S14-NEM-SCRATCHb3 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S14-NEM-SCRATCHp3c |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S14-NEM-TEMP |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S14-NEM-TEMPb2 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S14-NEM-TEMPb3 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S14-NEM-TEMPp1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S14-NEM-TEMPp6hl1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S14-NEM-TEMPp6tr4 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S14-NEM-WORDSb3 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S14-PACK-A72-M |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | pack-only |
| S14-PACK-A72-S |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S14-PACK-A75-M |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | pack-only |
| S14-R3-probe |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S14-X1-NOTES-ERN |  |  |  |  |  |  |  |  |  | pack-only |  |  |  |  |  |  |  |  |
| S14-X2-NOTES-ERN |  |  |  |  |  |  |  |  |  | pack-only |  |  |  |  |  |  |  |  |
| S15-PACK-A72-M-gold… |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S15-PACK-NOCTX |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S16-PACK-a72-chrono |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S16-PACK-dose0-hard |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S16-PACK-dose0-rand… |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S16-PACK-dose10-hard |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S16-PACK-dose10-ran… |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S16-PACK-dose2-rand… |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S16-PACK-dose20-ran… |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S16-PACK-dose5-rand… |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S16-PACK-pres-chron… |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S16-PACK-pres-chron… |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S16-PACK-pres-first… |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S16-PACK-pres-first… |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S16-PACK-pres-last-… |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S16-PACK-pres-last-… |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S16-PACK-pres-shuff… |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S16-PACK-pres-shuff… |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |

_Matrix truncated to 18 of 100 LME sets for readability; full data in `evaluations.csv`._
