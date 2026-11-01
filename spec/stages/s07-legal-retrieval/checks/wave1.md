# Wave-1 BM25

This is the harness reference (fixed 500, overlap 0, Lucene, Snowball), not a reproduction of the field-guide table. Four mini-gate cells sit outside ±1 point. See `checks/gate.md`.

Columns named privacy, contractnli, maud, and cuad are separate per-benchmark indexes. `all` is one shared index over that language's mini documents. It is not the mean of the source columns. English reference source cells average about 40.5; the shared index is 33.5.

Recall is character recall@64, in percent. Russian headlines drop short documents (CUAD n=19, all n=39). One val80 Russian query is on a short document, `legalbench-rag-8fae7d75-c219-47de-a075-8892dcedff40`.

Order: val80 English reference, shared index, n=80: FC4 25, FC2 24, ok 15, FC5 8, FC6 6, FC1 1, partial 1. FC4 and FC2 are tied, so B1 (longer windows) and B3 (clause, max 2000) are the boundary arms, and C1 is the wrong-clause arm. D3/D4 are in `checks/dense.md`. FC5 counts are not safe input to an xref arm: on the per-benchmark reference, 4 of 9 FC5 labels match a section number only in another document. `maud:1113` is recall 0 on the Eidos/BridgeBio agreement, while `section 7.1` is retrieved from `maud/Select_Bancorp_Inc_First_Bancorp.txt`.

## Why

Reference precision@64 stays at 0.10–1.03, and mean retrieved tokens stay near 6–7k. The metric is not swallowing whole documents.

B1-2000 raises English all-set recall from 33.5 to 67.6. Privacy reaches 100 on n=20 because a 2000-character window plus 64 hits covers those short policies (mean retrieved tokens 23,678). Precision stays at 1.14, so the gain is coverage, not a double-counted score.

B3-2000 moves the same way (all-set 60.7) with tokens near 20k. It is the clause chunker, not a second copy of B1: MAUD, which has headings (mean 62 per mini doc), goes 5.9 → 15.9, while B1-2000 on MAUD is 17.0.

C1-path keeps tokens near 6k, so it is not a bigger chunk. English all-set recall goes 33.5 → 62.0, and MAUD goes 5.9 → 38.3. The prefix is the filename title plus the heading path when the parser finds one. Twelve of 18 ContractNLI mini docs and 12 of 29 CUAD mini docs have no detected heading, so on those files the only new text is the title. Russian CUAD goes the other way, 47.1 → 38.4, while Russian ContractNLI goes 55.1 → 83.4.

D6 is split. **D6-route** changes only `route` (full query inside the routed document). **D6-short** parents on D6-route and changes `query` to the text after `;`. The old `D6-doc1` folder is the short variant and is held.

D6-route is the largest one-factor English gain on the shared index (33.5 → 82.8). D6-short reaches 86.5. The router picked the gold document on 79 of 80 queries. The one miss stays a miss: `legalbench-rag-1889de1b-1b93-42ea-9e3d-74cae4351ca5`, recall 0. On MAUD, route is 43.8 and short is 57.8 — the extra 14 points are the query rewrite. On Russian, route (95.0) beats short (91.2). Privacy precision rises to 6.04 with mean tokens ~4k because the chosen document is short.

B1-2000 moves FC4→ok 21 times on the shared index. Its recall gain is real and the retrieved text is about 26k tokens, against about 6.6k for the reference.

B2-500 is 4.2 points under the reference on the shared index. The paired interval crosses zero, so that dip is not a result at n=80.

Russian stems beat raw forms on CUAD (47.1 vs 27.3; the paired interval stays negative). Lemmas match stems on ContractNLI (55.5 vs 55.1). On CUAD the lemma point estimate is 41.0 vs 47.1, and that interval crosses zero at n=19.

| Arm | Lang | privacy | contractnli | maud | cuad | all |
|---|---|---|---|---|---|---|
| reference | en | 30.2 | 63.0 | 5.9 | 62.8 | 33.5 |
| B3-2000 | en | 98.1 | 80.0 | 15.9 | 90.4 | 60.7 |
| C1-path | en | 56.0 | 89.9 | 38.3 | 77.7 | 62.0 |
| B1-1000 | en | 69.2 | 75.5 | 9.4 | 68.8 | 52.5 |
| B1-2000 | en | 100.0 | 95.0 | 17.0 | 90.6 | 67.6 |
| B2-500 | en | 25.3 | 63.1 | 3.3 | 49.8 | 29.4 |
| D6-route | en | 100.0 | 95.0 | 43.8 | 92.5 | 82.8 |
| D6-short | en | 100.0 | 95.0 | 57.8 | 93.2 | 86.5 |
| reference | ru |  | 55.1 |  | 47.1 | 48.0 |
| B3-2000 | ru |  | 92.7 |  | 63.8 | 71.8 |
| C1-path | ru |  | 83.4 |  | 38.4 | 57.5 |
| B1-1000 | ru |  | 79.4 |  | 57.5 | 64.8 |
| B1-2000 | ru |  | 89.5 |  | 74.4 | 75.1 |
| B2-500 | ru |  | 53.7 |  | 36.1 | 42.1 |
| D6-route | ru |  | 100.0 |  | 89.7 | 95.0 |
| D6-short | ru |  | 100.0 |  | 82.0 | 91.2 |
| D2-raw | ru |  | 52.0 |  | 27.3 | 35.1 |
| D2-lemma | ru |  | 55.5 |  | 41.0 | 48.2 |

debug16 shared-index (n=16 EN / 8 RU), wins = recall@64 ≥ 0.95: reference 27.8 (4 wins) / 17.9 (1); B1-2000 56.6 (8) / 53.8 (4); D6-route 64.5 (9) / 86.6 (6); D6-short 75.0 (11) / 86.4 (6). Side-by-side: `checks/debug16-inspect.md`.
