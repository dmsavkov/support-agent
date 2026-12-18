# Phase 0 — G0/G3 failure relabel

Gold remapped ids from **A75** pack (the pack G0/G3 used). G3 = `full30` (24) ∪ `full30_tail` (6) = 30.

## Harness buckets (`lme/s14_agent.classify`)

| run | n | correct | evidence_not_opened | found_but_wrong | stopped_too_early | other |
|-----|--:|--------:|--------------------:|----------------:|------------------:|------:|
| G0 | 30 | 7 | 23 | 0 | 0 | 0 |
| G3 | 30 | 9 | 21 | 0 | 0 | 0 |

## Presentation buckets (opened / cited / wrong)

| run | n | correct | never_opened_gold | opened_not_cited | opened_cited_still_wrong | gold_unresolved |
|-----|--:|--------:|------------------:|-----------------:|-------------------------:|----------------:|
| G0 | 30 | 7 | 10 | 3 | 10 | 0 |
| G3 | 30 | 9 | 8 | 4 | 9 | 0 |

Harness `evidence_not_opened` ≈ presentation `never_opened_gold`. `found_but_wrong` would map to opened(+cited) still wrong; count was **0** in these logs.

JSON: `p0-agent-relabel.json`.
