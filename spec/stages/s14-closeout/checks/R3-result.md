# R3 result (2026-11-30, qid `3d86fd0a`, dev debug8; `reasoning.max_tokens=800`)

| model | reasoning | reasoning_tokens (raw usage) | tokens_out | served |
|---|---|---|---|---|
| NEM | off | 0 | 18 | nvidia/nemotron-3.5-super-vl:free |
| NEM | on | 127 | 152 | nvidia/nemotron-3.5-super-vl:free |
| ERN | off | 0 | 16 | baidu/ernie-5.5-flash-preview:free |
| ERN | on | 33 | 49 | baidu/ernie-5.5-flash-preview:free |

- Rule (methods.md R3): `reasoning_tokens > 0` -> R4 (low) applies to that model. Both models: yes. One qid; this shows the mechanism, not a benefit.
- Folders: `results/lme/S14-R3-probe/20261130_134335` (NEM cells; the two ERN cells there are 4 x HTTP 429, no usable response), `.../20261130_134630` (ERN-only re-run).
- Answers on and off were identical for both models.
