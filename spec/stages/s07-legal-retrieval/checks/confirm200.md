# confirm200 — shared mini index

Held-out 200 English / 100 Russian queries (RU headline drops short docs). Arms chosen after the debug16 results audit: D6-short, D6-route, B1-2000, plus the harness reference. 0 LLM calls. Predictions are one `index=all` row per qid.

Do not collapse to “short wins.” MAUD still drives the EN short−route gap; both D6 arms stay in the reading set.

## Recall@64

| Arm | Lang | privacy | contractnli | maud | cuad | all |
|---|---|---|---|---|---|---|
| reference | en | 51.0 | 61.3 | 1.8 | 45.9 | 34.4 |
| B1-2000 | en | 96.2 | 92.7 | 18.2 | 79.7 | 64.2 |
| D6-route | en | 98.8 | 96.0 | 43.4 | 84.1 | 80.1 |
| D6-short | en | 98.9 | 96.0 | 63.2 | 84.1 | 85.0 |
| reference | ru |  | 59.3 |  | 37.8 | 46.2 |
| B1-2000 | ru |  | 91.6 |  | 70.9 | 78.1 |
| D6-route | ru |  | 94.0 |  | 81.5 | 87.9 |
| D6-short | ru |  | 94.0 |  | 86.0 | 90.1 |

## Runs

| Arm | Lang | Folder |
|---|---|---|
| D6-short | en | `results/legal/D6-short/en/confirm200/20261101_163317` |
| D6-short | ru | `results/legal/D6-short/ru/confirm200/20261101_163323` |
| D6-route | en | `results/legal/D6-route/en/confirm200/20261101_163355` |
| D6-route | ru | `results/legal/D6-route/ru/confirm200/20261101_163400` |
| B1-2000 | en | `results/legal/B1-2000/en/confirm200/20261101_163434` |
| B1-2000 | ru | `results/legal/B1-2000/ru/confirm200/20261101_163442` |
| reference | en | `results/legal/reference/en/confirm200/20261101_163514` |
| reference | ru | `results/legal/reference/ru/confirm200/20261101_163519` |

## Notes

- EN all: short 85.0 > route 80.1 > B1 64.2 > reference 34.4. MAUD: short 63.2 vs route 43.4 (+19.8).
- RU all (n=98): short 90.1 > route 87.9 > B1 78.1 > reference 46.2. Unlike val80, short leads on RU here too.
- B1-2000 stays useful as the non-routed arm (debug16 FC1 regression on `…27e81751…`).
- Side-by-side mechanism write-up (full mini tops): `checks/debug16-inspect.md`.
