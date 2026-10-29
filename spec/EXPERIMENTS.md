# Experiments Log

Append-only. Never rewrite past rows; correct with a new row that references the old ID.
A row is written only after `audit-experiment-results` (or the stage orchestration says the batch does not need it).

## Debug gate

| ID | Date | Goal / Hypothesis | Set | Key Config | Main Metric | Delta | Verdict | Run ID | Evidence | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A02-debug8 | 2026-10-28 | Oracle context is an upper bound; abstention item refused | debug8 | reader nemotron-3.5-super-vl:free, judge laguna-s-2.1 | acc 0.75 (6/8) | — | Promising | A02/20261028_165357 | `results/lme/A02/20261028_165357` | TR 11 vs 15 weeks; MS clothing 2 vs 3 |
| A02-rejudge-free | 2026-10-28 | Free judge labels match paid on stored A02 answers | debug8 | judge laguna-s-2.1:free | acc 0.75 | 0 vs paid | Keep | A02/20261028_165357 | `…/rejudge_free.json` | 0 reader calls |
| stage2-S-debug8 | 2026-10-28 | All 46 arches Gate0+Gate1 on S (A02 oracle) | debug8 | setting=s, free reader+judge | A01/A03/A05=0.75; A04=0.125; fact writers ~0.125 | vs closed book | Promising / mixed | A01–A46 latest real | `analysis/story/index.html` | n=8 smoke only |
| stage2-closeout | 2026-10-29 | Live replay A26/A43/A44 after budget day | debug8 | free judge; B-CRUD batched | all 0.125 | — | Done | A26/001443, A43/005326, A44/005031 | those run dirs | A43 needed `batch: true` |

Conclusion: on debug8/S, full-history and BM25 can match the oracle ceiling; closed book and weak extractors collapse. n=8 is too thin to rank the 500.
