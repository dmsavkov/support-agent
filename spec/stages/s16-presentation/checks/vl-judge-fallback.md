# VL judge fallback (2026-12-19)

Ultra free (`nvidia/nemotron-3-ultra-550b-a55b:free`) returned HTTP 400: `DEGRADED function cannot be invoked`. OpenRouter endpoint status `-2`, uptime last 5m `0`.

VL (`nvidia/nemotron-3.5-super-vl:free`) was used as a same-day judge fallback. Reader stayed NEM/VL. Default `s14_replay.py` judge remains Ultra; fallback is `--judge vl`.

## Agreement on saved Ultra labels

| Slice | n LLM rows | agree | note |
|-------|----------:|------:|------|
| fresh_v2 M A72 CUR off ×2 | 49 | 49/49 | correct counts stay 15 and 14 |
| abs pool LLM rows | 44 | 43/44 | only saved disagreement: TEMP remain12 rep1 `80ec1f4f_abs` answer `0` |

A later VL draw on that same `80ec1f4f_abs` answer agreed with Ultra (`no`). Treat VL abs labels as fallback, not a silent protocol change.

## What used VL

- SCRATCH remain12 ×2
- fresh_v2 M A72 R4-low ×2
- rejudge sidecars under `results/lme/S16-VL-REJUDGE-*`

CUR/TEMP remain12 and all earlier cells keep their original Ultra labels.
