# plan — s06-performance

Drafted 2026-11-01 (Europe/Moscow) for execution. The start sha is recorded in `fix_plan.md` when this file's commit lands. After that sha, changes go to `fix_plan.md`, not here.
Goal, Vision, acceptance rules, expected values, done test: [`brief.md`](brief.md). Agents: [`orchestration.md`](orchestration.md). Discussion: [`context/v2/CHEAP-EVAL.md`](../../../context/v2/CHEAP-EVAL.md).

## Conclusion
- Batching is a run switch on the harness, default off. It is not a new architecture and it does not edit method YAMLs or past run folders.
- Two caches stay separate. The transport cache (`cache/llm/<setting>/v2/`) keeps today's rules. A new item ledger (`cache/items/<setting>/v1/`) keys one graded item. Measurement calls do not read the ledger. A replay after the measurement does.
- Validation re-judges saved answers. It does not run the reader. The 80 pairs and the pass rules are already frozen under `checks/`.
- Order of real judge calls: 16-pair Gemma single spot check, stop under 90 % vs Laguna; then batch 16; then batch 8; then 4 only if 8 fails; then one shuffle of the winning size (seed 42).
- The debug8 sweep uses the chosen judge batch size, canary-only method-card arms first, and stops at the free-only 200/UTC-day cap with a remaining list.

## Layout
| Path | Role |
|---|---|
| `lme/batching.py` | Pack a role's items, parse replies by item id, item-ledger key, pass invariants. |
| `lme/rule_judge.py` | Number / date / name matcher. Returns `None` when the gold is not matchable. |
| `lme/metrics.py` | `wilson_interval(k, n)` for agreement. |
| `lme/config.py` | New `batch` block. Unknown keys still fail. |
| `lme/runner.py` | Three passes when `batch.judge` or `batch.read` is non-zero. Single mode keeps today's per-question loop and today's prediction keys. |
| `lme/llm.py` | No change to the transport-cache key. Item ledger is not stored there. |
| `scripts/rejudge_batch.py` | Validation driver. Reads saved `predictions.jsonl`. Judge calls only. |
| `configs/base.yaml` | `batch.judge: 0`, `batch.read: 0`, `batch.read_item_cache: false`, `batch.judge_max_tokens: 800`. |
| `tests/test_batch_judge.py` | Offline tests mapped to A1–A12, A15. |
| `checks/sample-ids.json` | Frozen 80 pairs and the 16-pair spot subset. |
| `checks/pass-rules.json` | Frozen numeric rules. |
| `checks/reference-guards.json` | Two synthetic guards. |
| `checks/validation/` | Raw prompts, replies, and the report. Written at run time. Not a substitute for `fix_plan.md`. |
| `checks/sweep-remaining.json` | Written when the day cap stops the sweep. |

`checks/` means `spec/stages/s06-performance/checks/`.

## Switch
```yaml
batch:
  judge: 0                 # 0 = one judge call per question, today's path
  read: 0                  # answerer batch size; 0 = off
  read_item_cache: false   # measurement stays false
  judge_max_tokens: 800    # batched judge only; single mode stays at judge.max_tokens 10
```
- Allowed judge sizes: 0, 4, 8, 16. Anything else is a config error.
- A run records `batch_judge`, `batch_read`, and `read_item_cache` on the manifest.
- A batched verdict adds `judge_mode`, `judge_batch_size`, `judge_batch_position`. Single mode does not add these keys (A2: FakeLLM single-mode prediction keys stay the pre-stage set).
- Validation and the debug8 sweep pass `fallbacks=[]` on judge calls. A 429 retries the same id. A dead primary stops the run with a diagnosis. The 26B fallback is not used to fill scores.
- A row whose `judge_model` is not `google/gemma-4-31b-it:free` is excluded from every denominator. Two or more such rows on the spot-check 16 stops the spot check. Five or more on the 80 stops that batch size.

## Item id and ledger
- Study item id: `{arch}/{timestamp}/{qid}` from `checks/sample-ids.json`.
- Guard id: `guard-yes` and `guard-no`.
- Ledger path: `cache/items/<setting>/v1/<role>/<sha256>.json`. `setting` comes from the saved row (`s` for this sample). The directory is gitignored with the rest of `cache/`.
- Ledger blob, sorted keys, schema `item-v1`: `role`, `model`, `prompt_version` (`JUDGE_PROMPT_V` for the judge), `question_type`, `abstention`, `question`, `gold`, `answer`. Not the batch id, not the position, not sibling items.
- The transport cache is still the full message list. A batch of 16 is one transport blob. That blob is not a hit for a single item.
- Measurement (`read_item_cache: false`) writes the ledger and does not read it, so size 8 and the shuffle pay their own calls.
- After the winning size is chosen, one ledger replay of that size must report 0 new calls (A5). The offline test covers single-mode write → batched read on the same item.

## Judge batch format
- Each study item's body is `get_anscheck_prompt(...)` unchanged. The wrapper only adds ids.
- Prompt shape:

```
Grade each item on its own. Reply with one line per item and no other text.
<item-id> yes
<item-id> no

Item <item-id>
<official prompt>

Item <item-id>
<official prompt>
```

- Parser: strip a single leading `<think>...</think>` if present. Then every non-empty line must be `^<expected-id> (yes|no)$`. Missing, extra, or duplicate ids fail the pass. Do not run `judge_label()` on the whole blob. `"yes" in text` stays the single-mode rule only.
- `judge_batch_position` is the index of the item's `Item` block in that prompt, starting at 0.
- `finish_reason=length` fails the batch. Rerun that batch once at `judge_max_tokens` 1600. A second length failure stops the validation.
- Guards are appended by the slot rule, not counted as study items. Even batch index: `guard-yes` at the first Item block, `guard-no` at the last. Odd batch index: swapped. A wrong guard fails that batch. Rerun the batch once. A second wrong guard stops.
- Study-item count per call is the configured size (16, 8, or 4). Guards ride in the same call, so they add no calls. 80/16 = 5 calls, 80/8 = 10, 80/4 = 20.

## Rule judge
- Not the question-type router in `lme/route.py`.
- Not matchable, return `None`: qid ending `_abs`, `question_type == single-session-preference`, gold that is a sentence or a rubric.
- Number: gold is an integer written as digits or as an English word in zero..thirty. The answer matches when that integer appears as a whole token. No off-by-one.
- Date: gold parses with one of `%Y-%m-%d`, `%Y/%m/%d`, `%d %B %Y`, `%B %d, %Y`. The answer matches when it contains the same calendar day.
- Name: gold is 1–3 tokens, each starting with an uppercase letter, no digits. The answer matches when the casefolded gold appears as a phrase.
- A12 compares the rule's boolean to the chosen-size batched label on every matchable pair in the 80. Any disagreement is listed. A12 failure leaves rule judging off. It does not change a size that passed A8, and it does not by itself stop the sweep. The validity audit still sees the list.

## Sample
Frozen before any s06 call. File: `checks/sample-ids.json`. Hashes are sha256 of each `predictions.jsonl`.

| Arch | Run | Role in the sample |
|---|---|---|
| A07 | `20261029_160637` | spot + 80; hybrid read |
| A72 | `20261030_230800` | spot + 80; real hybrid baseline |
| A04 | `20261029_160056` | 80; closed book |
| A15 | `20261028_225415` | 80; extracted facts |
| A27 | `20261029_161337` | 80; query rewrite |
| A34 | `20261030_103617` | 80; chain-of-note |
| A40 | `20261030_120835` | 80; self-consistency |
| A47 | `20261030_231155` | 80; real dense |
| A59 | `20261031_005434` | 80; writer |
| A62 | `20261031_030703` | 80; temporal answer |

All 8 debug8 qids, in `sets/debug8.json` order, on each arch. That is 80 study pairs. The spot check is the 16 pairs from A07 and A72, which already include `6456829e`, `a89d7624`, `370a8ff4`, and `0a995998`.

Unshuffled batch order is the file order. The shuffle permutes study ids with seed 42 and leaves the guard slot rule in place.

## Call budget
| Step | Calls | Stop |
|---|---|---|
| Spot, Gemma single, 16 pairs, `max_tokens` 10 | 16 | under 15/16 vs Laguna, or ≥ 2 non-31B rows |
| Batch 16 | 5 | A8 fail → size 16 fails, continue to 8 |
| Batch 8 | 10 | A8 fail → try 4 |
| Batch 4, only if 8 failed | 20 | A8 fail → stop → human |
| Shuffle of the winning size | 5, 10, or 20 | position rule fails → that size fails; if a smaller size already passed, it becomes the winner and is shuffled; if none remains, stop → human |
| Ledger replay of the winner | 0 | any real call → stop |
| One smoke3 canary before the spot check | ≤ 40 | existing canary stop |

When size 16 passes, the validation total is 16+5+10+5 = 36, plus the canary. Above 80 validation calls, stop. The canary is not part of the 80.

## Three passes (debug8 after the size is chosen)
Used when `batch.judge > 0`. The same per-item functions as today's runner.

1. **Build.** Assemble each question's context. Write `contexts.jsonl` in the run folder. No reader or judge call.
2. **Answer.** `batch.read == 0`: one reader call per question, as today. `batch.read > 0`: pack reader prompts with the same id parser, map answers back, then the judge sees the parsed answer only. This stage ships the switch and FakeLLM coverage. The real answerer debug8 runs only if the judge validation passed and ≥ 8 free-cap calls remain that day.
3. **Judge.** Pack by `batch.judge`. Map verdicts by id.

Invariants after each pass, saved as `pass-invariants.json` in the run folder: ids in = ids out + logged exclusions; each id once; no id from another arch in the batch; ledger hits equal the expectation for that pass (`0` when `read_item_cache` is false and the pass is the first grading of those items). A failure stops the pass. The next pass does not start.

Cross-method: one judge batch may contain items from several arches (the validation does). One answerer batch may contain items from several arches. A batch never mixes roles, and it never mixes a method's internal calls (writer windows, query rewrites) with another method. Within-method batching is a note in `fix_plan.md` only.

## Sweep
Method-card arms with a config file. Delayed cards with no refreshed card stay out: A55, A57, A58, A65–A70.

Canary-only first (no successful Laguna debug8): A48, A49, A50, A51, A52, A54, A56, A71, A53, A60.
Then arms that already have Laguna debug8 and still need a batched Gemma debug8: A72, A47, A62, A63, A64, A61, A59.

Before each arm, read `results/lme/_budget/budget_day.json` for the UTC day. Remaining free-cap room is `200 - count`. Skip the arm and append it to `checks/sweep-remaining.json` when the arm's estimate is above the remaining room. Do not start that arm. Writer arms sit at the end so the cap cuts them before the read arms when the day is short. The ratio alarm is judge calls only: debug8 has 8 judge calls in single mode and 1 judge call at size ≥ 8.

## Steps
1. Add the `batch` block and the single-mode key-set snapshot test (A2). Transport-cache test: a judge entry written on a real-shaped call is not read unless `LME_REPLAY=1`.
2. `lme/batching.py` and `lme/rule_judge.py`, with the tests in the table below. No network.
3. Wire three passes into `runner.py` behind the switch. FakeLLM smoke3: single mode unchanged; batched mode passes invariants; kill after the first judge batch and resume with 0 new calls for finished ids.
4. `scripts/rejudge_batch.py` on a FakeLLM scripted ledger: size 16 then size 8 both issue batch calls (cache reads off); a following replay issues none; a planted id swap fails invariants.
5. Mechanics audit on the smoke3 FakeLLM run plus one real canary (`--qid 3d86fd0a` on A72, `batch.judge` 8, `fallbacks=[]`). Planted swap fixture included. Stop for the audit before the spot check.
6. Spot check, then the size sweep, then the shuffle, then the ledger replay. Write `checks/validation/report.md` from `pass-rules.json`. Do not edit the rules.
7. Validity audit. Then the debug8 sweep under the cap. Then `audit-trajectory` and the done test.

## Tests
| Test | Acceptance |
|---|---|
| Single-mode FakeLLM prediction keys equal the snapshot | A2 |
| Judge transport blob not read unless `LME_REPLAY=1` | architecture cache line |
| Pack/parse round-trip; missing, extra, and duplicate ids fail | A3 |
| Swapped id pair fails invariants | A3, planted bug 1 |
| One id judged twice after a scripted resume fails | A4, planted bug 3 |
| Ledger key unchanged when batch mates change; single write then batched read hits; a key that includes the batch id misses | A5, planted bug 2 |
| Measurement flag forces a second size to call again | A5, A9 |
| Accuracy-flat fixture, 3 lenient and 3 strict, fails the 95 % rule | A8, A10 |
| Wilson interval on 77/80 | A10 |
| Guard failure excluded from the denominator and failing the batch | A8 |
| Position rule: one changed disagree id passes; two fails; a named qid flip fails | A8, A9 |
| Spot rule: 15/16 passes, 14/16 stops | A11 |
| Rule matcher: `8` and `five` match, preference and `_abs` return `None`, off-by-one number does not match | A12 |
| `yes` inside one item's official prompt cannot flip a neighbour | A3 |
| Existing `tests/test_proxy_mode.py` and `tests/test_core.py` unchanged | A2, A15 |

## Report
`checks/validation/report.md`, generated only from the raw files and `pass-rules.json`:

- Spot: k/16 vs Laguna, pass or stop.
- Separation table for the 16: item id, Laguna, Gemma-single, batched, drift bit, batching bit.
- Per size: k/80, Wilson interval, lenient ids, strict ids, guard results, fallback exclusions, pass or fail.
- Shuffle: disagree-set difference, the four qids, pass or fail.
- Chosen size, one sentence, quoting the rule.
- Rule-judge disagreements, or "none".
- Call counts by step.

Raw files kept beside the report: one JSONL of sent prompts and one JSONL of replies per step, with item id, position, and model. The validity audit recomputes the numbers from those files.
