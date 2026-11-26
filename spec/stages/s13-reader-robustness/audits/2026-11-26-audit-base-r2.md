sha256-of-body: b94e22f460c0fa4223cf5797cf9ee40f854654f81967c500b7e8f9cab5b8ec0d

# audit-base r2 - mechanics re-audit - s13-reader-robustness - 2026-11-26

Auditor: audit-base (agent bc-fc4848ca-0d45-5b3d-be57-627ef780396d), read-only (no shell; could not run pytest/hash).
Executor note: condensed from the auditor's text; headings, verdict, evidence and fix directions kept. Full text is in the chat transcript.
Snapshot: commit e5499c3; debug8 runs S13-*__debug8 (6 arms x 8 qids); budget count=114.

## Verdict: TRUSTWORTHY WITH CAVEATS (no blocking; 2 pre-launch MAJOR)

Clean: AB1-1/3/4/5/6 implemented as claimed (parse_fallback, finish_reason/tokens/prompt_sha256, curly apostrophe, KeyError + fresh40 flag, winner rule == plan); val40 pack statuses cover 40/40 qids (37 ALL; 129d1232 ABSENT; gpt4_9a159967 and c8090214_abs PARTIAL); ledger 12 smoke + 48 debug8 rows = 114 = budget_day; calls.jsonl read|judge only; held-out guard confirm150-val40; CUR-RERUN fresh live read (real:true).

## Issues
1. MAJOR val40 contains all 9 hard30 movers (67e0d0f2, ba61f0b9, eace081b, gpt4_7de946e7, gpt4_65aabe59, gpt4_1e4a8aeb, 71017276, gpt4_468eb063, gpt4_9a159967); 8 in ALL-gold. Summariser had no selection-clean board. Fix: freeze overlap, report clean board, decide which board decides (SPEC-CHANGE).
2. MAJOR summariser trusts disk: takes newest predictions.jsonl (would pick a fake run), no qid-set equality, missing arm row = loss, missing pack status = non-ALL, no run dirs recorded, parse_fail/truncation gate nothing (REASON-CUE reached tokens_out 992 of 1200). Fix: validate and record; re-hash.
3. MINOR AB1-2 "fixed" overstated: uncounted request categories are broader (timeouts, empty bodies, length-no-ANSWER retries, reasoning fallback second request); kill switch est+10 cannot bind; BudgetExhausted not caught by partial-persist; no dashboard reconciliation artifact.
4. MINOR AB1-7 rationale false: cache read only with LME_REPLAY=1; crash re-bills the arm; LME_REPLAY=1 would break CUR-RERUN freshness. Fix: refuse at start.
5. MINOR rule edge cases: WIN possible at net<=0; length ratio dominated by short golds (13.75 for three arms); >3x flag noisy; _abs rows in net; over_ans counts not-abstained.
6. MINOR judge re-called per arm; identical answers can get different labels (0-call check after val40).
7. MINOR prompt differences: DIRECT/ABS_SOFT keep the recency sentence; TEMP/CON/SCRATCH-SOFT/COMB drop it; knowledge-update deltas confounded.
8. MINOR test count claims inconsistent (run pytest).
9. MINOR reasoning-only body quoting the abstain sentence would score as clean abstention (count rows lacking ANSWER: after val40).

## Ambiguities raised
- `_abs` rows in ALL-gold net (A: included, B: answerable only).
- Which board decides the winner (full vs non-overlap).
Executor resolved both as SC1 in fix_plan.md.
