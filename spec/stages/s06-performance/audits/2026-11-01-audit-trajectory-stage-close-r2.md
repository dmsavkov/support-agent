sha256: b1b1d149d39a8beac30cf5d8e0147d4c900ab921b7314b2648427d845fb93b53

# audit-trajectory audit - s06-performance - 2026-11-01

Snapshot: commit `8a03a0edb840ae4055dc5110c30a0a2beb897b17` (branch `cursor/s06-performance-paths-436e`, message `AV8 hygiene close: restore single-mode batch.judge=0.`); SC7 val40 runs A72/`20261101_163235`, A47/`20261101_163701`, A62/`20261101_164100`, A64/`20261101_164715`, A63/`20261101_165218`, A30/`20261101_165832`; key artifacts `configs/base.yaml` sha256 `6975d9c6…` (`batch.judge: 0`), `checks/pass-rules.sc7.json` `6e647161…` (`chosen.live_batch_judge: 8`, `base_default_batch_judge: 0`, `scoring_override: lme.runner --batch-judge 8`), `checks/val40-six-summary.json` `500f1051…`, `checks/validation/ultra/summary.json` chosen_size=8 / D7 note, `results/lme/_budget/budget_day.json` `d8254255…` count=528, EXPERIMENTS `s06-sc7-val40-six`, prior stage-close r1 sha256 `4ed7f18e…` (body hash verified), fix_plan AV8 `done`. Auditor: fresh read-only `audit-trajectory` (stage close / O6 r2 of 3), model inherit. Handoff decision pointer used only to locate artifacts; executor conclusions disregarded beyond that.

Purpose: after hygiene alt (1) from stage-close r1, should the executor CONTINUE to human Done-test review, or still ADJUST / STEP BACK? | Decision it feeds: CONTINUE for human Done-test review vs ADJUST/STEP BACK

## Verdict
**CONTINUE** — **TRUSTWORTHY WITH CAVEATS**. Hygiene alt (1) is present on HEAD: zero `| open |` rows in `fix_plan.md`, `configs/base.yaml` `batch.judge: 0` (resolved via `load_run_config`), SC7 size-8 scoring pin documented in `pass-rules.sc7.json` + `--batch-judge` / `scripts/s06_val40_six.py`, and AV8 recorded `done`. The SC7 science trajectory (Ultra/VL rejudge → answerer keep-off → val40 six) is unchanged and still matches raw predictions; standing D7 / answerer-off / A30+A63 caveats remain for the human, not new blockers. STOP → human Done-test review. Re-check this trajectory only if the human rejects SC7 supersession of Done test 5, rejects D7 keep-after-shuffle-fail, or asks for new real arms; do not launch further real calls on 2026-11-01 (day count 528).

Blocking, in order of impact:
None.

## Issues

### #1 Ultra size-8 named-qid shuffle failed (D7) — inherited caveat - MAJOR
**What's wrong.** Live scoring pin remains Ultra batch size 8 after the winning-size shuffle failed the named-qid same-label rule on `a89d7624` (A59 stricter on shuffle). Size 4 also failed shuffle. Recorded as D7 / AV5 #1 / r1 #3; not washed by AV8.
**Evidence.** `checks/validation/ultra/summary.json`: `chosen_size=8`, `chosen_note` admits keep-after-fail; `shuffle_supplement.position_ok=false`, `position_errors=["named qid a89d7624 flipped between shuffles"]`, symmetric_diff `{A59/…/a89d7624}`. Size 8 agreement 78/80 vs Laguna. `fix_plan.md` D7 updated under AV8 to say scoring pin via `--batch-judge 8` / `pass-rules.sc7.json` with base default 0.
**Why it matters for the goal.** Packing-sensitive preference verdicts; A59 is outside the SC7 val40 set, so the six-arm comparison remains usable with the caveat. Severity MAJOR (not BLOCKING): SC7 D7 kept size 8; AV5/AV7/r1 already allowed close under that caveat; human Done-test review must still see it.
**How it arises.** Preference-qid sensitivity to batch neighbors; D7 overrode stop→human.
**Confidence.** High.
**How to verify or refute.** Re-diff disagree sets from batch8 labels vs shuffle8 replies; if named qids all stable, this finding is wrong.
**Fix direction.** Footnote only for human review; no new size sweep without a new fix_plan row.

### #2 Answerer batching correctly rejected; protocol incomplete vs SC7 prose - MAJOR (accepted keep-off)
**What's wrong.** Step 2 left `batch.read=0` after size 16 parse miss and size 8 string match 2/8. AV6/r1 already noted Ultra score-of-both-answers was never run. Val40 is judge-only; answerer option remains partially closed.
**Evidence.** `checks/answerer-validation/summary.json`: `chosen_size: null`, `batch_read_still_off: true`. `configs/base.yaml` `batch.read: 0`. D9 / AV6 / AV8 #3–#5 standing.
**Why it matters for the goal.** Severity MAJOR for completeness of brief option 3; not BLOCKING for SC7 val40 logging or hygiene close.
**How it arises.** Batched reader collapses to abstention / incomplete packs on frozen prompts.
**Confidence.** High.
**How to verify or refute.** Re-parse batch8 reply ids; recompute exact/normalized vs `batch8.comparison.json`.
**Fix direction.** Leave read=0 unless human reopens.

### #3 A30 PROXY and A63 infra/parse rate — labelling debt - MAJOR
**What's wrong.** A30 manifest `proxies=["dense=hash256"]` with 85 calls; A63 `parse_fallback=11` on predictions while status=success accuracy 0.625. EXPERIMENTS already tags both. Human review must not treat the six as a clean peer ranking without footnotes.
**Evidence.** Recomputed from raw `predictions.jsonl` `judge_label is True`: A72 31/40=0.775, A47 30/40=0.75, A62 29/40=0.725, A64 30/40=0.75, A63 25/40=0.625 (pf=11), A30 29/40=0.725; sum `real_calls` 310 matching `val40-six-summary.json`. All six: `batch_judge=8`, `batch_read=0`, `judge_mode=batched`, positions 0–7, `real_calls_by_role.judge=5`.
**Why it matters for the goal.** Same as AV7/r1: comparison may be logged; winner tables must not erase PROXY/infra. Severity MAJOR for overclaim risk at human review.
**How it arises.** Planned A30 hash dense stand-in; A63 enumerate-count fragility under VL reader.
**Confidence.** High.
**How to verify or refute.** `jq` proxies / metrics on the six manifests; mismatch with EXPERIMENTS would escalate.
**Fix direction.** Human review uses EXPERIMENTS footnotes; no re-run for close.

### #4 SC7 frozen prose still says “live batch.judge becomes chosen size” - MINOR
**What's wrong.** The completed SC7 execution-plan paragraph in `fix_plan.md` still reads “Live `batch.judge` becomes Ultra's chosen size after the step-1 audit,” which is the wording that produced r1 #2 when applied to `base.yaml`. AV8 restored default 0 and rewrote D7 / `pass-rules.sc7.json` / AV8 row; the historical SC7 block was not rewritten.
**Evidence.** `fix_plan.md` ~line 97 (SC7 step 1 narrative) vs `configs/base.yaml` `judge: 0` with comment pointing at scoring pin; `pass-rules.sc7.json` `chosen.base_default_batch_judge: 0`, `scoring_override: "lme.runner --batch-judge 8"`; `scripts/s06_val40_six.py` passes `--batch-judge`.
**Why it matters for the goal.** Reproducibility / next-reader confusion; does not undo the file defaults or the pin. Severity MINOR after AV8.
**How it arises.** SC7 text frozen when size was chosen; AV8 fixed defaults without editing that paragraph.
**Confidence.** High.
**How to verify or refute.** Diff SC7 narrative vs D7/AV8/`base.yaml`.
**Fix direction.** Optional one-line clarification in SC7 narrative that “live scoring uses `--batch-judge 8`; base default stays 0” — not required before human Done-test review.

### #5 Stale pre-SC7 `pass-rules.json` vs `pass-rules.sc7.json` - MINOR
**What's wrong.** Frozen `checks/pass-rules.json` still encodes Gemma-era thresholds. SC7 overlays live in `pass-rules.sc7.json` (now also stamps `base_default_batch_judge` and `scoring_override`).
**Evidence.** `pass-rules.sc7.json` `extends: pass-rules.json`, `note` warns not to rescore SC7 from the base file alone; `chosen.caveats` includes AV8.
**Why it matters for the goal.** Reproducibility footgun; does not change recomputed SC7 numbers.
**How it arises.** SC7 CLI overrides; overlay file retained.
**Confidence.** High.
**How to verify or refute.** Diff the two JSON files.
**Fix direction.** Readers use `pass-rules.sc7.json` for SC7 artifacts.

### #6 Day spend above AP5 soft free band; dirty WT leftovers - NOTE
**What's wrong.** `budget_day.json` count=528 after val40 (AP5 soft 300–500 exceeded; harness soft 750 OK). Untracked early A51/A72/smoke3 folders remain in the working tree (same set as r1 outside-inventory).
**Evidence.** `{"day":"2026-11-01","count":528}`; `git status` shows `?? results/lme/A51/…`, `?? results/lme/A72/20261101_00…`, smoke3 dirs, `session-progress.pre-nemotron.json`.
**Why it matters for the goal.** Efficiency / inventory hygiene; not a reason to discard the six or reopen hygiene.
**How it arises.** Validation + A60 + val40 same UTC day; leftover local folders never committed.
**Confidence.** High.
**How to verify or refute.** Re-read budget_day and `git status`.
**Fix direction.** No more real calls today; WT cleanup optional.

## What I could not check
- **Full main-track pytest suite.** Ran `tests/test_batch_judge.py` (19 passed, including `test_batch_judge_cli_override_pins_without_base_default`) and `tests/test_invariants.py` + `tests/test_budget_day.py` (20 passed). Did not run every pre-stage main-track file against CI golden. Risk: unrelated failure outside these modules.
- **Paired FakeLLM single-mode vs batched prediction key bit-identity on disk.** Mechanics cited batched FakeLLM; this r2 did not re-diff a paired single-mode smoke folder. Risk: residual A2 gap.
- **EVREC unchanged artifact for s06.** Not re-validated here. Risk: low for SC7 close.
- **Gemma-era validation under original A7–A11.** Superseded by SC7; not re-audited as binding.
- **Human acceptance of SC7 Done-test reading A for item 5** (val40 six supersedes every method-card debug8). Same ambiguity as r1; CONTINUE assumes reading A pending human STOP.

## Ambiguities and questions
- **Does SC7 Done-test item 5 mean “val40 six” or still “every s04 method-card debug8”?** Reading A (handoff / O5 cancelled / EXPERIMENTS): item 5 PASSes via val40 six; A59/A61 absence intentional. Reading B (literal brief): FAIL until A47/A59/A61/A62/A63/A64/A72 all have batched debug8. This audit uses reading A; **who decides:** human at STOP.
- **Is D7 keep-after-shuffle-fail enough for Done test 4 “chosen batch size stated by rule”?** Reading A: SC7 size-pass floors + D7 keep. Reading B: no size passed shuffle ⇒ validation incomplete. Inherited A with MAJOR #1.
- **Must the SC7 narrative paragraph be rewritten to match AV8 defaults before Done test 1?** Reading A (this audit): no — live files and D7/AV8 pin are authoritative; #4 is MINOR. Reading B: ADJUST until prose matches. Recommend A.

## Outside the inventory
- Untracked `results/lme/A51/20261101_103714`, `103738`, `103837`; untracked `A72/20261101_002600`, `100915`, `102207`; `A72__s06_smoke3/` folders; `checks/session-progress.pre-nemotron.json` — dirty WT, not the SC7 six.
- `checks/answerer-validation-fake/` — FakeLLM answerer artifacts (AV6).
- Prior `audits/2026-11-01-audit-trajectory-stage-close-r1.md` — ADJUST that this r2 re-checks after AV8.
- No separate validity-audit filename under SC7; validity role filled by AV5 step1 (`audit-base-sc7-step1-r1.md`) per SC7 orchestration.

## What I checked and found clean
- `rg` / status-column parse: **zero** `open` rows in `fix_plan.md` (Open/Deviations/Audit/Approvals/SPEC-CHANGE).
- `load_run_config(A72)` → `batch.judge=0`, `batch.read=0`; YAML comment documents scoring pin ≠ default.
- `pass-rules.sc7.json` `chosen.live_batch_judge=8`, `base_default_batch_judge=0`, `scoring_override` set; caveats list includes AV8.
- AV8 commit `8a03a0e` touches `base.yaml`, `runner.py --batch-judge`, `s06_val40_six.py`, `pass-rules.sc7.json`, `fix_plan.md` (O2/O6 done, D4/AV1 cancelled, D7/AV8), r1 audit, CLI override test.
- r1 report body sha256 matches first line `4ed7f18e…`.
- Val40 accuracies recomputed from raw `judge_label` match `val40-six-summary.json` on every arm; spent 310; judge HTTP calls 5/arm.
- Provenance on predictions: `judge_mode=batched`, `judge_batch_size=8`, positions 0–7, Ultra free judge model.
- Ultra/VL `inputs.json` length 80; frozen `sample-ids.json` items 80.
- Ultra replay claim: `replay_real_calls=0`, `replay_ledger_hits=80`.
- Kill-resume demo both scenarios `ok: true`.
- EXPERIMENTS `s06-sc7-val40-six` present with PROXY/A63 footnotes.
- `plan.md` last content commit `7d92b1c` (frozen); still documents `batch.judge: 0`.
- Offline batch/invariant/budget tests passed in this environment (19+20).

## Done test (brief.md) under SC7 supersession — explicit score
| # | Item | Result under SC7 reading | Notes |
|---|---|---|---|
| 1 | Main-track tests unchanged; A1 diff clean | **PASS with caveats** | Sampled pytest green; `batch.judge` default 0 restored (r1 #2 fixed); A15/A16 judge overlays from master merge remain a mild A1-adjacent note. |
| 2 | FakeLLM single & batched; invariants | **PASS with caveats** | Batched FakeLLM + invariants evidenced in mechanics; paired single-mode smoke not re-diffed here. |
| 3 | Kill-and-resume (A4); mode-switch cache (A5) | **PASS** | `checks/kill-resume-demo.json`; Ultra replay 0 calls / 80 ledger hits. |
| 4 | Validation report + chosen size by rule | **PASS with caveats** | Ultra/VL reports under SC7; chosen 8 via D7 keep-after-shuffle-fail (#1). |
| 5 | Batched debug8 every s04 method-card arm | **PASS (superseded)** | O5 cancelled; SC7 val40 six complete with mode/judge/calls; A59/A61 excluded by SC7. Literal brief reading would FAIL. |
| 6 | Mechanics+validity audits TWC; trajectory CONTINUE; fix_plan empty | **PASS** | Mechanics TWC; validity→AV5 TWC; **this close r2 = CONTINUE**; open-item set empty after AV8. |
