# plan — s08 stage 1

Intent: [`brief.md`](brief.md). Constraints: [`stage1-spec.md`](stage1-spec.md).
Diagnosis below is against master `a0f0c53`. Do not treat it as a result; each item still needs the check named here.

## Diagnosis (what is wrong now)

| ID | Fact on this tree | Where |
|---|---|---|
| I-7 | Missing `dense_backend` becomes `hash256` and is only labelled, not refused. A30’s first val40 was this PROXY. | `lme/pipeline.py` `proxies_for`, `lme/emb.py` `make_embedder` |
| I-3 | `failure_class` returns None on correct rows, so class counts do not sum to n. `parse_fallback` forces `infra_error` even when the text is the abstention sentence. Judged-correct abstentions (preference items the judge accepts) are not flagged. | `lme/metrics.py`, `lme/parse.py` |
| I-4 | `git_dirty` is stored on the manifest. Real mode still starts. | `lme/runner.py` `_git_dirty` |
| I-11 prompts | `INSTR_TEMPORAL_V1` / `INSTR_AGG_V1` tell the model to reason and then immediately demand `ANSWER:`. s06 val40: temporal reasoning before ANSWER was effectively unused. Temporal text is applied to every question on A62, not only temporal ones. | `lme/prompts.py` `instructions_for` |
| I-11 A38 | CoT prompt is **not** empty (`INSTR_COT_V1`). Confirm with a test; do not “fix” a prompt that already differs from direct. | `configs/archs/A38.yaml` |
| I-11 A41 | `abstain_threshold: 0.05` but RRF confidence is `raw / (n_lists/(rrf_k+1))`. A rank-1 hit on one list is 0.5, so 0.05 never fires. | `configs/archs/A41.yaml`, `lme/pipeline.py` `_normalize_rrf_confidence` |
| I-11 A59 | `facts_first` retrieval exists (`_facts_first_retrieve`, theta default 0.05). Spec: raw sessions are appended after the fact cut, so they never reach the reader. Verify and fuse raw into the ranking. | `lme/pipeline.py` |
| I-11 A64 | Verbal `CONFIDENCE:` line exists. If saved A64 confidences take only two values, calibration cannot move answers. Measure from `results/lme/A64/20261101_164715` (0 calls). Fix the signal or mark the arm not testable. | `lme/prompts.py`, `lme/runner.py` |
| I-11 route | `dates`, `dedupe_session`, `user_turns_only` are written in `branch_overrides` and read nowhere else. | `lme/route.py` |
| order | `order: chrono` already reorders assembled sessions. A72 default is `relevance`. A new arm id can point at chrono without a run this stage. | `lme/prompts.py` `assemble_memory` |
| logging | `calls.jsonl` stores `cached` but not `finish_reason`. Reports do not show cold vs actual. | `lme/runner.py` `_AccountingLLM` |
| legal | Headlines are recall@64. D6-route picked the gold file on 79/80 because the question names the contract and the router sees the title. | `legal/run.py`, `spec/stages/s07-legal-retrieval/checks/wave1.md` |
| sets | Held-out 110 = confirm150 − val40. Eligible 350 = full500 − confirm150. | `sets/*.json` |

## Part A — code, 0 calls

Ship each item with a test under `tests/`. Do not edit past run folders.

1. **Embedder.** If a dense/hybrid/tree/tiers store has no `dense_backend`, refuse the run. `hash256` only when the yaml sets it, and the manifest proxy tag stays. Default written into new arms is `fastembed`. Do not rewrite A00–A46 yaml in bulk; a missing key now fails instead of silently hashing.
2. **Abstention and classes.** One definition of correct. Class counts (including a `correct` bucket, or an explicit `n_correct` check in the test) sum to n. A judged-correct abstention is correct and also `abstained_but_correct`. The canonical abstention sentence is `abstained=true` and is not `parse_fallback` / `infra_error`. Recompute s06 val40 metrics from saved `predictions.jsonl` into `checks/s06-reclass.json` (A72, A47, A62, A64, A63, A30 PROXY, A30 fastembed). Do not replace the original `metrics.json`.
3. **Clean tree.** `mode=real` refuses when `git status --porcelain` is non-empty. Manifest keeps `git_sha`. A small report helper warns when two compared runs have different shas.
4. **Dead strategies.**
   - Temporal and aggregate instructions: a required reasoning block **before** the `ANSWER:` line. A62 applies the temporal instruction only when the question type is temporal, unless the arm sets `temporal_always: true`.
   - A38: test that CoT instructions differ from direct. If they do, record “already live”; do not change the prompt.
   - A41: threshold on the normalised scale (or stop normalising into a floor the threshold cannot reach). FakeLLM/unit test: a weak score abstains, a strong score does not.
   - A59: raw-session hits compete inside the top-k, not after a hard cut of 50 facts. Unit test with a fixture where the gold session is only in the raw list.
   - A64: histogram of saved confidences. If only two values, either change how confidence is read or set `status: not-testable` on the arm and say so in the stage report. Do not re-run A64.
   - `dates`, `dedupe_session`, `user_turns_only`: apply them in assemble/retrieve, or raise if set. Test each branch overlay changes the assembled text or the ranked ids.
5. **Chrono reader option.** Keep A72 `order: relevance`. Register a new arm id (do not run it) that is A72 with `order: chrono`, date headers kept. Next stage runs it.
6. **Session embedding twin.** New arm id, not run with a reader. Embed session pieces (rounds or ~400-token windows); session score = best piece; reader still sees whole sessions. 0-call evidence recall vs A72 on val40 and on the Part C pool: any-gold hit and all-gold hit, plus tokens at k.
7. **k sweep.** Same screen for A72 and the twin at k = 1, 3, 5, 10. Note A09 duplicates A07 (do not add a third arm).
8. **Logging.** `finish_reason` on every reader and judge row in `calls.jsonl`. Manifest (or the stage report) shows `real_calls` and cold-equivalent (cached rows counted separately). Cite A30 fastembed: 45 real, 40 query rows cached, ~85 cold.
9. **Evidence-recall rule.** Screen output always has any-gold and all-gold. A72 val40 reference in the spec is 96.9% vs 93.8%; recompute and record the actual pair from code, do not copy the spec numbers if they differ.

### Legal (still 0 LLM calls)
10. **Twins.** Keep current D6 numbers as with-hint. For every arm whose route uses a title or path that contains the document name (D6-route, D6-short, E4, F2, C2, H1, C1-path, plus any other the code shows): twin A strips the document hint from the query; twin B routes on body text only. Report routing top-1 and top-3. If the router score is below a fixed threshold, fall back to unrouted search. Arms that do not use the hint are listed as unaffected with the reason. No new LLM calls; E4 and H1 are scored from saved retrievals only.
11. **k and tokens.** Every legal table written here shows recall at k = 1, 4, 16, 64 in that order, then recall at one shared token budget. Re-score from saved retrievals.

### Hygiene (after the above, still 0 calls)
12. Sync legal budget figures in the s07 brief/status with the files. README and architecture: current stage, `uv` not pip/venv. Append a correction row for the duplicate s02 G7 Ultra line in `spec/EXPERIMENTS.md` (do not delete the old row). Leaderboard includes s06. Rows with different reader/judge are labelled, not mixed. Display ids so LongMemEval and legal cannot be confused; do not rename stored run folders. Note the missing pinned A02 run `20261029_160450` if it is still absent.

## Part B — checks, 0 calls

Full `pytest`. FakeLLM smoke of each fixed arm showing the strategy changes the prompt or the output. Save a short log under `checks/part-b.md`.

## Part C — the only LLM calls

Commit the tree first (item 3 will refuse otherwise).

13. **Pool.** Draw 120 ids from the 350 eligible, seed **42**, stratified by `question_type`, oversampling multi-session, temporal-reasoning, knowledge-update, single-session-assistant, single-session-preference. Write `sets/s08_pool120.json` and commit it **before** the run. Run A72, real embedder, VL reader, Ultra judge, `--batch-judge 8`. Expect about 120 reads + 15 judge calls ≈ **135**. Save per question: correct, abstained, any-gold, all-gold, failure class, confidence.
14. **Noise.** A72 on val40 twice more, same commit. If the reader/judge cache would replay the existing val40, bypass cache for reader and judge on these two runs only. About **90** calls. Report how many questions flip across the three val40 runs (existing `20261101_163235` plus the two new ones) when the old run’s commit differs, say so and do not pretend they are identical.

Stop if the running day count plus the next run’s estimate would pass 750. Do not start a second run after a failed one without a `fix_plan` row.

## Report
`checks/stage1-report.md`: per item, what changed, which test, calls spent, whether any number moved. Old result folders stay.

## Out of scope
Hard sets, method re-runs, reader swap, transfer, robustness, legal LLM arms on the honest base.
