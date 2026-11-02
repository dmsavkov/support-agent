# v1b gated scoring — status table

Stack: **D6-short** (also named: D6-route, B1-2000). Judge Ultra batched **size 8**. Stage **419 / 500**. Day **419 / soft 750**. No A17 waiver. Snapshot `c8aaa3a` (Europe/Moscow 2026-11-02).

| Method | Settings | Status | Δ vs D6-short | Calls (real) | LLM tokens (prompt+compl, role pool) | Notes |
|---|---|---|---|---|---|---|
| E4-hyde | VL query; HyDE as D6-short routed query | **val80 EN+RU done**; confirm200 blocked | EN val80 **+6.80** (93.31 vs 86.51); RU val80 **−1.22** (90.03 vs 91.25); debug16 EN **+10.89** | **140** | ~share of query pool | Clear EN leader |
| F2-iter | VL query; RRF base + ≤2 follow-ups | **val80 EN+RU done**; confirm200 blocked | EN val80 **+1.02** (87.54 vs 86.51); RU val80 **+3.16** (94.41 vs 91.25); debug16 EN **+3.23** | **140** | ~share of query pool | RU leader; #2 EN |
| C2-context | VL query; rewrite ≤64/120 chunks | debug16 only (val80 skipped — stage) | debug16 EN **~0** (75.03154 vs 75.0315) | **96** | query | FP float “beat”; not a real lift |
| E3-decomp | VL query; RRF ≤3 subs | debug16 only (val80 skipped — stage) | debug16 EN **−2.00** (class-fix promote) | **20** | query | Named FC path; weak |
| H1-read | VL read + Ultra@8 + guards | debug16 only (val80 skipped — stage) | debug16 judge yes-rate **75%**; guards OK | **23** | read+judge | Reading check green through debug16 |

**LLM token pools (cache created 2026-11-02 UTC):** query 129,815 (384 files); read 15,255 (20); judge 7,301 (3). Method-level prompt attribution not split in ledger (one-factor prompts differ; call counts above are authoritative).

**Retrieval `tokens_mean` (corpus, not LLM):** E4 EN val80 4635; F2 EN 4750; E4 RU 9088; F2 RU 8994.

## Ladder
1. smoke4 EN real — OK, 49 calls, 0 parse/infra.
2. debug16 EN — all five promoted; 179 cumulative.
3. val80 EN+RU — **E4 + F2 only** (budget); C2/E3/H1 held.
4. confirm200 — **not run** (81 calls left; need ≥200 per method).

## Open decisions
1. **Raise stage cap (≥620)** or **next-UTC-day confirm200** for top 1–2 (E4 and/or F2)? No A17 waiver — cannot shrink the set.
2. EN/RU tradeoff: E4 wins EN (+6.8), F2 wins RU (+3.2). Which is #1 for confirm, or both?
3. Skip vs later-run C2/E3/H1 val80 (C2 was float-noise promote; E3 class-fix −2pp; H1 reading incomplete on val80).
4. Results + trajectory audits in flight / pending save after this freeze.

## Stop rules hit
- Stage headroom < confirm200 cost → stop before confirm (cap 500 honored).
- No parse/infra stop; guards OK on H1 debug16.
