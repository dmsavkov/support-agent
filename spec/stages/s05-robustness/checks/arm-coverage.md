# s05 arm coverage

Source: `canaries.json`, `evrec/*`, audits, `acceptance-offline.json`.
UTC day `2026-10-31`. Judge locked: Gemma 4 31B (`:free`) → 26B free fallback. Budget count **249** (STOP real canaries without AP8).

EVREC is FakeLLM/proxy (`real_calls=0`). Canary accuracy is 1-qid smoke — not a claim.
Early A72 mutation canaries used Laguna (pre-SC8); post-SC8 canaries use Gemma.

| Arm | Bench | smoke3 EVREC | debug EVREC | A72 canary | A59 canary | Audit | Overall |
|---|---|---|---|---|---|---|---|
| clean (baseline) | smoke3 + debug8 | 1.000 (n=3) | 0.875 (n=8) | done · Laguna · acc 1.0 · 2 calls | done · Gemma 26b fb · acc 1.0 · write hits 6 | baseline | complete |
| deletion | smoke3 3/3; debug8 kept 4/8 | 0.000 recall_at_k (n=3) | 0.000 recall_at_k (n=4) | done · Laguna · acc 1.0 · 2 calls | not required (D1 batch miss) | TRUSTWORTHY WITH CAVEATS · r1 | complete · kept-subset; AP6 |
| distractors | smoke3 + debug8 full | 1.000 (n=3) | 0.875 (n=8) Δ0 | done · Laguna · acc 1.0 · 2 calls | done · Gemma 26b fb · acc 1.0 · write hits 6 + 1 insert | TRUSTWORTHY WITH CAVEATS · r1 | complete |
| noise L1–L2 | smoke3 + debug8 full | 1.000 (n=3) | 0.875 (n=8) Δ0 | done · Laguna · acc 1.0 · 2 calls | done · Laguna · acc 1.0 · write hits 0 (D5) | TRUSTWORTHY WITH CAVEATS · r1 | complete · D5; AP7 |
| date_shift (+400d) | smoke3 kept 2/3; debug8 kept 4/8 | 1.000 (n=2) | 1.000 (n=4) | done · Laguna · acc 1.0 · 2 calls | n/a (date rewrite write miss) | TRUSTWORTHY WITH CAVEATS · r1 | complete · kept-subset; AP6 |
| d12 paraphrase | smoke3 + debug8 full | 1.000 (n=3) | 0.875 (n=8) Δ0 | done · Gemma 26b fb · acc 1.0 · 2 calls | done · Gemma→lightning fb · acc 1.0 · write hits 6 · 2 calls | TRUSTWORTHY WITH CAVEATS · r2 | complete |
| LongMemEval-M | m_smoke3 + m_debug8 | 1.000 (n=3) | 0.875 (n=8) | done · Gemma 31B · acc 1.0 · 2 calls | n/a | TRUSTWORTHY WITH CAVEATS · r1 | complete |
| LoCoMo smoke3 | 3 stratified | 0.333 scored-only (n_scored=3) | — | done · Gemma→lightning fb · acc 1.0 · 2 calls | n/a | locomo r3 | complete (D6 judge fb) |
| LoCoMo debug10 | 10 stratified | — | 0.857 scored-only (n_scored=7) | deferred AP8 | n/a | locomo r3 | proxy only |
| LoCoMo val100 | 100 stratified | — | 0.825 scored-only (n_scored=80) | deferred AP8 | n/a | locomo r3 | proxy only |
| LoCoMo full | 1982 / scored 1536 | — | 0.870 scored-only | deferred AP8 | n/a | TRUSTWORTHY WITH CAVEATS · r3 | offline complete · canary open |

## Cross-cutting

| Check | Status | Detail |
|---|---|---|
| Acceptance A1–A11 | pass offline | `acceptance-offline.json`; failures=[] |
| Planted-bug auditor | done | NOT TRUSTWORTHY on fixtures (expected); 3/4 plants caught |
| Stability matrix | done | deletion headline = mean `recall_at_k=0.000` |
| Unit / trial tests | 82 passed | incl. deletion-matrix regression |
| Judge policy | Gemma 4 31B | Poolside/Laguna removed (SC8/AP5) |
| Free-day budget | AP8 waived free-200 today | canaries completed under approvals 700 |

## Gaps vs full-build step 8

AP8 live canaries landed: A72 m_smoke3 (Gemma 31B), A72 locomo_smoke3 + A59 d12_smoke3 (Gemma exhausted → lightning free, D6).
Offline substitutes: A59-d12 session-identity proof; full LoCoMo/M EVREC ladders.
