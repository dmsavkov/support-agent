# fix_plan

Stage 1 only. Spec: `context/v1/spec.html`. Contract: `project-intelligence/v1/STAGE.md`. Keep this list under 30 lines. The executor updates it in the same commit as the code. The executor does not edit the spec.

1. [done][plan] Stage contract, `configs/base.yaml`, `configs/archs/A02.yaml`, `.cursor/agents/{drift-planner,run-analyst}.md`.
2. [done][R-data] Oracle downloaded locally (sha256 `821a2034…`, not committed). `sets/debug8.json`, `val40.json`, `confirm150.json`, `full500.json` committed.
3. [done][R-harness] Fake A02: `results/lme/A02/20261028_165029` status success, 0 real calls. `pytest` 13 passed.
4. [done][R-real] Accepted run `results/lme/A02/20261028_165357`: 16 calls, accuracy 0.75, abstention refused and judged yes. One-line-parser run `20261028_165105` (5/8) is kept. Its manifest git sha stays `14412fd`.
5. [done][R-dashboard] `analysis/dashboard` served the 8 rows of `20261028_165357` (HTTP 200). `analysis/leaderboard.csv` regenerated.
6. [done][R-analyst] `analysis/reports/20261028_165357.md` committed as written. Pass.
7. [done][R-planner] `analysis/reports/20261028_165357-planner.md` committed as written.
8. [open][R-parser] METHODS §4.9 is still the one-line regex. The code and the accepted run keep the span until `EVIDENCE:`. Waiting on the SPEC-CHANGE below. Do not edit `METHODS.md` until approved.
9. [open][rules] Do not apply `.cursor/rules/experimentation-rules.mdc` or `.cursor/rules/tech-stack.mdc` over this harness. Set order stays `sets/debug8.json`. Reader and judge stay the ids in `configs/base.yaml`.

SPEC-CHANGE? METHODS §4.9 and the old STAGE sentence require a one-line capture after `ANSWER:`. `lme/parse.py` and run `20261028_165357` keep every line until `EVIDENCE:`. `spec.html` has no such regex. STAGE.md now describes the code and waits for approval before METHODS is edited.
