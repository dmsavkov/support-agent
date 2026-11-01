# s06 validation report
Written: 2026-11-01T16:09:46.379169+00:00
Mode: real
Judge model: `nvidia/nemotron-3.5-super-vl:free`
Artifacts: `/workspace/spec/stages/s06-performance/checks/validation/vl`
Inputs: `inputs.json` (80 saved answers, no new reader calls)
Pass floor: 0.90 vs saved Laguna; prefer ≥ 0.95 when choosing the larger size
Lenient flips max: 12
Call stop: 120
Spot max_tokens: 64

## Spot check (nvidia/nemotron-3.5-super-vl:free single vs Laguna)
Agreement: 15/16 (0.938) Wilson [0.717, 0.989]
Non-primary rows: 0
Pass: True

## Batch 16
Agreement: 80/80 (1.000) Wilson [0.954, 1.000]
Lenient (0): []
Strict (0): []
Pass: True

## Batch 8
Agreement: 77/80 (0.963) Wilson [0.895, 0.987]
Lenient (1): ['A47/20261030_231155/370a8ff4']
Strict (2): ['A72/20261030_230800/a89d7624', 'A62/20261031_030703/a89d7624']
Pass: False

Note: size 16 passed and size 8 did not. Keeping 16 if it stays the chosen size.
Chosen size (pre-shuffle): 16 (preferred band; passing [16], preferred [16])
## Shuffle (size 16, seed 42)
Disagree-set A: []
Disagree-set B: ['A47/20261030_231155/370a8ff4']
Symmetric diff: ['A47/20261030_231155/370a8ff4']
Position pass: False ['named qid 370a8ff4 flipped between shuffles']

Shuffle failed at size 16; trying next smaller passing size if any.
STOP: shuffle position failed for every passing size

## Chosen after SC7 D8 caveat: **16** (comparison only)
SC7 D8: size 16 agreement 80/80; shuffle failed only named-qid 370a8ff4 flip (sym diff size 1). Size 8 failed named lenient on 370a8ff4. Comparison-only; live judge stays Ultra size 8.
Call counts: {"spot": 16, "batch_16": 5, "batch_8": 10, "shuffle_16": 5}
Total real≈36
