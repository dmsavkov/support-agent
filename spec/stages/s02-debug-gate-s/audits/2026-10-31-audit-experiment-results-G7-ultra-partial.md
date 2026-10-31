source: G7 ultra partial audit-experiment-results (bc-fca50b96-487c-5033-a160-320cc0aa8650)

# audit-experiment-results audit - s02-debug-gate-s - 2026-10-31

Snapshot: commit `15c72abaf818dbefff847ae8d63457106a5833f2`; auditor model = Composer; no G7 pins in `results/lme/gate_s02.json` (pins stop at A41). Gate: `results/lme/_gate/G7-20261031_021250.json` (sha256 prefix `ae78f12e1bb6c0f1`, `ok=false`). Ultra evidence set audited:

| Arch | Run id | Role | n | real_calls | git_sha (12) |
|---|---|---|---|---|---|
| A13 | `20261030_230249` | full debug8 | 8 | 148 | `220769c91c5e` |
| A14 | `20261031_000100` | full debug8 | 8 | 122 | `f25b9eaa2c49` |
| A24 | `20261030_234049` | full debug8 | 8 | 35 | `851c1e43ca06` |
| A15 | `20261031_021159` | canary only | 1 | 2 | `f25b9eaa2c49` |
| A16 | `20261031_021207` | canary only | 1 | 2 | `f25b9eaa2c49` |
| A20 | `20261031_021215` | canary only | 1 | 2 | `f25b9eaa2c49` |
| A24 | `20261031_021226` | canary (extra) | 1 | 3 | `f25b9eaa2c49` |

Key manifests: A13 `bf7b8865a9caa1a5`, A14 `98b712afc42c2f1c`, A24 full `763b88008d263c1e`, A15 `1bdeadd2d43f665e`, A16 `df31327e6a006647`, A20 `3b2ee997c851201f`. Budget: `cache/budget_day.json` day `2026-10-31` count **131** (under human post-UTC cap 200). `configs/base.yaml` reader/writer = `nvidia/nemotron-3-ultra-550b-a55b:free`.

Purpose: Can these results be trusted as evidence for the stage goal (attribution over accuracy)? | Decision it feeds: May we log this partial G7 ultra batch, and what must happen before pin / Keep / debug8-complete for A15/A16?

## Verdict

**TRUSTWORTHY WITH CAVEATS** — the landed ultra artifacts are real, model-pinned, and attributable enough to log as a **partial** G7 ultra batch (with honest caveats); they are **not** trustworthy as a G7 pin, Keep set, or debug8-complete group, and A15/A16 must not be treated as finished.

Ultra fulls A13/A14/A24 ran on the ultra free reader/writer with judge `poolside/laguna-s-2.1:free`, `setting=s`, `fallback_used=false`, non-empty writer stores, and `finish_reason=length` = 0. Writer units are visibly live in stores (`summary` / `factkey` / session+`#sum` tree). A15/A16/A20/A24 canaries are n=1 smoke on `3d86fd0a` only. Gate `G7-20261031_021250` is red for A13 parse_fail and A20≡A15. No val40. Older VL canaries/fulls exist under the same arch dirs and were not used as ultra evidence.

Blocking, in order of impact:
1. A13 writer parse_fail exceeds 10% — gate red; no G7 pin (#1)
2. A15/A16 (and A20) have ultra canary only — no debug8-complete / Keep / pin for those arches (#2)
3. A20 methods ≡ A15 — must not log as a distinct Keep (#3)

## Issues

### #1 A13 ultra full fails the G7 writer parse bar (19/132) — BLOCKING
**What's wrong.** A13 `20261030_230249` has `writer_parse_fail=19`, `writer_calls=132` → **14.4%** > brief/gate ≤10%. Gate issue text: `"A13: writer parse_fail/items bad calls=132 fail=19 items=387"`. Stores are still non-empty per question (29–52 items/qid), and `finish_reason=length` count is 0 in metrics and in all 132 `writer.jsonl` rows (`finish_reason=stop`). One fail text is length 7999 (near `writer.max_tokens=8000`) with `finish_reason=stop`; the other fails are shorter malformed JSON (`json.loads` → `Expecting ',' delimiter` at end-of-payload patterns like `...tourists."}`).

**Evidence.** `results/lme/A13/20261030_230249/metrics.json`: `writer_parse_fail=19`, `writer_truncated=0`, `accuracy=0.375`, `n=8`. `writer.jsonl`: `parse_ok` Counter True=113 / False=19; method all `summary`; cached all False (cold write). `results/lme/_gate/G7-20261031_021250.json`: `ok=false`. Per-qid fails concentrate on `6456829e` (6) and `a89d7624` (4). Store `*.store.jsonl` kinds are `summary` (e.g. `3d86fd0a.store.jsonl` item `s000` kind=`summary`).

**Why it matters for the goal.** Brief G7 expected values: “writer parse failures ≤ 10%”; must-have “Writer validity”. Attribution of A-SUMMARY is present, but the stage will not pin or Keep a writer arch that fails the parse invariant. Severity is BLOCKING for pin / group-complete; it does **not** by itself forbid a ledger row that says “A13 ultra full landed; parse bar failed; not Keep.”

**How it arises.** Batched summary writer (`summarize_sessions` / method `summary`) returns JSON that the parser rejects on 19/132 calls—mostly invalid/incomplete JSON under `finish_reason=stop`, not length-truncation accounting. Empty `n_items=0` on those fails; successful batches still fill the store, so the run is not an empty-store failure.

**Confidence.** High on the rate and gate impact; medium on the exact JSON breakage mode (unescaped quotes vs missing braces)—refutable by a repair/reparse pass.

**How to verify or refute.** `python -c` over `writer.jsonl` counting `parse_ok`; compare to `metrics.json`; confirm gate JSON. Refute if a recount shows fail/calls ≤0.1 or if metrics disagree with the file.

**Fix direction.** Before any A13 Keep/pin: fix summary JSON parsing/prompting and/or re-run A13 ultra debug8 cold until parse_fail/calls ≤0.1 with trunc=0; then re-gate G7.

### #2 A15 / A16 (and A20) ultra evidence is canary-only (n=1) — BLOCKING for pin/Keep/debug8-complete
**What's wrong.** Under the post-UTC ≤200 cap (spent 131), A15/A16/A20 only have ultra canaries `021159` / `021207` / `021215` with `n_questions=1`, `question_ids=['3d86fd0a']`, `real_calls=2`. There is **no** ultra debug8 full for these arches. Canaries are smoke, not n=8 method evidence.

**Evidence.** Manifests: `n_questions=1`; metrics `n=1`, accuracy 1.0 on the easy IE item; `writer_calls=19` with **all 19** `cached=True` for A15/A16/A20 (warm write reuse). Predictions single row each. Contrasts with A13/A14/A24 fulls (`n=8`).

**Why it matters for the goal.** Decision asks what must happen before pin/Keep/debug8-complete for A15/A16. Canary success on one qid cannot satisfy G7 expected values (facts non-empty **for every question**, answer-vector checks on debug8, accuracy vs A04 on n=8). Severity BLOCKING for those irreversible labels; NOTE only if the claim is “smoke looked alive.”

**How it arises.** Human spend cap left ~69 calls after A14 full + canaries—insufficient for A15/A16 fulls (~estimate 168 each cold). Executor correctly stopped at canaries.

**Confidence.** High.

**How to verify or refute.** `jq '.n_questions,.question_ids' results/lme/A15/20261031_021159/manifest.json` (and A16). Refute only if an ultra n=8 success run exists that this audit missed—none under `results/lme/A15/` / `A16/` with ultra `reader_model` and `n_questions=8`.

**Fix direction.** Before pin/Keep/debug8-complete for A15/A16: run cold (or honestly labeled warm) ultra **debug8 fulls** for A15 and A16; pass `check_gate` on the group with those pins; re-run this audit; only then pin. Do not promote canary ids.

### #3 A20 ≡ A15 in YAML and in ultra canary outputs — MAJOR (BLOCKING for distinct Keep)
**What's wrong.** `configs/archs/A20.yaml` methods are byte-identical to `A15.yaml` (both `unit: A-FACT`, `write: B-EXTRACT`, `batch_n: 3`, `k: 10`, `order: relevance`). Ultra canary A20 `021215` answer+retrieval are identical to A15 `021159` on `3d86fd0a`. Gate: `"A20: answer+retrieval identical to parent A15"`. Known from prior G7 canary audit; still open as pin debt.

**Evidence.** Python equality on YAML methods → True. Predictions: same answer `"You met Sophia at a coffee shop in the city."`; same retrieved id list/order. Gate JSON lists the issue. Parent field differs (`A20.parent=A15`, `A15.parent=A14`) but methods do not.

**Why it matters for the goal.** Logging A20 as a distinct “batched facts” Keep would repeat the historical false-positive pattern the auditor exists to stop. Severity MAJOR for partial log (must annotate); BLOCKING for any distinct Keep/pin of A20.

**How it arises.** Catalogue/YAML duplication: A20 prediction text claims “batched extract” but methods already match A15’s batched extract.

**Confidence.** High.

**How to verify or refute.** Diff the two YAML `methods:` blocks; `diff` prediction answer+id vectors. Refute if methods diverge or retrieval/answers differ on a real ablation.

**Fix direction.** SPEC/YAML change before any A20 Keep; until then log A20 only as “≡A15 / not distinct.” Optional: skip A20 fulls to save budget.

### #4 A24 ultra full is attributable tree, but write cache is warm and real_calls ≪ estimate — MAJOR
**What's wrong.** A24 `234049` is a real ultra debug8 success with C-TREE live: store has 55 `session` + 55 `summary` (`#sum`) items on `3d86fd0a`; retrieval includes `#sum` on 3/8 questions (`26bdc477`, `370a8ff4`, `f4f1d8a4_abs`). But `cache_hits.write=113`, `real_calls=35` vs `estimated_calls=168` → ratio **0.208**, outside the brief’s 0.5×–1.5× cold-cache band. `check_gate.py` does **not** currently enforce that band (so gate stayed silent on it). `writer_parse_fail=10/132≈7.6%` (under 10%), trunc=0. Accuracy 4/8. Extra canary `021226` matches the full on `3d86fd0a` answer+retrieval.

**Evidence.** Manifest cache_hits; metrics real/estimated; store kind Counter; predictions ids with `#sum`; writer.jsonl cached True=113 / False=19, model ultra on both.

**Why it matters for the goal.** Tree attribution holds (not a no-op). Cold-cost and “first run after cache bump” claims do not. Do not cite A24 as a cold-writer cost data point without the warm caveat.

**How it arises.** Prior ultra/incomplete A24 write traffic populated `cache/llm/s/v2/write/` under the A24 cache key; full run mostly replayed summaries.

**Confidence.** High on warm cache and tree liveness; high that gate omits the call-band check (read `check_gate.py` — no `real_calls`/`estimated` compare in `check_run`).

**How to verify or refute.** Recount cached rows in `writer.jsonl`; compare estimate ratio. Refute coldness if write hits are 0.

**Fix direction.** Log A24 Keep-candidate only with “warm write cache” note; optional cold re-pin after cache invalidation if cost accounting matters. Consider teaching gate the cold-cache call band.

### #5 Parent baselines for vector checks are VL-era pins, not ultra — MAJOR for parent deltas
**What's wrong.** Gate/parent comparisons for A13/A14 use pinned A11 `20261029_161017`, and A24 uses pinned A07 `20261029_160637`. Those parents’ manifests use `nvidia/nemotron-3.5-super-vl:free`, not ultra. Answer vectors differ (so gate parent-identity checks pass for A13/A14/A24), but accuracy deltas vs parent are **cross-model**, not pure method ablations. Closed-book A04 pin is also VL (`acc=0.125`); ultra fulls are ≥ A04+1/8 on raw judge labels (A13 3/8, A14 5/8, A24 4/8), but that bar is also cross-model.

**Evidence.** Parent manifest `reader_model` / `writer_model` = VL free. Ultra child manifests = ultra free. `avec` inequality True for A13/A11, A14/A11, A24/A07; retrieval also differs.

**Why it matters for the goal.** Attribution (“writer unit ran”) is still supported by stores and ≠-parent vectors. Ranking or “beats parent by k/8” claims are not like-for-like until parents are re-run on ultra (out of scope under the 200 cap / no val40).

**How it arises.** Model switch mid-stage after VL route failure; G1–G6 pins remain VL.

**Confidence.** High.

**How to verify or refute.** Diff parent vs child `reader_model` in manifests.

**Fix direction.** Ledger: attribute ultra writer units; mark parent comparisons as cross-model; do not use VL parent deltas as method effect sizes.

### #6 A15/A16 canary writers are 100% write-cache hits — NOTE (MAJOR if claimed as cold ultra extract)
**What's wrong.** A15/A16/A20 canary `writer.jsonl` rows are all `cached=True` (19/19). Unit assembly still differs: A15 store `kind=fact` with short fact texts; A16 store `kind=kv` with `with_date_in_key` behavior visible in `prompts.md` (chrono id order; session-blob values). A15 vs A16 answers identical on the canary qid; retrieval **same set**, different order (A16 sorted by session id — chrono). So smoke shows post-extract unit/order live, not a cold ultra extract burn.

**Evidence.** writer cached counters; prompts.md memory snippets differ (fact line vs User:/Assistant: blob); retrieval lists as above; `identical values` between A15/A16 stores = 0/556.

**Why it matters for the goal.** Fine for “canary OK / units wire up.” Invalid as evidence that A15/A16 cold writers are healthy under ultra at debug8 scale (see #2).

**Confidence.** High.

**How to verify or refute.** Check `cached` in canary `writer.jsonl`; compare store kinds.

**Fix direction.** On future A15/A16 fulls, prefer cold write (or report hit counts). Cache sharing of `batch_extract` across A-FACT / A-FACTKEY / A-KVTIME is expected.

### #7 A13 abstentions / retrieval misses on debug8 — NOTE
**What's wrong.** A13 acc 3/8 with 4 abstains (including correct ABS `f4f1d8a4_abs`). Non-ABS abstains on `3d86fd0a`, `a89d7624`, `6456829e`. Recall mean non-abs ≈0.40; several `recall_at_k=0`. Not 100% abstain on non-abs (gate OK). Do not read low accuracy as “summary method broken” without separating retrieval misses; also do not claim summary helps IE given this n.

**Evidence.** predictions.jsonl rows; metrics `n_abstained=4`, `recall_mean_non_abs≈0.405`.

**Why it matters.** Attribution ≠ quality win. Doubtful gold `370a8ff4` / `0a995998` remain noise per brief.

**Confidence.** High.

**Fix direction.** Log attribution; no ranking claim from n=8.

### #8 Heterogeneous dirty git_sha across ultra fulls — MINOR
**What's wrong.** A13/A14/A24 fulls have different `git_sha` and `git_dirty=true`. Canaries share A14’s sha. Reproduce from each run’s manifest + `config.yaml`, not from HEAD alone.

**Evidence.** Manifest fields cited in snapshot table.

**Confidence.** High.

**Fix direction.** Cite run sha in EXPERIMENTS rows.

## What I could not check
- Human agreement with the Laguna judge (no labeled sample in inventory) — residual judge-bias risk on 1/8 margins.
- Whether write-cache file bytes for A24 hits were produced only by ultra (manifest model_used says ultra; did not hash cache files).
- Full semantic quality of all 556 A16 kv values beyond sampling (unique values 55/556 ≈ one blob per session — consistent with `value_from_round=_session_blob`).
- Gate stdout table for `022548` duplicate (same issues as `021250`); treated as re-run of the same red gate.

## Ambiguities and questions
1. **Partial log vs pin.** Reading A: executor may write EXPERIMENTS rows for A13 (parse-fail caveat), A14 (clean ultra full), A24 (tree + warm-cache caveat), plus Canary OK for A15/A16/A20 — **without** updating `gate_s02.json`. Reading B: wait until gate green before any G7 ledger rows. Decision implied by handoff (“may we log this partial batch”) favors A with caveats; human/executor should confirm.
2. **A13 Keep after parse fix.** Re-run only A13 vs also refresh children that depended on narrative order — executor choice; budget-wise A13-only is enough for its own pin once gate allows.
3. **A20 fulls.** Skip vs run-for-gate-completeness-only — prior human note said run for completeness but do not Keep; still true.

## Outside the inventory
- Aborted/incomplete dirs **without** success manifests (not ultra evidence): e.g. A13 `20261030_224413`, A14 `233621`/`233716`/`234046`, A15/A16/A20 `20261030_234047`/`234048` (config/items only).
- Older **VL** canaries/fulls under the same arch folders (e.g. A15 `20261029_*`, `20261030_133818`, `134246`) — ignored as ultra evidence per handoff.
- Second gate file `G7-20261031_022548.json` with the same `ok=false` payload as `021250`.
- A24 ultra canary `20261031_021226` (present; consistent with full on canary qid).
- `check_gate.py` does not implement orchestration invariant 7 (real_calls band / cold `cache_hits.write==0`).

## What I checked and found clean
- `configs/base.yaml` reader/writer pinned to ultra free; judge Laguna free; writer `max_tokens=8000`.
- All audited ultra runs: `status=success`, `mode=real`, `setting=s`, row `reader_model`/`judge_model` match base, `fallback_used=false`.
- Row counts = metrics.n; n_correct recomputed from predictions matches metrics for A13/A14/A24/A15.
- No `finish_reason=length` on audited ultra writer.jsonl rows; A14 parse_fail=0; A24 parse_fail under 10%.
- No empty `retrieved_item_ids`; no leading positional `s000` fallback pattern on these ultra fulls.
- PROXY `dense=hash256` labeled on all audited ultra manifests (C-HYBRID / C-TREE).
- A14 factkey stores live (`kind=factkey`, `#rN` retrieval); A15 fact vs A16 kv+chrono live on canary prompts/stores.
- A20 YAML≡A15 confirmed (known).
- A04 answer vector not matched by A13/A14/A24.
- Budget day count 131 ≤ 200; no val40 artifacts involved.
- Raw artifacts read before `fix_plan.md` conclusions; fix_plan’s landed-run list matches disk for the ultra set.

---

**Decision answer (for the executor):**  
**Yes — log this as a partial G7 ultra batch** (A13 full with parse-bar failure; A14 full Keep-candidate on attribution; A24 full tree with warm-write caveat; A15/A16/A20 Canary OK smoke only; A20 not distinct). **No pin, no group Keep, no debug8-complete.**  

**Before pin / Keep / debug8-complete for A15/A16:** (1) ultra debug8 fulls n=8 for A15 and A16; (2) A13 re-run or parse fix to ≤10% fail with trunc=0; (3) A20 disposition (YAML/SPEC or explicit ≡A15 non-Keep); (4) `check_gate` green on pinned ultra runs; (5) fresh experiment audit (+ trajectory) on the completed set.

TRUSTWORTHY WITH CAVEATS  
Blocking: #1 A13 parse_fail gate red; #2 A15/A16 canary-only (no debug8-complete); #3 A20≡A15 (no distinct Keep)  
Report path: `spec/stages/s02-debug-gate-s/audits/2026-10-31-audit-experiment-results-G7-ultra-partial.md`
