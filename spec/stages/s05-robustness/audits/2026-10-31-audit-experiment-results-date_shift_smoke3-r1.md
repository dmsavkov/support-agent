sha256: 71eda27dbf28d7173b449a725825ea2e2181e7771e49ace2b26eb582f359f8b1

# audit-experiment-results audit - s05-robustness - 2026-10-31

Snapshot: commit `7c027b3d98b0dd39a18da45e2f46d911aef8070a` (branch `cursor/s05-robustness-trial-f28d`, git_dirty in run manifests); runs `A72B__date_shift_smoke3/20261031_123445` (FakeLLM), `A72B__date_shift_smoke3/20261031_123446` (EVREC/proxy), `A72__date_shift_smoke3/20261031_125309` (real canary; sibling `…_125308` fake dry-run); key artifacts `data/bench/date_shift_smoke3.json` (sha256 `de38f0c8…d5f4`, mtime 2026-10-31 12:33Z), `data/bench/date_shift_smoke3.log.json` / `checks/date_shift_smoke3.log.json` (identical, sha256 `8c3a2b5e…4ff9`), `sets/date_shift_smoke3.json` (sha256 `579c88ed…5ccc`), `checks/evrec/date_shift_smoke3.json`, `checks/mutation-diff-smoke3.html`, `checks/acceptance-offline.json`. Auditor model: inherit.

Purpose: Can these results be trusted as evidence for the stage's goal (variant label-valid, EVREC honest, canary sane)? | Decision it feeds: is date_shift_smoke3 valid enough to enter the bench?

Handoff note: the executor framed scope as “kept subset; debug8 drops noted in fix_plan”. That framing was disregarded for forming the verdict; drop rates and kept/dropped ids were recomputed from the raw log and data.

## Verdict
**TRUSTWORTHY WITH CAVEATS** - the two kept smoke3 items are label-valid under A7 (uniform +400d metadata/question dates, no unshifted absolute dates in question/answer/evidence, relative skip logged), FakeLLM+EVREC numbers recompute cleanly, and the A72 canary is sane; enter the bench only as this kept subset, not as a full-split or full in-text A7 proof.

n per arm: clean FakeLLM/EVREC in 3 / out 3 / excluded 0; date_shift FakeLLM+EVREC in 2 / out 2 / excluded 0 from the run (1 of 3 base ids dropped at generation with logged reason); canary in 1 (`--qid 3d86fd0a`) / out 1 / excluded 0. Headline delta: EVREC 1.0 (n=2) vs clean 1.0 (n=3), and vs clean-on-kept-subset also 1.0 / 1.0 (Δ 0); no uncertainty beyond the tiny n. Components: FakeLLM + proxy-reader/judge are PROXY/stand-ins; EVREC run is labelled `mode=proxy`, `source_tag=EVREC` (manifest `proxies=[]` is empty — see #4). Real canary uses live reader+judge.

Blocking, in order of impact:
None.

## Issues

### #1 Drop rate exceeds brief expected-value stop (>25%) - MAJOR
**What's wrong.** `date_shift_smoke3` keeps 2/3 (drops 33.3%); the sibling `date_shift_debug8` log keeps 4/8 (drops 50%). Brief expected values say stop if items dropped per mutation exceed ~25%. The kept rows themselves look valid; the retention rate does not clear the stage’s own stop line without an explicit human override.
**Evidence.** `data/bench/date_shift_smoke3.log.json`: `"n_in": 3, "n_kept": 2, "n_dropped": 1`; dropped `a89d7624` reason `"relative/weekday/season/holiday in evidence"`. `checks/date_shift_debug8.log.json`: `n_in=8`, `n_kept=4`, `n_dropped=4`. Brief: “Items dropped per mutation small | > 25 % dropped → stop”. `fix_plan.md` already has an open item acknowledging this and scoping to the kept subset.
**Why it matters for the goal.** Entering the bench as if smoke3/debug8 were fully populated would overclaim coverage. Severity is MAJOR (not BLOCKING) because the decision here is label validity of the kept subset, and the handoff/fix_plan already refuse a full-split claim; it would be BLOCKING for any claim that the full smoke3/debug8 date_shift sets are ready.
**How it arises.** `_RELATIVE` in `lme/mutate.py` skips any evidence session matching relative/weekday/season/holiday tokens; on these splits that fires often (`Today`/`tonight` on `a89d7624`, and half of debug8).
**Confidence.** High on the counts; medium on whether the human will waive the 25% stop for “drop rather than keep doubtful”.
**How to verify or refute.** `jq '.n_in,.n_kept,.n_dropped' data/bench/date_shift_smoke3.log.json` (expect 3,2,1). If the brief’s 25% line is waived in writing for relative-date skips, this issue is process-complete rather than open.
**Fix direction.** Keep the strict skip (labels over volume); document the waiver, or soften only false-positive relative matches after a reviewed rule change and regenerate — never hand-patch.

### #2 HTML self-review does not show the date-shift mutation - MAJOR
**What's wrong.** A16 asks for a side-by-side self-review / HTML diff of original vs mutated. For `date_shift`, the HTML shows identical Q, A, and session counts; the actual mutation (every `haystack_dates` entry and `question_date` +400d) is invisible. A reviewer looking only at the diff page cannot validate A7.
**Evidence.** `checks/mutation-diff-smoke3.html` date_shift rows for `3d86fd0a` and `70b3e69b`: original and mutated Q/A/sessions text are the same; no dates rendered. Raw data: clean `question_date` `2023/05/30 …` → shifted `2024/07/03 …`; all session-date deltas uniquely `{400}`.
**Why it matters for the goal.** Vision requires Dmitry to see that labels stay true; a no-op-looking diff fails that for this mutation. Severity MAJOR for A16 depth on date_shift (not for the underlying data, which is fine).
**How it arises.** Diff page prints question/answer/session count only; date_shift’s primary change is metadata timestamps.
**Confidence.** High.
**How to verify or refute.** Open the HTML date_shift section; if `question_date` / sample session dates appear and differ by 400 days, refute. Compare to `data/bench/clean_smoke3.json` vs `date_shift_smoke3.json` `question_date` fields.
**Fix direction.** Extend the diff renderer to show `question_date` and a few `haystack_dates` (and any in-text date replacements when `n_evidence_dates_shifted > 0`).

### #3 In-text absolute-date path is vacuously unexercised on kept smoke3 (and debug8 kept) - MAJOR
**What's wrong.** A7 requires absolute dates in evidence, answer, and question text to shift with the offset. On both kept smoke3 items, there are no absolute date phrases in those three fields, so `n_evidence_dates_shifted` is 0 for every kept row. The same is true for all four kept debug8 rows in the log. Smoke3 therefore does not demonstrate that the in-text shifter works on real LongMemEval evidence — only that metadata/question dates move and that “no unshifted abs date remains” holds vacuously.
**Evidence.** Log entries for `3d86fd0a` and `70b3e69b`: `"n_evidence_dates_shifted": 0`. Independent scan of shifted evidence/question/answer with DMY / MDY / YMD / `dd/mm/yyyy` patterns: no hits. Evidence content equals clean content (aside from stripping turn key `has_answer`). Mutator `shift_dmy_phrases` on evidence text returns unchanged text. Debug8 log: every kept row also has `n_evidence_dates_shifted: 0`.
**Why it matters for the goal.** Brief intent: “a date shift leaves an absolute date in evidence unshifted” is technically-wrong. Acceptance-offline records A7 as a prose string (“checked via regenerate + frozen absolute-date rule”), not a per-item in-text scan. Entering the bench is fine for metadata-shifted items; claiming full A7 proof from this split is not. Severity MAJOR for overclaim; not BLOCKING for kept-item validity.
**How it arises.** LME evidence for these ids has no `D Month YYYY` / ISO dates; non-evidence sessions can still hold ISO dates (e.g. `70b3e69b` / `sharegpt_DlVSong_0` keeps `2023-03-27` in text — allowed by A7 “in-text dates outside the evidence stay”).
**Confidence.** High that smoke3/debug8 kept sets don’t exercise in-text shift; medium that other future splits will.
**How to verify or refute.** `jq '.log[] | select(.kept) | {question_id,n_evidence_dates_shifted}' data/bench/date_shift_smoke3.log.json`. Find any kept row with `n_evidence_dates_shifted > 0` and confirm clean→shifted phrase pairs differ by +400d; that would refute “unexercised” for that row.
**Fix direction.** Add a fixture/planted item with an in-text absolute date in evidence (already in planted-bug test spirit), or note in the ledger that smoke3/debug8 date_shift validates metadata+skip only until a kept item with in-text dates appears.

### #4 Proxy/FakeLLM not listed in `manifest.proxies` - MINOR
**What's wrong.** Architecture says `PROXY` stand-ins appear in `manifest.proxies`. EVREC/FakeLLM runs use `proxy-reader` / `fake-reader` etc. but `proxies: []`. Mitigation: `mode` and `source_tag=EVREC` are set, and `checks/evrec/date_shift_smoke3.json` carries `source_tag`.
**Evidence.** `results/lme/A72B__date_shift_smoke3/20261031_123446/manifest.json`: `"mode": "proxy", "source_tag": "EVREC", "proxies": [], "reader_model": "proxy-reader"`.
**Why it matters for the goal.** Mis-reading the run as a real accuracy result would violate the brief (“no canary or debug-size number shown as accuracy”). Tags elsewhere reduce practical risk → MINOR.
**How it arises.** Proxy path sets `source_tag` / mode but does not append to `proxies`.
**Confidence.** High.
**How to verify or refute.** `jq '.proxies,.mode,.source_tag,.reader_model' …/manifest.json`.
**Fix direction.** Append explicit proxy labels to `manifest.proxies` whenever mode is `proxy`/`fake`.

### #5 Turn field `has_answer` stripped from sessions - NOTE
**What's wrong.** Date-shift rebuilds turns as `{role, content}` only, dropping `has_answer` present on clean evidence turns.
**Evidence.** For `3d86fd0a` evidence session `answer_19c24c11`: clean turn keys include `has_answer`; shifted keys are `{role, content}` only. Content strings unchanged.
**Why it matters for the goal.** `lme/types.py` says methods must not read `has_answer`, so this is unlikely to affect labels or EVREC. Recorded for completeness.
**How it arises.** `apply_date_shift` / `_strip_turns` rebuild minimal turns.
**Confidence.** High.
**How to verify or refute.** Diff turn keys on one evidence session clean vs shifted.
**Fix direction.** Preserve non-content keys on evidence turns if downstream tooling expects them; not required for A7.

## What I could not check
- **A59 write-cache canary on date_shift.** Brief/plan call for A59 where write cache is the claim. No `A59__date_shift_*` run found; only A72 canary for this variant. Risk: date-shifted session timestamps may change write prompts for every session — cache behaviour unaudited here (belongs mainly to audit-trajectory). Check: run or point to an A59 date_shift canary/replay.
- **Live re-run of FakeLLM/EVREC/canary.** Read-only; trusted saved manifests/metrics/predictions. Risk: low given byte-identical regenerate and consistent hashes.
- **Judge agreement / human labels.** Canary n=1, judge `True` on a clearly correct paraphrase; no human panel. Risk: low for this sanity canary.
- **Full debug8 item-by-item re-read.** Scope is smoke3; debug8 used only for drop-rate / `n_evidence_dates_shifted` context from its log.

## Ambiguities and questions
- **Does “enter the bench” require clearing the >25% drop stop, or is kept-subset entry enough?** Reading A: human must waive/stop before any date_shift variant is bench-official → strengthens #1 toward BLOCKING for promotion. Reading B (aligned with current fix_plan open item): kept subset may enter with the drop rate documented → #1 stays MAJOR. Executor/human should decide explicitly.
- **Is smoke3 date_shift meant to certify full A7 (including in-text), or only the metadata+skip slice?** If full A7, #3 blocks a “A7 passed” claim until an in-text-positive item exists. If metadata+skip is the smoke gate, #3 is documentation only.

## Outside the inventory
- Multiple `A72B__clean_smoke3/` timestamp folders (`20261031_123423`, `_123424`, `_123441`, `_123441_b`); EVREC summary points at `_123441_b` — consistent with `checks/evrec/clean_smoke3.json`.
- `A72__date_shift_smoke3/20261031_125308` fake dry-run beside the real canary — expected harness pattern; not in handoff but harmless.
- `date_shift_debug8` bench/log/EVREC present on disk; out of smoke3 scope except as drop-rate context.
- Working tree is dirty with many unrelated s05 artifacts; audited run `git_sha` matches HEAD `7c027b3…` with `git_dirty=true` at run time.

## What I checked and found clean
- A1: original dataset sha256 matches `original-hashes.json` / `original-hashes-after.json` for S/oracle/M/LoCoMo.
- A2: `apply_date_shift(clean_smoke3, seed=42, days=400).dumps()` byte-identical to `data/bench/date_shift_smoke3.json` (sha256 `de38f0c8…`).
- A3/A5: ids `3d86fd0a`, `70b3e69b` unchanged; drop of `a89d7624` logged with reason; no hand-patch surface in the rule path.
- A6 (non-deletion): gold strings still `contains_answer`-present in evidence for both kept items; answers unchanged (no dates to recompute).
- A7 metadata: every session date and both question dates shift by exactly 400 days; weekdays recomputed (`2023/05/30 Tue` → `2024/07/03 Wed`).
- A7 abs-date scan: no unshifted absolute dates in question, answer, or evidence text for either kept item; non-evidence in-text ISO dates left unchanged (allowed).
- Relative skip: `a89d7624` evidence hits `Today`, `tonight` under `_RELATIVE` — skip justified.
- Setting stays `s`; `haystack_session_ids` / `answer_session_ids` / `public_session_ids` stable (cache-friendly id policy).
- FakeLLM run: `real_calls=0`, `http_calls=0`, n=2, answers `fake`.
- EVREC recomputed from predictions: both items `recall_at_k=1.0`, gold evidence first in `reader_context_ids`; mean 1.0 matches `checks/evrec/date_shift_smoke3.json`; like-for-like vs clean on shared ids also 1.0/1.0.
- Canary `20261031_125309`: 2 real calls (read+judge), retrieval recall 1.0, answer “Coffee Shop (City)” judged correct vs gold “a coffee shop in the city”; not presented as stage accuracy in the EVREC table.
- Write/LLM cache key material (`lme/llm.py`) hashes messages+model+prompt_version+setting — not dataset path/name.
- Catalogue: no empty/truncated scored outputs; no denominator drop inside the run; no ablation-identity issue; EVREC vs clean comparison is same arch/mode/scorer; seed 42 / days 400 match pre-stated expectations file.

---

TRUSTWORTHY WITH CAVEATS — kept smoke3 date_shift items are valid; EVREC 1.0 recomputes; enter bench only as kept subset with drop-rate and vacuous in-text caveats.

Blocking: None.

Report path (for executor to save verbatim): `spec/stages/s05-robustness/audits/2026-10-31-audit-experiment-results-date_shift_smoke3-r1.md`
