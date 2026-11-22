sha256: 21d46c68d9d2d25745bdb1132115545eef880931073705ad9c73214caf2f7a96

# audit-experiment-results audit - s11-m-eval - 2026-11-22

Snapshot: handoff asked for commit `58ef225` / branch `cursor/s11-m-eval-plan-exec-1e5b`; this auditor session’s git status was `cursor/s10-errors-report-full-48ac` (Ask mode blocked `git rev-parse`). Audited **run-folder** evidence instead. Key runs:

| Arm | Path | mode | n_correct/n | proxies | real_calls | run git_sha |
|---|---|---|---|---|---|---|
| A72 | `results/lme/A72__m_union61/20261121_204850` | real | 36/61 (0.590) | [] | 69 | `822dad38…` |
| A82 | `results/lme/A82__m_union61/20261122_000607` | real | 35/61 (0.574) | [] | 69 | (manifest present) |
| A75 | `results/lme/A75__m_union61/20261121_224720` | real | 33/61 (0.541) | [] | 69 | (manifest present) |
| A81 | `results/lme/A81__m_union61/20261121_225445` | real | 34/61 (0.557) | [] | 69 | (manifest present) |

Also checked: S pins `A72/20261106_100918` (hard30), `A72/20261105_134602` (val40); S hard30 for A82/A75/A81; EVREC `checks/evrec-m-union61.json`; budget/approvals; canaries; pre row `A59-pre__m_smoke1/20261121_193011`; planted validity TRUSTWORTHY.

Purpose: Can these Day-1 M scores be trusted as evidence for S-vs-M comparison and the report? | Decision it feeds: may these M scores be compared to S and used in the report?

## Verdict
**TRUSTWORTHY WITH CAVEATS** — the four named **real** `m_union61` runs are complete, qid-judged, non-proxy accuracy numbers that may enter the report and be compared to available S runs, provided fake sibling folders are excluded, S columns for A82/A75/A81 stay hard30-screen (or A72’s reconstructed 61), and Day-1 day-total cost is not invented from the overwritten ledger file.

n per arm (in / out / excluded): **61 / 61 / 0** for each of A72, A82, A75, A81. Headline M accuracies: 36, 35, 33, 34 out of 61. Approximate binomial SE at p≈0.55, n=61 is ~6.4 pt — pairwise M deltas of 1–5 pt are within noise for “A beats B”. **PROXY components in these four scored runs: none** (`manifest.proxies: []`, `mode: real`). EVREC is a separate 0-request screen file, not in these metrics.

Blocking, in order of impact:
None.

## Issues

### #1 Sibling fake union61 folders with 61/61 accuracy - MAJOR
**What's wrong.** Next to each real scored folder sit `mode: fake` union61 runs with `n_correct: 61`, `accuracy: 1.0`, `fake-reader` / `fake-judge` (e.g. `A72__m_union61/20261121_200859`, `A75__…/20261121_205530`, `A81__…/20261121_205552`, `A82__…/20261121_230135`). Fake smoke/debug predecessors also exist (e.g. `A75__m_smoke3/20261121_194926`).
**Evidence.** Fake A72 manifest: `"mode": "fake"`, `"reader_model": "fake-reader"`, metrics `n_correct: 61`. Real A72: `"mode": "real"`, `n_correct: 36`.
**Why it matters for the goal.** Brief intent forbids fake/proxy in accuracy tables. Pinning “newest folder” or a wrong timestamp would invent a perfect score.
**How it arises.** Harness dry-runs before real spend leave adjacent timestamps.
**Confidence.** High.
**How to verify or refute.** `jq -r '.mode,.reader_model' results/lme/A72__m_union61/*/manifest.json`. Wrong if any fake folder is cited as the scored pin.
**Fix direction.** Pin only the four real paths in this audit; refuse `mode!=real` in any accuracy table.

### #2 Full 61-id S baselines missing for A82/A75/A81 - MAJOR (BLOCKING if report claims full-61 S for those arms)
**What's wrong.** Saved S runs for A82, A75, A81 are **hard30 only** (n=30). No `sets/val40.json` S manifests under those arches. A72 alone has both val40 (`20261105_134602`, 30/40) and hard30 (`20261106_100918`, 16/30).
**Evidence.** Grep `"set": "sets/val40.json"` under `results/lme/A{75,81,82}/**/manifest.json` → no matches. A82/A75/A81 hard30 S: 18/30, 14/30, 14/30.
**Why it matters.** Brief A8 wants the same 61 ids on S and M. Without S val40, a 61-column S accuracy for A82/A75/A81 cannot be computed from artifacts.
**How it arises.** s09 screened these arches on hard30; val40 S was not run.
**Confidence.** High for absence of local val40 S folders.
**How to verify or refute.** Glob `results/lme/A82/**/manifest.json` and check `set` / `n_questions`. Refuted if a real val40 S run appears.
**Fix direction.** Report: A72 S-vs-M on reconstructed union61 (val40∪hard30, overlap9 once); A82/A75/A81 S-vs-M on hard30 only, labelled screen. Or run S val40 before claiming full-61.

### #3 Day-1 `budget_day.json` not retained after UTC reset - MAJOR (cost / A11)
**What's wrong.** `results/lme/_budget/budget_day.json` currently holds only the active UTC day (`2026-11-22`, count observed mid-audit as 75 then 91). Day-1 (~2026-11-21) total is not in that file; fix_plan narrative says ~612/1000. Per-run `real_calls` remain in manifests (union61 = 69 each).
**Evidence.** `budget_day.json` → `{"day":"2026-11-22","count":…}`; `approvals.json` has `"2026-11-21": 1000`. fix_plan lines for 23:55–02:45 UTC budget trail.
**Why it matters.** A11 wants ledger vs estimate for every real run and day totals. Day-total from the live file alone is wrong for Day-1.
**How it arises.** Single rolling day file overwritten at UTC midnight.
**Confidence.** High for current file contents; medium for exact Day-1 total without summing call logs.
**How to verify or refute.** Sum `real_calls` from Day-1 run manifests + judge batches, or recover a committed Day-1 snapshot of `budget_day.json`.
**Fix direction.** Cost table: use per-run manifest `real_calls` (and fix_plan) for Day-1; do not quote today’s `budget_day.json` as Day-1 spend. Prefer appending day history.

### #4 Small-n uncertainty for arm ranking - NOTE
**What's wrong.** M scores sit in a ~5 pt band (54–59%). SE ≈ √(p(1−p)/61) ≈ 6 pt. Ordering A72 > A82 > A81 > A75 is not established beyond noise.
**Evidence.** Metrics above; Miller-style SE argument.
**Why it matters.** Brief Vision wants honest uncertainty; “A82 better on M” would overclaim.
**Confidence.** High.
**How to verify.** Bootstrap paired diffs on the 61 qids.
**Fix direction.** Report counts with n; hard30 nets as screen; no winner language from Day-1 alone.

### #5 Some executor “S→M flips” are judge noise on S, not clean method flips - NOTE
**What's wrong.** Sampled flips vs S hard30 A72:
- `71017276`, `gpt4_468eb063`: real S correct → M abstain (retrieval/OVER-ABS story).
- `5d3d2817`, `gpt4_21adecb5`: S `abstained=true` with abstention text but `judge_label: true` on non-ABS items; M abstained/`false`. Same abstention phrase graded differently.
**Evidence.** Predictions in `A72/20261106_100918` vs `A72__m_union61/20261121_204850` for those qids.
**Why it matters.** Spot-check / error cards should not treat lenient S abstention-as-correct as a retrieval loss.
**Confidence.** High on the four rows read.
**Fix direction.** Filter flip lists to S non-abstained corrects, or flag judge-disputed rows.

## What I could not check
- Full automated held-out-110 grep across all stage outputs (Ask mode blocked shell). Sampled held-out ids `06f04340`, `6f9b354f`, `0862e8bf`, `aae3761f`, `0bc8ad92` absent from `sets/m_union61.json` and the four real prediction trees; `checks/m-sets-benches.json` reports `held_out_leaks: 0`.
- Exact A72 S union61 accuracy (need scripted merge of val40+hard30 with overlap-once).
- Bootstrap CIs / full per-item solve matrix across all four M arms.
- Live git SHA of this workspace vs handoff `58ef225`.
- Day-1 budget total by replaying every call log.

## Ambiguities and questions
1. **S column scope for A82/A75/A81:** hard30-only (allowed as screen) vs waiting for S val40. Verdict assumes screen labelling. Claiming 61-id S without new runs → escalate #2 to BLOCKING.
2. **Day-1 cost source of truth:** per-run manifests vs lost day file vs fix_plan ~612. Prefer manifests for run costs; human/executor for day total attestation.

## Outside the inventory
- Fake union61 / smoke / debug siblings (listed in #1).
- Incomplete A82 real attempt noted in fix_plan (429); only fake `20261121_230135` + successful `20261122_000607` remain on disk under `A82__m_union61/`.
- No `m-eval-report.md` yet (expected; nothing to contradict).

## What I checked and found clean
- Planted validity gate TRUSTWORTHY (plants 7–9 FOUND).
- Judge mapping by qid: `parse_batch_reply` requires `<id> yes|no`; replies are id-keyed; `study_labels[it.item_id]`; A72/A75/A82 yes-counts match metrics 36/33/35.
- Denominator 61=61, `pass-invariants.ok`, `n_errors=0`, `n_parse_fallback=0`, judge `finish_reason: stop`.
- Set composition: `m_union61` 61 ids = val40∪hard30; overlap9 listed once in `checks/m-sets-benches.json`; manifest `split_sha256` matches set hash `48338547…`.
- A72-M reader/judge match S A72: `INSTR_DIRECT_V1`, same system prompt text, `judge_prompt` `lme-official@9e0b455f…`, free nemotron reader/judge; `fallback_used: false` on sampled calls.
- Real smoke3+debug8 exist for all four arms (real timestamps; fakes are separate).
- Packed context: 61 `##` sections in A72 `prompts.md`; 122 item files (61×2) per arm including sample flip qids; `reader_raw` on predictions.
- EVREC screen-only at `checks/evrec-m-union61.json` (P50 any 0.967 / all 0.934); not in run `metrics.json`.
- Pre row named `A59-pre__m_smoke1`, prediction text says question-aware / not native A59.
- No EVREC/proxy numbers in the four real metrics files; EXPERIMENTS.md not yet polluted with unaudited M union61 rows.
- Held-out sample clean; approvals present for both UTC dates.

## Error-analysis pass (sample)
~20 items from executor list + batch edges: dominant patterns on M A72 are (1) abstention on TR/IE with gold present in history (OVER-ABS / assembly), (2) ABS correctly abstained (5/5 sampled abs yes except known hard cases like `6456829e_abs`), (3) preference answers off-rubric (`32260d93`). No empty/truncated reader outputs in the sample. No new failure mode beyond catalogue + judge noise on S (#5).

---

**TRUSTWORTHY WITH CAVEATS**  
**Blocking:** None  
**Report path:** `spec/stages/s11-m-eval/audits/2026-11-22-audit-experiment-results-validity-r1.md`
