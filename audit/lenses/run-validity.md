# Lens: run validity and provenance

## Findings

- Findings ledger is the best provenance source: 798 manifests, validity classes, judge-rule tags, set-status tags.
- Scored accuracy table definition in `scripts/s14_build_ledger.py` is `VALID|LEGACY_REAL`, `n` and `correct` present, `status in (None,'success')`. That yields 396 rows. Do not use `status=='success'` only; many LEGACY_REAL rows have `status=None`.
- Non-success numbered rows are 10, not 91. A first-pass scan that treated `status=None` as failure overcounted; corrected here.
- Reasoning verification is strong only for s14 runs with V4 logging. Older S12/S13 REASON `calls.jsonl` files lack reasoning-token fields and cannot verify applied reasoning.
- R4-high has 11 failed length attempts (`text_source=reasoning_fallback`, `ok=false`) before final content predictions. Accuracy usable; cost/attempts dirty.
- X2 `extract-metrics.json` is stale/partial; `notes.jsonl` is complete.
- A47 raw metrics vs ledger snapshot differ in denominator/status; A47 runs are validation_failed and excluded from scored table, but they illustrate why denominator/status must be checked.

## Impact

Run validity is good enough for s14 scored claims when filtered by ledger rules, but historical labels and a few artifacts cannot be trusted at face value.
