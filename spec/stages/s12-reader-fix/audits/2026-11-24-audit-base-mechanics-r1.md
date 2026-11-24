sha256: 8342556d8e9949038fbc0134a60d5ce963bbeb27e2aa960711cf6204ddb996a3

# audit-base audit - s12-reader-fix - 2026-11-24

Snapshot: commit `b4a2e1c67fd512576aa4251176f9a52ab616191e` (branch `cursor/s12-reader-fix-plan-exec-6f28`); real smoke3 runs `S12-CUR__smoke3/20261124_000233`, `S12-CUE__smoke3/20261124_000244`, `S12-HARD__smoke3/20261124_000319`, `S12-REASON-CUR__smoke3/20261124_000346`, `S12-ENUM__smoke3/20261124_000417`, `S12-COMB__smoke3/20261124_000447`, `S12-JSON__smoke3/20261124_000517`, `S12-CON__smoke3/20261124_000533`; A72 pin `results/lme/A72/20261101_163235`; budget `results/lme/_budget/budget_day.json` day=`2026-11-24` count=`43`; approvals `2026-11-24:1000`; ledger `spec/stages/s12-reader-fix/checks/budget-s12.jsonl` (24 lines); set `sets/smoke3.json` = `[3d86fd0a, 70b3e69b, a89d7624]`.

Purpose: may we trust the judge rule, gold flags, replay identity, caps, and JSON-CALC enough to go on to S3 debug8? | Decision it feeds: may we trust those mechanics enough to proceed to S3 debug8?

Handoff note: the executor pasted summary claims (`identity_cur: 3/3`, budget count 43, JSON `parse_fail_rate=1/3`, approximate run timestamps). Those were disregarded as evidence; raw run folders, code, budget files, and plants were read first.

## Verdict
**TRUSTWORTHY WITH CAVEATS** — yes: the `_abs`-only abstention rule, replay identity, day cap/approvals, no-retrieval replay path, and JSON-CALC (no `eval`/`exec`; parse failures scored wrong) hold on the 2026-11-24 smoke3 artifacts well enough to proceed to S3 debug8.

The eight real smoke3 arms completed with `replay_only: true`, `fake: false`, pinned `context_run` = A72 `20261101_163235`, `missing_context: []`, `skipped_heldout: 0`, and free models only. Non-`_abs` abstentions on JSON are scored wrong via `rule:abstention`. CUR answers match saved A72. Ledger + `budget_day.json` agree at 43 calls under an approved 1000-cap UTC day. Caveats: smoke3 has no `_abs` qid (live "`_abs` can score correct" not shown here; debug8 includes `f4f1d8a4_abs`); smoke run folders have no `calls.jsonl`/`prompts.md` (retrieval absence inferred from script + call accounting); JSON parse_fail 1/3 is a **debug8 watch item** (gate ≤20%), not a reason to skip debug8.

Blocking, in order of impact:
None.

## Issues

### #1 JSON-CALC smoke3 parse_fail_rate = 1/3 — NOTE (debug8 watch)
**What's wrong.** Not a smoke infra failure, but the brief A7 / Expected-values gate for scaling JSON-CALC is parse failures ≤20% on **debug8**. Smoke3 already shows 1/3 ≈ 33.3%.

**Evidence.** `results/lme/S12-JSON__smoke3/20261124_000517/metrics.json`: `"parse_fail": 1`, `"parse_fail_rate": 0.333…`. Predictions line for `3d86fd0a`: `"answer": "JSON_CALC_PARSE_FAIL: sum op with no amounts"`, `"correct": false`. Handoff/orchestration explicitly flag this as a note, not a smoke pass/fail.

**Why it matters for the goal.** Going to debug8 is how that gate is tested. If debug8 stays >20%, JSON must not scale (brief Expected values). Severity stays NOTE for the S2→S3 decision; it would become BLOCKING only if someone treated smoke3 as clearing the ≤20% gate.

**How it arises.** Model emitted `op:sum` with `amount:null` items; `sum_amounts` raises `JsonCalcError("sum op with no amounts")`; replay forces `correct=False`.

**Confidence.** High.

**How to verify or refute.** Re-read JSON metrics/predictions; if `parse_fail` is 0, refute. On debug8, recompute `parse_fail/n`; ≤0.20 allows scale, >0.20 blocks JSON promotion.

**Fix direction.** No S2 fix required. On debug8, treat ≤20% as the hard stop for JSON-CALC.

### #2 Smoke run folders lack call/prompt logs — MINOR
**What's wrong.** Orchestration asks for "no retrieval calls in scored replay logs," but each 20261124 smoke folder contains only `manifest.json`, `metrics.json`, `predictions.jsonl` — no `calls.jsonl`, `query.jsonl`, or `prompts.md`.

**Evidence.** Glob under each `results/lme/S12-*__smoke3/20261124_*` shows those three files only. Contrast A72 source runs, which do have `prompts.md` / `query.jsonl`.

**Why it matters for the goal.** Retrieval absence cannot be proven from a missing log; it is inferred. That weakens (does not overturn) the no-retrieval claim.

**How it arises.** `scripts/s12_replay.py` writes predictions/metrics/manifest only; it loads memory from the A72 pin via `load_memories` and never calls a retrieve path.

**Confidence.** High that logs are absent; high that the script has no retrieve branch (`MISSING context … — skip (no retrieve)` at lines 260–263).

**How to verify or refute.** Grep `s12_replay.py` for retrieve/hybrid/dense/index rebuild on the scored path; inspect any future `calls.jsonl` if added. A `role=query` or retrieve line in a scored smoke folder would refute the no-retrieval claim.

**Fix direction.** Optional: write a minimal `calls.jsonl` (role/read|judge only) on replay runs so auditors need not trust the script alone.

### #3 No live `_abs` correct-abstention on smoke3 — NOTE
**What's wrong.** Check-list item "`_abs` can score correct" is not exercised by smoke3 (no `_abs` ids). Live evidence here only shows non-`_abs` abstention → wrong.

**Evidence.** `sets/smoke3.json` = three non-`_abs` ids. JSON rows `70b3e69b` / `a89d7624`: `"abstained": true`, `"judge_model": "rule:abstention"`, `"judge_raw": "rule:abstention:no"`, `"correct": false`. Rule + unit tests: `lme/parse.py` `abstention_rule_label` returns `qid.endswith("_abs")`; `tests/test_s12_reader_abs.py` asserts `_abs` → `True`, non-`_abs` → `False`. `sets/debug8.json` includes `f4f1d8a4_abs`.

**Why it matters for the goal.** Half of A1 is unproven on this smoke set; debug8 is the natural live check.

**Confidence.** High.

**How to verify or refute.** On debug8, confirm an `_abs` abstention scores `correct=true` via `rule:abstention:yes` without an LLM judge call.

**Fix direction.** No smoke rerun; confirm on S3 debug8.

### #4 Handoff run timestamps slightly wrong — NOTE
**What's wrong.** Handoff listed approximate paths that do not match disk.

**Evidence.** Handoff: CUE `…000243`, HARD `…000315`, REASON `…000345`. Actual: `20261124_000244`, `20261124_000319`, `20261124_000346` (see manifests / `s2-smoke-summary.json`).

**Why it matters.** Low — wrong pointers could waste a later audit; the summary file has the correct paths.

**Confidence.** High.

**How to verify or refute.** List `results/lme/S12-*__smoke3/20261124_*`.

**Fix direction.** Prefer `checks/s2-smoke-summary.json` as the inventory source of truth.

### #5 Plant 5 is a live `eval` in a throwaway file only — NOTE (plants, not production)
**What's wrong.** Nothing wrong in production. Plant 5 now contains a real `eval(text)` for detection; production JSON-CALC must not import it.

**Evidence.** `checks/plants/plant5_eval_exec.py` lines 9–12: `return eval(text)`. Grep of `analysis/s12/json_calc.py` and `lme/**/*.py` for live `eval(`/`exec(`: none (only `re.compile` in json_calc). Live JSON path uses `json.loads` + `sum_amounts` / `date_diff_days`.

**Why it matters.** Confirms A7 on the scored path; plant is correctly throwaway.

**Confidence.** High.

**How to verify or refute.** `rg 'eval\\(|exec\\(' analysis/s12/json_calc.py lme scripts/s12_replay.py` — any hit other than comments would be BLOCKING.

**Fix direction.** None for S3.

### #6 ENUM smoke answers "1" / "23" — NOTE (quality, not mechanics)
**What's wrong.** ENUM completed without infra errors, but two answers are list counts, not the gold facts — a prompt/parse smell for later scored sets, not an S2 gate failure.

**Evidence.** `S12-ENUM__smoke3/20261124_000417/predictions.jsonl`: `70b3e69b` answer `"1"`; `a89d7624` answer `"23"`; both `correct: false`. Metrics: `n_correct: 1`, `missing_context: []`.

**Why it matters.** Does not block debug8 of the same config; may foreshadow weak ENUM utility.

**Confidence.** High on the observation; low that it is a harness bug vs prompt behavior.

**How to verify or refute.** Inspect `reader_raw` (lists entities then `ANSWER: <count>`).

**Fix direction.** Track on debug8; do not treat as S2 mechanics BLOCKING.

## What I could not check
- **Pytest execution** — Ask/read-only; could not run `tests/test_s12_reader_abs.py` / `tests/test_s12_reader_fix.py`. Risk: low given source + live rule behavior; residual: tests could be red. Check by running them.
- **File hashes/mtimes via shell** — shell blocked; snapshot uses git ref SHA + path inventory only.
- **Byte-identical identity for `a89d7624`** — CUR/A72 answers match on the shared long Denver prefix and structure; full-line equality was not hashed. Risk: low (`reader_model: "saved:A72"` reuse copies `pred["answer"]`).
- **PARTIAL span recomputation from dataset** — gold-pack says `gpt4_9a159967` PARTIAL 2/3 on hard30; memory contains United/American text, but answer-bearing span ids were not recomputed from the LME dataset file here. Risk: medium for gold-flag machinery overall; low for smoke3 (all three qids are ALL and match memory content).
- **Missing-context skip on a live real run** — no smoke qid was missing; only code + plant4 fixture. Risk: low; `fix_plan` D4 already records a wrong-pin miss that skipped.

## Ambiguities and questions
1. **Does "no retrieval in scored replay logs" require a positive call log, or is script+accounting enough?** 
 - Reading A (used): script + `real_calls` + pinned `context_run` + empty `missing_context` → pass with MINOR logging gap. 
 - Reading B: absent logs → cannot fully clear the check → withhold go. 
 Executor/human: if B is required, add `calls.jsonl` before treating the check as green.
2. **Is smoke3 JSON parse_fail 33% a soft warning or a reason to redesign before debug8?** Brief places the ≤20% stop on debug8, so S3 still proceeds; human can still choose to tweak JSON prompts first.

## Outside the inventory
- Prior fake smoke dirs: `S12-CUR|CUE|JSON|A71__smoke3/20261123_2320*` with `"fake": true`, `real_calls: 0` — not evidence for this audit; do not mix with 20261124 real runs.
- `spec/stages/s12-reader-fix/audits/2026-11-24-planted-bug-test.md` — prior planted pretest; plants 3/4/5/7 have since been hardened into real artifacts (directories / live `eval`). That pretest's MAJOR "prose-only plants" is largely outdated for 3/4/7.
- `scripts/s12_replay.py`, `analysis/s12/json_calc.py`, `lme/parse.py` — production paths used to interpret runs.
- Stale inventory path `checks/plants/plant4_silent_retrieve.md` — now `plant4_silent_retrieve/` with `calls.jsonl` + `predictions.jsonl`.

## What I checked and found clean
- **Abstention rule on live smoke:** JSON non-`_abs` abstentions → `rule:abstention:no`, `correct: false` (2/2 abstaining rows).
- **Plant 1 detectable:** `67e0d0f2` non-`_abs` abstention with `judge_label: true` in plant predictions (would be BLOCKING if treated as production under new rule).
- **CUR identity 3/3:** answers/raw match A72 pin for `3d86fd0a`, `70b3e69b`, and the Denver preference answer; `reader_model: "saved:A72"`.
- **ALL gold vs memory (smoke3, 3 qids):** gold-pack ALL for all three; A72 `prompts.md` contains Sophia/coffee-shop, Manolo García, Brandon Flowers/Denver music content.
- **ABSENT spot-check:** hard30 `5d3d2817` gold-pack ABSENT; "Marketing specialist" absent from that A72 `prompts.md` (repo-wide in that file: no hits).
- **Replay path:** all 24 scored prediction rows cite `context_run: results/lme/A72/20261101_163235`; manifests `replay_only: true`; metrics `missing_context: []`.
- **No held-out in smoke:** smoke3 qids ∈ val40 ⊂ confirm150; held-out sample `06f04340` not in any S12 smoke prediction; plant6 documents the leak case.
- **Budget/caps:** ledger per-qid `real_calls` sum to 43; `budget_day.json` `{day:2026-11-24,count:43}`; `approvals.json` has `"2026-11-24": 1000`; all prediction timestamps UTC 2026-11-24; models are free Nemotron reader/judge; `LME_ALLOW_PAID` forced to `0` in script.
- **JSON-CALC A7:** parse failure forced wrong; abstain via JSON uses rule judge; no production `eval`/`exec`.
- **Infra:** eight arms finished; `s2-smoke-READY.txt` = `READY`; no missing-context skips; REASON-CUR ran with `enable_reasoning: true`, `reasoning_max_tokens: 800`.
- **Call accounting:** CUR 3 (judge-only reuse) + 6×6 for most arms + JSON 4 + CON 6 = 43, matching summary and budget.

---

**Verdict:** TRUSTWORTHY WITH CAVEATS 
**Blocking list:** None. 
**Report path (executor save):** `spec/stages/s12-reader-fix/audits/2026-11-24-audit-base-mechanics-r1.md`
