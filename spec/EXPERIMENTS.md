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
| s02-G1-bounds | 2026-10-29 | G1 bounds after harness fix | debug8 | pinned gate_s02 | A01/A02/A03=0.625; A04=0.125 | — | Keep (caveats) | old G1 audit | superseded for A03 by s02-G1-bounds-v2 |
| s02-G1-bounds-v2 | 2026-10-30 | G1 after A03 JSON path fix | debug8 | A03=`20261030_101354`; A01/A02/A04 prior | A01/A02=0.625; A03=0.75; A04=0.125 | vs A01 | Keep (caveats) | `audits/2026-10-30-audit-experiment-results-G1.md` | A03 CoN+JSON both live; +1/8 on truncated `a89d7624` — attribution yes, clean acc delta no |
| s02-G2-retrieval | 2026-10-29 | G2 retrieval after harness fix | debug8 | pinned | A05=0.625 A09=0.75 A06=0.5 | vs A04 | Keep (caveats) | pins G2 | `audits/2026-10-29-audit-experiment-results-G2.md` | PROXY dense/rerank; A10 λ=0.7 from resolved config |
| s02-G3-units | 2026-10-29 | G3 units/store-all | debug8 | pinned git_sha 2a9eec35 | A11/A17/A25=0.625 A12=0.375 | — | Partial keep | pins G3 | `audits/2026-10-29-audit-experiment-results-G3.md` | A11/A12/A17 OK; A25 PROXY relabeled + positional core note; group NOT TRUSTWORTHY until clean |
| s02-G4-query | 2026-10-29 | G4 query add-ons | debug8 | pinned git_sha 2a9eec35 | A29/A30/A31=0.75; A27=0.625; A28 hold | — | Partial keep | old G4 audit | superseded for A28 by s02-G4-query-v2 |
| s02-G4-query-v2 | 2026-10-30 | G4 after A28 harness fix | debug8 | A28=`20261030_101258`; A27/A29–A31 prior pins | A27/A28=0.625; A29/A30/A31=0.75 | vs A07 | Keep (caveats) | `audits/2026-10-30-audit-experiment-results-G4.md` | A28 ≠A07 on 2/8; A27 answers≡A07 retrieval≠; A29 hyde_texts missing on old pin; warm A28 query cache |
| s02-A28-D-TIME | 2026-10-29 | D-TIME must change retrieval vs A07 | debug8 | pin A28/20261029_162541 | retrieval identical 8/8 | vs A07 | Invalid / hold | A28 old pin | audit G4 #2 | superseded by s02-A28-D-TIME-v2 |
| s02-A28-D-TIME-v2 | 2026-10-30 | D-TIME filter always-on + ≤28d clamp | debug8 | A28/20261030_101258 | retrieval ≠ A07 on 2/8; acc 0.625 | vs A07 | Keep (caveats) | G4 audit 2026-10-30 | empty `370a8ff4`; moved `26bdc477`; no TR lift claim; warm query cache |
| s02-A03-json-v2 | 2026-10-30 | F-FULL honours json via assemble_memory | debug8 | A03/20261030_101354 | acc 0.75; JSON in prompts | vs A01 | Keep (caveats) | G1 audit 2026-10-30 | CoN+JSON attributable; truncated flip on `a89d7624` |
| s02-G5-context | 2026-10-30 | G5 context ablations vs A07 | debug8 | A32–A33 prior; A34–A37=`20261030_1036*` | A32/A35–A37=0.625; A33=0.75; A34=0.5 | vs A07 | Keep (caveats) | `audits/2026-10-30-audit-experiment-results-G5.md` | A35 JSON live null answers; A33=k10+position compound; no ranking on n=8; A37 nested memory tags |
| s02-G6-answer | 2026-10-30 | G6 answer/abstain vs A07 | debug8 | A38–A41=`20261030_1206*`/`1207*`/`1208*`/`1209*` | all 0.625 | vs A07 | Keep (caveats) | `audits/2026-10-30-audit-experiment-results-G6.md` | A38 CoT prompt null; A39 verbal conf live; A40 SC diversifies 4/8; A41 score conf live thr never fires; no accuracy claims |

| s02-G7-canary | 2026-10-30 | G7 writer canary smoke (1-qid) | canary `3d86fd0a` | A13=`134013`…A24=`134306` | n=1 only | — | Canary OK (caveats) | `audits/2026-10-30-audit-experiment-results-G7.md` | TRUSTWORTHY WITH CAVEATS; A20≡A15 methods; no pin/Keep/debug8 |
| s02-G8-canary | 2026-10-30 | G8 after CRUD trunc→per-session→`#f0` fix | canary | A18=`163623` A19=`164240` A21=`154406` A22=`154419` A23=`154425` A26=`154433` | n=1; trunc=0; multi-`#fN` store | — | Canary OK (caveats) | `audits/2026-10-30-audit-experiment-results-G8.md` | `#f0` fixed; A18/A19 abstain w/ recall=1.0 (dense); A21 reflect debt; no pin/Keep |
| s02-G9-canary | 2026-10-30 | G9 after `#f0` fix | canary | A42=`154800` A43=`164305` A44=`164318` A45=`155106` A46=`155117` | A43/A44 correct IE; trunc=0; store 575 | — | Canary OK (caveats) | `audits/2026-10-30-audit-experiment-results-G9.md` | TRUSTWORTHY WITH CAVEATS; A44 D-TIME gate FP vs verbal; A46 graph abstain; no pin/Keep |

| s02-G7-ultra-partial | 2026-10-31 | G7 debug8 on ultra after VL down; ≤200 post-UTC | debug8+canary | A13=`230249` A14=`000100` A24=`234049`; A15/A16/A20 canary | A13 acc 0.375 parse_fail 14%; A14 full; A24 full | — | Partial (caveats) | `audits/2026-10-31-audit-experiment-results-G7-ultra-partial.md` | TRUSTWORTHY WITH CAVEATS; no pin; A20≡A15; A15/A16 canary-only |

Conclusion: G1–G6 audited **TRUSTWORTHY WITH CAVEATS** on debug8/S (attribution, not ranking). G7–G9 **1-qid canary loops complete** (experiment+trajectory; G9 traj **CONTINUE**). Harness: per-session B-CRUD, truncation gate, unique `#fN` ADD ids, `store.jsonl` dumps. Open debts before any debug8/pin: A20≡A15, A21 reflect, A18/A19 dense ranking, A44 D-TIME gate carve-out. **No G7–G9 debug8 fulls / pins / Keep until human asks** (no val40). Merge vehicle: PR #11 (resolve vs master).
