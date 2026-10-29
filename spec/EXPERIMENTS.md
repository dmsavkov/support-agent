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
| stage2-S-debug8-INVALID | 2026-10-29 | Prior Gate1 rows invalid as method evidence | debug8 | cites HANDOFF T01–T11 | — | — | Invalid | refs stage2-S-debug8 | `context/v1/HANDOFF-technical-issues-stage2.md` | writers=A04; ablations no-ops |
| s02-G1-bounds | 2026-10-29 | G1 bounds after harness fix | debug8 | pinned gate_s02 | A01/A02/A03=0.625; A04=0.125 | — | Pending audit | pins G1 | `results/lme/gate_s02.json` | free judge; recall n/a F-FULL |
| s02-G2-retrieval | 2026-10-29 | G2 retrieval after harness fix | debug8 | pinned | A05=0.625 A09=0.75 A06=0.5 | vs A04 | Pending audit | pins G2 | gate_s02 | PROXY dense=hash |
| s02-G3-units | 2026-10-29 | G3 units/store-all | debug8 | pinned | A11/A17/A25=0.625 A12=0.375 | — | Pending audit | pins G3 | gate_s02 | |
| s02-G4-query | 2026-10-29 | G4 query add-ons | debug8 | pinned | A29/A30/A31=0.75; A27/A28=0.625 | — | Pending audit | pins G4 | gate_s02 | D-TIME heuristic window |

Conclusion: prior stage2-S-debug8 ledger rows are invalid (T25). Fresh G1–G4 pins exist after W1 fixes; formal `audit-experiment-results` still required before treating them as closed. G5–G9 await next UTC budget day.
