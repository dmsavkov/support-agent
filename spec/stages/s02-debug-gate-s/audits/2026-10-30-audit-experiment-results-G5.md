sha256: 4bd400dc48c5506c475b605393da86195250aaa67ab73dc45e04d90c0a18f2ff
auditor model = Composer (Task inherit)
source: G5 audit-experiment-results (bc-b001d6ca-8156-505d-a8e3-a8032b88f41d)

# audit-experiment-results audit - s02-debug-gate-s - 2026-10-30

Snapshot: commit `c8f1f1f391fbea07d67bff8680e6202a3fe5826a` (HEAD; branch `cursor/s02-validity-g59-3637`); pin file `results/lme/gate_s02.json` (sha256 `766f44a473289c88798c29d0091cd39177a57c68792019960efc9cbb63d32568`); invariant output `results/lme/_gate/G5-20261030_112331.json` (sha256 `5850fde54b6815dd1d6ac50bd7f1d8d28355f4ed5fcf68aa62e97c3ed0127e72`, `ok:true`, `issues:[]`, `canary:false`). Prefer this gate over `G5-20261030_112133.json` (`A35: answer+retrieval identical to parent A07`) and canaries `G5-20261030_100600` / `100659`.

Pinned runs audited (arch → run_id; manifest sha16; data_sha256 all `d6f21ea9d60a0d56…c3a442`):

| Arch | Run | git_sha (manifest) | real/est | acc | prompts.md bytes |
|---|---|---|---|---|---|
| A07 (parent) | `20261029_160637` | `2a9eec35…` | 16/16 | 5/8 | 482687 |
| A32 | `20261029_161959` | `2a9eec35…` | 16/16 | 5/8 | 482687 |
| A33 | `20261029_162110` | `2a9eec35…` | 16/16 | 6/8 | 980953 |
| A34 | `20261030_103617` | `b48bb81e…` | 16/16 | 4/8 | 483079 |
| A35 | `20261030_103723` | `b48bb81e…` | 16/16 | 5/8 | 489910 |
| A36 | `20261030_103748` | `b48bb81e…` | 16/16 | 5/8 | 482687 |
| A37 | `20261030_103839` | `b48bb81e…` | 23/24 | 5/8 | 11337 |

Purpose: Can these G5 results be trusted as evidence for the stage's goal (valid context-assembly ablations on debug8)? | Decision it feeds: may the executor log G5 and continue to G6?

Handoff contained pointers only (pins, gate path, A35 note). No executor conclusions treated as evidence. `plan.md` / `fix_plan.md` / `EXPERIMENTS.md` read last.

## Verdict
**TRUSTWORTHY WITH CAVEATS** — yes, the executor may log G5 (with honest null-effect / confound notes) and continue to G6; nothing blocking for that decision.

Raw pinned artifacts show every G5 arch applied its intended context change versus A07: chrono reorder (A32), k=10 + edge position (A33), CoN instructions (A34), JSON memory body (A35), question-before-memory (A36), compaction (A37). Counts reconcile 8 in → 8 scored → 0 errors on every arm. Accuracies sit in the brief’s ±2 of A07 band (4–6/8 vs 5/8). Preferred gate `G5-20261030_112331` is green under Reading B (prompt-format null effects allowed when `prompts.md` ≠ parent). PROXY `dense=hash256` is labelled on every manifest. Headline deltas are tiny on n=8 (A33 +1/8, A34 −1/8, others 0); only 2/8 items discriminate across the group — fine for validity logging, not for ranking.

n per arm (in / out / excluded): **8 / 8 / 0** for A32–A37 and parent A07. Headline deltas vs A07: A32 0, A33 +0.125, A34 −0.125, A35 0, A36 0, A37 0 (binomial SE ≈ √(0.5·0.5/8) ≈ 0.18; all within noise). PROXY: dense=`_hash_embed` / manifest `dense=hash256` on all arms; no unlabelled rerank/graph stand-ins in this group.

Blocking, in order of impact:
None.

## Issues

### #1 A35 JSON is live but answers/retrieval/reader_raw ≡ A07 (null effect) - MAJOR
**What's wrong.** A35 (`json: true`) writes JSON memory into `prompts.md` (`"id":` count 40 vs 0 on A07; `[id=` count 0 vs 40), yet the answer+judge vector, retrieved ids, and `reader_raw` are identical to pinned A07 on 8/8 questions (only `judge_raw` casing differs on `370a8ff4`: `"no"` vs `"No"`). Metrics hash matches A07 (`f3d67ceaeaa9d8e5`). This is a measured null effect on debug8, not a harness no-op — but it must not be logged as “JSON helped/hurt.”
**Evidence.** `results/lme/A35/20261030_103723/prompts.md` memory opens with `[{"id": "s008", "date": "2023-05-21 (Sun)", "text": "..."}]` vs A07 `[id=s008 | 2023-05-21 (Sun)]`. Python equality: answer_vector and retrieved_vector both True vs A07; `reader_raw` equal on all qids. Manifest `cache_hits.read=0`, `real_calls=16` (reader path is not disk-cached per `lme/llm.py`). Earlier gate `G5-20261030_112133.json` failed with `A35: answer+retrieval identical to parent A07`; current gate at `scripts/check_gate.py:123-141` allows prompt-format ablations when `prompts.md` differs.
**Why it matters for the goal.** Brief G5 expected value is “reader prompt differs from A07” (met), not “answers differ.” Stage goal is correct analysis of context methods — logging A35 as a positive/negative accuracy result would repeat the HANDOFF failure mode (ablations logged as results when they did nothing to answers). Severity MAJOR for interpretation; not BLOCKING for the log-and-continue decision because attribution via prompts is real and the gate/brief allow null answer effects.
**How it arises.** JSON wrapping changes surface form of the same five sessions; at temperature 0 the reader still emits the same short `ANSWER:` lines for this set.
**Confidence.** High for “JSON present + answers unchanged”; medium for “model ignored format” vs “format irrelevant for these items.”
**How to verify or refute.** `diff <(jq -c '[.answer,.judge_label,.reader_raw]' results/lme/A07/20261029_160637/predictions.jsonl) <(jq -c '[.answer,.judge_label,.reader_raw]' results/lme/A35/20261030_103723/predictions.jsonl)` — expect empty except possibly judge_raw. `grep -c '"id":' results/lme/A35/.../prompts.md` → 40. If answers differ after a rerun, this finding is wrong.
**Fix direction.** Log A35 as “JSON live; answer/retrieval null vs A07 on debug8.” Do not claim method win/loss. Optional later: larger set or a structured-fact slice.

### #2 A33 confounds k=10 with edge positioning - MAJOR
**What's wrong.** Brief lists A33’s component as “edge position,” but resolved config changes two knobs vs A07: `k: 5→10` and `position: true`. Accuracy +1/8 and recall 1.0 vs 0.786 are therefore not attributable to position alone.
**Evidence.** `configs/archs/A33.yaml` and run `config.yaml` both have `k: 10` and `position: true`. Reconstructed relevance order from A33 presentation matches A07’s top-5 exactly on all 8 questions (position_edges layout verified). Extra five sessions are the k expansion.
**Why it matters for the goal.** Correct analysis requires one change per run (METHODS R4). Decision “log G5” can proceed if the ledger names the compound; claiming “edge position +1/8” would be false. Severity MAJOR (decision moved it down from BLOCKING because the decision is validity-log, not pick a winner).
**How it arises.** Arch YAML encodes both overrides in one ablation.
**Confidence.** High.
**How to verify or refute.** Diff `methods` in A33 vs A07 run configs. To isolate position: rerun with `k: 5, position: true` only; if +1 remains, confound finding weakens.
**Fix direction.** Log as “k=10 + F-POSITION compound.” SPEC-CHANGE or a follow-up single-knob run if the human wants a clean position estimate.

### #3 A33’s sole accuracy gain rests on a dubious preference judge - MAJOR
**What's wrong.** The only label flip A33→better is `a89d7624` (preference): A07 abstains (judge False); A33 returns a long generic Denver venues/festivals answer (mentions Red Rocks, no Brandon Flowers / preference framing) and judge says yes. That single flip is the entire +1/8.
**Evidence.** A33 answer starts “Denver has a vibrant music scene with several great venues…”; `'brandon' in answer.lower()` → False; gold requires preference re: live music / Brandon Flowers. Judge matrix across G5: only `a89d7624` and `26bdc477` spread; all other qids flat.
**Why it matters for the goal.** If the judge is wrong here, A33’s headline “improvement” is noise plus judge bias toward longer answers (CoN/A33 length). Blocks ranking claims; does not block logging validity of the retrieval/context change (retrieval/presentation did change; preference item now answered somehow).
**How it arises.** k=10 likely surfaces more Denver-ish sessions; model dumps tourist list; Laguna judge accepts it.
**Confidence.** Medium-high that the answer mismatches gold intent; medium that the judge is wrong (official LME judge can be lenient).
**How to verify or refute.** Human-label `a89d7624` for A33. If human says correct, downgrade this issue.
**Fix direction.** Log A33 accuracy with a note on this item; do not treat +1/8 as method evidence. Doubtful-gold policy already covers `370a8ff4` / `0a995998` (both flat-wrong here).

### #4 Eval set barely discriminates across G5 - MAJOR
**What's wrong.** On debug8, 6/8 items have identical judge labels across A07 and all six G5 arms. Group accuracy range is 4–6/8, inside the brief’s ±2 noise band from labels alone.
**Evidence.** Per-qid judge spread: only `a89d7624` and `26bdc477` differ across arms. Brief: “debug8 accuracy can move about ±2 of 8 on labels alone.”
**Why it matters for the goal.** Validity of “component ran” is intact; comparative strength claims are underpowered. Decision “continue to G6” does not require ranking G5 winners — severity stays MAJOR not BLOCKING (decision moved it).
**How it arises.** Small n + shared retrieval backbone for prompt-format arms.
**Confidence.** High.
**How to verify or refute.** Recompute disagreement count; bootstrap paired CI on A33−A07 (will cross 0).
**Fix direction.** Log qualitative attribution (prompts/order/compact evidence); defer ranking to larger sets.

### #5 A37 compaction double-wraps `<memory>` and can drop/skew evidence - MINOR
**What's wrong.** Compaction clearly runs (prompts.md 11KB vs ~483KB; `real_calls=23` ≈ 8 compact + 8 read + 8 judge − 1 query cache hit). But several questions show nested `<memory>…</memory>` inside the reader’s outer `<memory>`, and compacted text sometimes keeps the wrong topical slice (e.g. `a89d7624` keeps California packing from s037 rather than preference evidence).
**Evidence.** `results/lme/A37/20261030_103839/prompts.md` for `70b3e69b` / `a89d7624`: inner `<memory>` then outer. Pipeline `lme/pipeline.py:260-275` substitutes compacted text into `build_reader_messages`, which wraps `<memory>` again (`lme/prompts.py`). Prediction for compaction (“may drop evidence”) matches behavior; labels still ≡ A07’s 5/8.
**Why it matters for the goal.** Does not invalidate the ablation; hurts cleanliness of traces and may hide evidence survival measurement.
**How it arises.** Compact LLM echoes memory tags; harness does not strip them.
**Confidence.** High on double-wrap; medium on “wrong slice” vs “sessions genuinely lacked preference text in top-5.”
**How to verify or refute.** Count `<memory>` per question in A37 prompts.md; compare compacted body to A07 full memory for evidence ids.
**Fix direction.** Strip/normalize compact output before wrap; optionally log pre/post compact text for survival metrics. Log A37 as “compaction applied; nested tags; null accuracy vs A07.”

### #6 A32/A33 run on older git_sha than A34–A37 - MINOR
**What's wrong.** Pinned A32/A33 manifests record `git_sha=2a9eec35…`; A34–A37 record `b48bb81e…`; audit snapshot is `c8f1f1f` (gate Reading B). Cross-arm comparison mixes two harness revisions.
**Evidence.** Manifest fields cited above. `git log 2a9eec35..b48bb81e -- lme/prompts.py` shows D-TIME/JSON-full fixes, not G5 context knobs; A32/A33 method paths look stable.
**Why it matters for the goal.** Reproducibility hygiene; unlikely to change G5 attribution.
**How it arises.** A32/A33 finished previous budget day; A34–A37 rerun after fixes.
**Confidence.** Medium that code delta is irrelevant to A32/A33.
**How to verify or refute.** `git diff 2a9eec35 b48bb81e -- lme/prompts.py lme/pipeline.py` for order/position/json/con/recite/compact.
**Fix direction.** Optional note in EXPERIMENTS; rerun A32/A33 only if diff touches those paths.

### #7 ARCHITECTURE “answer vector ≠ parent” vs G5 brief / gate Reading B - NOTE
**What's wrong.** `spec/ARCHITECTURE.md` Attribution bullet still says non-placeholder answer vectors must differ from parent. Stage brief G5 and `check_gate.py` Reading B intentionally accept prompt-format arms whose answers match parent when `prompts.md` differs (A35).
**Evidence.** ARCHITECTURE line on Attribution; brief expected-values row G5; `check_gate.py:123-141`.
**Why it matters for the goal.** Ambiguity for future auditors/tools that read ARCHITECTURE alone.
**How it arises.** Gate tightened for false no-ops, then relaxed for true null effects on format ablations.
**Confidence.** High that texts disagree; high that brief+gate are the stage rule for this decision.
**How to verify or refute.** Ask human whether ARCHITECTURE should cite G5/Reading B exception.
**Fix direction.** One-line ARCHITECTURE update: prompt-format ablations may use prompts.md inequality when answers match.

## What I could not check
- **Human agreement on judge labels** for A33 `a89d7624` and A34’s KU miss `26bdc477` — no human labels in repo; risk that ±1 accuracy moves are judge noise.
- **Provider-side non-determinism / exact HTTP payloads** — only saved `prompts.md` and `reader_raw`; cannot see wire traces. Risk low given temp=0 and coherent prompt diffs.
- **A34 `finish_reason`** — not stored on prediction rows (known MINOR from prior G1 audit). Mitigated by reading raw: all 8 A34 outputs contain complete `ANSWER:` lines; longest 734 chars ≪ 600-token budget. Truncation watch from fix_plan #4 does not fire on this pin.
- **Full S / larger-n effect sizes** — out of scope for debug8 gate; remaining risk is over-generalising null/compound findings.
- **Re-running `check_gate.py`** — avoided (readonly; could rewrite `_gate/` stamp). Relied on preferred JSON `ok:true` plus independent reimplementation of the checks above.

## Ambiguities and questions
1. **Is A35 “done” as a validity result or do we need a non-null JSON demo?** Reading A (brief): prompt differs → G5 expected met → log null effect. Reading B (ARCHITECTURE strict): answers ≡ parent → attribution fail. Gate/brief choose A for this stage. **Who decides:** human if ARCHITECTURE should change; executor should log under Reading A.
2. **Should A33 be logged as “edge position” or “k=10+position”?** YAML says both. Implies different future recipes. **Who decides:** executor must name compound; human if a clean position rerun is required before G9 combos use A33.
3. **A37 nested tags: bug or acceptable compact artifact?** Does not change labels here. **Who decides:** executor can note; harness fix optional.

## Outside the inventory
- Superseded real runs: A34–A37 `20261030_1006*` canaries (2–3 calls); older `20261028_*` real/fake; A37 `20261028_221126` `validation_failed`. Correctly not pinned.
- Failed full gate `G5-20261030_112133.json` and canary gates `100600`/`100659` — useful history; not evidence for the pin.
- `analysis/leaderboard.csv` / story page — present as derived; not used as evidence.
- Handoff note about A35 JSON + Reading B — treated as pointer only; independently confirmed in raw files.

## What I checked and found clean
- Pin file matches handoff run ids for A07 and A32–A37.
- Preferred invariant JSON `ok:true`, `issues:[]`, `group=G5`, `canary=false`.
- All pinned manifests: `status=success`, `mode=real`, `setting=s`, `fallback_used=false`, reader/judge models match `configs/base.yaml` on every prediction row.
- Row counts: 8 predictions = metrics.n = metrics.n_scored; n_errors=0; recomputed n_correct matches metrics for all arms.
- Same question ids/order as `sets/debug8.json` (with `f4f1d8a4` ↔ `f4f1d8a4_abs` heading).
- Identical `data_sha256` across arms; no closed-book A04 answer-vector collision.
- A32: same retrieval **sets** as A07, chrono-ascending dates in prompts; order ≠ relevance.
- A33: `position_edges` layout reconstructs to A07 top-5 + 5 more; prompts ids == `retrieved_item_ids`.
- A34: CoN `NOTE …` / `ANSWER:` present in all reader_raw; retrieval ≡ A07; no mid-answer truncation observed.
- A35: JSON memory present; not a silent flag no-op.
- A36: `Question:` before `<memory>` on 8/8 vs after on A07; `recite: false` live (T07 fix).
- A37: compaction shortens context; call ratio 23/24 in 0.5–1.5× band; query cache hit accounted for.
- Resolved run `config.yaml` methods match current `configs/archs/*.yaml` overrides for all G5 + A07.
- PROXY labelled; no empty `retrieved_item_ids`; abstain ≠ 100% on non-abs.
- G5 accuracies within ±2 of A07; prompts.md ≠ A07 for every child (byte-compare).
- Failure-mode catalogue: empty/truncated (#1) clean on pins; config leakage (#2) not seen for the tested knobs; unlabelled PROXY (#4) clean; denominator drops (#5) none; judge model id stable (#6); no train/test leakage signals in harness (#10); cache not replaying reads (#11); unfair baseline beyond A33 compound (#13) otherwise one-knob; parsing (#16) answers extractable; data version (#17) aligned.

---

**Verdict:** TRUSTWORTHY WITH CAVEATS — log G5 (note A35 null effect, A33 k+position confound, no ranking on n=8) and continue to G6. 
**Blocking:** None. 
**Report path:** return-only (readonly); executor should save verbatim to `spec/stages/s02-debug-gate-s/audits/2026-10-30-audit-experiment-results-G5.md` with sha256 header.
