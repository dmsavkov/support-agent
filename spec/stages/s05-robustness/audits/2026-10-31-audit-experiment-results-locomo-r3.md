sha256: 788b982dd9476caeb47cd8e45dd2e38cfc7663661f0ce0b32b36339cea11132d

# audit-experiment-results audit - s05-robustness / LoCoMo - 2026-10-31

Snapshot: commit `23e278490a05ac100a6c20341706c5babab18666` (branch `cursor/s05-robustness-trial-f28d`; tree dirty with unrelated untracked run dirs). Run manifests record `git_sha` `02d0dcfea8e97acc43a544d837a9d8eddb8d798b`. Model: **inherit** (orchestration AP1; `cursor-cloud/run-info` `originalModelName` unset). Round **r3 of 4** (r2 treated as not trustworthy on EVREC denom).  
Runs audited (proxy EVREC unless noted):  
- `results/lme/A72B__locomo_smoke3/20261031_133446` (fake twin `…_133442`)  
- `results/lme/A72B__locomo_debug10/20261031_133453` (fake `…_133449`)  
- `results/lme/A72B__locomo_val100/20261031_133502` (fake `…_133456`)  
- `results/lme/A72B__locomo_full/20261031_133555` (fake `…_133508`)  
Key artifacts (sha256 prefix 16): sets `locomo_{smoke3,debug10,val100,full}.json` (`8e44f240…`, `d6d31aec…`, `883903c4…`, `320884d1…`); `checks/locomo_meta.json` (`d9053e19…`); `lme/locomo.py` (`3c76c50b…`); `lme/runner.py` (`a3364c4c…`); full `metrics.json` (`a4df3341…`) / `predictions.jsonl` (`622ac16d…`); `checks/stability-matrix.md` (`0ab55948…`); `checks/locomo-self-review.html` (`3d0286fc…`); `data/locomo/locomo10.json` sha256 `79fa87e9…` (matches A1 hash files).  
Purpose: Can these results be trusted as evidence for the stage goal (valid LoCoMo variant)? | Decision it feeds: is LoCoMo adapter + ladders + EVREC valid enough to enter the bench?

## Verdict
**TRUSTWORTHY WITH CAVEATS** - LoCoMo adapter labels, A14 ladders, cat-5 abstention/skip wiring, and scored-only proxy EVREC are sound enough for the variant to enter the bench as a PROXY free signal; the remaining gap is the missing real canary (A12/A13), not the EVREC math.

Independently recomputed scored-only `evidence_recall` matches published metrics on all four ladders (full **1337/1536 = 0.87044**). All 446 `judge_label=None` rows are cat-5 `EVREC skip expect_abstain_no_evidence` and leave the denominator. A14 ladder regeneration from `build_locomo_ladders(..., seed=42)` plus empty-OD filter matches the frozen set files byte-for-id. Executor self-review HTML/JSON exist and check out structurally (handoff’s “no self-review HTML” claim was stale). Confidence high on the EVREC/label/ladder claim; caveats are process/completeness (canary, bench footgun), not a wrong headline number.

n per arm (in / out / scored / excluded-from-score):  
- smoke3: 3 / 3 / 3 / 0 — `evidence_recall=0.333`  
- debug10: 10 / 10 / 7 / 3 — `0.857` (vs all-denom 0.600)  
- val100: 100 / 100 / 80 / 20 — `0.825` (vs all-denom 0.660)  
- full: 1982 / 1982 / 1536 / 446 — `0.870` (vs all-denom 0.675); approx SE √(p(1−p)/n_scored) ≈ 0.009  
Headline “delta”: not an ablation vs LME clean (matrix correctly omits Δ). Material r2 error (~0.20 deflation) is gone. Component: EVREC is PROXY (`source_tag=EVREC`, `reader_model`/`judge_model` null on proxy metrics, `real_calls=0`); FakeLLM arms `accuracy=1.0`, `real_calls=0`.

Blocking, in order of impact:  
None.

## Issues

### #1 No LoCoMo real canary (A12/A13 still open) - MAJOR
**What's wrong.** A12/A13 want one real canary per bench/mutation. `checks/canaries.json` and `models-used.json` have no LoCoMo entry. All audited LoCoMo manifests are `mode=proxy|fake` with `real_calls=0`. No `mode=real` LoCoMo run exists under `results/lme/*locomo*`.

**Evidence.** `canaries.json` variants are clean/deletion/distractors/noise/date_shift/d12 only (`any locomo []`). Full proxy manifest: `mode=proxy`, `real_calls=0`. Done-test checklist itself marks M/LoCoMo real canaries deferred.

**Why it matters for the goal.** Does not invalidate adapter labels or EVREC math for entering the bench as a selectable suite with a free signal. Vision item “(3) whether the real reader behaves sanely on each (canary)” is unmet for LoCoMo. Severity kept MAJOR (not BLOCKING) for this decision, matching the handoff’s stated bar and A13’s canary clause as incomplete rather than contradictory evidence.

**How it arises.** Stage free-only/day cap; trajectory ADJUST paused further real calls.

**Confidence.** High.

**How to verify or refute.** `rg -l '"mode": "real"' results/lme/A72*locomo*/**/manifest.json` or a canaries.json row with `locomo` in variant/arch. Presence of a real LoCoMo canary with sane output refutes.

**Fix direction.** One A72 LoCoMo smoke/debug canary under current judge policy when budget allows; do not cite it as accuracy.

### #2 `data/bench/locomo.json` still contains 4 empty-evidence open-domain rows - MINOR
**What's wrong.** Empty-OD ids are excluded from ladders/full (`locomo_meta.empty_evidence_excluded`: `locomo_c00_q0030`, `c00_q0046`, `c09_q0039`, `c09_q0042`) but remain in the history file (1986 rows). Safe while runs pass `sets/locomo_*.json`; unsafe if someone runs the whole history path without a set filter.

**Evidence.** All four ids present in `data/bench/locomo.json`; absent from `sets/locomo_full.json` (1982). Converter emits 1986; set filter drops the four.

**Why it matters for the goal.** Low with current CLI discipline; residual footgun, not a wrong published EVREC.

**How it arises.** Build writes all converted rows to bench, filters only when writing set files.

**Confidence.** High.

**How to verify or refute.** Run harness with `history_path=data/bench/locomo.json` and no set / full-history mode; if the four appear in predictions, confirmed risk.

**Fix direction.** Write filtered bench, or assert set membership before scoring.

### #3 Proxy metrics rewritten in existing timestamp folders; skips tagged `failure_class=unknown` - MINOR
**What's wrong.** (a) `metrics.json` mtimes are later than `predictions.jsonl`/`manifest.json` in the same `20261031_133*` folders (in-place refresh after the scored-only fix rather than a new timestamped run). Numbers match an independent recompute from those predictions, so the headline is not wrong—but ARCHITECTURE prefers never overwriting a timestamp. (b) All 446 skipped cat-5 rows carry `failure_class=unknown`, so `failure_class_counts` looks like 446 unknowns rather than explicit EVREC excludes.

**Evidence.** Full run: predictions/manifest mtime earlier than metrics; metrics contain `n_evrec_scored=1536`, `evidence_recall=0.87044`, nulled `by_question_type.*.accuracy`. Skip label counter: `failure_class` for `judge_label is None` → `{'unknown': 446}`.

**Why it matters for the goal.** Hygiene/reproducibility and misreading of failure tables; does not change scored-only EVREC.

**How it arises.** Post-hoc metrics re-aggregation after runner fix; skip path sets `correct=None` without a dedicated failure class.

**Confidence.** High.

**How to verify or refute.** Diff mtimes; re-`summarize` from predictions; if a fresh proxy run folder exists with identical preds+metrics and skips labelled e.g. `evrec_skip`, this issue shrinks to NOTE.

**Fix direction.** Optional: one clean re-proxy into a new timestamp; give skips an explicit non-failure class or omit them from failure counts.

## What I could not check
- **Official LoCoMo `evaluation.py` byte-for-byte in this tree:** mapping checked against brief / category counts 282/321/96/841/446 and code comments citing issues #6/#29; no vendored eval file. Risk low.  
- **Full `prompts.md` for locomo_full (~large) for leak strings:** smoke3+debug10 prompts have zero hits for `session_summary` / `event_summary` / `observation` / `adversarial_answer`; converted rows have none of those top-level keys. Residual risk low.  
- **Real LoCoMo reader/judge behavior under the free judge policy:** no canary (#1).  
- **Content-keyed write-cache hit rates on LoCoMo:** A72B proxy/fake show empty writer activity; not a LoCoMo mutation cache test.  
- **Auditor model id beyond “inherit”:** run-info did not resolve a concrete model name.

## Ambiguities and questions
1. **Enter-the-bench vs done-test.** For *adapter + ladders + EVREC*, this audit says yes (with PROXY labelling). For the stage *done test* (A13 canary per variant), LoCoMo is still incomplete until #1 lands—executor/human should not treat r3 as closing the whole stage.  
2. **debug10 category balance:** all five cats present (A14), but 3/10 are cat-5 (30% EVREC skips). Acceptable under current builder; human taste whether to cap cat-5. Not BLOCKING.

## Outside the inventory
- Older LoCoMo runs on disk (`20261031_1235*`, `1258*`, `1312*`) — pre-fix ladders/EVREC; do not use for claims.  
- Untracked unrelated run dirs (`A59__*`, `A72B__d12_debug8/…`) — ignored for LoCoMo validity.  
- `checks/locomo-self-review.html` + `.json` (seed 42, 6 items spanning cats 1–5) — present despite handoff saying still open; verified structurally against bench.  
- Handoff asserted the scored-only fix and matrix refresh; treated as pointers, then independently recomputed and confirmed (not adopted on trust).

## What I checked and found clean
- **r2 BLOCKING (EVREC denom) fixed:** `runner.py` sets `evidence_recall` from `accuracy_scored` (fallback only if nothing scored); nulls `accuracy` / `accuracy_all` / `accuracy_scored` and `by_question_type`/`by_ability` accuracies. Unit test `test_proxy_empty_abstention_excluded_from_evrec_denominator` **passed**.  
- **Independent EVREC recompute:** smoke3/debug10/val100/full evidence_recall match preds scored-only exactly; all-denom would still be 0.333/0.600/0.660/0.675 (no longer published).  
- **Cat-5:** 446/446 in full preds have `judge_label=None`, skip raw string, ABSTAIN gold, empty `answer_session_ids`; 0 non-cat-5 None labels.  
- **A14 ladders:** smoke3 cats {1,2,3}; debug10 cats 1–5; val100 exactly 10/conversation and per-cat 20/20/17/23/20 (OD 17 ≥ 15); sets == `build_locomo_ladders` then empty-OD filter.  
- **Category mapping:** `LOCOMO_CATEGORY` 1–5 = multi-hop / temporal / open-domain / single-hop / adversarial; source counts match.  
- **Evidence dia→session map:** 1536/1536 non-cat-5 match; 0 mismatches.  
- **No summaries/observations in method-facing rows:** converter never copies those keys; smoke3/debug10 prompts clean.  
- **Empty-OD exclusion from sets/full:** four ids listed in meta and absent from full/ladders.  
- **Count reconcile:** prediction line counts = set sizes; FakeLLM n_correct=n; proxy real_calls=0; A1 `locomo10.json` hash unchanged.  
- **Stability matrix + `checks/evrec/locomo_*.json`:** scored-only figures and notes align with recomputed metrics.  
- **Deliberate sample ≥5 outside executor self-review:** `c00_q0003`, `c09_q0151`, `c00_q0000`, `c04_q0141`, `c00_q0152`, `c03_q0211`, `c09_q0203`, `c00_q0014`, `c00_q0007` — independent EVREC from `retrieved_session_ids` matches stored labels 9/9; smoke3 fully re-read.  
- **Error-analysis (~22 items):** misses are gold ranked outside context budget (`assembly_drop`); skips consistent; no new adapter-label failure mode.  
- **Catalogue N/A or clean for this scope:** no cross-method ablation (#3/#13); no train/test leakage into adapter (#10); PROXY labelled via `source_tag`/matrix (#4); judge drift N/A for proxy (#6); small-n smoke3 expected (#9 NOTE only); intentional cat-5 exclude is documented scored-only denom, not silent error drop (#5).
