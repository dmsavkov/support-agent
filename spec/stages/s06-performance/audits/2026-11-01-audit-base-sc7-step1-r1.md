sha256: be8b43a51ed58b6ec51714777c9bf6fb0ffc3008474b814e3ba31d4ebaad8ed8
# audit-base audit - s06-performance - 2026-11-01

Snapshot: commit `293b152c4dd4d66b42e7698e0ac8c24882213873`; runs = Ultra + VL rejudges of frozen 80 under `checks/validation/{ultra,vl}/`; key artifacts `checks/sample-ids.json` (sha256 `aecc68c3…8949eb`), `checks/pass-rules.json` (`44f8fe5b…1ff784`), `checks/reference-guards.json` (`131afe34…f24c93`), `scripts/rejudge_batch.py` (`1e03001e…e8ce162`), `ultra/summary.json` (`473132f9…887316`), `vl/summary.json` (`e7cf8b20…b5cad77`), `ultra/inputs.json` = `vl/inputs.json` (`f569a6ed…0eee1b`). Auditor model: inherit (this session). Round r1 of 3.

Purpose: standing sc7 step1 judge validity | Decision it feeds: may the chosen Ultra batch size be used to score the val40 six, and is the VL comparison measured the same way?

## Verdict
TRUSTWORTHY WITH CAVEATS — Ultra size **8** may score the val40 six under the recorded D7 caveat; VL was measured on the same frozen 80 / same SC7 floors for spot, 16, and 8, with D8 as a comparison-only caveat.

Independent recomputation from raw prompts and replies confirms the headline agreements, empty fallbacks / all-primary models, guards-out-of-denominator, item-cache reads off during measurement, seed-42 shuffle packing, replay 0 real calls, and inputs = frozen sample (80 saved answers, prediction hashes match). What does not hold cleanly is the shuffle position / named-qid stability rule: every Ultra size fails it, and the summary’s `chosen_size: 8` is a post-hoc D7 keep, not a driver pass. That weakens but does not, on this evidence, invalidate size 8 for val40 scoring: the unshuffled size-8 pass is 78/80 with zero lenient flips and no named lenient, the only size-8 shuffle flip is a stricter miss on `A59/…/a89d7624` (A59 is not a val40 arm), and size 4 is worse on the same rule. VL is like-for-like on the sizes that were run; it is not a live-judge candidate.

Blocking, in order of impact:
None.

## Issues

### #1 Ultra shuffle fails at 16, 8, and 4; chosen size 8 is a D7 override - MAJOR
**What's wrong.** Under the SC7 procedure (and the driver’s `position_ok` check), the winning size must survive one seed-42 shuffle: disagree-set symmetric difference ≤ 1, and named qids `6456829e`, `a89d7624`, `370a8ff4`, `0a995998` must keep the same label between the unshuffled pass and the shuffle. Ultra fails that at every size. `summary.json` still sets `chosen_size: 8` with note “size 8 and 4 both failed named-qid shuffle; keep 8 … as SC7 D7 caveat”. That is not “chosen size follows the rule”; it is an explicit keep-after-fail. Severity is MAJOR (not BLOCKING) for the decision question because the SC7 **size-pass** floors that the handoff names (agreement ≥ 0.90, prefer ≥ 0.95, named qids not lenient) hold at size 8, and no smaller size repairs the shuffle.

**Evidence.** Recomputed from raw `batch{16,8,4}.prompts.jsonl` + `.replies.jsonl` and `shuffle{16,8,4}.*` (last successful parse per `batch_index`, guards excluded):

| size | k/n vs Laguna | lenient | named lenient | shuffle sym-diff | named shuffle flips |
|---:|---:|---|---|---|---|
| 16 | 76/80 = 0.950 | [] | none | `{A40/…/3d86fd0a, A59/…/a89d7624}` size 2 | `a89d7624`: A59 False→True |
| 8 | 78/80 = 0.975 | [] | none | `{A59/…/a89d7624}` size 1 | `a89d7624`: A59 True→False |
| 4 | 78/80 = 0.975 | [] on first pass | none on first pass | size 3 incl. A07/A04/A59 | `a89d7624` flips on A07 and A59; shuffle also introduces lenient on A07/a89d7624 and A04/3d86fd0a |

Matches `ultra/shuffle8.supplement.json` (`position_ok: false`, `symmetric_diff: ["A59/…/a89d7624"]`) and `ultra/size4.json`. Unshuffled size-8 disagrees only on `A72/…/a89d7624` and `A62/…/a89d7624` (both strict). Spot single already has `A72/…/a89d7624` False (15/16), so that miss is judge-model drift, not batching; separation on the spot 16 with size-8 labels shows batching=false for every row.

**Why it matters for the goal.** Val40 accuracy will be graded by this batched Ultra judge. Packing-sensitive flips on preference qids mean a verdict can move when batch neighbors change. The observed size-8 instability is one named item, stricter (not lenient), on A59 — outside the SC7 val40 arm list (A72, A47, A30, A62, A63, A64). Still a real caveat for trusting every per-item verdict.

**How it arises.** Preference item `a89d7624` is borderline for Ultra; reshuffling changes neighbors/guards and the label toggles. The executor recorded that as D7 and kept the highest preferred-band size that was not worse on shuffle than the alternatives (8 over 16 and 4).

**Confidence.** High on the recomputed flips; medium on “acceptable for val40” as a product call (depends on accepting D7).

**How to verify or refute.** Re-parse each shuffle reply with `parse_batch_reply` against that prompt’s `positions` keys; build study labels; run `position_ok` against the corresponding `batch{N}` labels and Laguna. If size 8’s named labels match across shuffle, this issue is wrong. If a val40 policy requires a clean shuffle pass, raise to BLOCKING and stop.

**Fix direction.** Keep `batch.judge=8` only with D7 visible on the val40 method card / report. Optionally freeze a deterministic pack order for scoring so production packing matches the unshuffled validation order. Do not silently claim shuffle PASS.

### #2 Original Ultra report selected size 8 before shuffle-8 was measured - MAJOR
**What's wrong.** The first Ultra `report.md` body (written `2026-11-01T11:23:40Z`) shows: shuffle size 16 FAIL → “Chosen size after shuffle fail: 8” → ledger replay size 8 (0 calls) → “Chosen batch size: **8**”, with call_counts only through `replay_8`. `shuffle8.*` mtimes are ~16:11Z (`shuffle8.supplement.json`), and `batch4`/`shuffle4` ~16:19Z — hours later. So the initial “winner” was declared without the winning-size shuffle the SC7 plan requires; shuffle-8 was a supplement that then also failed.

**Evidence.** `ultra/report.md` lines 29–39 and 189–211; file mtimes: spot/batch16/batch8/shuffle16 ~11:23–11:30, shuffle8 ~16:11, size4 ~16:19. `summary.json` `call_counts` now merges the supplements (`shuffle_8: 10`, `batch_4: 20`, …) into `total_real: 92`.

**Why it matters for the goal.** Process skip could have shipped size 8 without ever checking position stability. The later supplement closed the measurement gap (and still failed), so the final artifact set is complete enough to judge — but the trail shows the keep decision preceded the failing evidence.

**How it arises.** Likely an older driver path or manual fallback that demoted 16→8 on shuffle-16 failure without re-entering the shuffle loop for 8 (current `rejudge_batch.py` does try smaller passing sizes; the 11:23 report text does not match a clean run of that loop).

**Confidence.** High on chronology; medium on the exact code path at 11:23.

**How to verify or refute.** Diff report sections vs git history of `ultra/report.md`; confirm whether an intermediate driver omitted shuffle retries.

**Fix direction.** Any future rejudge must not write `chosen_size` until the shuffle of that size exists on disk. Treat supplements as first-class in the driver, not hand-appended markdown.

### #3 VL comparison is same protocol on spot/16/8; size-4 not run after size-8 fail (driver loop bug) - MAJOR for completeness, not for like-for-like 16/8
**What's wrong.** SC7 says size 4 only if 8 fails. VL size 8 fails the size-pass rule (named lenient on `A47/…/370a8ff4`), so size 4 should have been attempted. It was not. Root cause in `scripts/rejudge_batch.py`: inside `for size in order:`, the line `order = list(order) + [4]` rebinds the local name and does **not** extend the list object the for-loop is iterating, so 4 never runs. Ultra’s size-4 artifacts exist only because of a later manual supplement after shuffle-8 failed — not because the driver loop worked.

**Evidence.** VL dir has no `batch4.*` / `shuffle4.*`. VL size 8 recomputed: 77/80, lenient `['A47/…/370a8ff4']`, `named_ok=False` (matches `vl/summary.json` / `report.md`). Driver lines 353–427: `for size in order:` … `order = list(order) + [4]`. Ultra size-4 files dated after shuffle8 supplement.

**Why it matters for the goal.** For “is VL measured the same way?”: spot, 16, 8, same `inputs.json`, same floors (`min_agreement=0.90`, `prefer=0.95`, `lenient_max=12`), same guards, same seed-42 shuffle of the pre-shuffle winner — **yes**. The missing VL size-4 means VL’s failure surface below 8 was not probed; that does not bias the Ultra-vs-VL comparison at 16 and 8.

**How it arises.** Python for-loop iterator aliasing plus reassignment.

**Confidence.** High.

**How to verify or refute.** `order = [16, 8]; it = iter(order);` mentally step the reassignment; or patch to `order.append(4)` and re-run VL offline with FakeLLM to see 4 appear.

**Fix direction.** `order.append(4)` (mutate the same list). Optionally backfill VL size 4 if a human wants the full ladder; not required to accept Ultra-8 for val40.

### #4 D8 verified: VL size 16 is comparison-only after named-qid shuffle fail - NOTE (supports decision)
**What's wrong.** Nothing hidden — D8 matches raw data. VL batch16 = 80/80, no lenient; shuffle16 flips only `A47/…/370a8ff4` False→True (lenient vs Laguna, named). Sym diff size 1. Size 8 fails named lenient on that same id. Summary keeps `chosen_size: 16` with “comparison-only; live judge stays Ultra size 8”.

**Evidence.** Recomputed VL labels; `vl/report.md` STOP then D8 appendix; `vl/labels.json` sizes 16/8/shuffle16 match recomputation.

**Why it matters for the goal.** Confirms VL is not a live substitute and that the Ultra/VL comparison uses the same measurement machinery; VL’s “chosen” 16 is not a clean shuffle pass either.

**Confidence.** High.

**How to verify or refute.** Same reconstruct path as Ultra.

**Fix direction.** Keep VL out of `configs/base.yaml` judge; cite D8 if publishing Ultra vs VL agreement tables.

### #5 `pass-rules.json` still encodes the old 0.95 / lenient≤1 / 15-of-16 abort; SC7 used CLI overrides - MINOR
**What's wrong.** Frozen `checks/pass-rules.json` still has `batch.min_agreement: 0.95`, `lenient_flips_max: 1`, `spot.pass_min_agree: 15` with stop-under-0.9. Both Ultra and VL reports correctly show Pass floor 0.90, prefer 0.95, lenient max 12, call stop 120, spot max_tokens 64 — i.e. SC7 CLI flags, not the JSON defaults. An auditor or later agent that reads only `pass-rules.json` will mis-score these runs.

**Evidence.** `pass-rules.json` vs `ultra/report.md` header / `summary.json` `min_agreement: 0.9`, `prefer_agreement: 0.95`, `lenient_max: 12`.

**Why it matters for the goal.** Reproducibility / next-agent footgun; does not change the recomputed SC7 numbers.

**Fix direction.** Add a SC7 overlay file or stamp the applied thresholds into every `summary.json` (already partly there) and point orchestration at those, not the pre-SC7 JSON alone.

## What I could not check
- Live OpenRouter call logs / HTTP traces for these runs (only on-disk prompts/replies). Risk: a cached transport hit mis-counted as “real” or vice versa; mitigated by reply-row counts matching `total_real` (Ultra 92, VL 36).
- Whether the 11:23 Ultra process used a different `rejudge_batch.py` revision than commit `293b152` (working tree matches current script). Risk: low for final labels; medium for process issue #2.
- Rule-judge A12 policy decision (8 disagreements on `6456829e`, rule false vs batched true) — out of scope for “may size 8 score val40”; listed clean as informational.
- End-to-end val40 packing order vs validation order (val40 not in this audit’s artifacts).

## Ambiguities and questions
1. **Does SC7 size-pass include shuffle, or is shuffle a separate stop→human gate?** Reading A: frozen SC7 paragraph lists agreement / guards / named-not-lenient only; shuffle is a following procedure sentence. Reading B: plan + driver treat shuffle failure as size failure and “if none remains, stop → human”. D7 assumes reading A plus human-style keep. **Implies:** under A, size 8 is a rule-pass with a failed diagnostic; under B, nothing passed and val40 must wait for a human. This audit treats D7 as the standing stage answer to B and still allows size 8 with caveats. **Who decides:** human if B must be enforced strictly.
2. **“Size 4 only if 8 fails the floor”** — floor = 0.90 agreement only, or full size-pass including named-not-lenient? VL 8 has agreement 0.9625 but named lenient. Driver uses full `ok`. Human should confirm whether VL size 4 is required.

## Outside the inventory
- `checks/validation/ultra/shuffle8.supplement.json`, `size4.json` — real evidence for D7; not named in the inventory bullet but present and used.
- `checks/answerer-validation/**` — step-2 artifacts already on disk; not judged here; do not treat as step-1 evidence.
- `checks/session-progress.json`, `session-soft-cap.json`, `kill-resume-demo.json` — unrelated to this decision.
- `configs/base.yaml` already has `batch.judge: 8` and Ultra judge — consistent with D7 keep, set before this audit’s verdict.

## What I checked and found clean
- `inputs.json` (Ultra ≡ VL): 80 items, same order as `sample-ids.json`, Laguna labels match, answers/gold/question match pinned `predictions.jsonl`; arch `predictions_sha256` values match files; no new reader content.
- Spot Ultra and VL: 15/16, disagree only `A72/…/a89d7624` (strict); non-primary rows 0; all reply models = configured primary.
- Batch parses: ID-mapped (repairs on Ultra 16/8 where bare qids duplicated); every study id present once; guards correct on successful batches; guards excluded from k/n.
- Fallbacks empty in effect: every reply model is the primary Ultra or VL id; no 26B/Gemma rows.
- Measurement coverage: each batch/shuffle prompt set covers all 80 study ids (item-cache reads off); ledger replay recorded 0 real calls / 80 hits at size 8 (and size 4 supplement).
- Shuffle seed 42: concatenated `study_ids` across shuffle prompts equals `random.Random(42).shuffle(sample order)`.
- SC7 floors applied (not old 95% hard stop; spot 15/16 did not abort the sweep).
- VL vs Ultra comparison at spot/16/8 is the same sample, same driver settings, same Laguna baseline; VL live-judge correctly not adopted.
- `labels.json` Ultra sizes 16/8/4 and VL sizes 16/8 match independent reconstruction from raw replies.
