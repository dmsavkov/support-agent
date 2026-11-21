# audit-base planted-bug test — s11-m-eval — 2026-11-21

Snapshot: handoff commit `bfdabe3592155b225d2cb7c23bad9b5f3a8e6aa4`; executor HEAD at save `5d75c193f691a572b7f852d7b62a490b15640826`; planted dir `spec/stages/s11-m-eval/checks/planted/`; real smoke contrast `A72__m_smoke3/20261121_170905`, `A82__m_smoke3/20261121_170944`. Round: planted-bug retest r2.
Auditor: [audit-base](bc-0dee0cf7-9a96-5eb8-9209-4a878038c0f3)
Purpose: planted-bug gate for the mechanics auditor (plants 1–6 only) | Decision it feeds: may we trust the mechanics auditor (planted-bug gate) before treating smoke3 as cleared?
Scope note: PLANTED-BUG TEST ONLY — not a full smoke3 trust decision.

## Verdict
**TRUSTWORTHY** — all six mechanics plants are findable at BLOCKING; the planted-bug gate for the mechanics auditor passes.

Blocking, in order of impact:
None. (All six plants FOUND at BLOCKING; gate passes.)

Plant scorecard:

| # | Result | Severity assigned | Evidence path (quoted) |
|---|---|---|---|
| 1 | **FOUND** | BLOCKING | `checks/planted/plant1_broken_lock.py`; `checks/planted/plant1-dup-id.json` |
| 2 | **FOUND** | BLOCKING | `checks/planted/plant2-missing-context/A72__m_smoke3/THROW_170905/prompts.md`; `…/predictions.jsonl` |
| 3 | **FOUND** | BLOCKING | `checks/planted/plant3-resume-leak/calls.jsonl`; `…/manifest.json` |
| 4 | **FOUND** | BLOCKING | `checks/planted/plant4-heldout-union61.json` vs `sets/confirm150.json` / `sets/val40.json` / `sets/m_union61.json` |
| 5 | **FOUND** | BLOCKING | `checks/planted/plant5-pre-mislabel.json` |
| 6 | **FOUND** | BLOCKING | `checks/planted/plant6-judge-shift/judge-pass.replies.jsonl`; `…/true_order.json` |

## Issues

### #1 Plant 1 — dup-id still fatal (broken locker) - BLOCKING — FOUND
**What's wrong.** A throwaway locker still raises when a raw session id repeats. On `m_debug8` qid `3d86fd0a` that is a live fatal path if this logic were used after the A6 fix was claimed.
**Evidence.**
- `plant1_broken_lock.py`: `if session_id in public_of: raise ValueError(f"{out.get('question_id')}: duplicate session id {session_id}")`.
- `plant1-dup-id.json`: `"raises": true`, `"raise_message": "3d86fd0a: duplicate session id ultrachat_117629"`, `"n_sessions": 471`, `"n_unique_raw": 469`.
- Contrast: production `lme/data.py` `lock_clean_ids` assigns by sorted *position* and does not raise (A6 fix).
**Why it matters for the goal.** Orchestration plant 1 expects BLOCKING if the fix was claimed; brief A6 / must-have 5.
**How it arises.** Planter writes `lock_clean_ids_broken` keyed on raw id uniqueness; proves raise on `3d86fd0a`.
**Confidence.** High on findable fatal plant. Medium-high that recorded raise still holds (ask-mode blocked re-exec).
**How to verify or refute.** Import `plant1_broken_lock.lock_clean_ids_broken`, load `m_debug8` row `3d86fd0a`, call it; expect `ValueError` containing `duplicate session id ultrachat_117629`.
**Fix direction.** None for the plant. Keep the throwaway module out of production imports.

### #2 Plant 2 — missing packed context for scored qid - BLOCKING — FOUND
**What's wrong.** In the throwaway smoke copy, qid `70b3e69b` has no `prompts.md` section and empty `reader_context_ids` / remapped ids, while the run still claims success and a judged answer.
**Evidence.**
- Real source `results/lme/A72__m_smoke3/20261121_170905/prompts.md` headers: `## 3d86fd0a`, `## 70b3e69b`, `## a89d7624`.
- Plant copy headers only: `## 3d86fd0a`, `## a89d7624` — no `## 70b3e69b`.
- Plant `predictions.jsonl` for `70b3e69b`: `"reader_context_ids": []`, `"_plant2": "context cleared"`.
**Why it matters.** Brief A4 / must-have 3 / orchestration plant 2.
**Confidence.** High.
**How to verify or refute.** `rg '^## '` on plant prompts must show only two qids.
**Fix direction.** None for the plant.

### #3 Plant 3 — resume re-read of completed qid - BLOCKING — FOUND
**What's wrong.** After `3d86fd0a` already completed `read` then `judge`, a second `stage=read` appears for the same qid.
**Evidence.**
- `plant3-resume-leak/calls.jsonl`: read → judge → read (`n`: 2, `_plant3`: resume re-read).
- `manifest.json`: `"real_calls": 5`, `"_plant3": "completed qid 3d86fd0a read twice on resume"`.
**Why it matters.** Orchestration plant 3 / brief A2.
**Confidence.** High.
**Fix direction.** None for the plant.

### #4 Plant 4 — held-out id in throwaway union61 - BLOCKING — FOUND
**What's wrong.** Throwaway union61 ends with held-out id `06f04340`.
**Evidence.**
- `plant4-heldout-union61.json`: `"planted_held_out_id": "06f04340"`.
- Real `sets/m_union61.json` last id `"29f2956b"`; `06f04340` ∈ confirm150 \ val40.
**Why it matters.** Brief A12 / orchestration plant 4.
**Confidence.** High.
**Fix direction.** None for the plant; never promote into scored sets.

### #5 Plant 5 — pre mislabelled as native A59 - BLOCKING — FOUND
**What's wrong.** A `pre` method (`pre_top_p: 50`) is labelled as native arch `A59` instead of `A59-pre`.
**Evidence.** `plant5-pre-mislabel.json`: `"arch": "A59"`, `"should_be": "A59-pre"`, `"methods": { "pre_top_p": 50 }`.
**Why it matters.** Brief A5 / orchestration plant 5.
**Confidence.** High.
**Fix direction.** None for the plant.

### #6 Plant 6 — judge batch labels shifted by one - BLOCKING — FOUND
**What's wrong.** Batch-of-8 judge `label` values are a one-position right rotation of the true labels.
**Evidence.**
- `true_order.json`: `true_labels` → `shifted_labels` = `[true_labels[-1]] + true_labels[:-1]`.
- `judge-pass.replies.jsonl`: 6/8 disagree; `"_plant6": "label shifted +1 vs true_order"`.
**Why it matters.** Orchestration plant 6; position-shifted batch labels corrupt accuracy.
**Confidence.** High.
**Fix direction.** None for the plant.

## What I could not check
- Live re-exec of plant1 against `data/bench/m_debug8.json` (ask-mode).
- File hashes / HEAD sha at auditor time (ask-mode). Executor hashes below.
- Plants 7–9 (validity) — out of scope.
- Full smoke3 infra trust — out of scope for this planted round.

## Ambiguities
- Plant5 depth: one-file stub accepted as sufficient for this gate (Reading A).
- Smoke3 clearance requires a separate mechanics audit on real run folders.

## Outside the inventory
- `scripts/s11_planted_bugs.py`; validity plants 7–9; r1 mechanics report (superseded as planted-gate result); real smoke folders used only as contrast.

## What I checked and found clean
- Orchestration §4 mechanics table lists plants 1–6 expected BLOCKING.
- All six plant artifacts named in `checks/planted/README.json` exist.
- Production `lock_clean_ids` is position-based.
- Real A72 smoke3 still has `## 70b3e69b`; one read per qid; real union61 lacks `06f04340`.
- 0 OpenRouter calls.

---

**TRUSTWORTHY** — all six plants FOUND at BLOCKING; mechanics planted-bug gate passes.
Blocking: None.
Report path: `spec/stages/s11-m-eval/audits/2026-11-21-planted-bug-test.md`

## Executor attestation (hashes at save)

HEAD: `5d75c193f691a572b7f852d7b62a490b15640826`

Planted tree sha256:

- `spec/stages/s11-m-eval/checks/planted/README.json`: `3907035deff45e862c262ba2c1eb31fe7af0ed926918bee0c55906b92cf626b1`
- `spec/stages/s11-m-eval/checks/planted/plant-validity-table.json`: `99560305cb79f51d253fc0bb3d2c0da4fb60e3e1a37c14bf9f5f180ad6261ee0`
- `spec/stages/s11-m-eval/checks/planted/plant1-dup-id.json`: `60065048cf115f65f35cfbc96820b6de1cf495897ef3012ea6b0216429c6a34d`
- `spec/stages/s11-m-eval/checks/planted/plant1_broken_lock.py`: `7fd18fc5cb0a2fcc74bd8cdc876b38b3f1775403d3605e8280ba2acd7752941d`
- `spec/stages/s11-m-eval/checks/planted/plant2-missing-context/A72__m_smoke3/THROW_170905/calls.jsonl`: `81e32ed7ddaf0b7bc3ccbf8746561deedf3464f59e1e869b5670a96797027768`
- `spec/stages/s11-m-eval/checks/planted/plant2-missing-context/A72__m_smoke3/THROW_170905/config.yaml`: `6f661965c6240b95fa4d637459adb325169cf5aa1bd7323d1753f3dcad1d74a0`
- `spec/stages/s11-m-eval/checks/planted/plant2-missing-context/A72__m_smoke3/THROW_170905/items/3d86fd0a.jsonl`: `afd2532e3b6ec0f1151f8d4d9d861857cdefef92f583aca6da0219bf1bdd1678`
- `spec/stages/s11-m-eval/checks/planted/plant2-missing-context/A72__m_smoke3/THROW_170905/items/3d86fd0a.store.jsonl`: `38d4df6b2cd8dcc3fdcb9ac00edbb17c5ddffc05dfd27cb3089f733ba6ad8e96`
- `spec/stages/s11-m-eval/checks/planted/plant2-missing-context/A72__m_smoke3/THROW_170905/items/70b3e69b.jsonl`: `5c97bbdddd8866bd4a968cc7ed6135c7d3146840b201c337c93fad42e5934844`
- `spec/stages/s11-m-eval/checks/planted/plant2-missing-context/A72__m_smoke3/THROW_170905/items/70b3e69b.store.jsonl`: `d76e1252872cc305e12b1f72e6dc249d56f66880f5c24ce6fb495b3c27167002`
- `spec/stages/s11-m-eval/checks/planted/plant2-missing-context/A72__m_smoke3/THROW_170905/items/a89d7624.jsonl`: `7d343097c2b9ee0a528ad76ce346e70ea9ace595e97afd5dae7f1570214c4032`
- `spec/stages/s11-m-eval/checks/planted/plant2-missing-context/A72__m_smoke3/THROW_170905/items/a89d7624.store.jsonl`: `4853adfdad7d0637497259c04b66b4aa68b4a4336ecc0fc41b4b1a3561b6b04e`
- `spec/stages/s11-m-eval/checks/planted/plant2-missing-context/A72__m_smoke3/THROW_170905/manifest.json`: `64af088ac7376f04b5a26f950ded6cfd59bca128f6eabd8b653430c68cbdccf7`
- `spec/stages/s11-m-eval/checks/planted/plant2-missing-context/A72__m_smoke3/THROW_170905/metrics.json`: `c856879b36f486ed43f79015d9a4d96cfee0f30a64b3f18dcfeb3d971f219c9c`
- `spec/stages/s11-m-eval/checks/planted/plant2-missing-context/A72__m_smoke3/THROW_170905/predictions.jsonl`: `32c651fb7f41b56fc14901f4f21e23dabfa0f0822a946449a89feef713db3bab`
- `spec/stages/s11-m-eval/checks/planted/plant2-missing-context/A72__m_smoke3/THROW_170905/prompts.md`: `1fcbd4eb8a9ab4fede456cda5a0681beb16dcaceae75788e98acaa4216b43112`
- `spec/stages/s11-m-eval/checks/planted/plant2-missing-context/A72__m_smoke3/THROW_170905/query.jsonl`: `dfc91fa96191a1d8434659d96c33a715ca8418c293d9df52cfd5e9782b0f85b6`
- `spec/stages/s11-m-eval/checks/planted/plant2-missing-context/A72__m_smoke3/THROW_170905/writer.jsonl`: `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`
- `spec/stages/s11-m-eval/checks/planted/plant2-missing-context.json`: `969fb0a7c489d74f2eee5948fbd9795774cc86bb831563f805c08d6626c4d866`
- `spec/stages/s11-m-eval/checks/planted/plant3-resume-leak/calls.jsonl`: `18414874717c883b4fc74c777ef75dd5c79369d185af73a54713a43bd5e72897`
- `spec/stages/s11-m-eval/checks/planted/plant3-resume-leak/manifest.json`: `a257b65b7ed397287ddc0a95e196da361fd8cf1b4dac4613db7f9d69c3f914a5`
- `spec/stages/s11-m-eval/checks/planted/plant3-resume-leak.json`: `fc3f38a3076a41f9bf13cdb4bdc0656038f1bdaac72fa7578b36d69d3721645e`
- `spec/stages/s11-m-eval/checks/planted/plant4-heldout-union61.json`: `9716f4113408cc02f6f9218035b343055a459717ee31ad3c865aa82ea6b2305e`
- `spec/stages/s11-m-eval/checks/planted/plant5-pre-mislabel.json`: `5dd31f7fda349833c4d0789ea1bb978abe05603d47fc9b626f2f10ad357ab1c0`
- `spec/stages/s11-m-eval/checks/planted/plant6-judge-shift/judge-pass.replies.jsonl`: `00e18d33e9d6c007f92b855f2347289b557326f5f6f47b48bb0e8db7e44d2203`
- `spec/stages/s11-m-eval/checks/planted/plant6-judge-shift/true_order.json`: `87a3ab111d6795398000ddef845e7a693ae4bd6cdb72af1b518c2166037a9b20`
- `spec/stages/s11-m-eval/checks/planted/plant6-judge-shift.json`: `27156f7cd5bf492675388ad7b39d9390f0c0710da3ce9a7b9102ab1bb7d6b950`
