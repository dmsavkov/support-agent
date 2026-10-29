# planted-bug test — s02 — 2026-10-29

Snapshot: commit before W1 fixes; runs e.g. A15 `20261028_225415` (empty retrieval / =A04).
Purpose: confirm `scripts/check_gate.py` and invariant tests catch the known Gate-1 bugs.

## Verdict
TRUSTWORTHY for the planted-bug harness check — the gate fails on the pre-fix results as required.

## Evidence
- `pytest tests/test_invariants.py::test_check_gate_fails_on_current_results` passes (exit non-zero from `evaluate_current` naming writer/identical-to-A04 arches).
- Local confirmation: answer vectors of A13/A15/A16/A18–A23/A26/A41/A43/A46 equalled A04 before the repair.

## Note
Formal `audit-experiment-results` on post-fix G1–G4 pins is still outstanding (budget day exhausted mid-G5). This file records only the planted-bug / T32 acceptance check.
