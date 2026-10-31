# plan — s05-robustness

Frozen when the mini-trial commit lands. The start sha is recorded in `fix_plan.md`. Later changes go there, not here.
Goal, Vision, acceptance rules, expected values, done test: [`brief.md`](brief.md). Agents: [`orchestration.md`](orchestration.md). Discussion: [`context/infra/ROBUSTNESS-GENERALISATION.md`](../../../context/infra/ROBUSTNESS-GENERALISATION.md).

## Conclusion
- A variant is another history file, not another `data.setting`. S mutations use `setting: s` and `data.history_path`. The cache key keeps `setting` (oracle must not leak into S) and does not include the variant name or the path.
- Survivors keep the clean `sNNN` ids and write indexes from `lock_clean_ids`. New sessions get the next `sNNN` and a write index at or above `WRITE_INDEX_SUFFIX` (1_000_000), and they are batched on their own. Date-shift write misses are expected, because the date is inside the prompt.
- Deletion does not add `_abs`. Gold answer becomes `ABSTAIN_TEXT`. Old `answer_session_ids` stay, so proxy EVREC is 0 rather than null or 1. `Gold.expect_abstain` selects the abstention judge rubric only.
- The mini-trial is deletion + simple-safe distractors on three synthetic items, plus a BM25 date probe. It does not download LongMemEval, does not call OpenRouter, and does not build the other variants.
- Full build (after review): smoke3 file, the other three mutations, M and LoCoMo, stability matrix, canaries on A72 and A59, then the auditor planted-bug test before any variant is trusted.

## Layout
| Path | Role |
|---|---|
| `lme/mutate.py` | Rules. `apply_deletion`, `apply_distractors`, `shift_dmy_phrases`. Seed `42`. |
| `lme/data.py` | `lock_clean_ids`. `to_pair` uses `public_session_ids` / `write_indexes` / `expect_abstain` when present. |
| `lme/config.py` | `data.history_path` overrides the setting file. Setting is still required. |
| `lme/write.py` | `iter_batch_windows`, `render_extract_prompt`, `render_batch_prompt`. |
| `lme/types.py` | `Session.write_index`, `Gold.expect_abstain`, `WRITE_INDEX_SUFFIX`. |
| `tests/test_robustness_trial.py` | The mini-trial. |
| `sets/smoke3.json` | Full build. First three ids of `sets/debug8.json`: `3d86fd0a`, `70b3e69b`, `a89d7624`. |
| `data/bench/<variant>.json` | Full-build outputs. `data/` is gitignored. Change logs that are small enough go under `spec/stages/s05-robustness/checks/`. |

Manifest fields added: `variant`, `history_path`. Prediction rows carry `deletion_abstention`. None of these enter the LLM cache blob.

## Mini-trial contract
Stated in `lme.mutate.TRIAL_EXPECTATIONS` before generation.

1. Original fixture rows are unchanged. Both rules regenerate byte-identically (`sort_keys` JSON).
2. Deletion of `q_leak` drops the item (`two plants` remains in a non-gold session). `q_kettle` and `q_span` stay, ids unchanged, answer is the abstention string, evidence ids kept.
3. A planted answer string in a survivor fails `deletion_leak`.
4. Survivors keep clean public ids (`k_late` stays `s002`, not `s001`). A renumbered control changes the A59-sized batch prompt. Distractor base-batch prompt equals the clean prompt. The new session is a second window.
5. Deletion survivor extract prompts match clean. The deletion batch prompt does not: the removed session was inside the only window. That miss is expected for A59 on deletion. It is not a frozen-evidence miss.
6. Temporal item `q_span` inserts nothing: every interior gap sits between the gold sessions.
7. `--mode proxy` on the deletion file, `setting: s`, `C-BM25` (no fastembed download): `real_calls=0`, `evidence_recall=0`, `accuracy` null, every row `deletion_abstention` and `recall_at_k=0`. The same file with `B-EXTRACT` is `EVREC-degraded` and still 0 real calls.
8. Date probe, offset 400 days (`10 April 2023` → `14 May 2024`), in-repo BM25: question text left unshifted ranks the unshifted competitor first; shifting the question text ranks the gold session first.

A72 and A59 are not executed here. A72 is `B-STOREALL` (no write cache to hit). A59 is `B-EXTRACT` with `batch_n=10`, which is the batch size the prompt test uses. The proxy runs use `C-BM25` so the trial stays offline.

## Cache rules the full build must keep
- `cache_key_prefix` and `OpenRouterLLM._cache_path` include `setting`, model, prompt version, messages, max tokens, temperature. They do not include `variant` or `history_path`.
- Reader and judge disk entries are read only in `--mode replay`. A second real run pays again. Re-runs use replay unless Dmitry asks.
- Distractors and noise: base write-batches must match clean. Deletion: per-session extract prompts of survivors must match; batch windows that lost a member may miss.
- Noise and date shift are not generated yet. Date shift will miss writes on purpose.

## Full build (do not start until the trial review)
1. Download `data/longmemeval_s_cleaned.json` and `data/longmemeval_m_cleaned.json`. Confirm M question ids cover S `val40` and that gold sessions are present. Stop on a mismatch.
2. Write `sets/smoke3.json` as the first three debug8 ids.
3. Run deletion and distractors on smoke3, then debug8, with the same checks as the trial. State expectations in `fix_plan.md` before each generation.
4. Date shift: same offset for metadata, evidence text, answer, and question text. Skip or flag relative, weekday, season, and holiday mentions in evidence. Leave in-text dates outside the evidence. Provisional stop: mean EVREC drop > ~0.15 on debug8, or any absolute date left unshifted in evidence, answer, or question text.
5. Noise L1–L2 on non-evidence sessions. Evidence sessions byte-identical. L3 off.
6. D12: the executor writes 2–3 paraphrases per question. No OpenRouter. Dmitry reviews 10.
7. LoCoMo adapter from the GitHub `locomo10.json`. Cat 5 gold is abstention. Category names from the eval code. Never pass `session_summary`, `event_summary`, or `observation`.
8. One real canary per finished variant: A72, and A59 where the write cache is the claim. Then stop for review before val40 / val100.
9. Auditor planted-bug test (four bugs in `orchestration.md`) with a fresh inherit auditor, before the first real-variant audit. Save the report verbatim with sha256.
10. Stability matrix in the existing report generator. EVREC and accuracy-given-evidence. No canary or debug8 number in an accuracy claim.

## Tests
| Test | Acceptance |
|---|---|
| `tests/test_robustness_trial.py` | A1–A6, A11, A12 (0 real calls), deletion polarity, stable ids, date-probe ranks |
| `tests/test_core.py` | clean `to_pair` still assigns `sNNN` when no lock is stored |
| `tests/test_proxy_mode.py` | existing EVREC sanity, untouched |
