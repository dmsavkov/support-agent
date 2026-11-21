sha256: ba9d70917aae60dd49f7529bd317268302965deda8c41fc28457fd6f8f5199a5

# audit-base mechanics r1 — s10-error-analysis — 2026-11-21

Snapshot: commit `4d42b6e`; cards 454; index `de0bf3e3…`; A72 `20261106_100918`.
Auditor: bc-44a019d4-a568-55d5-89c4-27b10fbeea8e.

## Verdict
**NOT TRUSTWORTHY** — context text matches prompts.md for all cards, but A02 `gold_spans[].remapped_id` uses full-history ids instead of the reader’s compact `s000…` map.

## Blocking
### #1 A02 remapped_id wrong vs reader zip
32/32 A02 in-context spans: claimed remapped_id ∉ zip(reader_context_ids, reader_context_ids_remapped). Example `hard30__A02__3a704032`: claims s001/s013/s016; correct s000/s001/s002. Root: `gold_mark.gold_spans_for_row` used `to_pair` full-haystack remap only.

## Major (non-blocking for this decision)
### #2 Writer/item arms: GOLD_PRESENT by id but quote often unmarked in context
A59/A61/A03/A81/A82: has_answer quotes from raw sessions often absent from assembled item/JSON text.

## Minor
### #3 card-build.json count assertion skips val40/pool120 (numbers correct today)
### #4 ranked_session_ids truncated to 20
### #5 Mechanics gate timing: coding/spot-check ran before this audit closed

## Clean
454 counts vs metrics; determinism; 454/454 context==prompts memory; judge by qid; held-out exact overlap 0; A72 EPW GOLD_PRESENT 30/30.

## Follow-up
AV3: prefer reader remap zip in gold_mark; rebuild; re-audit mechanics r2. A02 wave-1 codes appear to cite visible s000… headers (not the bad field) — verify before recode.
