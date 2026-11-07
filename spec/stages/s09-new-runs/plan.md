# plan — s09 new runs

Intent: [`brief.md`](brief.md) (stage name there is `s09-hard-set-sweep`; the committed folder is `s09-new-runs`, OPEN-1). Constraints: [`orchestration.md`](orchestration.md). Hard-set source: `context/infra/hardsets-proposal.md`, `context/infra/hardsets-ids.json`.

Do not start a scoring run until P1–P6 are committed on one sha. This file is the step list. It does not change the brief.

## Diagnosis (checked on master `35b6c98`, 2026-11-05)

| ID | Fact | Where |
|---|---|---|
| Sets | `hardsets-ids.json` is the source. Nothing under `sets/` or the legal split loader is named hard30 / hard40 / route-miss9. The runner only accepts a JSON **list** of strings (`lme/data.py` `load_id_list`). | P1 |
| Hashes | `sha256(json.dumps(sorted(ids)).encode()).hexdigest()[:16]` matches the brief: hard30 `19457d1e27a623c6`, hard40 `f68974c2a829d3bb`, route-miss9 `4ddc17c4aa2f0dba`. Compact JSON does not. | P1 |
| Overlap | hard30 ∩ held-out 110 = 0. hard30 ∩ val40 = 9 (the movers). hard30 ∩ pool120 = 21 (17 errors + 4 guards). hard40 ⊂ val80 (40/40). route-miss9 ⊂ val80, ∩ hard40 = 0, ∩ confirm200 = 0. | P1 |
| Composition | hard30 = 9 movers + 17 pool errors + 4 guards. hard40 = 36 hard + 4 guards. route-miss9 = 9. Reserve (11 LME, 9 legal) and 6 doubtful gold ids stay out of the scored lists. | P1 |
| `git_dirty` | Real mode refuses a dirty tree at start (`runner.py` ~201). The manifest writes `_git_dirty` again after the run folder exists (~817), so a successful real run records `git_dirty: true`. | P2 |
| Fallback | Twin arms set `route_fallback_threshold: 0.5`. Proposal: top-1 scores are 1.7–8.6, so the fallback rate is 0. τ is not tuned. | P3 |
| Legal corpus | `legal/run.py` `score_all` indexes only the documents of the queries being scored. A hard40-only index is not the val80 index. | P4 |
| Arms that refuse | `A29`, `A31`, `A40` have no `dense_backend`. `A57` does not exist. Editing those old ids would rewrite history. | P6 |
| A62 vs A5 | s08 applies `INSTR_TEMPORAL` only on temporal question types. Brief A5 asks for a reasoning block on ≥ 90 % of **all** rows. hard30 is 13/30 temporal, so the live A62 prompt fails that sentence. | SPEC-CHANGE below |
| Budget today | `budget_day.json` is `2026-11-05` count **225**. Soft room left today is 525. The brief’s day-1 bundle (~530) does not fit. UTC day rolls at 03:00 Moscow. | day cut |
| G3 | Ultra reader is paid and the same family as the judge. No chat approval in this thread. | skip until approved |
| Held-out | confirm150 − val40 = 110. Do not write a runnable set file for it until the confirm step. | A15 |

## SPEC-CHANGE (proposed, not applied to brief.md)

1. **Stage path.** Keep `spec/stages/s09-new-runs/` (the folder on master). Do not rename to `s09-hard-set-sweep`.
2. **A62 evidence.** Keep the s08 gate: temporal instructions only when `question_type` starts with `temporal`, unless the arm sets `temporal_always`. For A62, A5’s “≥ 90 %” applies to temporal-reasoning rows, not to all 30. A63 and A38 stay “≥ 90 % of all rows” (their prompts are not type-gated). Do not set `temporal_always` on A62.
3. **G3.** Skip unless a later message approves the paid Ultra reader. No A-id for it until then.
4. **Day cut.** P1–P6 are 0 calls and land first. Scoring starts on a UTC day with a full 750, or uses only the room that is left. Do not split one arm across the cap.

## Frozen ids (do not redraw)

| Set | File the runner will read | n | Hash |
|---|---|---:|---|
| `lme-hard30` | `sets/lme-hard30.json` | 30 | `19457d1e27a623c6` |
| `legal-hard40` | `spec/stages/s09-new-runs/splits/legal-hard40.json` | 40 | `f68974c2a829d3bb` |
| `legal-route-miss9` | `spec/stages/s09-new-runs/splits/legal-route-miss9.json` | 9 | `4ddc17c4aa2f0dba` |

Hash function, pinned:

```text
sha256(json.dumps(sorted(ids)).encode("utf-8")).hexdigest()[:16]
```

`json.dumps` defaults (space after `,` and `:`). Sort before hashing. File order may follow the proposal table; the hash does not depend on it.

Sidecar (not passed to `--set`): `sets/lme-hard30.meta.json` and `splits/legal-hard40.meta.json`. They hold subgroup lists (movers, pool_errors, guards, hard, route-miss, reserve, excluded), the screen-only caveat, and the source commit `b92807b`. The runner never loads them.

Held-out 110 is computed at the confirm step as `sets/confirm150.json` minus `sets/val40.json`. No file until that step.

## New arm ids

Old ids stay. New yaml copies the parent and changes one thing, with `dense_backend: fastembed` where the store is dense.

| New id | Parent | Change | Group |
|---|---|---|---|
| A75 | A72 | `k: 10` | G2 |
| A76 | A30 | `k: 10` (decomp stays) | G2 |
| A77 | A29 | add `dense_backend: fastembed` | G2 |
| A78 | A31 | add `dense_backend: fastembed` | G2 |
| A79 | A40 | add `dense_backend: fastembed`; SC n=3 already in the runner | G1 |
| A80 | A72 | second read that may replace the answer with the abstention sentence | G1 |

Re-used as-is (already have `dense_backend`): A72, A62, A63, A38, A41, A64, A47, A73, A59.

A64-retrieval is not an arm. After A64, a 0-read script abstains when verbal confidence is below 0.4 **or** normalised RRF confidence is below 0.55. Re-judge only the rows whose answer changed (≤ 4 judge calls).

A74 stays registered and is not run.

## P1 — materialise the sets (0 calls)

1. Write the three id files and the two sidecars from `hardsets-ids.json`. Do not add, drop, or reorder membership.
2. Test: each file’s sorted-id hash equals the table above; hard30 has 30 unique ids; hard40 has 40; route-miss9 has 9; hard30 ∩ (confirm150 − val40) = 0; hard40 ∩ confirm200 = 0; route-miss9 ∩ hard40 = 0; route-miss9 ∩ confirm200 = 0; every hard30 id is in `data/longmemeval_s_cleaned.json`; every legal id is in val80.
3. Test: subgroup sizes are 9 / 17 / 4 and 36 / 4 / 9, and their union is the scored list.
4. The runner, on `--set sets/lme-hard30.json`, hashes the ids it loaded and refuses if the hash is not `19457d1e27a623c6`. Same check for the two legal splits. A swapped id fails even if a hand-written manifest still shows the old hash (plant 2).

## P2 — dirty flag at start (0 calls)

Capture `git_dirty` once, in the same check that refuses `mode=real` on a dirty tree, **before** the run directory is created. Write that boolean on the manifest. A clean-tree real run must record `false` after `predictions.jsonl` exists. Fake mode may still record the live value; the test uses a monkeypatched snapshot, not a real dirty tree.

## P3 — fallback τ on the tune half only (0 calls)

1. Unused queries: mini membership minus smoke4, debug16, val80, confirm200. Expect 119 per source, 476.
2. Split 50/50, stratified by source, seed 42. Write `splits/legal-tune.json` and `splits/legal-confirm.json` with their own hashes. Confirm ids are not read again until a legal candidate exists.
3. On the tune half only, sweep τ on D6-short-twinB body routing. Record the curve: route-miss catch rate and fraction of route-hits sent to fallback.
4. E10: take the smallest τ that catches ≥ 80 % of tune-half misses with ≤ 10 % of hits sent to fallback. If none does, record the curve, leave fallback off, continue.
5. If a τ is chosen, register `D6-short-twinB-fb` and `D6-route-twinB-fb` with that threshold. Do not retune on val80, hard40, or the confirm half.

## P4 — one legal corpus (0 calls)

`score_all` for `legal-hard40` and `legal-route-miss9` indexes the **val80** document set (every file path used by a val80 query) and scores only the split’s queries. A test scores five hard40 ids two ways: inside a val80 run, and as a hard40 run. Character recall at k=64 matches. A hard40-only index must not be what the arm writes.

## P5 — one commit

After P1–P4 and P6, one commit. Every later scoring manifest shares that sha and `git_dirty: false` from P2. A code edit after the first scoring run re-runs the open group or stops.

## P6 — arms that do not exist yet (0 LLM, then FakeLLM)

1. Add A75–A80 yaml. Do not edit A29, A31, A40.
2. A80: after the first reader call, one more read. The second prompt includes the first answer and may replace it with the canonical abstention sentence. Judge the final answer once. Manifest call estimate is 2 reads + judge.
3. FakeLLM smoke3 for A75, A76, A77, A78, A79, A80, and smoke3 again for A62, A63, A38, A41, A64, A47, A73, A59. Legal: smoke4 FakeLLM for any new legal arm type before its canary.
4. `checks/mechanics.md`: one line per new arm — prompt differs from A72 in the intended slot, role counts match the brief cost table, the A5 field is present, set hash matches, read/judge cache is off.

## Scoring order (only after the stage commit)

Replay off for read and judge (`cached` read/judge = 0). `--batch-judge 8`. Stop if the next estimate would put the UTC day over 750.

| Block | Work | Cold calls | Stop |
|---|---|---:|---|
| Canaries | 1 real question per new arm type | ~25 | A5 missing → fix once |
| Base + G1 | A72, A62, A63, A38, A41, A64, A64-retrieval, A80, A79 | 34+332 | E1 outside 8–12/30, or E2 < 27/30 labels match saved rows |
| Audit | results audit `main-g1` before G2 | 0 | orchestration cap 3 |
| G2 | A75, A76, A47, A77, A78, A73, A59 last | ≤ 628 | next-day if A59 does not fit |
| Audit | `main-g2` | 0 | |
| G3 | skip (SPEC-CHANGE 3) | 0 | |
| Combined | only if G1 and G2 both have a CANDIDATE | ~64 | |
| Legal 0-call | reference, B1-1000, B1-2000, B3-2000, B2-500, C1-path-twinB, D6-route-twinB, D6-short-twinB, plus fb arms if E10 passed. Leaky D6 and C1-path labelled only. val80 + hard40 + route-miss9. Columns R@1, R@4, R@16, R@64, then one shared token budget. | 0 | E8, E9 |
| Legal real | E4 on D6-short-twinB (or the fb arm if E10 passed). Then H1 on that stack and on E4’s retrieval. hard40 only. | ~133 | E11 negative → audit before H1 |
| Confirm | held-out 110: A72 + at most 2 arms, once. Legal fresh set only if a legal CANDIDATE exists, built from the confirm half by the hard40 rules, hash frozen before the run. | ≤ 400 main or stop (E12) | A15 |

Verdicts are the brief’s rules. Every hard-set number is labelled screen. Tables match question ids, not batch position.

## Tests to add

`tests/test_s09_sets.py`: hash, membership, overlaps, runner refuses a mutated hard30 list.

`tests/test_s09_dirty.py`: manifest `git_dirty` is the value captured at start.

`tests/test_s09_legal_corpus.py`: five hard40 ids match their val80 rows after P4.

## Out of this plan

Robustness, transfer, LME-M, answerer batching, judge changes, dev350, paid G3 without approval.
(A74 / legal E2–F2 / C2 were deferred here; they are reopened in **Exploration batch** below.)

## Exploration batch (running-more-2) — screen only, hard sets frozen

Source: user note `running-more-2` after stage close (no CANDIDATE / no held-out). Goal: run more *existing* methods on hard30 / hard40. Not confirmation. Free VL reader + Ultra free judge only. Soft 750 / hard 950 UTC day.

### Main — readiness

| Pri | Arms | Ready? | Notes |
|---|---|---|---|
| 1 | A01, A02, A03, A04 | **yes** | Full / oracle / CoN / closed-book. ~34 cold calls each w/ `--batch-judge 8`. |
| 2 | A48, A50 | **yes** | Cross-encoder + MMR already have `dense_backend: fastembed`. |
| 3 | A11, A12 → **A81, A82**; A74 | **A81/A82 new**; A74 yes | A11/A12 refuse without explicit embedder; yaml copies add `dense_backend: fastembed` (same pattern as A77). |
| 4 | A61 | **yes** | Tree build adds write calls (~est 150/30); run last in the day. |

Nine-arm cold estimate ≈ **306** (batched judge), matching the note. Fits in remaining soft room when started with day count ≪ 750.

**Defer (not this batch):** A14/A16 (build hundreds–1000+), A22/A23, A18/A19, A55 (missing yaml). A33/A34/A36 also need `dense_backend` copies — cheap reader contrasts; add only if P1–P4 leave room. Ultra reader / paid G3 still skipped.

### Legal — readiness

| Pri | Work | Ready? | Notes |
|---|---|---|---|
| 1 | D3/D4/D5, B3/B4/B5, G3, F1, E2 **on twinB-fb** | **new arms** | Unrouted registry arms do not answer the honest-stack question. Register `*-twinB-fb` one-factor children. **0 LLM.** Pipeline fix: `route≠none` + dense/hybrid now routes with BM25 then ranks **within** picked docs (was silently unrouted `_dense`). D3/D4 still CPU-heavy (e5-large); gate with `EXPLORE_LEGAL_DENSE=1`. BM25 comps + D5 run first. |
| 1b | Same + **cached HyDE** (E4 `call_meta`) | script | 0 new LLM; reuse `results/legal/v1b/E4-hyde/.../call_meta.json`. |
| 2 | H1 on **B1-2000**; F2 / E3 on twinB-fb | **yes** (v1b methods) | ~45 / ~40 / ~40 calls. After 0-call tables. |
| 3 | C2 contextual prefixes | **yes** (method) | Build-time; cost ∝ chunks — after simpler comps. |

### Run order (executor, no subagents)

1. Commit A81/A82 + legal `*-twinB-fb` arms + this note (clean tree).
2. **Main P1→P2→P3→P4** on `sets/lme-hard30.json`, commit after each arm; stop before soft 750.
3. **Legal 0-call** twinB-fb compositions on val80 + hard40 (+ route-miss9), then HyDE-cached comps.
4. **Legal real** H1/B1-2000, F2, E3 as soft room allows; else next UTC day via timer.
5. Write `checks/explore-main.md` and `checks/explore-legal.md`. No held-out unless a formal CANDIDATE appears (unlikely for exploration).

### Soft-cap / multi-day

If the next arm’s estimate would pass 750: commit, push, subscribe a one-shot timer at next UTC midnight (+5 min) with prompt to resume the queued arm list. Do not split one arm across the cap.
