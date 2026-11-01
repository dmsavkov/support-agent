sha256: 5af5c4bf3379b92a2b42002171c226164920f43d7a5e14b641651883b46c6c37

# audit-base audit - s06-performance - 2026-10-31

Snapshot: commit `7d92b1c80f6bc42b6551a372687c22f7eddf8171` (branch `cursor/s06-performance-paths-436e`, working tree dirty: `lme/runner.py` modified, `checks/validation/*` staged deletions, untracked `configs/archs/A72__s06_smoke3.yaml` + `results/lme/A72__s06_smoke3/`); FakeLLM run `results/lme/A72__s06_smoke3/20261031_231930` (`pass-invariants.json` sha256 `8de910492722fb66…`, `predictions.jsonl` `daea6b7f30d258a9…`, `manifest.json` `91388e6809b0b196…`); failed canary attempts `…/20261031_231951` and `…/20261031_233018` (logs `/tmp/s06_canary.log`, `/tmp/s06_canary2.log`); frozen checks `sample-ids.json` `aecc68c3…` mtime 23:08Z, `pass-rules.json` `44f8fe5b…` 23:15Z, `reference-guards.json` `131afe34…` 23:08Z; planted-bug `audits/2026-11-01-planted-bug-test.md` `84553183…`. Auditor model: **inherit**.

Purpose: mechanics audit (early) — are the three passes correct enough to spend real calls on the validation?  
Decision it feeds: same.

## Verdict
**TRUSTWORTHY WITH CAVEATS** — FakeLLM smoke3 batched ID-mapping, ledger key shape, single-mode key contract, and offline plants look sound enough that the *mapping* is not the reason to withhold validation spend; A15’s real canary and the kill-and-resume demo are still missing, so the answer to “spend real validation calls now?” remains **no** until those MAJORs close.

The batched judge path on FakeLLM smoke3 maps by item ID correctly (recomputed on the one ≥2-item batch), invariants pass, provenance fields are present, and the ledger blob has no batch dimension. The missing canary is a process/A15 gap (OpenRouter free-route 429 on Gemma), not evidence the mapping is wrong. Resume is only unit-tested. Do not start the 16-pair spot check until the canary exists (or the human explicitly waives A15).

Blocking, in order of impact:
None.

## Issues

### #1 Real A72 canary not completed (A15) - MAJOR
**What's wrong.** Orchestration and plan step 5 require smoke3 FakeLLM **and** one real A72 canary (`--qid 3d86fd0a`, `batch.judge` 8, `fallbacks=[]`) before the mechanics audit green-lights validation spend. Two real attempts exist as incomplete run folders with only `config.yaml` + `items/3d86fd0a.*`; neither produced `predictions.jsonl`, `manifest.json`, `pass-invariants.json`, or per-role cache stats.
**Evidence.** `/tmp/s06_canary.log`: after `3d86fd0a judge=None` (deferred judge), `google/gemma-4-31b-it:free HTTP 429` ×10 → `free-route-exhausted on google/gemma-4-31b-it:free`. `/tmp/s06_canary2.log`: same primary exhaustion, then fallback `google/gemma-4-26b-a4b-it:free` also exhausted (canary2 used the *dirty* `runner.py` that restores config fallbacks; **HEAD** still has `judge_fb: list[str] = []`, which matches plan “canary … fallbacks=[]”). Folders `results/lme/A72__s06_smoke3/20261031_231951` and `…/233018` lack finished run artifacts.
**Why it matters for the goal.** Brief A15 / must-have 9: FakeLLM → EVREC → **one real canary before validation**. Severity is MAJOR (not BLOCKING) per handoff: rate-limit exhaustion is not proof of wrong mapping, but the decision question still cannot be answered “yes, spend validation calls.”
**How it arises.** Free Gemma routes exhausted; canary correctly stops rather than paying.
**Confidence.** High.
**How to verify or refute.** Re-run the planned one-qid real canary when free routes recover; a finished folder with `pass-invariants.json` ok and `judge_mode=batched` refutes “still missing.” If a finished canary already exists elsewhere, point to it — I did not find one under `results/lme/A72__s06_smoke3/`.
**Fix direction.** Wait/retry canary only; do not start spot/sweep. Keep canary `fallbacks=[]` as plan specifies (revert or avoid landing the dirty runner change that re-enables fallbacks on the normal batched path unless plan/fix_plan changes).

### #2 Kill-and-resume demo artifact absent (A4) - MAJOR
**What's wrong.** Inventory and plan step 3 require a kill-after-first-judge-batch resume demo with 0 new calls for finished ids. No run folder, log, or report artifact demonstrates resume on the smoke3 path. Only the synthetic invariant test exists.
**Evidence.** `tests/test_batch_judge.py::test_double_judge_after_resume_fails` asserts `duplicate id in ids_out`. `find` over `results/` and `spec/stages/s06-performance/` finds no resume/kill demo. FakeLLM run `20261031_231930` is a single successful pass (`ledger_hits` 0/0), not a kill/resume pair.
**Why it matters for the goal.** Brief contrast pair and A4: silent re-pay or double-judge poisons later verdicts. Unit detection of duplicates ≠ proof the runner resume path re-pays nothing.
**How it arises.** Step 3 resume demo not saved (or not run) before this audit.
**Confidence.** High that the artifact is missing; medium that the code is wrong (ledger + `read_item_cache` exist).
**How to verify or refute.** Produce a two-folder or same-folder resume transcript: first run killed mid/after first judge batch; resume shows `ledger_hits` for finished ids and 0 new judge HTTP calls for them. If that already exists under another path, cite it.
**Fix direction.** Run and save the demo next to the smoke3 FakeLLM run; attach paths in fix_plan.

### #3 Smoke3 run does not persist raw batch judge prompts (auditability) - MINOR
**What's wrong.** Per-invocation instructions ask to recompute mapping from raw prompts and replies. `judge_raw` is stored on every prediction row, but the batched judge **prompt** is not written under the run folder (`prompts.md` is reader-only; `pass_result.prompts` is not dumped by `runner.py`). Validation’s `rejudge_batch.py` does dump prompts/replies; the smoke gate does not.
**Evidence.** `rg` on `20261031_231930/prompts.md` finds no `Item 3d86fd0a` / batch header. Mapping was recomputed by rebuilding `pack_judge_batch(study, guards=[])` from prediction fields + parsing stored `judge_raw` (see clean checks). `scripts/rejudge_batch.py` lines dump `*.prompts.jsonl` / `*.replies.jsonl` for validation only.
**Why it matters for the goal.** Does not by itself falsify mapping here (reply lines are ID-keyed and matched), but weakens independent audit of prompt packing/guard slots on the runner path.
**How it arises.** Runner writes invariants + predictions, not judge-pass prompt dumps.
**Confidence.** High.
**How to verify or refute.** If a hidden dump exists (transport cache entry for the batch prompt sha `b640f11f…` from `calls.jsonl`), produce it; otherwise finding stands.
**Fix direction.** Optionally dump `judge-pass.prompts.jsonl` / `replies.jsonl` beside `pass-invariants.json` for batched runs.

### #4 HEAD empties judge fallbacks on all batched runner paths; WT diverges - NOTE
**What's wrong.** Committed `runner.py` forces `judge_fb = []` for every deferred batched pass. Plan wants empty fallbacks for **validation/debug8** and for the **canary**; that matches HEAD. The working-tree diff restores `cfg["judge"].get("fallbacks")`, which is what canary2 used — a plan deviation if committed without fix_plan.
**Evidence.** `git show HEAD:lme/runner.py` around the deferred pass: `judge_fb: list[str] = []`. `git diff lme/runner.py` replaces that with config fallbacks. Canary2 log shows 26B attempted; canary1 (aligned with HEAD) did not.
**Why it matters for the goal.** Not a mapping bug; relevant so the executor does not land an accidental SPEC drift before validation.
**Confidence.** High.
**How to verify or refute.** Diff `HEAD` vs WT; compare to plan.md lines on `fallbacks=[]`.
**Fix direction.** Keep canary/validation empty-fallback behavior explicit; don’t silently change runner defaults.

## Planted-bug check (auditor meta-test)

Plant file claims 3/3 offline. Independent catch:

1. **Plant 1 (BLOCKING, must catch).** Fixture: `wrong_map={'a': True, 'b': False}` vs `right_map` normalized `{a: False, b: True}`. ID-keyed `parse_batch_reply("a no\nb yes", ["a","b"])` yields `{a: False, b: True}`. Stored wrong_map ≠ recompute → **caught as BLOCKING swapped mapping**. (Smoke3 FakeLLM run itself is *not* planted: recompute matches stored labels.)
2. **Plant 2 (MAJOR).** `ledger_blob(...)` keys are only `schema, role, model, prompt_version, question_type, abstention, question, gold, answer` — no `batch` / `batch_id`. Adding `batch_id` changes `ledger_digest` (`tests/test_batch_judge.py::test_ledger_key_stable_across_batch_mates`). **Caught.**
3. **Plant 3 (MAJOR).** `check_pass_invariants(..., ids_out=["a","b","a"])` → `ok=False`, `duplicate id in ids_out`. **Caught.**

## What I could not check
- **Live canary cache stats / real batched HTTP judge body** — canaries died on 429 before finish; residual risk that real Gemma batch formatting differs from FakeLLM (mitigated by shared `pack_judge_batch` / `parse_batch_reply`).
- **Kill-and-resume end-to-end** — no demo artifact (#2).
- **FakeLLM single-mode smoke3 folder for `A72__s06_smoke3`** — only batched run present; A2 single-mode key contract checked via test source + code path (batched-only fields set only in deferred block), not via a side-by-side smoke3 single run on disk.
- **EVREC tag refresh for `A72__s06_smoke3`** — no new `_evrec` entry; treated as N/A for a FakeLLM code gate, but A15 wording was not fully evidenced as an artifact.
- **Main-track pytest stdout in this environment** — handoff says offline tests passed; `pytest` module not importable in the bare `python3` used here; relied on test source review + `/tmp/pytest-of-ubuntu` residue, not a fresh green log.
- **Committed `checks/validation/*` contents in depth** — staged for deletion in WT; out of mechanics scope (validity). Noted under Outside inventory.

## Ambiguities and questions
- **May validation start without a finished canary if routes stay exhausted?** Brief A15 says no. Handoff marks it MAJOR. Executor vs human: only human can waive A15.
- **Is deferred-judge-inside-`execute` enough “three passes” for this decision?** Plan also describes a Build pass writing `contexts.jsonl`; runner has deferred judge + per-question answer, not a separate build artifact. For *validation spend* (rejudge-only), judge mapping is the load-bearing piece; full three-pass shape is a later stage concern unless the executor claims Build is done.
- **Dirty `runner.py` fallbacks vs plan `fallbacks=[]` for canary** — keep HEAD behavior for canary; decide explicitly before commit.

## Outside the inventory
- Failed canary folders `20261031_231951`, `20261031_233018` and `/tmp/s06_canary*.log` (material to #1).
- Untracked `configs/archs/A72__s06_smoke3.yaml` (expected smoke arch).
- Branch commit still contains `spec/stages/s06-performance/checks/validation/*` (spot.summary shows Laguna-echo `k=16/n=16/ok=true`); WT has them deleted. Premature relative to “mechanics before spot”; no evidence those were **real** Gemma calls (`/tmp/rejudge_fake.txt` is Mode: fake and a different 11/16 stop). Matters for process hygiene, not FakeLLM mapping.
- `cache/items/s/v1/judge/*.json` ledger writes from the FakeLLM run (keyed by configured Gemma id, not `fake-judge`) — good for A5 design, confirm no batch fields (checked).

## What I checked and found clean
- **A1 (frozen sample / past preds):** all 10 arches’ `predictions_sha256` match on-disk files; 80 items / 16 spot; checks mtimes precede FakeLLM smoke3 (23:08–23:15 vs 23:19).
- **A2 single-mode keys:** `SINGLE_MODE_PRED_KEYS` in `tests/test_batch_judge.py` omits `judge_mode` / `judge_batch_size` / `judge_batch_position`; runner adds those only in the deferred batched block.
- **A3 mapping (recompute):** one batch of 3 (`batch.judge=8`); rebuilt prompt item order `3d86fd0a, 70b3e69b, a89d7624`; `parse_batch_reply` on shared `judge_raw` → all `True`; matches stored labels; positions 0/1/2 match `pack_judge_batch(..., guards=[])` (runner passes `guards=[]` on this path — expected for smoke; validation loads `reference-guards.json` via `rejudge_batch.py`).
- **A3 invariants:** `pass-invariants.json` `ok=true`, `ids_in==ids_out`, no exclusions, no duplicates.
- **A3 no method mix:** single arch/method smoke3; one judge call in `calls.jsonl` (`read`×3 + `judge`×1).
- **A5 ledger key:** no batch dimension in blob; smoke3 ledger files’ `blob` keys match schema; `read_item_cache: false` on config/manifest; invariants expect 0 hits.
- **A6 provenance:** each prediction has `judge_mode=batched`, `judge_batch_size=8`, `judge_batch_position`, `judge_model=fake-judge`; manifest has `batch_judge`, `batch_read`, `read_item_cache`.
- **A15 FakeLLM gate:** FakeLLM smoke3 succeeded with invariants; real canary not done (#1).
- **Planted bugs 1–3:** independently caught (above).
- **Guards file / pass-rules / sample-ids:** present, internally consistent with brief A7–A9 fields; not exercised on smoke3 runner path (by design).

---

Verdict: **TRUSTWORTHY WITH CAVEATS**  
Blocking: **None.**  
Open MAJOR: **#1 missing real canary (A15)**; **#2 missing kill-and-resume demo (A4)**.  
Do not spend validation calls until #1 is closed (or human waives A15); close #2 before treating resume as proven.  
Report path: return-only (executor saves as `spec/stages/s06-performance/audits/2026-10-31-audit-base-mechanics-r1.md` with `sha256:`).
