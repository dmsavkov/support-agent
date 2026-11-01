# Reference gate — harness baseline

The reference is accepted as the **harness baseline**, not a reproduction of the field-guide table. It stays fixed 500-character windows, overlap 0, bm25s Lucene (k1=1.5, b=0.75), lowercase `\w+`, Snowball. Run `results/legal/gate/20261031_232452`. 0 LLM calls. `pass: false`.

## Four documented misses (outside ±1)

| Cell | Measured R@64 | Field-guide | Δ |
|---|---|---|---|
| EN CUAD | 45.79 | 48.1 | −2.31 |
| RU Snowball ContractNLI | 56.42 | 54.9 | +1.52 |
| RU Snowball CUAD | 35.23 | 38.4 | −3.17 |
| RU raw CUAD | 23.12 | 24.6 | −1.48 |

These misses are recorded, not retuned. Later arm gaps are gaps versus this harness, not versus the published baseline on the missed cells.

## EN reference

| Set | n | R@64 | expected | P@64 | fully covered | top class |
|---|---|---|---|---|---|---|
| privacy_qa | 194 | 48.3 | 48.2 | 1.58 | 23.7 | FC4 101 |
| contractnli | 194 | 65.1 | 65.0 | 0.92 | 41.2 | ok 80 |
| maud | 194 | 4.7 | 5.4 | 0.17 | 1.0 | FC2 96 |
| cuad | 194 | 45.8 | 48.1 | 0.79 | 29.9 | FC2 71 |
| all | 776 | 34.4 | 35.0 | 0.72 | 19.1 | FC2 267 |

## RU Snowball, short docs excluded

| Set | n | R@64 | expected | P@64 | fully covered | top class |
|---|---|---|---|---|---|---|
| contractnli | 194 | 56.4 | 54.9 | 0.91 | 35.1 | ok 68 |
| cuad | 186 | 35.2 | 38.4 | 0.72 | 17.2 | FC2 80 |

## RU raw, short docs excluded

| Set | n | R@64 | expected | P@64 | fully covered | top class |
|---|---|---|---|---|---|---|
| contractnli | 194 | 46.8 | 47.2 | 0.76 | 25.3 | FC4 57 |
| cuad | 186 | 23.1 | 24.6 | 0.46 | 9.7 | FC2 107 |

Probes that were not adopted (would change the written reference or a different task): `method=robertson` ContractNLI 63.17; bm25s stopwords 66.56; recursive-500 CUAD 41.29; overlap-100 CUAD 48.36; single-document CUAD 88.4.
