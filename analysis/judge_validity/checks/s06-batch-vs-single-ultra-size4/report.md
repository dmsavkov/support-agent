# Judge validity: s06-batch-vs-single-ultra-size4

- Type: `judge_agreement`
- Agreement kind: `batch_judge_vs_saved_single_labels`
- Judge: `nvidia/nemotron-3-ultra-550b-a55b:free` batch_size=4
- Baseline: saved `laguna_label` (single-judge reference)
- Sample: n=80 from s06 validation study

## Agreement

- Scored: 80
- Agree: 78 | Disagree: 2
- Agreement rate: 97.500%
- Wilson 95% CI: [91.335%, 99.312%]

## Strict disagreements
- A72/20261030_230800/a89d7624
- A62/20261031_030703/a89d7624

## Caveats
- Compares batched judge to saved single-label reference, not to human blind raters.
- S06 SC7 pass rules apply: min_agreement 0.9, prefer 0.95, lenient_flips_max 12.
- Ultra shuffle supplement showed named-qid position issue; chosen live batch_judge=8 with D7 caveat per summary.
