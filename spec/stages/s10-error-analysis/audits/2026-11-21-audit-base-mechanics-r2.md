sha256: d5cc0be4fed9d3bf8ddff64b314f52bf80ae87016546fc66dbae07f6bd01a999

# audit-base mechanics r2 — s10-error-analysis — 2026-11-21

Snapshot: AV3 at `87d6ddd`; cards 454; index `36514bff…`; A72 `20261106_100918`; hard30 `19457d1e27a623c6`.
Auditor: bc-a5f992a5-d394-57e3-8ae0-deba252a4523.

## Verdict
**TRUSTWORTHY WITH CAVEATS** — r1 A02 remapped_id BLOCKING fixed; writer/item unmarked «GOLD» remains MAJOR (not blocking).

Blocking: none.

## Confirmed clean after AV3
- A02: 32/32 in-context remapped_id == reader zip; all ≠ full-haystack public id
- All arms: 901/901 in-context spans match zip
- Context == prompts.md memory 454/454
- Counts, judge-by-qid, held-out exact overlap 0, A72 EPW GOLD_PRESENT 30/30
- val40/pool120 count assertions present

## Caveats
### #1 MAJOR — writer/item arms unmarked gold quotes
A03/A59/A61/A81/A82: 31 spans quote ∉ context_text → no «GOLD» mark; id-level GOLD_PRESENT still correct.

### #2 MINOR — ranked_session_ids truncated to 20
### #3 NOTE — coding ran before mechanics closed; A02 codes cited s000… headers (no recode)

## Decision
S1 mechanics closed. Proceed with wave-2 / S5+.
