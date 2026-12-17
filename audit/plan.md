# Audit plan

## Goal

Validate or falsify `paper-core.md` claims C1-C9 and methodological claims against raw repository evidence. Be hostile: try to break each claim. Add rival explanations beyond the supplied audit lenses.

## Constraints honoured

- 0 LLM/API calls for this audit.
- No held-out 110 questions, answers, or runs read.
- Writes only inside `audit/`.
- Existing reports/results/code not edited.
- Unreproducible numbers are marked `not found`, not estimated.

## Lenses used

Supplied lenses: provenance; run validity; statistics; confounds; alternative explanation; construct validity.

Added lenses:

- **Label validity:** bucket names, check titles, and metric files can be wrong (`evidence_not_opened`, Q3 mislabel, X2 stale metrics).
- **Baseline mixing:** A72 vs A75 method baselines change surviving-gain arithmetic.
- **Factorial confounds:** pack size, token budget, gold position, filler hardness, and prompt/output length must be separated.
- **Replicate non-independence:** reps share questions/packs/seeds; they estimate reader stochasticity, not new-sample generalization.
- **Cost-scope ambiguity:** extract-only vs extract+compose, usable vs attempts vs 429, per-run vs per-arm totals.
- **Provenance drift:** served model, free-route availability, pack sha, prompt version, judge rule/mode, data sha.

## Order

1. Provenance/recompute core numbers.
2. C1/C3/C4, then C2/C5/M, then C6-C9.
3. Lenses, assumptions, alternatives, ideas, proposed experiments.
4. Summary last.
