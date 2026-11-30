# Judge validity: s06-batch-vs-single-vl-size8

- Type: `judge_agreement`
- Agreement kind: `batch_judge_vs_saved_single_labels`
- Judge: `nvidia/nemotron-3.5-super-vl:free` batch_size=8
- Baseline: saved `laguna_label` (single-judge reference)
- Sample: n=80 from s06 validation study
- Pass: False reason: named qid lenient on 370a8ff4

## Agreement

- Scored: 80
- Agree: 77 | Disagree: 3
- Agreement rate: 96.250%
- Wilson 95% CI: [89.545%, 98.717%]

## Caveats
- Compares batched judge to saved single-label reference, not to human blind raters.
- VL size 16 comparison-only; live judge stays Ultra size 8 per SC7.
