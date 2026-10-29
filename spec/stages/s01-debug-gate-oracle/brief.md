# brief — s01-debug-gate-oracle

Status: closed 2026-10-28. Human should revise wording if it misstates intent; facts below match the accepted run.

## Goal
Prove the LongMemEval harness end-to-end on eight real oracle questions with architecture **A02**: fake gate (0 API calls), then one real run with distinct reader and judge, artifacts committed, and a readable local dashboard.

## Intent
- This is a **reading ceiling**, not a retrieval result: evidence sessions only, handed to the reader in date order.
- Most of the eight should be judged yes; the abstention item should be refused. A high score here does not prove S/M methods.
- Prefer a working, inspectable pipeline over exploring A01–A46 or longer sets.
- A technically green run that pastes gold outside `<memory>`, shuffles the set, or uses the same model for reader and judge is still wrong.

## Must-haves
1. Fake A02 on `sets/debug8.json`, 0 real calls — check: `manifest.mode=fake`, `real_calls=0`, `status=success`.
2. Real A02 on the same eight; reader ≠ judge; hard stop at 20 real calls — check: `manifest` model ids + `real_calls`.
3. Run folder committed with resolved config, manifest, metrics, predictions, prompts — check: path under `results/lme/A02/<ts>/`.
4. `analysis/leaderboard.csv` includes the run; local dashboard serves the eight rows.
5. Process artifacts for this stage live under `spec/stages/s01-debug-gate-oracle/` (brief/plan/fix_plan/orchestration).

## Expected values
- Accuracy roughly high on oracle (accepted: 6/8). Accuracy near 0 or perfect 8/8 without abstention refusal is surprising → stop.
- Real calls on the order of 16 (8 read + 8 judge), never above 20.

## Done test
Accepted real run `results/lme/A02/20261028_165357` (6/8) is on `master`; stage folder is frozen; no open items in `fix_plan.md`; next work belongs to a later stage.

## Non-goals
- A01 and A03–A46; S and M histories; `val40` / `confirm150` / `full500`; multi-day budget queue; editing `context/v1/spec.html` or `METHODS.md`.
