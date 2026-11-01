sha256: 4ed7f18e669ad88cdee1b48746e7fc2c6746bcc70664cb9cd7ccccc26b1541db

# audit-trajectory audit - s06-performance - 2026-11-01

Snapshot: commit `6b11d654bb31ed13c169107afc7986f64f30bb91` (branch `cursor/s06-performance-paths-436e`); SC7 val40 runs A72/`20261101_163235`, A47/`20261101_163701`, A62/`20261101_164100`, A64/`20261101_164715`, A63/`20261101_165218`, A30/`20261101_165832`; A60 debug8 `20261101_104808`; key artifacts `checks/val40-six-summary.json` sha256 `500f1051…` mtime 17:08Z, `checks/validation/ultra/summary.json` `473132f9…` 16:19Z, `checks/validation/vl/summary.json` `e7cf8b20…`, `checks/answerer-validation/summary.json` `378d31f1…`, `checks/pass-rules.sc7.json` `1a1549cb…`, `checks/sample-ids.json` `aecc68c3…`, `results/lme/_budget/budget_day.json` `d8254255…` count=528, EXPERIMENTS row `s06-sc7-val40-six`, prior audits AV5/AV6/AV7 + mechanics r1. Auditor: fresh read-only `audit-trajectory` (stage close / O6), model inherit. Handoff named SC7 supersession of the full method-card debug8 sweep; executor conclusions in the handoff pointers were disregarded beyond locating artifacts.

Purpose: given everything executed in s06 under SC7, should the executor CONTINUE (declare done-test ready), ADJUST, or STEP BACK? | Decision it feeds: CONTINUE to declare stage done-test ready, ADJUST (what remains), or STEP BACK?

## Verdict
**ADJUST** — **TRUSTWORTHY WITH CAVEATS** for the SC7 execution trajectory (judge rejudge → answerer keep-off → val40 six logged), but **not** ready to declare the brief Done test passed while `fix_plan.md` still lists open rows and `configs/base.yaml` freezes `batch.judge: 8` as the harness default.

SC7 replaced the original Gemma validation + full method-card debug8 sweep with Ultra/VL rejudge, answerer reject, and a six-arm val40. That graph completed: Ultra live size **8** (78/80 vs Laguna, D7 shuffle caveat), `batch.read=0`, six arms success with spent **310/500**, accuracies recomputed from raw `predictions.jsonl` matching `val40-six-summary.json`, EXPERIMENTS row present, AV5/AV6 TRUSTWORTHY WITH CAVEATS and AV7 CONTINUE. Judge-call saving on val40 is exactly 5 judge calls per 40-item arm (`real_calls_by_role.judge=5`) vs 40 singles. What blocks “done-test ready” is close hygiene and a default-mode drift against the brief’s “single mode stays the default,” not a broken comparison or a need to re-plan the science. Re-check this trajectory only after the ADJUST alternatives below are applied (or refused by the human); do not launch further real arms on 2026-11-01 (day count already 528; soft free band AP5 300–500 exceeded; harness soft 750 still OK).

Blocking, in order of impact:
1. `fix_plan.md` still has open items — Done test 6 fails (#1)
2. Harness default `batch.judge: 8` contradicts brief/plan single-mode default (#2)

## Issues

### #1 Open `fix_plan.md` rows block Done test 6 - BLOCKING
**What's wrong.** Brief Done test item 6 requires: mechanics and validity audits TRUSTWORTHY (or WITH CAVEATS); audit-trajectory CONTINUE; **`fix_plan.md` has no open items**. Independently parsing the status column still finds four `open` rows: `O2` (mechanics after canary), `O6` (this close), `D4` (temporary Gemma 26B primary), `AV1` (mechanics #1 missing Gemma canary). O3–O5 are correctly `cancelled` under SC7, and AV5–AV7 are `done`, but the Open/Deviations/Audit sections were never emptied or marked superseded for the stale Gemma-era items.
**Evidence.** Command: extract `| ID | … | status |` from `spec/stages/s06-performance/fix_plan.md` → still open: `O2`, `O6`, `D4`, `AV1`. Mechanics r1 (`audits/2026-11-01-audit-base-mechanics-r1.md`) recorded the missing Gemma canary; later `checks/session-progress.json` shows a successful Ultra-era canary and batched debug8 arms (e.g. A72_batched_d8 spent 9); SC6/SC7 replaced Gemma. `D4` still says “Revert when 31B recovers” while `configs/base.yaml` judge primary is already Ultra free (SC6). O6 is this audit — expected open until the close lands, but Done test 6 cannot pass until the whole open set is cleared.
**Why it matters for the goal.** Decision severity: BLOCKING for “declare stage done-test ready” (the handoff decision). The SC7 science can still be trusted as AV7 said; the stage-close checkbox cannot be ticked. Severity would drop to MAJOR if the human waived Done test 6’s “no open items” clause.
**How it arises.** SC6/SC7 superseded Gemma mechanics debt without closing the corresponding fix_plan rows; O6 remains until this report is filed and acted on.
**Confidence.** High.
**How to verify or refute.** `rg -n '\\| open \\|' spec/stages/s06-performance/fix_plan.md`. Empty open set (or only a newly filed post-close note the human accepts) refutes this as blocking. If the brief Done test was SPEC-CHANGED to ignore stale opens, cite that row — none exists today.
**Fix direction.** Mark `O2`/`AV1` done or cancelled with pointer to Ultra canary + SC6; mark `D4` cancelled/superseded by SC6; after accepting this ADJUST, mark `O6` done and leave Open items empty.

### #2 Default `batch.judge: 8` vs single-mode default - BLOCKING (for done-test / A1 intent)
**What's wrong.** Brief Intent and plan.md require batching as a switch with **single mode default and valid** (`batch.judge: 0`). Live `configs/base.yaml` now has `batch.judge: 8` and `batch.read: 0`. Every ordinary run without an override therefore takes the batched judge path. SC7 said “Live `batch.judge` becomes Ultra’s chosen size after step-1 audit,” which was implemented by editing the frozen defaults file rather than a run-level override. Plan.md layout still documents `batch.judge: 0`.
**Evidence.** `configs/base.yaml` lines 45–48: `batch: judge: 8`, `read: 0`. `plan.md` lines 23–24 and 33–35: default `judge: 0`. Merge commit message `fc7607d` explicitly kept `batch.judge=8`. Val40 manifests correctly record `batch_judge=8`, proving runs used 8; that does not require the repo default to be 8 forever. Brief must-have 1 / A2: single mode default; “technically passing but still wrong if … main-track tests change or … a method or past result is modified” — default-on batching changes the default execution path for all arches.
**Why it matters for the goal.** Decision severity: BLOCKING for declaring Done test 1/intent satisfied under a strict reading; would be MAJOR only if the human accepts SC7 as silently amending the default. Later agents reusing base.yaml will batch-judge without opting in, which is exactly the “switch over rewrite” failure mode the Vision warns about.
**How it arises.** SC7 step-1 “live batch.judge becomes chosen size” applied to `base.yaml` instead of val40/driver flags.
**Confidence.** High on the file facts; medium on whether Dmitry already intended default-on after validation (no SPEC-CHANGE row says so).
**How to verify or refute.** Read `configs/base.yaml` `batch.judge`. If a SPEC-CHANGE sets default 8 and updates brief/plan, #2 is refuted as blocking. If restoring `batch.judge: 0` and passing `batch.judge=8` only on scoring runs is rejected by the human, record that waiver.
**Fix direction.** Prefer restore `batch.judge: 0` in `base.yaml` and keep Ultra size 8 on explicit run config / SC7 driver; stamp `pass-rules.sc7.json` `chosen.live_batch_judge: 8` as the scoring pin. Alternative: add SPEC-CHANGE that single is no longer default.

### #3 Ultra size-8 named-qid shuffle failed (D7) — inherited caveat - MAJOR
**What's wrong.** The live judge size was kept at 8 after the winning-size shuffle failed the named-qid same-label rule on `a89d7624` (A59 stricter on shuffle). Size 4 also failed shuffle. This is recorded as D7 / AV5 #1, not hidden.
**Evidence.** Recomputed from `checks/validation/ultra/labels.json` sizes["8"] vs Laguna: agree 78/80, lenient=[], strict=`A72/…/a89d7624`, `A62/…/a89d7624`. `shuffle8.supplement.json`: disagree sets symdiff `{A59/…/a89d7624}`, `position_ok=false`, error `named qid a89d7624 flipped between shuffles`. Independent parse of `shuffle8.replies.jsonl` reproduces A59/`a89d7624` True→False across shuffle. `summary.json` `chosen_note` admits keep-after-fail.
**Why it matters for the goal.** Packing-sensitive preference verdicts; A59 is outside the SC7 val40 set, so the six-arm comparison remains usable with the caveat. Severity stays MAJOR (not BLOCKING) because SC7 D7 explicitly kept size 8 and AV5 already allowed val40 under that caveat; stage close must not wash the caveat away.
**How it arises.** Preference-qid sensitivity to batch neighbors; driver/procedure treated shuffle failure as stop→human, D7 overrode.
**Confidence.** High.
**How to verify or refute.** Re-diff disagree sets from `batch8` labels vs `shuffle8` replies; if named qids all stable, this finding is wrong.
**Fix direction.** Keep the D7 footnote on EXPERIMENTS / human review; do not raise size to 16 on Ultra; no more size sweeps without a new fix_plan row.

### #4 Answerer batching correctly rejected; protocol incomplete vs SC7 prose - MAJOR (accepted keep-off)
**What's wrong.** Step 2 left `batch.read=0` after size 16 parse miss and size 8 string match 2/8. AV6 already noted Ultra score-of-both-answers was never run. That does not reopen val40 (judge-only), but Done-test/OPEN “answerer switch + FakeLLM; real check if budget remains” is only partially closed: Fake artifacts exist under `answerer-validation-fake/`, real comparison exists, size not adopted.
**Evidence.** `checks/answerer-validation/summary.json`: `chosen_size: null`, `batch_read_still_off: true`, size16 parse missing four A72 ids, size8 `exact_rate=0.25`. Raw `batch8.replies.jsonl` maps by Item id (spot-checked); most batched answers are abstention boilerplate vs saved singles. `configs/base.yaml` `batch.read: 0`.
**Why it matters for the goal.** Severity MAJOR for completeness of brief option 3; not BLOCKING for SC7 val40 logging (AV6/AV7 path).
**How it arises.** Batched reader collapses to abstention / incomplete packs on frozen prompts.
**Confidence.** High.
**How to verify or refute.** Re-parse batch8 reply ids; recompute exact/normalized vs `batch8.comparison.json` rows.
**Fix direction.** Leave read=0; optional later redesign is out of stage unless human reopens.

### #5 A30 PROXY and A63 infra/parse rate — labelling debt, not invalid set - MAJOR
**What's wrong.** A30 manifest `proxies=["dense=hash256"]` with 85 calls; A63 `n_parse_fallback=11`, failure_class `infra_error=5` while status=success accuracy 0.625. EXPERIMENTS already tags both. Stage close must not treat the six as a clean peer ranking without those footnotes.
**Evidence.** Recomputed accuracies: A72 31/40=0.775, A47 30/40=0.75, A62 29/40=0.725, A64 30/40=0.75, A63 25/40=0.625, A30 29/40=0.725; sum `real_calls` 310. A63 sample parse_fallback rows show abstention-like answers / `EVIDENCE: none` with `parse_fallback=True`.
**Why it matters for the goal.** Same as AV7: comparison may be logged; winner tables must not erase PROXY/infra. Severity MAJOR for overclaim risk at human review.
**How it arises.** Planned A30 lever with hash dense stand-in; A63 enumerate-count fragility under VL reader.
**Confidence.** High.
**How to verify or refute.** `jq` proxies / metrics on the six manifests; mismatch with EXPERIMENTS would escalate.
**Fix direction.** Human review uses EXPERIMENTS footnotes; no re-run required for close.

### #6 Stale pre-SC7 `pass-rules.json` vs `pass-rules.sc7.json` - MINOR
**What's wrong.** Frozen `checks/pass-rules.json` still encodes Gemma, agreement 0.95, lenient≤1, validation_call_stop 80. SC7 overlays live in `pass-rules.sc7.json` and the ultra/vl summaries. Next agent can mis-score if they open the wrong file.
**Evidence.** `pass-rules.json` `judge_model: google/gemma-4-31b-it:free`, `min_agreement: 0.95`, `validation_call_stop: 80`. `pass-rules.sc7.json` Ultra/VL ids, min 0.90, prefer 0.95, lenient_max 12, stop 120, `chosen.live_batch_judge: 8`.
**Why it matters for the goal.** Reproducibility footgun; does not change recomputed SC7 numbers.
**How it arises.** SC7 used CLI overrides; overlay file added later (AV5 #5).
**Confidence.** High.
**How to verify or refute.** Diff the two JSON files.
**Fix direction.** Point orchestration/brief readers at `pass-rules.sc7.json` for SC7 artifacts; do not silently edit the original freeze without SPEC-CHANGE.

### #7 Day spend above AP5 soft free band; no further real arms today - NOTE
**What's wrong.** AP5 soft free band ~300–500; `budget_day.json` count=528 after val40. Session spent 310 ≤ 500 cap. Harness soft 750 not breached; `approvals.json` has no 2026-11-01 entry (not required below 750).
**Evidence.** `budget_day.json` `{"day":"2026-11-01","count":528}`; progress `day_after` chain ends 528=218+310.
**Why it matters for the goal.** Efficiency / stop trigger for more calls; not a reason to discard the six.
**How it arises.** Validation rejudge + A60 (88) + val40 on the same UTC day.
**Confidence.** High.
**How to verify or refute.** Re-read budget_day and progress.
**Fix direction.** No more real calls today; close is paperwork.

## Alternatives (required for ADJUST)

1. **Hygiene close, restore single default (recommended).** Close/cancel O2, AV1, D4 with SC6/Ultra evidence; set `batch.judge: 0` in `base.yaml`; keep scoring pin in `pass-rules.sc7.json` / run flags at 8; mark O6 done; STOP → human Done-test review. Cost: near-zero calls. Risk: low. Tells you: done-test 1 and 6 can pass under brief wording.
2. **SPEC-CHANGE the brief.** Explicitly amend Done test / single-default / A13 to SC7 (val40 six; default batch.judge 8; Ultra judge). Then empty open items and CONTINUE to human. Cost: zero calls; needs human. Risk: papers over Vision “switch over rewrite” if default-on stays. Tells you: stage closes matching what was actually run.
3. **STEP-adjacent re-open science.** Re-run Ultra shuffle policy to human, or restore full method-card debug8 including A59/A61. Cost: hundreds of calls; contradicts SC7 freeze. Risk: high waste. Only if human rejects D7 or SC7 arm list.

Recommendation: **(1)**, then human review. Do not start new real sweeps.

## What I could not check
- **Full main-track pytest suite beyond sampled modules.** Ran `.venv/bin/python -m pytest tests/test_batch_judge.py` (18 passed) and `tests/test_invariants.py tests/test_budget_day.py` (20 passed). Did not enumerate every pre-stage main-track file or compare to a golden CI log. Risk: an unrelated failing test outside these modules. Check: run the project’s usual full test command in CI.
- **FakeLLM single-mode vs batched bit-identical prediction key sets on disk.** Mechanics cited FakeLLM batched smoke3; this close did not re-diff a paired single-mode smoke folder. Risk: residual A2 gap. Check: produce/compare FakeLLM single vs batched prediction keys.
- **EVREC unchanged artifact for s06.** Not re-validated here. Risk: low for SC7 rejudge/val40.
- **Gemma validation artifacts** under original A7–A11. Superseded by SC7; not re-audited as binding.
- **Untracked run folders** `results/lme/A51/20261101_103714` etc. and untracked A72 early folders — not in HEAD; may be dirty WT leftovers. Risk: inventory confusion only.

## Ambiguities and questions
- **Does SC7 Done-test item 5 mean “val40 six” or still “every s04 method-card debug8”?** Reading A (handoff / O5 cancelled): item 5 PASSes via val40 six; A59/A61 absence is intentional. Reading B (literal brief): FAIL until A47/A59/A61/A62/A63/A64/A72 all have batched debug8. This audit uses reading A per handoff “SC7 supersession,” and still flags human confirmation. **Who decides:** human at STOP.
- **Is D7 keep-after-shuffle-fail enough for Done test 4 “chosen batch size stated by rule”?** Reading A: SC7 size-pass floors + D7 human-style keep. Reading B: no size passed shuffle ⇒ validation incomplete. AV5/D7 chose A; this close inherits A with MAJOR caveat #3.
- **May `batch.judge: 8` remain the repo default?** Tied to #2; human or SPEC-CHANGE.

## Outside the inventory
- Untracked `results/lme/A51/20261101_103714`, `103738`, `103837`; untracked `A72/20261101_002600`, `100915`, `102207`; smoke3 folders under `A72__s06_smoke3/` — dirty WT, not the SC7 six. Matter for cleanliness, not the logged comparison.
- `checks/answerer-validation-fake/` — FakeLLM answerer artifacts after real overwrite of the main folder (AV6).
- `checks/session-progress.pre-nemotron.json`, `session-soft-cap.json` — earlier sweep state.
- `configs/archs/A15.yaml` / `A16.yaml` judge overrides brought via master merge (`8656227` / `fc7607d`) — not SC7 method edits, but A1-adjacent if someone diffs the branch vs pre-merge.
- Prior `audits/2026-11-01-audit-trajectory-sc7-step3-r1.md` (AV7) — step-3 only; this report is stage-close.

## What I checked and found clean
- Sample `inputs.json` ids for Ultra and VL match frozen `sample-ids.json` 80/80, no dupes.
- Ultra/VL spot 15/16 vs Laguna from raw spot replies; non_primary empty in spot.summary.
- Ultra batch 16/8/4 agreement and flip directions match summary (76/80, 78/80, 78/80; no lenient).
- VL batch 16 = 80/80; batch 8 fails named lenient on `A47/…/370a8ff4` as summarized.
- Val40 arm set exactly A72,A47,A62,A64,A63,A30; no 20261101 runs for A15/A16/A13/A59/A61.
- All six manifests `batch_judge=8`, `batch_read=0`, judge Ultra free; provenance `judge_mode=batched`, `judge_batch_size=8`, positions 0–7 present on predictions.
- Accuracy recomputed from `judge_label` matches metrics and `val40-six-summary.json` on every arm; real_calls sum 310.
- Judge saving: 5 judge HTTP calls per 40-qid arm (8× batch) on A72/A30 role breakdown.
- Ledger replay claim for Ultra size 8: supplement `replay_real_calls=0`, `replay_ledger_hits=80`.
- EXPERIMENTS `s06-sc7-val40-six` present with PROXY/A63 footnotes aligned to manifests.
- `plan.md` last content commit `7d92b1c` (frozen); SC7 deviations live in fix_plan as required.
- Planted-bug test file exists; mechanics audit recorded plants caught.
- Kill-resume demo JSON both scenarios `ok: true`.
- Offline batch/invariant/budget tests passed in this environment (18+20).

## Done test (brief.md) under SC7 supersession — explicit score
| # | Item | Result under SC7 reading | Notes |
|---|---|---|---|
| 1 | Main-track tests unchanged; A1 diff clean | **PASS with caveats** | Sampled pytest green; A15/A16 judge overlays from master merge; default `batch.judge=8` is the A1/intent tension (#2). |
| 2 | FakeLLM single & batched; invariants | **PASS with caveats** | Batched FakeLLM + invariants evidenced in mechanics; paired single-mode smoke not re-checked here. |
| 3 | Kill-and-resume (A4); mode-switch cache (A5) | **PASS** | `checks/kill-resume-demo.json`; Ultra replay 0 calls / 80 ledger hits. |
| 4 | Validation report + chosen size by rule | **PASS with caveats** | Ultra/VL reports under SC7; chosen 8 via D7 keep-after-shuffle-fail (#3). |
| 5 | Batched debug8 every s04 method-card arm | **PASS (superseded)** | O5 cancelled; SC7 val40 six complete with mode/judge/calls; A59/A61 excluded by SC7. Literal brief reading would FAIL. |
| 6 | Mechanics+validity audits TWC; trajectory CONTINUE; fix_plan empty | **FAIL** | Mechanics TWC; validity→AV5 TWC; prior step3 CONTINUE; **this close = ADJUST**; open O2/O6/D4/AV1 (#1). |

