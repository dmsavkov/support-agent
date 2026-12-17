# P4 reasoning rescore (existing runs, 0 LLM calls)

Scope: score S16 Phase 4 from runs already on disk. No new LLM calls. High rep2 and fresh_v2 CUR off/low/high confirmation cells are not in this rescore unless listed.

## Union61 A75 CUR reasoning (NEM)

| Cell | Rep1 | Rep2 | Mean | Paired vs off (same rep) |
|---|---:|---:|---:|---|
| Off | 32/61 | 30/61 | 31.0 | — |
| R4-low (`reasoning.max_tokens=800`) | 37/61 | 39/61 | 38.0 | rep1 +5 (7W/2L); rep2 +9 (11W/2L); mean +7.0 |
| R4-high (`reasoning.max_tokens=3000`) | 40/61 | not found | not found | rep1 +8 vs off rep1 |

Verification from `calls.jsonl` recompute:

- R4-low rep2: 61 read calls, all `reasoning_requested=on`, reasoning_tokens sum 33,380, nonzero 61/61, `reasoning_body_dropped=0`, `text_source=content` for all.
- CUR off rep2: reasoning_tokens sum 0, requested off.
- R4-high rep1 is usable for accuracy (final predictions content-sourced, all nonzero in predictions), but its call log has 11 failed length attempts, including 10 repeats on `0a995998`; cost/attempt accounting is dirty.

## TEMP+R4-low on fresh_v2 (existing runs)

| Pack | TEMP mean | TEMP+R4-low | Delta |
|---|---:|---:|---:|
| S A72 | 24.5 (24,25) | 25/35 | +0.5 |
| M A72 | 18.5 (19,18) | 22/35 | +3.5 |
| M A75 | 19.5 (19,20) | 22/35 | +2.5 |

All within ±3/35 operational noise except M72 borderline +3.5 on mean-of-reps.

## Audited conclusion

- **Low reasoning is a real NEM lever on union61 A75** in the two available paired reps (+5, +9; mean +7).
- **High remains 1-rep diagnostic** (+8 vs off rep1; low→high +3 noise).
- **Fresh confirmation for CUR reasoning alone is still missing** from this rescore; TEMP+R4 fresh cells show little add-on over TEMP.
- Overlap: TEMP and R4-low gains intersect on 5/8 union questions on union61 A75 (Jaccard 0.625 from prior audit), consistent with partial overlap, not proven identical mechanism.

## Still needed to close P4

1. Score/write the official S16 P4 check from these runs.
2. High rep2 on union61 A75 (pending budget per `p4-remainder.md`).
3. Fresh_v2 CUR off/low/high confirmation if claiming beyond diagnostic.
