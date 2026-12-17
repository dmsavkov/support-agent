# Recompute

## Run

From repo root:

```bash
python audit/recompute/stress_recompute.py
python audit/recompute/build_audit_pack.py
python audit/recompute/expand_evidence.py
python audit/recompute/check_s16_packbug.py
python audit/recompute/minimal_gates.py
python audit/recompute/build_registry.py
```

Outputs:

- `audit/recompute/outputs/stress_results.json` — recomputed tables from raw predictions/metrics/calls/agent/query/extract files and ledger.
- `audit/evidence-index.csv` — cited-number provenance.

## Notes

- `stress_recompute.py` is a copy of the scratch recompute used for this audit. It reads existing files only and makes no LLM calls.
- `build_audit_pack.py` regenerates the core Markdown/CSV reports in this folder from the recomputed JSON plus checked narrative templates.
- `expand_evidence.py` builds `evidence-inventory.md`, `patterns.md`, `method-results-inventory.csv`, `configuration-inventory.csv`, and `outputs/expanded_results.json` from the findings ledger, manifests/configs, predictions, and checks.
- `check_s16_packbug.py` audits S15/S16 pack `prompts.md` files for empty session bodies caused by unpadded session ids.
- `minimal_gates.py` is the G0 rendered-pack gate used by `audit/minimal-audit-gates.md`; it exits 1 when any listed pack has empty bodies.
- Known first-pass bugs corrected before final numbers: attempts double-counted once; V11 key field corrected to `original_judge_label`; X2 metrics file is stale, so X2 uses `notes.jsonl`.
