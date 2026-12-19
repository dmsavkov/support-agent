# Phase 3 wrap-up — abs pool expansion

TEMP remain12 finished on 2026-12-19. SCRATCH remain12 ran with the VL judge because Ultra free returned `DEGRADED function cannot be invoked`. FREECOT remain12 was not requested in this wrap-up.

| Pool | n `_abs` (safe) | notes |
|------|----------------:|-------|
| CUR (prior∪remain12) | 23 | remain12 CUR ×2 complete (12/12 + 12/12 correct) |
| TEMP vs CUR overlap | 23 | remain12 TEMP ×2 complete (10/12 + 10/12; Ultra judge) |
| SCRATCH vs CUR overlap | 23 | remain12 SCRATCH ×2 complete (11/12 + 11/12; VL judge) |
| FREECOT | prior-11 only | remain12 not run |

## Safety vs CUR (over-answer sum Δ)

| Arm | Δ | CI90 | safety |
|-----|--:|------|--------|
| TEMP | 2.5 | [0.5, 5.0] | **unsafe** |
| SCRATCH | 2.0 | [0.5, 4.0] | **unsafe** |
| FREECOT | 0.0 | [0.0, 0.0] | **ok** |

## Decision

- CUR abstention on remain12 is clean (24/24 correct across 2 reps).
- TEMP on the 23-qid pool: Δ=2.5 CI90=[0.5, 5.0] → **unsafe**.
- SCRATCH on the 23-qid pool: Δ=2.0 CI90=[0.5, 4.0] → **unsafe**.
- FREECOT remain12 still open; prior-11 FREECOT stays **ok**.
- VL vs Ultra on saved abs LLM rows: 43/44 agree. One TEMP remain12 disagreement is `80ec1f4f_abs` answering `0` (Ultra no; one VL draw yes).
