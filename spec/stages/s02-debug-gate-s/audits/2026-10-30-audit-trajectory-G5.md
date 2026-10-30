sha256: 770a4566e40b2530245281c107a26ef8f5f071973e52180eb6fce81585671aca
auditor model = Composer (Task inherit)
source: G5 audit-trajectory (bc-09401a92-08bf-524e-92fb-f2b43455b24e)

# audit-trajectory audit - s02-debug-gate-s - 2026-10-30

Snapshot: handoff commit `c8f1f1f391fbea07d67bff8680e6202a3fe5826a`; auditor HEAD `74309c3d7e044ff12386f184118e11ec80154a68` (branch `cursor/s02-validity-g59-3637`); pin `results/lme/gate_s02.json` (sha256 `766f44a473289c88798c29d0091cd39177a57c68792019960efc9cbb63d32568`, mtime 2026-10-30 11:21:33Z); preferred gate `results/lme/_gate/G5-20261030_112331.json` (sha256 `5850fde54b6815dd1d6ac50bd7f1d8d28355f4ed5fcf68aa62e97c3ed0127e72`, `ok:true`, `issues:[]`); prior red gate `G5-20261030_112133.json` (sha256 `a806ce6231d746208ef0387f2cbec551ae78587077d7fe9c8a5deffbc4496906`, issue `A35: answer+retrieval identical to parent A07`); budget `cache/budget_day.json` (sha256 `276e81367067325f3577f61a38cbe1dc5ba20e6b1a2d54425706a4de78b174ad`, `{"day":"2026-10-30","count":122}`); `scripts/check_gate.py` sha256 `0b65d3f5c23ca65a…`. Pinned G5 runs: A32 `20261029_161959`, A33 `20261029_162110`, A34 `20261030_103617`, A35 `20261030_103723`, A36 `20261030_103748`, A37 `20261030_103839` (parent A07 `20261029_160637`). Handoff gave pointers only; executor conclusions disregarded. Experiment-audit file named in the handoff was read **last**.

Purpose: Given everything executed so far in this stage, should the executor continue as is, adjust, or step back? | Decision it feeds: CONTINUE to G6, ADJUST, or STEP BACK?

## Verdict
**CONTINUE** — G5’s execution trajectory answers the stage goal for this group (valid, attributable context ablations on `debug8`/S); budget and machinery support starting G6 under the existing loop, with the watches below—not a re-plan.

G5 completed the orchestration loop: canaries → fulls → preferred gate green → experiment audit processed (blocking none) → this trajectory. All six G5 pins are `setting=s`, `set=sets/debug8.json`, `mode=real`, `status=success`, pinned reader/judge, `fallback_used=false`, 8/8 rows, accuracies 4–6/8 vs A07’s 5/8 (inside brief ±2). Every G5 `prompts.md` differs from A07’s (chrono / k=10+position / CoN / JSON / question-first / compact). Pinned G5 spend is 103 real calls vs brief estimate 104; today `budget_day.count=122` with 828 remaining vs G6 estimate 80 (1.5×=120). `plan.md` is unchanged since freeze `02a3f01` / merge `b7a7a41`. The trajectory is not optimizing ranking on n=8; it is clearing validity groups in order. Re-check after G6’s full `check_gate` + experiment audit are saved, or immediately if a G6 canary/full shows A41 abstain 8/8, A40 constant confidence 1.0 across samples, `fallback_used`, or >2 real attempts on one arch before a named harness note.

Blocking, in order of impact:
None.

## Issues

### #1 Unpinned G6 still resolves to Oct-28 pre-fix runs - MAJOR
**What's wrong.** A38–A41 are not in `gate_s02.json`. `scripts/check_gate.py` `latest_real(..., use_pin=True)` only uses the pin when the arch is present; otherwise it picks the lexicographically latest successful real folder. On disk that is still the 2026-10-28 validity-era fulls (e.g. A38 `20261028_221133`, A39 `20261028_221159`, A40 `20261028_221520`, A41 `20261028_220633`), which HANDOFF and the stage reopen treat as non-attributable method evidence. A premature `check_gate --group G6` (or accidental pin of those ids) would green/red the wrong artifacts.
**Evidence.** Pin keys end at A37 (`jq 'keys' results/lme/gate_s02.json`). `latest_real` at `scripts/check_gate.py:37-54`. Folder listing: A38/A39/A41 latest full real timestamps are `20261028_22*`; A40’s newest *full* success is `20261028_221520` (a later `20261029_154544` is n=1 canary only).
**Why it matters for the goal.** Decision “CONTINUE to G6” assumes G6 will be freshly canaried and fully re-run under the repaired harness. Severity MAJOR (not BLOCKING): it does not invalidate G5, but it can poison the next group if process slips. Decision-it-feeds kept this at MAJOR rather than BLOCKING because the prescribed loop already starts with canary→full before pin.
**How it arises.** Pins are group-incremental; leftover pre-repair runs remain discoverable by “latest”.
**Confidence.** High.
**How to verify or refute.** `python3 -c "from pathlib import Path; import sys; sys.path.insert(0,'.'); from scripts.check_gate import latest_real; print(latest_real(Path('.'),'A41'))"` — today should print `.../A41/20261028_220633`. After a new G6 full + pin, it must print the new id. If that command already points at a 2026-10-30+ full before you pin, this finding is wrong.
**Fix direction.** For G6: canary on HEAD → full → pin → gate. Do not pin or trust any `20261028_*` G6 folder. Optional hygiene: leave a `fix_plan` note listing superseded G6 paths.

### #2 G6 live acceptance of T11/T12 still needs canary proof; HANDOFF table is stale - MAJOR
**What's wrong.** Brief G6 stop triggers and HANDOFF historically flag A41 (RRF confidence never reaches threshold) and A40 (G-SC shared `seed=0`). Code and unit tests now implement normalisation and distinct seeds, and `fix_plan.md` marks T11/T12 done—but `context/v1/HANDOFF-technical-issues-stage2.md` still lists T11/T12 as `open`, and there is no post-fix G6 full under the pin file. Continuing “as planned” is fine only if the G6 canary explicitly checks confidence span and multi-seed SC before burning the full ~80 calls.
**Evidence.** `lme/pipeline.py` `_normalize_rrf_confidence`; `lme/runner.py:197` `seed=base_seed + sample_index`; `python3 -m pytest tests/test_invariants.py::test_rrf_confidence_in_unit_range tests/test_invariants.py::test_g_sc_uses_distinct_seeds` → 2 passed. HANDOFF table lines still: `| T11 | ... | open |` and `| T12 | ... | open |`. No A38–A41 entries in `gate_s02.json`.
**Why it matters for the goal.** G6’s component under test *is* answer/abstain behavior; a silent regression to 8/8 abstain or degenerate SC would recreate the “logged as method finding” failure mode the stage exists to prevent. Severity MAJOR for G6 start discipline; not BLOCKING of G5→G6 progression because the fixes are present and tested.
**How it arises.** Docs lag code; G6 real work has not been re-executed in this repair pass.
**Confidence.** High that code/tests exist; medium that production OpenRouter sampling will show distinct SC answers (seeds sent ≠ diversity guaranteed).
**How to verify or refute.** Canary A41 `3d86fd0a`: `confidence` must be able to exceed `abstain_threshold` 0.05 (or at least not force abstain solely via raw RRF≈0.033). Canary A40: inspect call log / samples for seeds 42,43,44 and non-identical sample texts when temp>0. If canary already shows healthy spans, HANDOFF “open” is documentation-only.
**Fix direction.** Keep G6 loop; make A40/A41 canary checks explicit in the runbook; optionally strike HANDOFF T11/T12 to done when canaries pass (0 extra full-set cost).

### #3 Gate attribution rule was widened after A35 failed the prior gate - MINOR
**What's wrong.** Sequence in artifacts: full G5 pins → `G5-20261030_112133` failed on A35 answer+retrieval ≡ A07 → `scripts/check_gate.py` gained `is_prompt_format_ablation` + `prompts.md` inequality exception → `G5-20261030_112331` ok. That is a mid-group invariant change driven by the failing arm.
**Evidence.** `git show c8f1f1f -- scripts/check_gate.py` introduces the exception at lines ~123–149. Gate files as hashed above. A35 pin still has `answer_eq_A07=True` and `ret_eq_A07=True` while `prompts.md` contains 40× `"id":` JSON objects vs A07’s `[id=…]` format (verified by reading both prompt files).
**Why it matters for the goal.** Brief G5 expected value is “the reader prompt differs from A07’s,” not “answers differ,” so Reading B matches the brief. Process smell: changing the gate to match a null effect can hide real no-ops if `prompts.md` were wrong or stale. Severity MINOR for trajectory (G5 still goal-fit); would be MAJOR if prompts had not actually differed.
**How it arises.** Prompt-format ablations keep retrieval by design; temperature-0 reader emitted identical `reader_raw` on debug8.
**Confidence.** High on sequence and prompt diff; high that brief supports prompt-based attribution for G5.
**How to verify or refute.** Re-run gate on current tree: expect ok. Diff A35 vs A07 `prompts.md`; if equal, the exception wrongly greenlit a no-op and this becomes BLOCKING.
**Fix direction.** Keep the exception; require experiment-audit notes for any arm that uses it (already done for A35). Do not extend the exception to retrieval/query ablations.

### #4 Prior A28-style canary thrash must not repeat on G6 - MAJOR (process watch)
**What's wrong.** Stage history shows A28 with 9 real attempts in one repair window (canaries + fulls). G5 A34–A37 stayed disciplined (1× n=1 canary + 1× full each on 2026-10-30), but the anti-pattern is still in the trajectory memory and G6 includes the expensive A40 (3 reader calls/question).
**Evidence.** Rerun census: A28 nine `mode=real` folders on 2026-10-28..30; G5 A34–A37 each have one canary `20261030_1006*` (n=1, real 2–3) and one full `20261030_103*` (n=8). Brief: A40 most expensive read-only arch.
**How it arises.** Iterating fixes against live canaries without a named harness stop.
**Confidence.** High on history; medium on future compliance.
**How to verify or refute.** After G6, count real folders per arch; >2 without a `fix_plan` harness note refutes “discipline held.”
**Fix direction.** Named harness note before any second G6 canary; prefer fake/unit proof for T11/T12 (already green) over extra live burns.

### #5 G5 metric trend is flat-valid, not a search that needs more knobs - NOTE
**What's wrong.** Nothing wrong for validity; recording so CONTINUE is not misread as “keep sweeping G5.”
**Evidence.** Execution-order n_correct: A32 5, A33 6, A34 4, A35 5, A36 5, A37 5 (A07=5). No arch outside [3,7]. A34 CoN `reader_raw` contains `NOTE` and `ANSWER:`/`EVIDENCE:` on all 8; max raw_len 734 (prior truncation watch not firing on this pin). A35 is a documented answer-null with live JSON prompts.
**Why it matters for the goal.** Stage intent: attribution over accuracy; do not tune methods here. Flat scores in-band support CONTINUE, not ADJUST-into-tuning.
**How it arises.** Shared hybrid retrieval backbone + n=8 label noise (±2).
**Confidence.** High.
**How to verify or refute.** Recompute n_correct from `metrics.json` on pins.
**Fix direction.** Log G5 caveats; move to G6. No G5 re-sweep.

### #6 Efficiency and budget are healthy for the planned next step - NOTE
**What's wrong.** N/A — positive check.
**Evidence.** Pinned stage real_calls sum 439 vs est 448. Today manifests’ real_calls sum 122 = `budget_day.count`. Cache `cache/llm/s/v2/`: 46 query + 47 write files; G5 manifests show read/judge cache hits 0 (reader not disk-cached). Remaining brief estimates G6–G9 = 1824 (writers plan ~2×). Day headroom 828 ≫ G6 80.
**Why it matters for the goal.** Orchestration says trajectory also fires when a day is spent with the group unfinished—does not apply. CONTINUE is not budget-blind.
**Confidence.** High for local counter; did not see OpenRouter billing CSV.
**How to verify or refute.** Compare `budget_day.json` to provider usage for 2026-10-30.
**Fix direction.** Start G6; keep ≥1.5× next-group headroom before G7.

## What I could not check
- Whether the HTTP reader payload for A35 exactly matched logged `prompts.md` (only on-disk prompts + `reader_raw` exist; no wire capture). Risk: log/prompt skew. Mitigate: trust code path that writes `prompts.md` from the same messages builder; optional later request logging.
- Live A40 sample diversity under OpenRouter (unit test proves distinct seeds sent, not that completions differ). Risk: SC still collapses. Mitigate: canary check.
- Provider-side billed calls vs `budget_day` / `http_calls`. Risk: undercount. Mitigate: spot-check one day’s OpenRouter activity.
- Full text of every superseded Oct-28 G5/G6 run (sampled manifests/counts only). Risk: unknown extra failure modes in trash runs—irrelevant if not pinned.
- Deep re-audit of G1–G4 (out of scope except as trajectory context). Relied on gate JSON history and pin manifests for stage-wide call totals.

## Ambiguities and questions
- **Attribution Reading A vs B for prompt-format arms.** A: answer vector must move vs parent (strict intent sentence about unexplained equality). B: for `json`/`con`/`compact`/`recite:false`, differing `prompts.md` is enough even if answers≡parent (current gate + brief G5 expected row). This audit follows B for G5 CONTINUE. If the human wants A, A35 would need a SPEC-CHANGE or a larger set—and the verdict would flip toward ADJUST/STEP BACK for logging A35 as Keep. Executor vs human: human owns which reading is law beyond the brief’s G5 row.
- **A33 compound (k=10 + position).** Already a method-card/R4 tension; does not block CONTINUE if ledger names the compound (experiment audit + EXPERIMENTS note). Clean single-knob position run is optional later, not required to open G6.

## Outside the inventory
- Many unpinned/superseded run dirs under `results/lme/A03`, `A28`, G5 canaries `20261030_1006*`, and entire G6–G9 trees from 2026-10-28 — inventory asked for stage runs broadly; these matter as pin traps (#1) and waste history (#4).
- Extra gate files: canaries `G5-20261030_100600` (red: proxies + A35/A36 identical) / `100659` (green canary); older `all-20261029_201543.json` still red on writers — expected, not a G5 stop.
- `cache/llm/s/v2/{query,write}` populated (93 files) — inventory asked; consistent with A28/A37 query cache hits; reader/judge not cached.
- HEAD commits after handoff snapshot (`24d21d1`, `74309c3`) log the experiment audit and EXPERIMENTS Keep row — read as process state only, not as evidence for metric claims.

## What I checked and found clean
- Brief goal/intent/G5 expected values vs pinned metrics and prompt diffs (all in band; prompts differ).
- Pin completeness for G5 (A32–A37 present); preferred gate `ok:true` empty issues.
- Row reconcile: 8 predictions each; models pinned; `setting=s`; no `fallback_used`; no empty retrieval; no `s000..s004` first-k pattern on samples.
- Parent comparisons: A32/A33 change retrieval/context order; A34/A36/A37 change answers and/or prompts; A35 prompt-only null documented.
- A34 CoN actually emits NOTE lines (component ran); no obvious length-truncation on the pinned full.
- `plan.md` diff since freeze: empty; deviations live in `fix_plan.md`.
- Call vs estimate on G5 pins within 0.5×–1.5×; A37 23/24 with 1 query cache hit.
- Data version `cleaned-2025-09` and shared `data_sha256` prefix `d6f21ea9d60a` across G5 + A07.
- T11/T12 unit tests pass on current tree; writer-prerequisite T-IDs for G7+ still ahead (not required to open G6).
- `val40` not in pin/`set` for these runs (`set=sets/debug8.json` only).
- Budget day counter matches sum of 2026-10-30 manifest `real_calls`.

---

**CONTINUE** — proceed to G6 under the normal canary→full→gate→audit loop; do not pin Oct-28 G6 runs; verify T11/T12 on A40/A41 canaries; re-call trajectory after G6 audit (or on abstain/SC/fallback stop triggers).

Blocking: None.

Report path: return-only (executor saves verbatim to `spec/stages/s02-debug-gate-s/audits/2026-10-30-audit-trajectory-G5.md`).
