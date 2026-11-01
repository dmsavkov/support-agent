# v1b gated scoring — status table

Stack: **D6-short** (arms also named: D6-route, B1-2000). Judge Ultra batched **size 8**. Stage cap **500**. No A17 waiver. Start after **00:00 UTC**.

| Method | Settings | Status | Δ vs D6-short (EN) | Calls | Tokens | Notes |
|---|---|---|---|---|---|---|
| C2-context | VL query; D6-short index rewrite ≤cap chunks | pending real smoke4 | — | 0 | — | FakeLLM smoke4 OK |
| E3-decomp | VL query; RRF of ≤3 sub-queries | pending real smoke4 | — | 0 | — | FakeLLM smoke4 OK |
| E4-hyde | VL query; HyDE rewrite as routed short | pending real smoke4 | — | 0 | — | FakeLLM smoke4 OK |
| F2-iter | VL query; RRF base + ≤2 follow-ups | pending real smoke4 | — | 0 | — | FakeLLM smoke4 OK |
| H1-read | VL read + Ultra@8 judge + guards | pending real smoke4 | — (judge yes-rate) | 0 | — | FakeLLM smoke4 OK |

## Open decisions
- Which 1–2 methods enter confirm200 after val80.
- Whether any FC-fix promotion (≤5 pp recall loss) is accepted over pure recall beat.
- Day-budget headroom vs concurrent bots after UTC flip.

## Stop rules
- Stage 500 or day soft 750 / hard 950.
- smoke4: any parse/infra error.
- Later: >10% parse/infra or reference guards fail.
