# Judge validity: s06-batch-vs-single-vl-size16

- Type: `judge_agreement`
- Agreement kind: `batch_judge_vs_saved_single_labels`
- Judge: `nvidia/nemotron-3.5-super-vl:free` batch_size=16
- Baseline: saved `laguna_label` (single-judge reference)
- Sample: n=80 from s06 validation study
- Pass: True 

## Agreement

- Scored: 80
- Agree: 80 | Disagree: 0
- Agreement rate: 100.000%
- Wilson 95% CI: [95.418%, 100.000%]

## Caveats
- Compares batched judge to saved single-label reference, not to human blind raters.
- VL size 16 comparison-only; live judge stays Ultra size 8 per SC7.
