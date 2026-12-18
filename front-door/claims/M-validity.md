# Methodological claims

## Claim as stated

Harness bugs change conclusions; replicate noise is large; no contamination; sets near-natural; judge reliable; fresh sets clean.

## Audited label

**holds-with-caveat.** Confidence: medium.

## Evidence

- Ledger totals (frozen 2026-12-17 snapshot; +14 post-freeze scored runs in `audit/ledger-supplement.md`): 910 runs; VALID 390; LEGACY_REAL 88; INVALID_ACCURACY 49; EXCLUDED_NO_REAL_CALLS 383. Numbered rows 475; scored accuracy table 396; non-success numbered 79. (An earlier 798-run snapshot here was stale and has been corrected.)
- Invalid accuracy: D-TIME 28 runs + A59/A61 family 21 runs in findings ledger.
- Replicate recompute selected pairs: score diffs -3..+3 on n=35, flips 1-3. Operational noise rule ≤3/35 or ≤5/61 is justified as a guardrail, not a universal variance law.
- B1 no-context NEM: non-_abs 0/52 correct; _abs 9/9 correct abstentions. Strong evidence against answer memorization for NEM on union61.
- TVD recomputed by streaming natural S types: fresh_v1 0.038; fresh_v2 0.026; union61 0.075.
- Judge V11 recomputed: 48/50 agree. Disagreements V11-001 and V11-007, both judge incorrect / rater correct. Kappa reported 0.92 in check.

## Gaps

- Contamination test is NEM-only and union61-only. It does not test ERN memorization, judge leakage, prompt leakage, or selection leakage.
- Judge rater is a blind subagent, not a human. Dmitry 10-item spot-check remains open. V11 sample is stratified by judge verdict, not prevalence-natural.
- Reweighting flips no winner, but three noise-threshold crossings remain: ERN TEMP-CUR M72/M75 and gold_fill-A72.
- Fresh_v2 leak-guard overlaps are 0 in selection JSON, but F2 pooled headline includes contaminated fresh_v1. Label pooled results accordingly.
- Label validity failures also belong in methodological threats: agent bucket mislabels, Q3 mislabel in one check, X2 stale metrics file, gold_fill pack imperfections.

## Rival explanation

Validity infrastructure is strong for exclusion/judge-rule tagging, weaker for causal labels derived from buckets and check titles.

## What would flip the verdict; cheapest test

Human judge spot-check and prevalence-weighted judge sample; relabel agent buckets from steps; fix X2/Q3 artifacts. No LLM calls needed for label fixes.

## Suggested paper wording

The ledger excludes fake/invalid runs and tags judge rules, but several derived labels and check artifacts are unreliable. Contamination is ruled out only for NEM no-context answers on union61; judge agreement is good on a small blind-agent sample but not human-verified.
