# s08 stage 1 report

## Part A (0 LLM)

| Item | Change | Check | Calls | Moved? |
|---|---|---|---:|---|
| I-7 embedder | Retrieve stores require explicit `dense_backend`; silent hash256 removed | `tests/test_s08_stage1.py::test_dense_backend_required_for_hybrid` | 0 | n/a (gate) |
| I-3 classes | `failure_class_counts` includes `correct`; abstain sentence ≠ infra; `n_abstained_but_correct` | `test_failure_classes_sum_to_n_and_abstain_not_infra`; `checks/s06-reclass.json` | 0 | reclass only |
| I-4 dirty tree | `mode=real` refuses dirty porcelain; `lme/compare_shas.py` warns on sha mismatch | `test_real_mode_refuses_dirty_tree` | 0 | n/a |
| I-11 temporal/agg | `REASONING:` before `ANSWER:`; A62 temporal prompt only on temporal types | `test_a38_cot_prompt_not_empty` | 0 | old A62/A63 marked inactive |
| I-11 A38 | CoT already live | same test | 0 | no |
| I-11 A41 | `abstain_threshold: 0.55` on normalised RRF scale | `test_a41_threshold_on_normalised_scale`; FakeLLM smoke abstains | 0 | yes (arm can fire) |
| I-11 A59 | Raw sessions fuse by score into top-pool | `test_facts_first_raw_competes_inside_pool` | 0 | yes (retrieve) |
| I-11 A64 | 4 confidence values → **testable** (limited range) | `checks/a64-confidence.json` | 0 | no re-run |
| I-11 route | `dates` / `dedupe_session` / `user_turns_only` applied in `assemble_memory` | `test_route_overlays_change_assembled_text` | 0 | yes |
| Chrono twin | **A73** = A72 + `order: chrono` (registered, not run) | config load | 0 | n/a |
| Session-piece twin | **A74** + k-sweep vs A72 | `checks/evidence-recall-ksweep.*` | 0 | see table |
| Logging | `finish_reason` on `calls.jsonl`; manifest `cold_equivalent_calls` / `cached_calls` | `test_finish_reason_logged_on_fake_run` | 0 | n/a |
| Legal twins | D6/C1 twinA (no hint) / twinB (body route); k=1,4,16,64 + token budget | `checks/legal-k-token-twins.*` | 0 | twinA collapses (~7.5% R@64) |
| Hygiene | README uv/stage; EXPERIMENTS s02 G7 duplicate note; leaderboard regen; A02 pin present | `checks/hygiene.json` | 0 | n/a |

### Legal title leak (val80 EN)

D6-route with hint: R@64 ≈ 82.8, route@1 ≈ 98.8%. TwinA (strip hint): R@64 ≈ 7.5, route@1 ≈ 7.5%. TwinB (body index): R@64 ≈ 72.8, route@1 ≈ 88.8%. E4/F2/C2/H1 inherit D6-short; scored from saved preds only.

## Part B

Full `pytest`: 137 passed. FakeLLM smoke3 for A38/A41/A59/A62/A64/A72/A73/A74: all success (`checks/part-b.md`). A41 now abstains on smoke (threshold reachable).

## Part C

(filled after real runs)

- Pool: `sets/s08_pool120.json` (seed 42, n=120, eligible 350).
- A72 pool120 + two val40 noise runs.

## Closing audit

See `audits/` after Part C.
