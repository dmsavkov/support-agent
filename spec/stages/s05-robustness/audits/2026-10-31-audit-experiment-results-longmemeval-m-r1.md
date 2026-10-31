sha256: 58d86d8c045ab224d094fce960e38c9f3314edfecbe480487df187055db945d0

# audit-experiment-results audit - s05-robustness / LongMemEval-M - 2026-10-31

Snapshot: commit `7c027b3d98b0dd39a18da45e2f46d911aef8070a` on `cursor/s05-robustness-trial-f28d`; runs `A72B__m_smoke3/{20261031_123550=fake, 20261031_123553=proxy}`, `A72B__m_debug8/{20261031_123705=fake, 20261031_123713=proxy}` vs clean `A72B__clean_smoke3/20261031_123441_b`, `A72B__clean_debug8/20261031_123451`; key artifacts `sets/m_{smoke3,debug8,val40}.json` (sha256 prefixes `1de7769d` / `74b522e2` / `e6abebdf`, byte-identical to S splits), `data/bench/m_{smoke3,debug8}.json` (`b63f423b` / `24e35b25`), `spec/stages/s05-robustness/checks/evrec/m_{smoke3,debug8}.json`, `data/longmemeval_m_cleaned.json` (`9d79e552…`, A1 match). Auditor model: inherit. Round r1 of 4.

Purpose: Can these results be trusted as evidence that the LongMemEval-M ladder is valid enough to enter the bench? | Decision it feeds: is LongMemEval-M ladder valid enough to enter the bench?

## Verdict
**TRUSTWORTHY WITH CAVEATS** — ID reuse, gold-session presence, and EVREC-vs-clean on smoke3/debug8 hold; the ladder may enter the bench for those gates, with reproducibility and A13/canary gaps still open.

All S `smoke3` / `debug8` / `val40` IDs exist in M (in fact S and M share the same 500 question IDs). For every val40 ID, gold `answer_session_ids` are in the M haystack and gold-session turn content is byte-identical to S; question/answer/type match. FakeLLM and proxy EVREC runs are complete (n in = n out, 0 real calls). Headline EVREC: m_smoke3 **1.0** (n=3) vs clean 1.0 (Δ **0**); m_debug8 **0.875** (n=8) vs clean 0.875 (Δ **0**). Independent recompute: evidence *presence* is **1.0** on both M and clean debug8 (all gold sessions in reader context, including the `_abs` item). Components: FakeLLM + proxy EVREC (`source_tag=EVREC`); no real reader. Confidence is high on the brief stop condition (“M IDs ⊇ S val40; gold sessions present”); lower on full A13 “variant done” because there is no M canary and M extract is not wired into the regenerating build script.

Blocking, in order of impact:
1. None.

## Issues

### #1 M canary missing (A13 incomplete for this variant) - MAJOR
**What's wrong.** `spec/stages/s05-robustness/checks/canaries.json` lists canaries for clean/mutations on smoke3 only. There is no `m_smoke3` / `m_debug8` (or other M) canary entry. FakeLLM + EVREC exist; the one real canary required by A13 / default flow does not.
**Evidence.** Canary variants observed: `clean_smoke3`, `d12_smoke3`, `date_shift_smoke3`, `deletion_smoke3`, `distractors_smoke3`, `noise_smoke3` (plus A59 noise). Filter for `m_` / `setting==m` → empty. M runs under `results/lme/A72B__m_*` are `mode` fake/proxy only (`real_calls: 0`).
**Why it matters for the goal.** For *this* decision (ID reuse + gold + EVREC validity), severity is dialed down from BLOCKING: the brief’s first M stop is the ID/gold check, which passes. For entering the bench as a *finished* variant under A13/done-test, a canary is still required before citing sanity of a real reader on M.
**How it arises.** Executor finished free signals on M and has not yet spent the A72 (and optional A59) canary for the M history.
**Confidence.** High.
**How to verify or refute.** `jq -r '.[].variant' spec/stages/s05-robustness/checks/canaries.json | sort -u | grep m_`; look for `results/lme/A72*__m_*` with `manifest.mode=="real"`. Any successful real M canary with `real_calls` in budget refutes “missing.”
**Fix direction.** Run one A72 canary on `m_smoke3` (and A59 if write-cache claim is in scope for M); record under `checks/canaries.json`. Do not treat canary accuracy as a claim.

### #2 M ladder/bench not produced by the regenerating build script - MAJOR
**What's wrong.** `scripts/build_robustness_bench.py` builds clean S mutations and LoCoMo; it never writes `sets/m_*.json` or `data/bench/m_*.json`. The M set files are byte-copies of S splits; benches match M source rows but have no logged generator rule/seed path analogous to mutations.
**Evidence.** Grep of `build_robustness_bench.py` shows M only in A1 hash recording. No `m_smoke3`/`m_val40` writers under `scripts/*.py` / `lme/*.py`. `sets/m_smoke3.json` etc. are byte-identical to `sets/smoke3.json` / `debug8` / `val40`. Benches equal streamed M source for those IDs (exact field match, order = set order).
**Why it matters for the goal.** A2 / must-have “regenerate by rule, never hand-patch” is weak for M extracts. Ladder validity of *current* artifacts is fine; future regenerations can drift silently.
**How it arises.** Ad-hoc extract after downloading M, outside the mutation pipeline (plan step 1 says confirm IDs/gold then continue; the script was not extended).
**Confidence.** High.
**How to verify or refute.** Re-read `scripts/build_robustness_bench.py` for an M block; if present and it recreates current sha256 of `data/bench/m_debug8.json`, refute.
**Fix direction.** Add a deterministic step: copy S ladder ID lists to `sets/m_*.json`, subset `longmemeval_m_cleaned.json` in set order into `data/bench/m_*.json`, optionally materialize `m_val40`, record sha in checks.

### #3 Duplicate session IDs in M haystacks break `lock_clean_ids` - MAJOR
**What's wrong.** Every m_debug8 item has 1–5 duplicated `haystack_session_ids` (contents equal at both positions). Gold IDs are never among the duplicates. `lme.data.lock_clean_ids` raises `ValueError: … duplicate session id …` on M rows (e.g. `3d86fd0a` / `ultrachat_117629`). S clean_debug8 has zero duplicates.
**Evidence.** e.g. m_smoke3 `3d86fd0a`: 471 sessions, 469 unique; dups `sharegpt_pc6mFD7_39`, `ultrachat_117629` with `contents_equal=True`. `to_pair` still runs (assigns distinct `sNNN` per index). Fake/proxy M runs succeeded. `lock_clean_ids(found['3d86fd0a'])` → ValueError.
**Why it matters for the goal.** Current BM25 EVREC screen is unaffected (gold present, retrieval recall 1.0). Writer arches / S-style locking / later “D3 on M” cannot use the same lock path without a dedupe rule. Severity is MAJOR for future M work; not BLOCKING for this retrieval ladder gate.
**How it arises.** LongMemEval-M haystacks contain repeated session IDs; `lock_clean_ids` assumes uniqueness (valid on S).
**Confidence.** High.
**How to verify or refute.** Re-run the Counter over `haystack_session_ids` on `data/bench/m_debug8.json`; call `lock_clean_ids` on one row. If lock succeeds on current M benches, this finding is wrong.
**Fix direction.** Document M as incompatible with `lock_clean_ids` until a content-keyed dedupe (or official unique IDs) is defined; keep retrieval-only screens on raw M.

### #4 Proxy EVREC `*_abs` polarity understates presence (same on clean and M) - MINOR
**What's wrong.** Reported `evidence_recall` uses proxy judge accuracy. For `*_abs`, runner sets `correct = (not hit)` (`lme/runner.py`), so retrieving the gold abs session scores **False**. On both clean and M debug8, `f4f1d8a4_abs` has `recall_at_k=1.0`, evidence in context, `judge_label=False` → headline **0.875** while presence is **8/8**.
**Evidence.** Predictions `reader_raw: "EVREC hit=True correct=False"` for `f4f1d8a4_abs` on both arms. Metrics `evidence_recall: 0.875`, `n_correct: 7`. Stability matrix Δ vs clean for m_debug8 = `+0.000`.
**Why it matters for the goal.** M-vs-clean comparison remains like-for-like (Δ 0). Absolute EVREC on splits containing `_abs` is not “fraction of items with evidence in context.” Brief A6’s “non-abstention polarity” language is about deletion survivors; native `_abs` still uses inverted polarity (SC4). Does not invalidate the ladder check.
**How it arises.** Intentional proxy rule for LongMemEval abstention IDs.
**Confidence.** High.
**How to verify or refute.** Recompute presence as `bool(set(evidence_ids)&set(reader_context_ids))` per row; compare to `judge_label` on `_abs` rows.
**Fix direction.** When reporting M vs clean, publish both presence-recall and proxy `evidence_recall`, or footnote `_abs` inversion (matrix already warns about `_abs` inflation in another direction).

### #5 `manifest.proxies` empty on EVREC/FakeLLM M runs - MINOR
**What's wrong.** Architecture says PROXY stand-ins appear in `manifest.proxies`. M fake/proxy manifests have `"proxies": []` while models are `fake-*` / `proxy-*` and proxy sets `source_tag: "EVREC"`.
**Evidence.** All four M run manifests: `proxies: []`; proxy runs `source_tag: "EVREC"`, `accuracy: null`.
**Why it matters for the goal.** EVREC is labelled via `source_tag` and null accuracy (good). Table/ledger consumers that only look at `proxies` can miss the stand-in. Not a wrong number.
**How it arises.** Runner sets `source_tag` for proxy mode but does not append to `proxies`.
**Confidence.** High.
**How to verify or refute.** `jq .proxies,.source_tag results/lme/A72B__m_debug8/20261031_123713/manifest.json`.
**Fix direction.** Populate `manifest.proxies` for fake/proxy modes, or document that `source_tag` is the EVREC label.

### #6 `evrec/summary.json` omits M rows - MINOR
**What's wrong.** Per-variant files `checks/evrec/m_smoke3.json` and `m_debug8.json` exist and match metrics; `summary.json` has no `m_*` entries (it does include locomo_*). Stability matrix does include M.
**Evidence.** `summary.json` variants end with locomo_*; no `m_smoke3`/`m_debug8`. Matrix rows present with 1.000 / 0.875.
**Why it matters for the goal.** Secondary aggregate can under-report M if someone reads only `summary.json`.
**How it arises.** Summary written before M EVREC (or not refreshed).
**Confidence.** High.
**How to verify or refute.** `jq '.[].variant' spec/stages/s05-robustness/checks/evrec/summary.json | grep m_`.
**Fix direction.** Rebuild summary from all `checks/evrec/*.json`.

### #7 `data/bench/m_val40.json` not materialized - NOTE
**What's wrong.** `sets/m_val40.json` exists and is byte-identical to `sets/val40.json`; all 40 IDs verified in full M with gold sessions. No `data/bench/m_val40.json`.
**Evidence.** Path missing; brief scope defers m_val40 *runs*; A14 asks for fixed ID lists (satisfied).
**Why it matters for the goal.** Ladder freeze for val40 IDs is done; a bench file is only needed when someone runs val40.
**How it arises.** Deferred work.
**Confidence.** High.
**How to verify or refute.** `test -f data/bench/m_val40.json`.
**Fix direction.** Generate when val40 runs are approved (same extract as smoke3/debug8).

### #8 S vs M `question_date` metadata drift - NOTE
**What's wrong.** For all 40 val40 IDs, `question` / `answer` / `question_type` match and gold sessions match, but `question_date` always differs; **9/40** differ on calendar day (including debug8 `26bdc477`: S `2023/06/06` vs M `2023/06/03`). Haystacks are ~10× larger on M (S∩M session IDs are mostly just the gold sessions, not the full S haystack)—expected for M as a scale setting.
**Evidence.** Streamed S/M comparison on val40; non-date field issues = 0.
**Why it matters for the goal.** Labels (answer + gold sessions) still align. Temporal methods that consume question_date may see S/M differences beyond haystack length; that is transfer reality, not a broken ladder.
**How it arises.** Published LongMemEval S vs M metadata, not an executor mutation.
**Confidence.** High.
**How to verify or refute.** Diff `question_date` for shared IDs between the two cleaned JSON files.
**Fix direction.** Document in the stability matrix notes; do not “fix” dates.

## What I could not check
- **Real M canary behavior** — artifact absent; risk that BM25-on-~480 sessions still looks fine under FakeLLM/EVREC but a real reader fails for length/context reasons. Check after canary.
- **Full 500-ID gold-session content equality S↔M** — verified all val40 (the brief stop set) and all debug8; not every non-val40 ID’s session bytes. Residual risk low given identical ID sets and val40 clean.
- **HTML diff / 5-sample self-review for M** — N/A for a non-mutation; no executor self-review file for M found. Risk: none for label mutation; ID/gold checked independently instead.
- **Cache hit rates on M vs clean for writer arches** — A72B is `B-STOREALL`; no write-cache claim in these runs (`cache_hits` all 0). Trajectory audit territory.
- **Whether working-tree dirty files alter committed semantics** — many uncommitted paths on the branch; audited on-disk artifacts and run manifests pinned to `git_sha` `7c027b3d…`.

## Ambiguities and questions
1. **Does “enter the bench” require A13 canary for M, or only the brief’s ID/gold stop?** Reading A: ID/gold+EVREC enough to *register* the ladder (this verdict). Reading B: no variant enters until FakeLLM+EVREC+canary. Executor/human should pick; I used A for BLOCKING and filed canary as MAJOR under B.
2. **Should native `_abs` EVREC use presence polarity?** Code and SC4 keep inverted `_abs` polarity; brief “non-abstention polarity” is aimed at deletion. If human wants presence-EVREC for abs on M reports, that is a SPEC clarification, not an M-data bug.

## Outside the inventory
- Handoff path `checks/evrec/m_*.json` is actually under `spec/stages/s05-robustness/checks/evrec/` (no repo-root `checks/evrec/`).
- `data/bench/m_val40.json` listed implicitly by ladder scope but absent (see #7).
- `checks/evrec/summary.json` and live `stability-matrix.md` disagree on whether M (and some locomo rows) are listed; matrix is more complete for M.
- `lock_clean_ids` incompatibility with M (#3) was not called out in the handoff prerequisites.
- Working tree has many other variant runs and dirty tracked files unrelated to this M scope; not re-audited here.

## What I checked and found clean
- Brief expected stop: M IDs ⊇ S val40 — pass (40/40; entire 500 ID sets equal).
- Gold session IDs ⊆ M haystack for all val40; gold session content S↔M identical; no non-date label field diffs.
- A14 ladder: `sets/m_*` byte-identical to S; smoke3 = first 3 of debug8; set(debug8) ⊆ set(val40); bench order matches sets.
- A1: `longmemeval_m_cleaned.json` sha matches `original-hashes.json` / after.
- FakeLLM M: n=3 and n=8, 0 errors, 0 real/http calls, status success; answers are the expected stub `"fake"`.
- Proxy EVREC M: n match, `accuracy` null, `source_tag=EVREC`, `real_calls=0`; metrics match `checks/evrec/m_*.json`.
- EVREC Δ vs clean = 0 on smoke3 and debug8; per-item judge/presence pattern identical to clean (including abs miss).
- Resolved run config: `setting: m`, `history_path` → M benches, set hashes match.
- Catalogue N/A or clean for this scope: no empty scored answers; no cross-arm denominator drop; no train/test leakage in M extract; no ablation parent confusion; metric–goal for *ladder validity* aligned; small-n NOTE only (debug8 not for robustness *claims*, per brief).

---

**TRUSTWORTHY WITH CAVEATS** — LongMemEval-M ladder ID reuse, gold presence, and EVREC-vs-clean are valid enough to enter the bench pending canary/reproducibility follow-ups.

Blocking: None.

Report path (executor should save verbatim): `spec/stages/s05-robustness/audits/2026-10-31-audit-experiment-results-longmemeval-m-r1.md`
