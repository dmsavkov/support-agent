sha256: 24872c93dd6211edc74c9fa0052b0fe36e9c42151ec2c9adf5fa60b7dce17a11
auditor model = Composer (cloud Task inherit)
source: Audit G1–G2 pinned runs (bc-06ed8156-66d5-584a-9e57-399bed5c6151)

# audit-experiment-results audit - s02-debug-gate-s - 2026-10-29

Snapshot: commit `29d705f` (handoff); pinned run `git_sha` = `2a9eec35cf93caece39196e743e71e5e0f7a5b38` for every G1–G2 arch; pin file `results/lme/gate_s02.json`; invariant outputs `results/lme/_gate/G1-20261029_201608.json`, `results/lme/_gate/G2-20261029_201608.json` (both `ok: true`, `issues: []`).

Pinned runs audited:
- G1: A01/`20261029_160137`, A02/`20261029_160450`, A03/`20261029_160307`, A04/`20261029_160056`
- G2: A05/`20261029_160526`, A06/`20261029_160559`, A07/`20261029_160637`, A08/`20261029_160805`, A09/`20261029_160841`, A10/`20261029_160934`

Purpose: Can these results be trusted as evidence that G1–G2 components are valid and attributable on `debug8`/S? | Decision it feeds: may the executor log G1–G2 and continue to later groups after budget reset

---

## Verdict

**TRUSTWORTHY WITH CAVEATS** — G1–G2 may be logged and the stage may continue **only if** A03 is logged as CoN-attributable (not CoN+JSON), G2 PROXY stand-ins stay labelled, and A10 is logged with the resolved `mmr_lambda=0.7` (not the current YAML `0.35`).

Raw pinned runs are complete (n=8 in / 8 out / 0 excluded on every arm), use the pinned reader/judge with `fallback_used=false`, match expected accuracy bands, and show real retrieval movement vs parents on G2. The one attribution hole that would make an honest ledger row false is A03’s `json: true`, which never reaches the F-FULL memory path. That is a G1 logging constraint, not a reason to re-run G2.

Blocking, in order of impact:
1. A03 `json:true` is inert on F-FULL — cannot attribute JSON (#1)

---

## G1 — Bounds (A01–A04)

### Headline (n=8 / 8 / 0 each; no PROXY component actually used)

| Arch | Setting | Acc | Notes |
|---|---|---|---|
| A01 | s | 5/8 | Full history; expected 5–6 |
| A02 | oracle | 5/8 | Free judge ceiling; expected 5–6 |
| A03 | s | 5/8 | Answers ≠ A01; CoN visible; **JSON not applied** |
| A04 | s | 1/8 | Closed book; only ABS correct; expected =1 |

`real_calls=16=estimated_calls` on all four; `cache_hits.write=0`; models match `configs/base.yaml`; A02 `data_sha256` differs from S (oracle file) as required.

### Issues (G1)

### #1 A03 `json:true` never applied on F-FULL — BLOCKING
**What's wrong.** A03 is configured and predicted as CoN+JSON on full S history. CoN instructions ran; JSON memory formatting did not. The logged method card “CoN+JSON” is only half true.

**Evidence.**
- Resolved run config `results/lme/A03/20261029_160307/config.yaml` has `methods.con: true` and `methods.json: true`.
- `results/lme/A03/20261029_160307/prompts.md` uses CoN instructions (`NOTE <id>: …`) but memory is plain `[id=s000 | …]` session text, not a JSON array.
- Contrast A35 (JSON on retrieve path): `results/lme/A35/.../prompts.md` starts memory with `{"id": "s008", ...}` — JSON path works when `assemble_memory` is used.
- Mechanism in code: F-FULL short-circuit bypasses `assemble_memory`:

```175:184:lme/pipeline.py
 if context in {"F-ORACLE", "F-FULL"}:
 assembled = AssembledContext(
 memory_text=render_memory(instance),
 item_ids=[s.session_id for s in instance.sessions],
 ...
 )
 messages = build_reader_messages(instance, memory=assembled.memory_text, methods=methods)
```

`render_memory` → `render_session` ignores `json`. `assemble_memory` (which honours `json`) is only reached on F-RETRIEVE.

- CoN half **did** run and move answers vs A01 (e.g. `a89d7624`: A01 long tourist answer vs A03 abstain; `370a8ff4`: A01 abstain vs A03 `13 weeks`; `0a995998`: A01 abstain vs A03 `1 item`). Gate answer-vector ≠ parent still holds for CoN alone.

**Why it matters for the goal.** Stage intent: attribution over accuracy. Logging A03 as “CoN+JSON helped / didn’t help” would be a bug logged as a method finding — explicitly unacceptable in the brief.

**How it arises.** F-FULL/F-ORACLE path renders sessions directly and never calls `assemble_memory(..., methods)`.

**Confidence.** High. Evidence would change if A03 `prompts.md` showed a JSON array body under `<memory>`.

**How to verify or refute.** Diff A01 vs A03 instruction blocks (CoN present). Search A03 `prompts.md` for `"id":` JSON objects at memory start — absence confirms. Patch F-FULL to route through item+`assemble_memory` and re-canary A03; if JSON then appears, finding confirmed.

**Fix direction.** Either (a) make F-FULL honour `json` via session→item + `assemble_memory`, then rerun A03, or (b) log A03 now as **CoN-only** with an explicit note that JSON was a no-op on this path (SPEC/ledger caveat). Do not claim JSON attribution from this pin.

### #2 G1 manifests list `dense=hash256` though no dense ran — MAJOR
**What's wrong.** A01–A04 manifests all have `"proxies": ["dense=hash256"]`, but F-FULL / F-ORACLE / F-NONE never instantiate dense.

**Evidence.** A01/A02/A03/A04 `manifest.json` `proxies` arrays; current `proxies_for` returns `[]` for those contexts (`lme/pipeline.py` lines 73–76). Runs’ `git_sha` is `2a9eec35`, before handoff snapshot `29d705f`.

**Why it matters.** Unlabelled PROXY is blocking; **wrongly labelled** PROXY corrupts the honest-log must-have if ledger copies manifest blindly.

**Confidence.** High.

**Fix direction.** When logging G1, override/correct PROXY notes to empty for A01–A04; do not treat manifest proxies as evidence that hash-dense ran.

### #3 `history_session_ids` / `evidence_ids` still carry `answer_*` — MINOR
**What's wrong.** Predictions store original `answer_*` ids in `history_session_ids` and `evidence_ids` (HANDOFF T28). Reader-facing ids are remapped (`reader_context_ids` / `retrieved_*` use `s000`…).

**Evidence.** e.g. A01 `3d86fd0a`: `evidence_ids: ["answer_19c24c11"]` while `reader_context_ids` are remapped. A04 closed-book correctly uses empty context (`prompts.md` shows `(no records)`).

**Why it matters.** Leak hygiene for stored artifacts; does not invalidate scores (reader did not see `answer_` ids).

**Fix direction.** Remap stored id fields; do not block logging.

---

## G2 — Retrieval (A05–A10)

### Headline (n=8 / 8 / 0 each)

| Arch | Parent | Acc | recall_mean_non_abs | PROXY (manifest) | Retrieval vs parent |
|---|---|---|---|---|---|
| A05 | — | 5/8 | **1.0** | none | BM25 lists non-positional |
| A06 | A05 | 4/8 | 0.571 | dense=hash256 | differs; 3 recall fails |
| A07 | A05 | 5/8 | 0.786 | dense=hash256 | differs |
| A08 | A05 | 5/8 | 0.857 | dense=hash256, rerank=overlap | differs |
| A09 | A07 | 6/8 | 1.0 | dense=hash256 | k=10; lists length 10 ≠ A07 |
| A10 | A07 | 5/8 | 0.714 | dense=hash256 | differs on ≥1 q |

Expected band 4–6/8 accuracy: met. A05 recall ≥0.8: met (1.0). Stop “recall below BM25 bar” does **not** fire on A05. Lower A06/A10 recall is consistent with PROXY dense / MMR diversification, not a silent BM25 collapse.

`real_calls=16=estimated` all arms; pinned models; `fallback_used=false`; `retrieval_empty` never set; no `s000..s004` positional signature on A05.

### Issues (G2)

### #4 A10 resolved `mmr_lambda=0.7` ≠ current arch YAML `0.35` — MAJOR
**What's wrong.** The pinned A10 run used `mmr_lambda: 0.7`. Current `configs/archs/A10.yaml` says `0.35`. Logging the YAML value would mis-state the run.

**Evidence.**
- `results/lme/A10/20261029_160934/config.yaml`: `mmr_lambda: 0.7`, `rank: E-MMR`
- `configs/archs/A10.yaml`: `mmr_lambda: 0.35`
- Pipeline default: `mmr_lambda=float(methods.get("mmr_lambda") or 0.7)` in `lme/pipeline.py`
- Attribution of MMR vs A07 still holds: e.g. `3d86fd0a` A07 `[s008,s039,s043,s026,s006]` vs A10 `[s008,s039,s026,s006,s050]`; gate treats E-MMR as retrieval ablation.

**Why it matters.** Honest log / reproducibility. Not blocking for “MMR ran”, blocking for “λ=0.35 was tested”.

**Confidence.** High (resolved config is ground truth for the pin).

**Fix direction.** Log λ=0.7 from resolved config; align YAML to 0.7 or rerun if 0.35 is intended.

### #5 A06 (and hybrid family) are PROXY — must survive into ledger — MAJOR if omitted
**What's wrong.** Dense is `_hash_embed` (`lme/retrieve.py`); A08 rerank is `overlap_rerank`. Manifests label them. A06’s weak recall (0 on `a89d7624`, `26bdc477`, `370a8ff4`) is expected hash-proxy behaviour, not a BM25 regression.

**Evidence.** A06/A07/A08/A09/A10 `manifest.proxies`; A05 `proxies: []`. Inventory check list matches code.

**Why it matters.** Brief: unlabelled stand-in reported as real method is blocking. Labels are present in manifests; the risk is dropping them from EXPERIMENTS/story.

**Fix direction.** Keep PROXY in every G2 ledger/story row that uses dense or overlap rerank. A05 BM25 remains the non-proxy retrieval bar.

### #6 Several G2 answer-label vectors are close; retrieval is the attribution signal — NOTE
**What's wrong / observation.** Judge-label patterns often match A05’s `T T F T T F T F` (A07/A08/A10). A06 flips KU; A09 flips preference to yes. Gate correctly allows retrieval-only movement for E-MMR/E-RERANK; parents still differ in `retrieved_item_ids` on ≥1 question.

**Why it matters.** Do not claim ranking wins from 1/8 accuracy deltas on n=8. Attribution claims from retrieval lists are fine.

---

## Cross-cutting / process

### #7 Pin `git_sha` ≠ handoff snapshot commit — NOTE
Runs record `2a9eec35…`; handoff snapshot is `29d705f` (later merge). Results are reproducible from the run commit + resolved `config.yaml`, not necessarily from HEAD. Gate JSON stamps `20261029_201608` are after the runs and report `ok: true` with empty issues — consistent with manual invariant checks.

### #8 EXPERIMENTS already has “Pending audit” draft rows — NOTE
`spec/EXPERIMENTS.md` has `s02-G1-bounds` / `s02-G2-retrieval` marked Pending audit. Numbers match these pins (A01/A02/A03=0.625, A04=0.125, A05=0.625, A09=0.75, A06=0.5). Promote only after disposition of #1 and PROXY/#4 notes.

---

## Error-analysis pass (~24 items across arms)

Open-coded failure types (counts approximate across G1–G2):

1. **Preference / gold style mismatch (`a89d7624`)** — frequent. Models emit generic Denver music/tourist lists; gold wants Brandon Flowers prior-experience framing. Judge mostly `no` (A09 got `yes` with k=10). Not a harness bug.
2. **Doubtful temporal gold (`370a8ff4`)** — oracle A02 answers `11 weeks`, gold `15`; A01/A05–A10 mostly wrong or abstain. Matches brief noise note; do not treat as method evidence.
3. **Ambiguous MS clothing (`0a995998`)** — answers cluster on 1–2 items; gold 3. Matches brief.
4. **PROXY dense misses (A06)** — empty evidence / abstain when hash retrieval drops gold sessions (`26bdc477`, `370a8ff4`, `a89d7624` recall 0). Supports “component ran (badly)” rather than clone-of-parent.
5. **Closed book A04** — all non-ABS abstain; ABS correct. Healthy baseline.

No empty/truncated reader outputs, no wrong-model rows, no dropped denominator, no positional `s000..s004` fallback on F-RETRIEVE pins.

---

## What I could not check
- Exact file hashes/mtimes via shell (Ask mode blocked non-readonly shell); paths and JSON fields above are from direct reads.
- Human–judge agreement sample (none provided); judge bias noted only via length/preference qualitative read — risk low for validity gate, higher for ranking (not this stage’s claim).
- Whether `check_gate.py` was run on these exact pins *before* later G3–G5 pins were added — current gate files exist and are green against the pin file’s `latest_real` pin path.
- Costly re-judge with a second judge model.

## Ambiguities and questions
1. **A03 logging:** (A) Log as CoN-only with JSON-no-op note and continue, or (B) fix F-FULL JSON path and rerun A03 (~16 calls). (A) is enough for “continue after budget reset”; (B) needed before any claim about JSON on full history. **Executor/human.**
2. **A10 λ:** Treat pinned 0.7 as the tested value, or intentionally move to 0.35 and rerun. **Executor.**

## Outside the inventory
- Older real/fake folders under each arch (e.g. `20261029_1525*`, `20261028_*`) — correctly superseded by pin file; not used as evidence.
- Pin file already contains G3–G5 arches beyond this audit’s G1–G2 scope.
- `cache/budget_day.json`: day `2026-10-29`, count `937` (near cap) — explains pause; not a validity defect.
- Gate outputs also include `G3-*.json`, `G4-*.json`, `all-*.json` written the same stamp window.

## What I checked and found clean
- Count reconciliation: every pinned G1–G2 run has 8 prediction rows, `metrics.n=n_scored=8`, `n_errors=0`.
- Setting: A02 `oracle`; all others `s`; A02 not mixed into S.
- Pinned models on every prediction row; no `fallback_used`.
- A04 = 1/8 ABS-only; A01 ≥4/8; no G1 stop trigger.
- A03 answer vector ≠ A01 (CoN effect); A04 ≠ other arms.
- A05 recall_mean_non_abs = 1.0; retrieval lists not first-k positional.
- Each G2 child differs from parent in `retrieved_item_ids` on ≥1 question (A06/A07/A08 vs A05; A09/A10 vs A07).
- PROXY labels present on dense/rerank arches; absent on A05 BM25.
- Call counts within 0.5×–1.5× estimate; cold write cache (`cache_hits.write=0`).
- No empty/truncated answers; reader outputs parseable; judge_raw yes/no.
- Invariant scripts report G1/G2 `ok: true` on current pins.
- Doubtful gold items behave as brief warns; not used as stop evidence.

---

**Verdict line:** TRUSTWORTHY WITH CAVEATS — log G1–G2 and continue after budget reset, with A03 logged as CoN-only (JSON no-op), PROXY labels kept, A10 λ=0.7 from resolved config.

**Blocking list:** #1 A03 JSON inert on F-FULL.

**Report path:** return-only (Ask mode); executor should save verbatim to `spec/stages/s02-debug-gate-s/audits/2026-10-29-audit-experiment-results-G1-G2.md` with sha256 header.
