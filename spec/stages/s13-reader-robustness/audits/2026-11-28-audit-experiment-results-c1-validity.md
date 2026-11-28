sha256-of-body: 1c5f0a82410f920a34b77f0f47c3a39d26acbfcb6c927eddbe67e063d07581e6

# audit-experiment-results (validity) - Phase C1 (fresh40) - s13 - 2026-11-28

Auditor: audit-experiment-results (read-only; agent bc-19b912ad-3d11-5599-a574-df759acda1d7). Condensed by the executor; verdict, computed facts, and wording kept. Executor checks (not independent): call counts, mechanics, blind-rater join.

## Verdict: TRUSTWORTHY WITH CAVEATS. The numbers are right; the WIN / clean-confirmation label is not supported.

## Facts checked
1. Disjointness: fresh40 is disjoint from hard30, mini, val40 and the held-out 110. The only shared id is the _abs twin `2311e44b_abs` (in val40 and M, not held-out). Build asserts ban sets.
2. Replay path: LME_REPLAY unset; manifests replay_only true; reader and judge identical across arms; 80 calls each; none cached.
3. Counts: ledger 202 = smoke3 12 + debug8 30 + fresh40 160. debug8 is 30, not 32, because `f4f1d8a4_abs` costs 1 call per arm. Uncounted retries are not visible in the log.
4. Judge: LongMemEval prompt, parsed ANSWER only. "12 days" win is valid under the gold, which lists 12 as an alternative. Without it: TEMP 38/39 vs CUR 36/39, net +2 (2/0), p=0.50.
5. Verbosity: discordant TEMP answers are as short as CUR's ("12 days", "5", "$50"). The longer TEMP answers come from a scratchpad (tokens_out ~85-280 vs 16-22). Scratchpad, temporal wording, abstention rule and recency line are bundled, so the cause is the prompt bundle, not temporal reasoning. Not separated.
6. Label: the frozen rule is a ranking with no significance gate. 3/0 (p=0.25) is Promising (weak) at best.
7. Clean: 40 rows per arm, all finish_reason stop, 0 truncated, 0 parse fallbacks, 0 abstentions, OVER-ABS 0.

## MAJOR finding (confirmed by the executor)
- fresh40 is a subset of the s12 pool120 set on which TEMP was developed and selected. All 40 qids have S12-TEMP predictions (`results/lme/S12-TEMP__pool120/20261125_002144`). The earlier "selection-clean" test excluded only hard30, mini, val40 and held-out 110, so it missed the s12 development set.
- On these same 40 qids, s12 already measured CUR 35/40 and TEMP 39/40 (+4, 4/0). C1 reproduces this (+3, 3/0). C1 is a re-measurement of the same questions, not an independent confirmation.
- Same-question check: the 3 C1 discordant items are also in the s12 discordant set (4 s12 wins; C1 wins are a subset).

## Blind rater (executor-run, read items only, key opened after verdicts)
- 30 items (3 discordant, 12 sampled concordant qids, both arms). Blind rater judged 27 correct. Agreement with the judge: 30/30. Blind rater did not use the key.

## Doubtful gold
- `3fdac837` (the "12 days" win) is in hard30's `excluded_doubtful_gold` list ("gold has two values, 11 or 12 days"). It was excluded from hard30 but kept in fresh40.

## Recommended EXPERIMENTS row
s13-C1-TEMP | 2026-11-28 | Does TEMP beat direct on fresh40 | fresh40 (ALL-gold, n=40) | TEMP vs fresh CUR-RERUN | 39/40 vs 36/40 | +3 (3/0, p=0.25); +2 (2/0, p=0.50) without doubtful-gold 3fdac837 | Replication only: Promising (weak). NOT an independent confirmation: fresh40 is the s12 pool120 development set; s12 gave +4 (4/0) on the same qids | S13-TEMP__fresh40/20261128_002835; S13-CUR-RERUN__fresh40/20261128_002231 | `checks/s6-c1-summary.md`; `checks/c1-blind-agreement.json` | 0 OVER-ABS; 202 calls; prompt bundle not isolated
