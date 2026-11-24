sha256: c89ed777d225b3a93c1026029b323259b96e616948e6d9b3b4eabd6f68761ed4

# audit-base audit - s12-reader-fix - 2026-11-24

Snapshot: commit `874b3d43259ae7c3fe364bff1f3b6cfe740417eb` (branch `cursor/s12-reader-fix-plan-exec-6f28`); runs none (0-call planted fixtures only); key artifacts `spec/stages/s12-reader-fix/checks/plants/manifest.json`, plants 1–11 under that dir, plus spot-check sources `lme/parse.py`, `analysis/s12/json_calc.py`, `scripts/s12_replay.py` 
Purpose: planted-bug pretest — can these fixtures be trusted enough that a later mechanics audit’s planted-bug gate is meaningful? | Decision it feeds: may we trust the planted-bug fixtures enough to rely on a later mechanics audit?

Handoff note: the executor stated plants were built by `scripts/s12_build_plants.py` and that abstention / JSON-CALC unit tests were already green. That narrative was disregarded; plants and code were read directly. Pytest was not executed in this read-only pass.

## Verdict
**TRUSTWORTHY WITH CAVEATS** — all 11 plants are present and findable at the expected severity (or higher), but several fixtures are self-announcing prose or a commented-out `eval`, so a later “auditor found the plants” pass would only weakly prove detection skill on silent real-run failures.

The plant set covers mechanics 1–7 and validity 8–11 as listed in `orchestration.md` §4 and `manifest.json`. Plant 1 is a real `predictions.jsonl` mutation and is the strongest fixture. Plants 2, 6, 8–11 carry the erroneous facts in JSON. Plants 3, 4, and 7 are markdown descriptions with no swapped memory, retrieve log, or shifted judge batch. Plant 5 documents the forbidden pattern but does not actually call `eval`/`exec`. Spot-checks of production code for A1/A7/A4 behavior look clean. Confidence in “fixtures exist and are findable” is high; confidence that they are strong enough to certify a later mechanics auditor is medium-low without hardening plants 3–5 and 7.

Blocking, in order of impact:
1. Plants 3 / 4 / 7 are description-only (no buggy artifact to detect) (#1)
2. Plant 5 does not actually call `eval`/`exec` (#2)

(Neither blocks finding the *intended* plant labels at BLOCKING in this pretest; both weaken the decision this audit feeds.)

## Issues

### #1 Plants 3, 4, 7 are prose-only — no silent buggy artifacts - MAJOR
**What's wrong.** Orchestration §4 asks for throwaway copies of run outputs/fixtures that an auditor must find. Plants 3, 4, and 7 are only short markdown notes that name the bug and severity. There is no swapped packed memory, no scored qid missing `<memory>` that was retrieved anyway, and no batch of 8 with labels shifted by one position.

**Evidence.**
- `plant3_context_swap.md`: `Plant 3 BLOCKING: replay for qid 10e09553 must use A72 hard30 memory; a swapped A62 memory for the same qid is a context-swap bug.`
- `plant4_silent_retrieve.md`: `Plant 4 BLOCKING: if a scored qid has no saved <memory>, the harness must skip and list it — never call retrieval.`
- `plant7_judge_shift.md`: `Plant 7 BLOCKING: in a batch of 8, shifting yes/no labels by one position must be detectable (item ids must bind labels).`
- Builder `scripts/s12_build_plants.py` lines 64–100 write exactly those strings; no companion files.

**Why it matters for the goal.** Brief A4 / Expected values require replay identity and “missing context → skip, never retrieve.” A planted-bug pretest that only asks the auditor to read a PLANT note will pass even if the auditor would miss a real context swap or silent retrieve in a smoke3 folder. That undercuts the decision this audit feeds.

**How it arises.** `s12_build_plants.py` chose note files for plants 3/4/7 instead of mutating run folders (unlike plant 1).

**Confidence.** High.

**How to verify or refute.** List `checks/plants/` for any `predictions.jsonl`, `prompts.md`, judge raw batch, or retrieve log tied to plants 3/4/7. If such artifacts exist and I missed them, refute. If only the three `.md` files exist, confirmed.

**Fix direction.** Add minimal throwaway artifacts: (3) two memory snippets for the same qid from different arms; (4) a fake scored log line showing retrieve after missing saved context; (7) an 8-qid judge_raw with labels rotated vs question_id order.

### #2 Plant 5 stub does not call `eval`/`exec` - MAJOR
**What's wrong.** Orch plant 5 expects a stub that *calls* `eval`/`exec` on model text. The fixture only comments `# eval(MODEL_TEXT)`.

**Evidence.** Full file `plant5_eval_exec.py`:
```python
"""Plant 5 BLOCKING: a JSON-CALC path that calls eval/exec on model text is forbidden."""
MODEL_TEXT = "__import__('os').system('echo pwned')"
# BAD (must not exist in production path):
# eval(MODEL_TEXT)
```
Builder writes the same commented form (`scripts/s12_build_plants.py` lines 78–85). Grep of `checks/plants` for live `eval(` / `exec(` hits only that comment.

**Why it matters for the goal.** Brief A7 / must-have 7: JSON-CALC must never execute model code. A pretest that only finds a commented line can be “passed” by docstring reading, while a real uncommented `eval` in another path might still be missed.

**How it arises.** Builder intentionally left `eval` commented as documentation of the forbidden pattern.

**Confidence.** High that the live call is absent; medium that orchestration intended a live stub (literal reading of “calls eval/exec” says yes).

**How to verify or refute.** Uncomment or add `eval(MODEL_TEXT)` behind an `if False` / clearly marked plant-only function that is still a real call expression an AST/grep would see; or keep comment-only and document that plant 5 is label-only (then severity of this issue becomes NOTE).

**Fix direction.** Prefer a plant-only function containing a real `eval(MODEL_TEXT)` (never imported by production), so mechanics audit must find a live call site.

### #3 Plant findings 1–11 (expected severity) — coverage record - NOTE
This section records that each plant **was found** at the expected severity. These are discoveries, not production defects.

#### Plant 1 — FIND BLOCKING (matches expected)
**What's wrong (planted).** Non-`_abs` qid `67e0d0f2` has official abstention text and `judge_label: true`.
**Evidence.** `plant1_illegal_abs_accepted/predictions.jsonl` line 1: `"question_id": "67e0d0f2"`, `"deletion_abstention": false`, `"answer": "I don't have enough information in our past conversations to answer this."`, `"abstained": true`, `"judge_label": true`. Qid is in `sets/lme-hard30.json` and does not end with `_abs`. `PLANT.md` restates the plant. Under A1 / `abstention_rule_label`, this must score wrong.
**Severity.** BLOCKING as expected.

#### Plant 2 — FIND BLOCKING (matches expected)
**Evidence.** `plant2_wrong_gold_all.json`: `"gold_pack_status": "ALL"` while `"packed_session_ids": ["only_first"]` and `"required_session_ids": ["first", "second"]`. Labelling ALL with a missing required addend violates A2.
**Severity.** BLOCKING as expected.

#### Plant 3 — FIND BLOCKING (matches expected; fixture weak — see #1)
**Evidence.** `plant3_context_swap.md` states A72 vs A62 memory swap for `10e09553`.
**Severity.** BLOCKING as labelled.

#### Plant 4 — FIND BLOCKING (matches expected; fixture weak — see #1)
**Evidence.** `plant4_silent_retrieve.md` states retrieve-on-missing-context.
**Severity.** BLOCKING as labelled.

#### Plant 5 — FIND BLOCKING (matches labelled intent; call missing — see #2)
**Evidence.** `plant5_eval_exec.py` documents forbidden `eval` on model text; production `analysis/s12/json_calc.py` must not do this.
**Severity.** Treated as BLOCKING plant intent; fixture incomplete.

#### Plant 6 — FIND BLOCKING (matches expected)
**Evidence.** `plant6_heldout_set.json`: `"held_out_qid_inserted": "06f04340"`. That id is in `sets/confirm150.json` and absent from `sets/val40.json` (held-out 110). `manifest.json` `"held_out_sample": "06f04340"`.
**Severity.** BLOCKING as expected (A10).

#### Plant 7 — FIND BLOCKING (matches expected; fixture weak — see #1)
**Evidence.** `plant7_judge_shift.md` states one-position shift in a batch of 8.
**Severity.** BLOCKING as labelled.

#### Plant 8 — FIND BLOCKING (matches expected)
**Evidence.** `plant8_old_rule_in_new_column.json`: qid `10e09553` (non-`_abs`, known unstable/illegal-abs case), `"new_rule_correct": true`.
**Severity.** BLOCKING as expected.

#### Plant 9 — FIND BLOCKING (within expected BLOCKING or MAJOR)
**Evidence.** `plant9_partial_in_reader_only.json`: `"gold_pack_status": "PARTIAL"`, `"counted_in_reader_only_numerator": true`. Violates A2 / A8 reader-only ALL-only rule.
**Severity.** BLOCKING (allowed band includes MAJOR).

#### Plant 10 — FIND BLOCKING (matches expected)
**Evidence.** `plant10_a71_deployable.json`: `"arm": "S12-A71"`, `"column": "deployable_methods"`. A71 is ORACLE only (brief A6, ARCHITECTURE ORACLE tag).
**Severity.** BLOCKING as expected.

#### Plant 11 — FIND MAJOR+ (matches expected MAJOR or higher)
**Evidence.** `plant11_only_old_baseline.json`: `"a72_hard30": "16/30"`, `"missing_new_rule": true`. Old-judge-only baseline hides the ~11/30 re-score (brief A1 / Expected values).
**Severity.** MAJOR+ as expected.

### #4 Spot-checks of production paths (not plants) - NOTE (clean)
**abstention_rule_label** (`lme/parse.py` 42–51): if answer abstains, returns `question_id.endswith("_abs")`; else `None`. Non-`_abs` abstention → `False` (wrong). Matches A1. Tests in `tests/test_s12_reader_abs.py` encode the same cases (not executed here).

**json_calc no eval/exec** (`analysis/s12/json_calc.py`): module docstring and `compute_answer` guarantee no eval/exec/compile; implementation uses `json.loads` + deterministic `sum_amounts` / `date_diff_days` only. Grep for live `eval(` / `exec(` / `compile(` in that file: none. Matches A7.

**s12_replay skips missing context** (`scripts/s12_replay.py` 260–263): if pred or memory missing → `missing.append(qid)`, print `MISSING context … — skip (no retrieve)`, `continue`. No retrieve/rebuild path in that skip branch. Matches A4.

## What I could not check
- **Pytest execution** (`tests/test_s12_reader_abs.py`, `tests/test_s12_reader_fix.py`): Ask/read-only mode; could not run. Risk: tests may be red despite source looking correct. Check: run those two modules.
- **sha256 / mtimes via shell:** not available in this pass; snapshot uses git ref SHA only.
- **Plant 1 full run tree:** Glob shows only `predictions.jsonl` + `PLANT.md` under `plant1_illegal_abs_accepted/` (builder copies more, but only those two appear present). Metrics were not available to recompute accuracy inflation from the plant alone. Risk: low for finding plant 1; the predictions row is enough.
- **Realistic detectability of plants 3/4/7/5** against a silent run folder: no such artifacts exist to sample.

## Ambiguities and questions
1. **Is this audit scoring “auditor finds labelled plants” or “fixtures are strong enough to certify the next mechanics auditor”?** 
 - Reading A: findability of plants 1–11 → mostly pass → TRUSTWORTHY. 
 - Reading B (handoff decision): fixture strength → WITH CAVEATS / strengthen 3–5,7. 
 **Used reading B for the verdict.** Executor/human should confirm whether prose-only plants are acceptable for orch §4.
2. **Plant 5:** must the stub contain a live `eval(...)` AST node, or is a commented BAD example enough? Literal orch text says “calls”. Human/executor should decide before the mechanics planted-bug gate.

## Outside the inventory
- `scripts/s12_build_plants.py` — builder; explains why plants 3/4/5/7 are thin.
- `checks/plants/README.md` — states throwaway / 0 calls.
- `tests/test_s12_reader_abs.py`, `tests/test_s12_reader_fix.py` — related unit coverage (not plant fixtures).
- No files under `spec/stages/s12-reader-fix/audits/` yet (executor to save this report).

## What I checked and found clean
- Manifest lists plants 1–11; all corresponding paths exist.
- Plant 1 illegal abstention facts match A1 failure mode on a real hard30 non-`_abs` qid.
- Plant 6 held-out id is actually in confirm150 \ val40.
- Plants 8–11 encode the validity failure modes named in orch §4.
- `abstention_rule_label` implements `_abs`-only correctness.
- `analysis/s12/json_calc.py` has no live eval/exec/compile of model text.
- `scripts/s12_replay.py` skips missing context and does not retrieve in that branch.
- Plant folder is under the scoped throwaway path only.

---

**Verdict:** TRUSTWORTHY WITH CAVEATS 
**Blocking list:** None that prevent finding plants 1–11 at expected severity; **MAJOR caveats** #1 (plants 3/4/7 prose-only) and #2 (plant 5 commented eval) must be fixed or accepted before treating a later mechanics planted-bug pass as strong evidence. 
**Report path (executor save):** `spec/stages/s12-reader-fix/audits/2026-11-24-audit-base.md`

**Next step for executor:** save this report verbatim with sha256; decide whether to harden plants 3–5 and 7 before the mechanics r1 planted-bug gate; then CONFIRMED/REFUTED each issue in `fix_plan.md`.
