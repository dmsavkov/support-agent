# v1b gated scoring — status table

Stack: **D6-short** (also named: D6-route, B1-2000). Judge Ultra batched **size 8**. Stage **419 / 500**. Day **419 / soft 750**. No A17 waiver. Results: [TRUSTWORTHY WITH CAVEATS](../audits/2026-11-02-audit-experiment-results-v1b-gated-r1.md) ([v1b gated results audit](bc-b3f5754f-7c43-5dd5-ad20-e8cba3f53f7d)). Trajectory: **ADJUST** ([gated partial](../audits/2026-11-02-audit-trajectory-gated-partial-r1.md); [v1b gated trajectory audit](bc-824a97ef-827a-5ad1-a11c-fa76aa6cb51a)) — **no further real calls** under cap 500.

| Method | Settings | Status | Δ vs D6-short | Calls (real) | Notes |
|---|---|---|---|---|---|
| **E4-hyde** | VL HyDE on D6-short | val80 EN+RU; confirm pending headroom | EN **+6.80** (CI +1.93…+12.25); RU fair excl-short **−1.47** | **140** | Confirm200 **#1** |
| **F2-iter** | VL follow-ups + RRF | val80 EN+RU; confirm pending headroom | EN **+1.02** (CI crosses 0); RU fair **+4.95** | **140** | Confirm200 **#2** (RU-oriented) |
| C2-context | VL chunk rewrite | debug16 only | ~0 float; **would HOLD** under ε=0.5 | 96 | val80 correctly skipped |
| E3-decomp | VL decomp + RRF | debug16 only | −2.0; **would HOLD** (no paired FC drop) | 20 | broken class_fix fixed forward |
| H1-read | VL + Ultra@8 | debug16 only | judge yes **75%**; guards OK | 23 | val80 reading gap (NOTE) |

**RU deltas** use excl-short n=39 to match D6 headline (audit #1). Stored all-40 means were E4 90.03 / F2 94.41.

**LLM token pools (2026-11-02 UTC cache):** query ~130k; read ~15k; judge ~7k. Call counts above are authoritative.

## Ladder
1. smoke4 EN real — OK (49).
2. debug16 EN — historical promote-all; corrected gate keeps **E4+F2** (+H1 reading).
3. val80 EN+RU — E4+F2 only (419 cum.).
4. confirm200 — **blocked** (81 left &lt; 200).

## Open decisions
1. **AP6 (b) accepted:** confirm200 EN for E4 + F2; stage cap **870**; day approved 950 for 2026-11-02.
2. H1 val80 still deferred (~50 leftover expected; not enough for honest H1 val80).
3. Post-confirm: results audit + trajectory re-check.

## Stop rules
- Stage 870 / day hard 950 (AP6). Stop if &gt;10% parse/infra or guards fail.
- Do not spend leftover on C2/E3 pilots.
