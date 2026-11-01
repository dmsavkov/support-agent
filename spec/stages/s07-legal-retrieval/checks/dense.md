# D3 / D4

Same val80 queries and the same 500-character chunks as the BM25 wave. One E5 embedding of each language's mini corpus. Source columns are per-benchmark indexes. `all` is the shared mini index, not the mean of the source columns. The BM25 reference here is the harness reference, not the field-guide table. Russian headlines drop one short CUAD query (n=19). The 20-row D3 CUAD recall is 69.5; the file stores the 19-row headline 72.9 and does not store an unfiltered field.

| Arm | Lang | privacy | contractnli | maud | cuad | all |
|---|---|---|---|---|---|---|
| D3-e5 | en | 64.4 | 65.8 | 25.0 | 58.3 | 50.5 |
| D4-rrf | en | 57.9 | 72.5 | 19.7 | 58.3 | 49.9 |
| D3-e5 | ru |  | 56.5 |  | 72.9 | 64.4 |
| D4-rrf | ru |  | 64.9 |  | 66.6 | 60.5 |

## Why

Same 500-character chunks as the BM25 reference. English mean retrieved tokens stay near 6.0–6.5k, so the recall change is rank, not chunk size. Russian windows are the same length and encode to about 13.6k cl100k tokens.

Against the English reference all-set (33.5), E5 reaches 50.5. The gain is PrivacyQA 30.2 → 64.4 and MAUD 5.9 → 25.0. The MAUD paired interval stays positive. The CUAD dip, 62.8 → 58.3, has an interval that crosses zero at n=20. ContractNLI moves 63.0 → 65.8. Precision stays 0.47–2.92. On the shared index E5 moves FC2→ok only 2 times, and moves FC2→FC5 7 times, so this is not an FC2 fix.

RRF is not above the better of the two inputs on the English all-set: 49.9 versus E5 50.5 and BM25 33.5. It does beat both on ContractNLI (72.5 versus 65.8 and 63.0) and loses some of the E5 gain on PrivacyQA (57.9 versus 64.4) and MAUD (19.7 versus 25.0). CUAD stays at 58.3. The "at least the best single" expectation holds on ContractNLI and not on the all-set.

Russian E5 lifts CUAD from 47.1 to 72.9 and leaves ContractNLI almost unchanged (55.1 → 56.5). RRF then lifts ContractNLI to 64.9 and brings CUAD back to 66.6. All-set: reference 48.0, E5 64.4, RRF 60.5. Zero LLM calls.