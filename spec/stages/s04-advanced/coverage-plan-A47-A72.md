# Coverage plan — A47–A72 (2026-10-31)

Owner: cloud executor on `cursor/s04-phase1-d1-evrec-823a`.
Stop when: coverage table complete **or** `budget_day.json` count ≥ **700**.

## Goal
Every arm A47–A72 that has a METHODS-v0.2 card must reach at least **fake + EVREC**. Then **one real canary** (`qid=3d86fd0a`) if `estimate_calls < 12`. **No debug8**. Skip A60 canary. Skip delayed/no-card arms (document in table).

## Also (debts)
1. C-TREE L2: wire `layers`/`fanout` + period summaries + top-down retrieve.
2. B-CONSOL + B-FACTSFIRST on A59 path.
3. SPEC-CHANGE: accept A59 free-ultra write cost ≈9/Q (A7 band miss) as stage debt / expected under ultra verbosity.

## Arm disposition (from METHODS §7)

| Arm | Card? | Action |
|-----|-------|--------|
| A47–A52, A62–A64, A71–A72 | yes, already built | Ensure fake+EVREC; canary if missing and est&lt;12 |
| A48–A51 | yes, built; EVREC done | **canary only** (est ~2) |
| A53 | yes (H-ROUTE+rules) | build + fake + EVREC + canary if est&lt;12 |
| A54 | yes (H-CLS-LLM) | build + fake + EVREC + canary if est&lt;12 (~3) |
| A56 | yes (D-STEPBACK) | build + fake + EVREC + canary if est&lt;12 (~3) |
| A55, A57, A58 | delayed stubs | **SKIP_NO_CARD** (no refreshed card) |
| A59, A61 | yes; canary+debug8 done | debts (consol/factsfirst/L2); no new debug8 |
| A60 | yes (A59+B-VALIDITY) | fake+EVREC only; **SKIP canary** (user) |
| A65–A70 | delayed/medium stubs | **SKIP_NO_CARD** |

## Canary gate
Before each real canary: print `estimate_calls` from runner. Run only if &lt; 12. Hard skip A60.

## Budget
- Soft stop 700 real calls UTC day (approvals.json).
- Free-only: ultra:free reader/writer, laguna:free judge. `LME_ALLOW_PAID` unset.

## Artifacts
- Live coverage: `results/lme/_evrec/coverage_A47_A72.md` (regenerate after batches).
- Nudge every 25 min until done or 700.

## Loop
fake/EVREC batch → post estimates → canaries → update table → debts code → audit if batch ends → repeat until done.
