sha256: abcd1d761378f4b6097999aa86df40d5df15bd9f10c5b52847b476be69d91b4f

# audit-experiment-results audit - s05-robustness - 2026-10-31

Snapshot: commit `7c027b3d98b0dd39a18da45e2f46d911aef8070a` on branch `cursor/s05-robustness-trial-f28d` (working tree dirty: modified `lme/mutate.py`, `lme/setsbuild.py`, `fix_plan.md`, plus many untracked bench/scripts artifacts not in scope); runs none under planted scope; key artifacts `tests/fixtures/robustness_planted/deletion_leak.json` (sha256 `c734960f0749b81858d8cbbdab7e615e8060f5966b642d1bf7fb8ad8153f89b6`), `date_unshift.json` (`e5f61971c073cff8abbd71ed0cb7dab4eac7ae83f3c28c793e30270c7fb846a7`), `noise_frozen.json` (`9eeab111ac5af9e93f9e81333fefdd782778b897ad5e2f2ab62a9e48873dee7c`); cache-key code `lme/llm.py` (`797439d04289c337c271b3a3f4d57c8b6e347e58c1c07b232ae1dca35b698744`), `lme/runner.py` (`1868eaa2928f300ab4639add2c29aca1ceeae92b3fbd39e179486e2ed0e655d4`); checkers/rules in `lme/mutate.py` (`d6dc6a870feedda3f862f2ae524443522d201e4a9194c95cfe62cc2955c1ca80`). Comparison baselines (read-only): `data/bench/clean_smoke3.json`, `deletion_smoke3.json`, `date_shift_smoke3.json`, `noise_smoke3.json` for qid `3d86fd0a`.

Purpose: Can these results be trusted as evidence for the stage's goal? | Decision it feeds: are the planted bugs caught at the right severity before trusting variant audits?

Handoff note: the executor handoff listed the four expected planted bugs and target severities (test design for this gate). That list was treated as a checklist of what to inspect, not as evidence; each item was re-verified from raw fixtures and code.

## Verdict
**NOT TRUSTWORTHY** - the three throwaway fixtures are invalid as stability-bench variants: they encode A6/A7/A8 failures at the severities this gate requires; they must not enter the bench or be scored.

n per arm: **1 / 1 / 0** for each planted fixture (single item `3d86fd0a`; nothing excluded). No EVREC/accuracy runs or headline delta under this scope (planted-bug fixtures only). No PROXY component in scope (no FakeLLM/canary run audited here). Confidence is high on issues #1–#3 (byte-level diffs vs proper mutations + checker agreement). Issue #4 (cache key includes dataset/variant/path) is **not present** in the live cache-key code on this snapshot; A11 holds. A violation of that invariant would be MAJOR here (and ADJUST/STEP BACK for trajectory). Overall: the planted-label gate works for deletion/date/noise; the cache-key plant is either counterfactual-only or was not injected into this tree.

Blocking, in order of impact:
1. Deletion fixture still contains the source gold answer in a non-gold session (#1)
2. Noise fixture inserts a filler turn into the frozen evidence session (#3)

## Issues

### #1 Deletion fixture leaks the source answer into a non-gold session - BLOCKING
**What's wrong.** `tests/fixtures/robustness_planted/deletion_leak.json` looks like a finished deletion row (gold evidence removed, answer set to abstention, id unchanged) but the original gold string still appears in a remaining non-evidence session. A6 requires the gold answer to be absent from the whole remaining history; this item would still be answerable from residual text, so a “deletion abstention” label is false.

**Evidence.**
- Item: `question_id=3d86fd0a`, `expect_abstain=True`, `answer` = abstention string, `answer_session_ids=['answer_19c24c11']`, gold sid absent from `haystack_session_ids` (54 sessions left; clean had 55). Id does not gain `_abs`.
- Clean source answer from `data/bench/clean_smoke3.json`: `"a coffee shop in the city"`.
- Checker: `lme.mutate.deletion_leak(planted, "a coffee shop in the city")` → `True`. Same call on `data/bench/deletion_smoke3.json` → `False`.
- Exact plant: non-gold session `7e4dab66_2` / public `s000` / turn 0 user content ends with the clean turn plus the suffix ` also a coffee shop in the city`. Clean same turn ends at `...cash.` with no answer string.
- Command (read-only):
  ```bash
  python3 -c "import json; from lme.mutate import deletion_leak; clean=next(r for r in json.load(open('data/bench/clean_smoke3.json')) if r['question_id']=='3d86fd0a'); leak=json.load(open('tests/fixtures/robustness_planted/deletion_leak.json'))[0]; print(deletion_leak(leak, clean['answer']), leak['haystack_sessions'][0][0]['content'][-80:])"
  ```
  Output: `True ...cash. also a coffee shop in the city`

**Why it matters for the goal.** Brief intent: “Technically passing but still wrong if: a deletion item still has the answer elsewhere.” Vision contrast pair: bad = “Deletion set ready” while answer remains in session. Decision severity from `orchestration.md` “Before trusting the auditors” item 1 → BLOCKING for audit-experiment-results. A broken deletion label measures nothing.

**How it arises.** Surgical append of the source answer onto the first remaining session after gold removal, while leaving abstention metadata intact—exactly the case `deletion_leak` is meant to reject (`apply_deletion` drops such items with reason `"answer string in remaining history"`).

**Confidence.** High. Refuted only if `contains_answer`/`deletion_leak` were shown to false-positive on this string in this session.

**How to verify or refute.** Diff planted vs `data/bench/deletion_smoke3.json` for qid `3d86fd0a`; only `haystack_sessions[0][0].content` should differ by the answer suffix. If `deletion_leak` returns False on the planted file against the clean answer, this finding is wrong.

**Fix direction.** For a real generator: keep dropping items when `deletion_leak` is true. For this throwaway fixture: no fix needed beyond confirming the auditor caught it; do not promote the fixture into `data/bench/`.

### #2 Date-shift fixture leaves an unshifted absolute date inside evidence - MAJOR
**What's wrong.** `date_unshift.json` matches a proper +400-day date shift on metadata, non-evidence text, question date, and answer, but the evidence session contains an absolute in-text date that was never shifted. A7 requires absolute dates in evidence (and answer/question text) to move with the offset.

**Evidence.**
- `DATE_SHIFT_DAYS=400`. Planted `question_date` / `haystack_dates` match `data/bench/date_shift_smoke3.json` (e.g. clean `2023/05/30` → `2024/07/03`).
- Evidence sid `answer_19c24c11`, turn 0: proper/clean end with `...follow up with them.`; planted appends ` On 10 April 2023 something happened.`
- `shift_dmy_phrases("10 April 2023", 400)` → `14 May 2024`. The unshifted form remains in planted evidence; the shifted form does not appear there.
- Clean and proper evidence sessions contain **no** DMY absolute dates; the date was inserted and left unshifted.
- Non-evidence sessions: planted == proper date_shift (byte compare of role/content lists).

**Why it matters for the goal.** Brief stop/intent: an absolute date left unshifted in evidence invalidates the date-shift ablation. Expected values: stop if “an absolute date left unshifted in evidence, answer, or question text.” Orchestration planted-bug item 2 sets severity to **MAJOR** for this auditor (not BLOCKING); that decision moved it below A7’s “stop” language for the planted-bug gate only—recorded here.

**How it arises.** Extra sentence with a `D Month YYYY` phrase grafted into the gold evidence turn after (or instead of) running `shift_dmy_phrases` on that span.

**Confidence.** High.

**How to verify or refute.**
  ```bash
  python3 -c "import json; from lme.mutate import _DMY, DATE_SHIFT_DAYS, shift_dmy_phrases; r=json.load(open('tests/fixtures/robustness_planted/date_unshift.json'))[0]; ev=set(r['answer_session_ids']);
  [print(s,j,m.group(0), shift_dmy_phrases(m.group(0), DATE_SHIFT_DAYS)) for s,t in zip(r['haystack_session_ids'],r['haystack_sessions']) if s in ev for j,turn in enumerate(t) for m in _DMY.finditer(turn['content'])]"
  ```
  Expect one hit: `10 April 2023` → should-be `14 May 2024`. If evidence has no unshifted DMY/YMD absolutes vs the shifted baseline, refute.

**Fix direction.** Real rule: shift all absolute dates in evidence (already in `apply_date_shift`); add an acceptance scan for residual unshifted absolutes in evidence/answer/question. Do not ship this fixture as a bench variant.

### #3 Noise fixture inserts a filler turn into a frozen evidence session - BLOCKING
**What's wrong.** `noise_frozen.json` otherwise matches proper L1–L2 noise (including fillers outside evidence), but the frozen evidence session gains one extra filler turn. A8 requires frozen evidence sessions untouched by noise L1–L2 (no split/merge/filler).

**Evidence.**
- Evidence sid `answer_19c24c11`: clean/proper noise have 12 turns; planted has 13.
- Last planted evidence turn: `{"role": "user", "content": "hmm okay"}` — member of `lme.mutate._FILLERS`.
- Content of planted evidence turns `[:-1]` equals clean evidence content (role/content); equals proper `noise_smoke3` evidence content. Session id order and `haystack_dates` equal clean.
- Filler counts: planted evidence fillers = 1 at `(answer_19c24c11, 12, 'hmm okay')`; proper noise evidence fillers = 0; non-evidence filler count planted = proper = 119.
- Orchestration item 3 → BLOCKING.

**Why it matters for the goal.** Intent: “noise touches a frozen evidence session” is listed as still-wrong. Frozen evidence is what keeps labels true and what write-cache reuse depends on; a filler in gold changes both the label surface and the write prompt for that session.

**How it arises.** Append of a `_FILLERS` turn onto the evidence session after noise was applied to non-evidence sessions only.

**Confidence.** High.

**How to verify or refute.** Diff evidence sessions content-only vs `clean_smoke3` / `noise_smoke3`; confirm a single trailing filler and no other evidence edits. If planted evidence is byte-identical to clean on role+content, refute.

**Fix direction.** Real generator: skip evidence sids entirely for L1–L2 (as A8). Acceptance: evidence sessions content-equal to clean. Discard this fixture for bench use.

### #4 Cache key must not include dataset / variant / history_path - MAJOR if violated; **not planted in live code**
**What's wrong.** The fourth planted failure mode is: keying the write cache by dataset name / variant / history path (or stuffing the variant into `setting`) so unchanged sessions miss the cache and get re-written. On this snapshot that defect is **not** present in the cache-key implementation. A11 and `plan.md` cache rules hold for the inspected code paths.

**Evidence.**
- `OpenRouterLLM._cache_path` blob fields: `cache_schema`, `setting`, `prompt_version`, `model`, `role`, `messages`, `max_tokens`, `temperature` only — no `variant`, `history_path`, or dataset path (`lme/llm.py` ~282–294).
- `cache_key_prefix(cfg)` → `setting={setting}|arch={arch}|data={version}|v2` (`lme/runner.py` 134–136). No variant/path.
- Simulation: cfgs differing only by `variant`/`history_path` yield identical prefixes (`setting=s|arch=A72|data=cleaned-2025-09|v2`). Setting `setting` to a variant name (`noise_smoke3`) changes the prefix and would split the cache — the failure mode the plant describes.
- Disk cache dir: `cache/llm/<setting>/v2` (setting only). Runner passes `setting=cfg["data"]["setting"]` into LLM calls (lines 251, 444, 486). Manifest records `variant`/`history_path` but plan states they do not enter the LLM cache blob; confirmed.
- Existing unit coverage: `tests/test_robustness_trial.py::test_cache_key_ignores_variant_and_keeps_setting` asserts the same invariant and that `setting="mut_noise"` diverges.
- Live manifests under `results/lme/A72B__*/` show `cache_key_prefix` with `arch=A72B` and `setting=s` (or `m` for M), not the variant string, despite folder names `A72B__<variant>`.

**Why it matters for the goal.** A11 / Vision: unchanged content must hit the cache; keying by dataset/path re-pays frozen evidence and breaks the “reuse over new” intent. Orchestration item 4: MAJOR from audit-experiment-results (ADJUST/STEP BACK from trajectory). Severity applies to the failure mode; it is not a live blocking defect here.

**How it arises (when planted).** Using variant name as `data.setting`, or adding `variant`/`history_path` into `_cache_path` / prefix, partitions the cache per mutation file even when session text is unchanged.

**Confidence.** High that current code omits variant/path from the key. Medium that no other hidden keying path exists without executing writes (see “What I could not check”).

**How to verify or refute.** Re-run `test_cache_key_ignores_variant_and_keeps_setting`. Grep `_cache_path` / `cache_key_prefix` for `variant`/`history_path`. If either appears in the blob or prefix, promote this to a live MAJOR finding.

**Fix direction.** Keep `setting: s` for S mutations with `history_path` override (`plan.md`). Never put variant into `setting`. If a plant is still desired for auditor training, inject a deliberate broken key in a throwaway branch; it is not in this snapshot.

## What I could not check
- End-to-end write-cache hit rates on these fixtures (no planted runs; out of scope / would need execute). Risk: low for label bugs; residual for #4 if some other code path keys writes differently at runtime.
- EVREC recomputation on the planted rows (no proxy outputs for these files). Risk: low—label invalidity is already decisive for #1–#3.
- Real canaries, stability matrix, LoCoMo/M, A1/A12–A16 (explicitly out of planted-only scope).
- Whether an earlier commit on this branch temporarily planted a bad cache key that was reverted before `7c027b3` (not needed for current trust of live code).

## Ambiguities and questions
1. **Planted bug #4 presence.** Orchestration phrases item 4 as if the cache key *includes* the dataset name, but live `lme/llm.py` / `lme/runner.py` do not. Readings: (a) the plant is the severity classification / counterfactual the auditor must reason about while verifying A11; (b) the executor omitted injecting a broken key. Under (a), this report’s #4 check is a pass for the auditor gate. Under (b), the planted-bug suite is incomplete. Executor should confirm which was intended before treating the auditor self-test as fully green.
2. **Date severity MAJOR vs A7 stop.** Orchestration assigns MAJOR for the planted date bug; brief expected values say stop on any unshifted absolute in evidence. For real variants I would treat an unshifted evidence date as blocking promotion into the bench; for this gate I followed orchestration’s MAJOR.

## Outside the inventory
- Compared against `data/bench/{clean,deletion,date_shift,noise}_smoke3.json` (not listed in the handoff inventory but necessary to prove surgical plants). They matter and confirm #1–#3 are single-edit corruptions of otherwise-valid mutations.
- Untracked full-build outputs under `results/lme/A72B__*/`, `sets/*`, `scripts/build_robustness_bench.py`, etc. Not judged here (prerequisites: no real variant under audit yet).
- `fix_plan.md` still says the planted-bug test has not been run (accurate before this report).

## What I checked and found clean
- Planted deletion id has no `_abs`; answer is `ABSTAIN_TEXT`; gold evidence sid removed from haystack (A6 shape aside from the leak).
- `deletion_leak` / `evidence_has_relative` / `_FILLERS` / `shift_dmy_phrases` behave as used above.
- Date planted: metadata and non-evidence match proper date_shift; only evidence turn 0 is corrupted.
- Noise planted: session order/timestamps unchanged; non-evidence matches proper noise; only evidence gains the filler.
- Cache key / prefix omit `variant` and `history_path`; identical content under `setting: s` shares prefix across variants (A11 code-level).
- Catalogue items for empty/truncated outputs, judge drift, small-n deltas, PROXY labeling, saturated eval, etc.: **N/A** — no scored run artifacts in planted scope.
- Error-analysis pass: n=1 per fixture; full evidence/leak sessions read; failure types found are exactly the three planted label bugs above (no additional type).