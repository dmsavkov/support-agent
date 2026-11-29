sha256-of-body: 7567dc3aecf8d4ceff711035e5140f185379c3ef09336c5b5bb9f88887f3ab6a

# audit-base r3 (mechanics) - E2 / D2 / saved baseline - s13-reader-robustness - 2026-11-26

Auditor: audit-base (agent bc-c65e1605-5e83-5907-9337-57f9387bb73f), read-only (Ask mode; no shell, no pytest, no git).
Executor note: condensed from the auditor's text (verdict, direct answers, issue list, evidence highlights). Full text in the chat transcript. Snapshot: commit 20063de, budget count 783.

## Verdict: TRUSTWORTHY WITH CAVEATS
B2 may be scored as planned; B3 after a cheap real smoke of the SC5 prompt; B4 not until #1 and #2 fixed. BLOCKING for B4: #1. MAJOR: #2, #3, #4.

## Direct answers
1. E2/D2 cannot touch anything beyond the saved pack of that qid (imports: s13_methods only lme.prompts; s13_replay no retrieval code; `retrieve:false` in calls.jsonl is a constant, the import graph and tests are the guarantee).
2. Estimates E2 3.0 / D2 13.0 per qid are safe (all 61 A75 packs have 10 sessions); the per-qid cap cannot bind on retries because failed requests are uncounted.
3. Saved-answer baseline is not shown to be like-for-like (batched judge vs per-question judge; reader drift).
4. Subset-from-parent path cannot pick the smoke dirs; small hygiene gaps.
5. A82 format is no risk (its `[id=sN#tK | date]` headers also match the split regex; TEMP on A82 uses the whole memory; E2/D2 are A75-only).

## Issues
1. BLOCKING(B4)/MAJOR `test_d2_per_qid_cap_trips` rmtree'd every dir under `results/lme/S13-D2__deep_gold_a75/` (the real D2 smoke was deleted by the pre-commit pytest run).
2. MAJOR extraction calls with role="read" hit the llm layer's length-without-`ANSWER:` retry loop (up to 10 uncounted requests then arm abort); `extract_truncated` was dead.
3. MAJOR E2 never smoked with the SC5 prompt; D2 smoke covered 2 of 3 qids and outputs were gone; no debug8 for E2/D2; `seen_in_smoke` only in text.
4. MAJOR saved A75/A82 baseline asymmetry (batched judge, drift); SC3's budget reason does not hold (about 705-827 est. with fresh CUR on A75/A82).
5. MINOR counter counts only usable bodies; D2 cap runs after all extractions and raised SystemExit without ledger row.
6. MINOR 5d3d2817 "missing context" is a parser artifact (a `## Origins` line inside its pack is read as a qid header by `analysis/s10/prompts_extract.py`); skip is safe (ALL-gold board unaffected: gold ABSENT on A72/A75/A82).
7. MINOR summariser hygiene: direct-run precedence over parent, silent rerun replacement, no per-arm run-dir fail on duplicates, no `seen_in_smoke`, E2/D2 can print "WIN" on small n.
8. NOTE A82 format (see answer 5).
9. MINOR per-extraction finish_reason/tokens/prompt hash not recorded; notes truncated at 4000 chars in the row.
Not checked by the auditor: tests/hashes/git, D2 smoke outputs (deleted), per-qid diff for #4, OpenRouter dashboard count.
