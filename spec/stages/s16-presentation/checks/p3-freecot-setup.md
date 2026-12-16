# Phase 3 setup — FREE-COT arm (0 LLM beyond wiring)

## Prompt

New constant `INSTR_FREE_COT_V1` in `lme/prompts.py` (CUR/TEMP strings untouched):

> Think step by step briefly (a few sentences), then reply in this format: …

Wired as arm **`FREECOT`** in `scripts/s14_replay.py` (`prompt: free_cot`).

## Reuse (union61 M A72)

| arm | reps available | scores |
|-----|----------------|--------|
| CUR | 1 | 35/61 |
| TEMP (b3) | 2 | 35, 38 → mean 36.5 |
| SCRATCH (b3) | 1 | 39/61 |
| WORDS (b3) | 1 | 35/61 |
| FREECOT | pending ×2 | — |

## Queue

1. FREECOT ×2 on union61 A72 (dev) — runner waits on UTC day budget.
2. Then fresh_v2 confirm + `_abs` safety probe per `plan.md`.
