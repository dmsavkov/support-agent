# status-note — s13 2026-11-25

## Done
- Stage scaffold (brief/orch/plan/fix_plan/method-cards)
- S0: INSTR_SCRATCH_SOFT_V1, abstention paraphrase normalisation, s13_replay, plants, tests
- S1: selection-corrected pool120 (TEMP **+7/71** ALL-gold fresh); fresh40 frozen sha `b34667554a0d7b75…`
- Prep gate green; plan ready to freeze
- Phase A **not started** (quota)

## Budget
- day 2026-11-25 count **771** (s12 leftover on same UTC day)
- remaining **229** < Phase A need **610** (510+100)

## Next
1. Wait for UTC **2026-11-26** reset (03:00 MSK)
2. Confirm `budget_day.json` rolls to 0; approvals `2026-11-26:1000`
3. Resume: smoke3 → mechanics → debug8 → val40 Phase A (6 arms)
4. Command sketch: `LME_ALLOW_PAID=0 PYTHONPATH=. python3 scripts/s13_replay.py --arm TEMP --set val40`

## Open risks
- s12 PR #29 CONFLICTING with master — s13 branch includes s12 execution; merge order TBD
- Phase A est ~510 with ~1.8/qid; 503 retries may inflate
