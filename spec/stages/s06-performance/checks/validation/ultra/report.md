# s06 validation report
Written: 2026-11-01T11:23:40.151553+00:00
Mode: real
Judge model: `nvidia/nemotron-3-ultra-550b-a55b:free`
Artifacts: `/workspace/spec/stages/s06-performance/checks/validation/ultra`
Inputs: `inputs.json` (80 saved answers, no new reader calls)
Pass floor: 0.90 vs saved Laguna; prefer ≥ 0.95 when choosing the larger size
Lenient flips max: 12
Call stop: 120
Spot max_tokens: 64

## Spot check (nvidia/nemotron-3-ultra-550b-a55b:free single vs Laguna)
Agreement: 15/16 (0.938) Wilson [0.717, 0.989]
Non-primary rows: 0
Pass: True

## Batch 16
Agreement: 76/80 (0.950) Wilson [0.878, 0.980]
Lenient (0): []
Strict (4): ['A72/20261030_230800/a89d7624', 'A40/20261030_120835/3d86fd0a', 'A59/20261031_005434/a89d7624', 'A62/20261031_030703/a89d7624']
Pass: True

## Batch 8
Agreement: 78/80 (0.975) Wilson [0.913, 0.993]
Lenient (0): []
Strict (2): ['A72/20261030_230800/a89d7624', 'A62/20261031_030703/a89d7624']
Pass: True

Chosen size (pre-shuffle): 16 (preferred band; passing [16, 8], preferred [16, 8])
## Shuffle (size 16, seed 42)
Disagree-set A: ['A40/20261030_120835/3d86fd0a', 'A59/20261031_005434/a89d7624', 'A62/20261031_030703/a89d7624', 'A72/20261030_230800/a89d7624']
Disagree-set B: ['A62/20261031_030703/a89d7624', 'A72/20261030_230800/a89d7624']
Symmetric diff: ['A40/20261030_120835/3d86fd0a', 'A59/20261031_005434/a89d7624']
Position pass: False ["disagree-set diff ['A40/20261030_120835/3d86fd0a', 'A59/20261031_005434/a89d7624'] size 2 > 1", 'named qid a89d7624 flipped between shuffles']

Chosen size after shuffle fail: 8
## Ledger replay (size 8)
Real calls: 0 (expect 0)
Ledger hits: 80

## Separation table (spot 16)
| item | Laguna | single | batched | drift | batching |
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
| `A72/20261030_230800/a89d7624` | True | False | False | True | False |
| `A72/20261030_230800/6456829e` | True | True | True | False | False |
| `A72/20261030_230800/26bdc477` | True | True | True | False | False |
| `A72/20261030_230800/370a8ff4` | False | False | False | False | False |
| `A72/20261030_230800/f4f1d8a4_abs` | True | True | True | False | False |
| `A72/20261030_230800/0a995998` | False | False | False | False | False |

## Study labels (size 8)
| item | Laguna | batched | match |
|---|---|---|---|
| `A07/20261029_160637/3d86fd0a` | True | True | True |
| `A07/20261029_160637/70b3e69b` | True | True | True |
| `A07/20261029_160637/a89d7624` | False | False | True |
| `A07/20261029_160637/6456829e` | True | True | True |
| `A07/20261029_160637/26bdc477` | True | True | True |
| `A07/20261029_160637/370a8ff4` | False | False | True |
| `A07/20261029_160637/f4f1d8a4_abs` | True | True | True |
| `A07/20261029_160637/0a995998` | False | False | True |
| `A72/20261030_230800/3d86fd0a` | True | True | True |
| `A72/20261030_230800/70b3e69b` | True | True | True |
| `A72/20261030_230800/a89d7624` | True | False | False |
| `A72/20261030_230800/6456829e` | True | True | True |
| `A72/20261030_230800/26bdc477` | True | True | True |
| `A72/20261030_230800/370a8ff4` | False | False | True |
| `A72/20261030_230800/f4f1d8a4_abs` | True | True | True |
| `A72/20261030_230800/0a995998` | False | False | True |
| `A04/20261029_160056/3d86fd0a` | False | False | True |
| `A04/20261029_160056/70b3e69b` | False | False | True |
| `A04/20261029_160056/a89d7624` | False | False | True |
| `A04/20261029_160056/6456829e` | False | False | True |
| `A04/20261029_160056/26bdc477` | False | False | True |
| `A04/20261029_160056/370a8ff4` | False | False | True |
| `A04/20261029_160056/f4f1d8a4_abs` | True | True | True |
| `A04/20261029_160056/0a995998` | False | False | True |
| `A15/20261028_225415/3d86fd0a` | False | False | True |
| `A15/20261028_225415/70b3e69b` | False | False | True |
| `A15/20261028_225415/a89d7624` | False | False | True |
| `A15/20261028_225415/6456829e` | False | False | True |
| `A15/20261028_225415/26bdc477` | False | False | True |
| `A15/20261028_225415/370a8ff4` | False | False | True |
| `A15/20261028_225415/f4f1d8a4_abs` | True | True | True |
| `A15/20261028_225415/0a995998` | False | False | True |
| `A27/20261029_161337/3d86fd0a` | True | True | True |
| `A27/20261029_161337/70b3e69b` | True | True | True |
| `A27/20261029_161337/a89d7624` | False | False | True |
| `A27/20261029_161337/6456829e` | True | True | True |
| `A27/20261029_161337/26bdc477` | True | True | True |
| `A27/20261029_161337/370a8ff4` | False | False | True |
| `A27/20261029_161337/f4f1d8a4_abs` | True | True | True |
| `A27/20261029_161337/0a995998` | False | False | True |
| `A34/20261030_103617/3d86fd0a` | True | True | True |
| `A34/20261030_103617/70b3e69b` | True | True | True |
| `A34/20261030_103617/a89d7624` | False | False | True |
| `A34/20261030_103617/6456829e` | True | True | True |
| `A34/20261030_103617/26bdc477` | False | False | True |
| `A34/20261030_103617/370a8ff4` | False | False | True |
| `A34/20261030_103617/f4f1d8a4_abs` | True | True | True |
| `A34/20261030_103617/0a995998` | False | False | True |
| `A40/20261030_120835/3d86fd0a` | True | True | True |
| `A40/20261030_120835/70b3e69b` | True | True | True |
| `A40/20261030_120835/a89d7624` | False | False | True |
| `A40/20261030_120835/6456829e` | True | True | True |
| `A40/20261030_120835/26bdc477` | True | True | True |
| `A40/20261030_120835/370a8ff4` | False | False | True |
| `A40/20261030_120835/f4f1d8a4_abs` | True | True | True |
| `A40/20261030_120835/0a995998` | False | False | True |
| `A47/20261030_231155/3d86fd0a` | True | True | True |
| `A47/20261030_231155/70b3e69b` | True | True | True |
| `A47/20261030_231155/a89d7624` | True | True | True |
| `A47/20261030_231155/6456829e` | True | True | True |
| `A47/20261030_231155/26bdc477` | True | True | True |
| `A47/20261030_231155/370a8ff4` | False | False | True |
| `A47/20261030_231155/f4f1d8a4_abs` | True | True | True |
| `A47/20261030_231155/0a995998` | False | False | True |
| `A59/20261031_005434/3d86fd0a` | True | True | True |
| `A59/20261031_005434/70b3e69b` | True | True | True |
| `A59/20261031_005434/a89d7624` | True | True | True |
| `A59/20261031_005434/6456829e` | True | True | True |
| `A59/20261031_005434/26bdc477` | True | True | True |
| `A59/20261031_005434/370a8ff4` | False | False | True |
| `A59/20261031_005434/f4f1d8a4_abs` | True | True | True |
| `A59/20261031_005434/0a995998` | False | False | True |
| `A62/20261031_030703/3d86fd0a` | True | True | True |
| `A62/20261031_030703/70b3e69b` | True | True | True |
| `A62/20261031_030703/a89d7624` | True | False | False |
| `A62/20261031_030703/6456829e` | True | True | True |
| `A62/20261031_030703/26bdc477` | True | True | True |
| `A62/20261031_030703/370a8ff4` | False | False | True |
| `A62/20261031_030703/f4f1d8a4_abs` | True | True | True |
| `A62/20261031_030703/0a995998` | False | False | True |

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
  "spot": 16,
  "batch_16": 8,
  "batch_8": 12,
  "shuffle_16": 6,
  "replay_8": 0
}
Total real (this process): 42

## Chosen batch size: **8**
Floor 0.90; prefer 0.95 for the larger size. Prompts and replies are the jsonl files in this directory.

## Shuffle supplement (size 8, seed 42)
Written: 2026-11-01T16:11:40.263394+00:00
Disagree-set A: ['A62/20261031_030703/a89d7624', 'A72/20261030_230800/a89d7624']
Disagree-set B: ['A59/20261031_005434/a89d7624', 'A62/20261031_030703/a89d7624', 'A72/20261030_230800/a89d7624']
Symmetric diff: ['A59/20261031_005434/a89d7624']
Position pass: False ['named qid a89d7624 flipped between shuffles']
Shuffle real calls: 10
Replay real calls: 0 (expect 0); ledger hits 80

STOP: shuffle size 8 failed position check

## Size 4 after size-8 shuffle fail
{
  "written": "2026-11-01T16:19:08.763169+00:00",
  "size": 4,
  "k": 78,
  "n": 80,
  "ok": true,
  "position_ok": false,
  "position_errors": [
    "disagree-set diff ['A04/20261029_160056/3d86fd0a', 'A07/20261029_160637/a89d7624', 'A59/20261031_005434/a89d7624'] size 3 > 1",
    "named qid a89d7624 flipped between shuffles",
    "named qid a89d7624 flipped between shuffles"
  ],
  "shuffle_real": 20,
  "replay_real": 0,
  "disagree_a": [
    "A62/20261031_030703/a89d7624",
    "A72/20261030_230800/a89d7624"
  ],
  "disagree_b": [
    "A04/20261029_160056/3d86fd0a",
    "A07/20261029_160637/a89d7624",
    "A59/20261031_005434/a89d7624",
    "A62/20261031_030703/a89d7624",
    "A72/20261030_230800/a89d7624"
  ],
  "sym": [
    "A04/20261029_160056/3d86fd0a",
    "A07/20261029_160637/a89d7624",
    "A59/20261031_005434/a89d7624"
  ]
}
Chosen after size4 attempt: 8
size 8 and 4 both failed named-qid shuffle; keep 8 (78/80=0.975 vs Laguna) as SC7 D7 caveat
