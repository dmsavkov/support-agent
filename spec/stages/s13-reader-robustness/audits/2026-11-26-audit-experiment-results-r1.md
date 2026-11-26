sha256-of-body: ca2ac5c40bd7a09a73946c0f75fef447a075363d26e8fa4a9ee3464810b462b2

# audit-experiment-results r1 - Phase A val40 - s13-reader-robustness - 2026-11-26

Auditor: audit-experiment-results (agent bc-27bbd887-1721-559a-b2ef-3e66354c9088), read-only (no shell).
Executor note: condensed from the auditor's text; verdict, issue list, evidence highlights and next steps kept. Full text in the chat transcript.
Snapshot: runs S13-{CUR-RERUN,TEMP,SCRATCH-SOFT,REASON-CUE,CON,COMB}__val40; budget count 542.

## Verdict: TRUSTWORTHY WITH CAVEATS
Supports logging TEMP as Promising and carrying it into Phase B; does not support "Winner", "confirmed", or any statement about why TEMP helps. Blocking: none (issue 1 becomes BLOCKING only if the ledger says Winner/confirmed).

Recomputed by hand: CUR-RERUN 22/30, TEMP 26/30 (ALL-gold answerable); clean 15/22 vs 18/22; all40 30/40 vs 34/40; 4/0 win ids; sign p 0.125 (clean 3/0, p 0.25); ledger 24+90+428 = 542.

## Issues
1. MAJOR TEMP's win is within noise and mostly not TEMP-specific: 06878be2 (CUR abstains, all other arms answer) and 2788b940 (CUR "4", scratchpad arms count 5) are shared by all five arms; 07741c45 TEMP only; ba61f0b9 TEMP and CON. 4/0 is the most lopsided result four discordant pairs allow and p is still 0.125; max-of-5 selection gives roughly p 0.6. Log as Promising.
2. NOTE noise control: CUR-RERUN equals saved A72 text on 38/40 (case-only and one reworded); only label change 06878be2 (rule vs batched judge).
3. MINOR leniency: judge returns bare yes/no; official LongMemEval judge prompts are lenient in places; evidence against pure length reward (SCRATCH-SOFT longest, +1; REASON-CUE shortest, +1; hedged/long answers scored no); `>3x gold` flag mostly short golds.
4. MINOR blind check cannot fail without negative controls (all 12 correct, judge true). Add judge-no and hedged items.
5. MINOR 06878be2 win depends on the abstention rule; OVER-ANS 1 = 6456829e_abs partial abstention ("I don't have information about chili...") not caught by the paraphrase list; guard sits at the +1 limit. REASON-CUE has 6 rows lacking ANSWER: (canonical abstention only), COMB 1.
6. MINOR selection leakage: the 9 overlap qids are exactly the first 9 of sets/lme-hard30.json; clean net +3 consistent with headline +4 (ba61f0b9 is the only overlap row adding to the net).
7. NOTE REASON-CUE a89d7624 truncated (finish_reason length); wrong in all arms anyway; rankings unchanged.
8. NOTE ledger reconciles to 542; counted calls only (uncounted retries likely: long ledger gaps 01:22-01:34, 01:47-02:04, 02:22-02:29).

## Next steps given by auditor
Log Promising with p-values and clean 3/0; carry TEMP (and cheaply CON) into Phase B; extend blind set with negatives; record dashboard cross-check or accept counted-calls-only; save report.
Open ambiguities: clean_claim_ok wording (auditor recommends reading B: not a confirmation statistically); 06878be2 counts as a reader win under the `_abs`-only rule (brief supports) but is not comparable to A72's saved 23/30.
