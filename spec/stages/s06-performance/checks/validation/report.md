# s06 validation report
Written: 2026-10-31T23:18:31.238522+00:00
Mode: fake

## Spot check (Gemma single vs Laguna)
Agreement: 16/16 (1.000) Wilson [0.806, 1.000]
Non-primary rows: 0
Pass: True

## Batch 16
Agreement: 80/80 (1.000) Wilson [0.954, 1.000]
Lenient (0): []
Strict (0): []
Pass: True

## Batch 8
Agreement: 80/80 (1.000) Wilson [0.954, 1.000]
Lenient (0): []
Strict (0): []
Pass: True

Chosen size (pre-shuffle): 16 (largest passing)
## Shuffle (size 16, seed 42)
Disagree-set A: []
Disagree-set B: []
Symmetric diff: []
Position pass: True []

## Ledger replay (size 16)
Real calls: 0 (expect 0)
Ledger hits: 80

## Separation table (spot 16)
| item | Laguna | Gemma-single | batched | drift | batching |
|---|---|---|---|---|---|
| `A07/20261029_160637/3d86fd0a` | True | True | True | False | False |
| `A07/20261029_160637/70b3e69b` | True | True | True | False | False |
| `A07/20261029_160637/a89d7624` | False | False | False | False | False |
| `A07/20261029_160637/6456829e` | True | True | True | False | False |
| `A07/20261029_160637/26bdc477` | True | True | True | False | False |
| `A07/20261029_160637/370a8ff4` | False | False | False | False | False |
| `A07/20261029_160637/f4f1d8a4_abs` | True | True | True | False | False |
| `A07/20261029_160637/0a995998` | False | False | False | False | False |
| `A72/20261030_230800/3d86fd0a` | True | True | True | False | False |
| `A72/20261030_230800/70b3e69b` | True | True | True | False | False |
| `A72/20261030_230800/a89d7624` | True | True | True | False | False |
| `A72/20261030_230800/6456829e` | True | True | True | False | False |
| `A72/20261030_230800/26bdc477` | True | True | True | False | False |
| `A72/20261030_230800/370a8ff4` | False | False | False | False | False |
| `A72/20261030_230800/f4f1d8a4_abs` | True | True | True | False | False |
| `A72/20261030_230800/0a995998` | False | False | False | False | False |

## Rule judge (A12)
[
  {
    "id": "A07/20261029_160637/6456829e",
    "rule": false,
    "batched": true
  },
  {
    "id": "A72/20261030_230800/6456829e",
    "rule": false,
    "batched": true
  },
  {
    "id": "A27/20261029_161337/6456829e",
    "rule": false,
    "batched": true
  },
  {
    "id": "A34/20261030_103617/6456829e",
    "rule": false,
    "batched": true
  },
  {
    "id": "A40/20261030_120835/6456829e",
    "rule": false,
    "batched": true
  },
  {
    "id": "A47/20261030_231155/6456829e",
    "rule": false,
    "batched": true
  },
  {
    "id": "A59/20261031_005434/6456829e",
    "rule": false,
    "batched": true
  },
  {
    "id": "A62/20261031_030703/6456829e",
    "rule": false,
    "batched": true
  }
]

## Call counts
{
  "spot": 0,
  "batch_16": 0,
  "batch_8": 0,
  "shuffle_16": 0,
  "replay_16": 0
}
Total real (this process): 0

## Chosen batch size: **16** (largest size that passed A8 including shuffle)
