sha256: f36ed84b24e79c8e5c9d6924dd8841ff04ee3dabd061933bad482d13c7c3aa0c

# audit-base (sc7 step2 answerer) audit - s06-performance - 2026-11-01

Snapshot: commit `d232f73` (handoff named `70cc451`, which is an ancestor; answerer-validation real artifacts and D9 land in `d232f73`); runs offline validate via `scripts/answerer_batch_validate.py` (no `results/lme/<arch>/<ts>/` run folder); key artifacts:
- `checks/answerer-validation/inputs.json` (sha256 `ca09e5bf…`, mtime 2026-11-01 16:28)
- `batch16.prompts.jsonl` (`c851a225…`), `batch16.replies.jsonl` (`1593d273…`), `batch16.comparison.json` (`4da54858…`)
- `batch8.prompts.jsonl` (`aef461ad…`), `batch8.replies.jsonl` (`f1170402…`), `batch8.comparison.json` (`6679290d…`)
- `report.md` (`9aaba959…`), `summary.json` (`378d31f1…`)
- `configs/base.yaml` batch block `{judge: 8, read: 0, …}`; `lme/batching.py` `pack_read_batch`/`parse_read_batch_reply`; `tests/test_batch_judge.py` read-batch unit tests; FakeLLM offline output only in git `2d161ff` (overwritten on disk by the real run)

Purpose: independent check that answerer batching evidence is safe to act on | Decision it feeds: may batched reading be turned on for any later run, or must val40 stay on `batch.read` 0?

## Verdict
TRUSTWORTHY WITH CAVEATS — real size-16-then-8 evidence supports keeping `batch.read=0` for val40 and any later run; no size cleared the bar.

Independently recomputing id→answer maps from the raw replies reproduces the saved comparisons: size 16 is a parse failure (4 study ids missing) and was not scored; size 8 parses cleanly but matches saved single-mode answers on only 2/8 exact and 2/8 normalized. `summary.json` correctly sets `chosen_size: null` after 2 real reader calls. `configs/base.yaml` still has `batch.read: 0`. Caveats below do not reverse that decision; they limit how complete step 2 is relative to the frozen SC7 protocol.

Blocking, in order of impact:
None.

## Issues

### #1 SC7 step-2 Ultra judge scoring of answer strings was never run - MAJOR
**What's wrong.** The frozen SC7 step-2 protocol (fix_plan) requires: compare batched strings to saved answers, then “Score both strings with the step-1 Ultra judge at the chosen size, reading the item ledger when the blob matches.” The driver `scripts/answerer_batch_validate.py` only calls `answers_match` (exact / whitespace-normalized). There are no judge prompts, replies, or labels under `checks/answerer-validation/`. Inventory also named “the step-1 chosen judge used to score both answer strings”; that artifact set is absent.

**Evidence.** Protocol text in `spec/stages/s06-performance/fix_plan.md` Step 2 bullets. Script path ends at string compare (`answers_match` around the comparison loop) and writes only `batch{N}.comparison.json` rows with `exact`/`normalized`. `rg` over `checks/answerer-validation/` finds no Ultra/judge scoring files. Step-1 Ultra chosen size remains 8 in `checks/validation/ultra/` (out of this audit’s re-validate scope, but that is the judge the protocol points at).

**Why it matters for the goal.** Brief intent: trustworthy verdicts over savings; answerer batching changes answers and needs its own check. String mismatch already fails the 0.75 normalized bar used by the driver, so the operational decision “keep `batch.read=0`” does not depend on the missing judge pass. Severity is MAJOR (not BLOCKING) for this audit’s decision question because the missing step could only have made a borderline pass less trustworthy; it cannot create a pass from 2/8. It would become BLOCKING if anyone proposed turning `batch.read` on from string match alone.

**How it arises.** Driver implemented the pack/parse/compare half of the protocol and stopped before wiring a rejudge of saved vs batched answer text.

**Confidence.** High for absence of scoring artifacts; high that string rates alone already reject both sizes.

**How to verify or refute.** List `checks/answerer-validation/`; confirm no `*judge*` / Ultra label files. Read `scripts/answerer_batch_validate.py` for any call into `run_judge_pass` / `rejudge_batch` / OpenRouter with the Ultra judge id — none. Refute by producing those artifacts with timestamps after the reader replies.

**Fix direction.** Either run the Ultra score pass and persist it before any future proposal to enable `batch.read`, or record an explicit fix_plan deviation that string-only compare is the step-2 bar (and keep read batching off until a full protocol pass exists).

### #2 FakeLLM answerer artifacts overwritten; fake `chosen_size` inconsistent with largest-wins code - MINOR
**What's wrong.** Inventory asks for FakeLLM test output. Commit `2d161ff` wrote Mode:fake artifacts under `checks/answerer-validation/` (16/16 and 8/8 exact, `total_real: 0`). Commit `d232f73` replaced the same paths with the real run. On-disk FakeLLM output is gone unless recovered from git. Separately, the fake `summary.json` / `report.md` claim `chosen_size: 8` while both sizes passed at 100%; the script’s chooser (`if chosen is None or size > chosen` over sizes `(16, 8)`) would keep 16.

**Evidence.** `git show 2d161ff:…/summary.json` → `chosen_size: 8`, both rates 1.0, `total_real: 0`. Current `summary.json` → `chosen_size: null`, real rates as below. Same choose block in `scripts/answerer_batch_validate.py` at `2d161ff` and `HEAD`.

**Why it matters for the goal.** Offline FakeLLM coverage for pack→parse→compare existed and was green before real calls (good for A15-style gating). Losing it from the working tree weakens reproducibility of the audit trail. The fake chooser inconsistency is hygiene; it does not affect the real-run null choice.

**How it arises.** Single output directory reused for fake then real; chooser bug or hand-stale summary on the fake write.

**Confidence.** High that overwrite happened; medium on why fake chose 8 (code and summary disagree).

**How to verify or refute.** `git show 2d161ff:spec/stages/s06-performance/checks/answerer-validation/summary.json` vs current file. Re-run `python3 scripts/answerer_batch_validate.py --fake --out /tmp/ans-fake` and inspect `chosen_size` (expect 16 if both pass).

**Fix direction.** Write fake and real to separate dirs (e.g. `answerer-validation/fake/` and `…/real/`), or commit fake under a distinct name before overwriting.

### #3 Read packer/parser exist offline but `batch.read` is not wired in the runner - NOTE
**What's wrong.** `lme/batching.py` defines `pack_read_batch` / `parse_read_batch_reply`. `lme/runner.py` reads `batch.read` into `batch_read` and records it on the manifest, but never calls the read packer. A repo-wide search under `lme/` outside `batching.py` finds no `pack_read_batch` / `parse_read_batch_reply` / `ReadItem` usage. Unit coverage is limited to `tests/test_batch_judge.py::test_pack_and_parse_read_batch` and `::test_read_batch_rejects_crossed_ids` (parser accepts any order of ids; crossed *content* is left to `answers_match`).

**Evidence.** `rg` on `lme/runner.py` only hits assignment and manifest fields for `batch_read`. fix_plan Step 2 opening line still says the packer is not wired (protocol written before build); offline script is the only real caller.

**Why it matters for the goal.** Even a future flip of `configs/base.yaml` `batch.read` to 8/16 would not batch reader calls in `execute()` today. That reinforces “do not turn reading on” for val40 (step 3 already mandates `batch.read` 0) and warns that “accepting a size” is not the same as “runner batches reads.”

**How it arises.** Step 2 delivered an offline validate driver + library helpers without integrating a read pass into the runner.

**Confidence.** High.

**How to verify or refute.** Search `lme/` for `pack_read_batch`. If a later commit wires a read pass, this NOTE is obsolete.

**Fix direction.** Wire only after a protocol-complete offline pass; until then keep `batch.read: 0` (already true).

### #4 Size-16 partial reply shows ID-labeled content crossing; correctly unscored - NOTE
**What's wrong / observation.** Raw `batch16.replies.jsonl` returns 12 of 16 Item headers. Missing study ids: `A72/…/26bdc477`, `370a8ff4`, `f4f1d8a4_abs`, `0a995998`. Among present blocks, `A72/…/a89d7624` and `A47/…/a89d7624` carry `ANSWER: Manolo García`, which is the saved answer for `…/70b3e69b`, not for `a89d7624`. `finish_reason` is `stop` (not `length`) despite a ~1.0M-char packed prompt. `parse_read_batch_reply` raises `BatchError` on the id set mismatch; `batch16.comparison.json` has `ok: false`, `rows: []`, matching the protocol rule that parse failure drops the size unscored.

**Evidence.** Recompute with `parse_read_batch_reply` on the saved raw text and expected `study_ids` from `batch16.prompts.jsonl` reproduces the saved error string exactly. Manual extract of the 12 blocks shows the Manolo García cross. Saved comparison rows empty.

**Why it matters for the goal.** Supports dropping size 16. Also illustrates the brief’s feared failure mode (reply text under the wrong id) can occur even when headers look id-keyed; the incomplete id set saved us from scoring that batch. Size 8 had a complete id set but near-uniform abstention answers (2/8 match only because two saved answers were already the abstention string).

**Confidence.** High.

**How to verify or refute.** Re-run the parse one-liner against `batch16.replies.jsonl`; compare to `batch16.comparison.json`.

**Fix direction.** None for this decision; keep size 16 rejected.

## What I could not check
- Whether the two LLM calls were transport-cache hits vs net-new: script reports `real_calls: 1` per size and `total_real: 2`; day budget file shows `count: 218` with no per-call attribution. Risk: undercount if `judged.real` were wrong; residual low because two reply lines exist and mode is `real`.
- Pytest execution in this environment: `python3 -m pytest` and `uv` unavailable. Risk: unit tests might fail locally; mitigated by reading the test source and re-running pack/parse against the real replies with an inline import of `lme.batching`.
- Semantic quality of batched answers beyond string identity (no Ultra labels). Risk: already covered under #1; does not threaten “keep off.”
- Live runner behaviour with `batch.read>0`: no such run in artifacts; static code shows no packing (#3).

## Ambiguities and questions
- Pass bar for answerer: driver uses `normalized_rate >= 0.75` to set `chosen_size`; SC7 prose emphasizes string compare plus Ultra scoring but does not restate 0.75 in the frozen bullets. Reading A: 0.75 is the intended gate. Reading B: only Ultra agreement matters and 0.75 is informal. Either reading still rejects 2/8. Executor should stamp the numeric bar in fix_plan if step 2 is ever re-run.
- Handoff snapshot `70cc451` vs audited tree `d232f73`: treated as “audit current answerer-validation + code that produced D9,” not the older commit alone.

## Outside the inventory
- `checks/val40-six-progress.json` — step-3 progress file present; not used for this verdict; consistent with val40 starting under `batch.read` 0 per step-3 plan.
- `checks/validation/{ultra,vl}/` — step-1 judge artifacts; referenced only as the Ultra size the missing score step should have used.
- Git-only FakeLLM answerer tree at `2d161ff` (see #2).
- Untracked/other stage noise from the session start (various `results/lme/…` folders) not required for step-2 mapping checks.

## What I checked and found clean
- Inputs: 16 unique ids = A72 `20261030_230800` debug8 ∪ A47 `20261030_231155` debug8; `saved_answer` matches those runs’ `predictions.jsonl` exactly.
- Prompt `study_ids` order equals `Item` headers in both packed prompts; sizes 16 and 8 as claimed.
- Recomputed parse for size 16: failure, unscored; matches saved `batch16.comparison.json`.
- Recomputed parse + `answers_match` for size 8: exact 2/8, normalized 2/8; matches saved rows and `summary.json` rates.
- No comparison row assigns a parsed answer under a different study id than the reply’s `Item` header (mapping is by id; failures are missing ids or wrong content).
- Length/parse drop rule: size 16 parse error → not scored; neither reply used `finish_reason=length`.
- Real call count from artifacts: 1 reply record per size, `total_real: 2` ≤ step-2 cap of 4.
- `configs/base.yaml` `batch.read` is still `0`; summary flag `batch_read_still_off: true`.
- D9’s factual claims (incomplete size 16; 2/8 on size 8; keep read 0; 2 real calls) match the raw files.
- Decision answer from evidence: val40 (and later runs) must stay on `batch.read` 0; batched reading must not be turned on from this step-2 result.
