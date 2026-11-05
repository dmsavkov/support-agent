# s08 stage 1 report

## Part A (0 LLM)

| Item | Change | Check | Calls | Moved? |
|---|---|---|---:|---|
| I-7 embedder | Retrieve stores require explicit `dense_backend` | `test_dense_backend_required_for_hybrid` | 0 | gate |
| I-3 classes | counts include `correct` + `n_abstained_but_correct`; abstain ≠ infra | `test_failure_classes_*`; `s06-reclass.json` | 0 | reclass |
| I-4 dirty tree | `mode=real` refuses dirty porcelain; `compare_shas.warn_sha_mismatch` | `test_real_mode_refuses_dirty_tree` | 0 | gate |
| I-11 temporal/agg | `REASONING:` before `ANSWER:`; temporal only on temporal types | `test_a38_cot_prompt_not_empty` | 0 | prompts |
| I-11 A38 | CoT already live | same | 0 | no |
| I-11 A41 | threshold **0.55** | unit + FakeLLM abstains | 0 | yes |
| I-11 A59 | raw fused into top-pool by score | `test_facts_first_*` | 0 | yes |
| I-11 A64 | 4 confidence values → testable | `a64-confidence.json` | 0 | no re-run |
| I-11 route | dates / dedupe_session / user_turns_only applied | `test_route_overlays_*` | 0 | yes |
| Chrono twin | **A73** registered | config | 0 | n/a |
| Session-piece twin | **A74** + k-sweep | `evidence-recall-ksweep.*` | 0 | see below |
| Logging | `finish_reason`; cold/cached on manifest | unit test | 0 | n/a |
| Legal twins | twinA no-hint / twinB body; k=1,4,16,64 + token budget | `legal-k-token-twins.*` | 0 | twinA collapse |
| Hygiene | README uv/stage; EXPERIMENTS note; leaderboard; A02 pin present | `hygiene.json` | 0 | n/a |

### Evidence recall (recomputed)

| Arch | set | k | any-gold | all-gold |
|---|---|---:|---:|---:|
| A72 | val40 | 5 | **97.5%** | **92.5%** |
| A74 | val40 | 5 | 97.5% | 90.0% |

### Legal title leak (val80 EN)

D6-route with hint R@64 ≈ 82.8 / route@1 ≈ 98.8%. TwinA (strip hint) ≈ 7.5 / 7.5%. TwinB (body) ≈ 72.8 / 88.8%.

## Part B

`pytest`: **137 passed**. FakeLLM smoke3 for A38/A41/A59/A62/A64/A72/A73/A74: all OK (`part-b.md`).

## Part C (225 LLM calls)

| Run | Folder | Acc | Calls |
|---|---|---:|---:|
| A72 pool120 | `results/lme/A72/20261105_131455` | **0.592** (71/120) | 135 |
| A72 val40 noise1 | `…/20261105_133045` | 0.750 (30/40) | 45 |
| A72 val40 noise2 | `…/20261105_134602` | 0.750 (30/40) | 45 |

Pool any-gold **98.3%**, all-gold **83.3%**. Failure classes sum to n (`correct` 71, `evidence_present_wrong` 16, `abstention_error` 17, `assembly_drop` 16).

Noise: **0 flips** between the two new val40 runs; 1 flip vs old `20261101_163235` (`gpt4_1e4a8aeb`) on a **different git_sha** — not same-commit noise (`noise-flips.json`).

Day total **225 / 750** soft.

## Closing audit

`audits/2026-11-05-stage1-closing.md` — CONTINUE.
