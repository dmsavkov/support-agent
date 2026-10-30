sha256: 6fe832e0c515a4d9e2ab00019d6c9fcfb2038cb2c4fafb1d7c878b58a4e90400
auditor model = Composer (Task inherit)
source: G1 audit-experiment-results (bc-57b0e868-93a3-579b-a9b0-4d9c1b0a2b0e)

# audit-experiment-results audit - s02-debug-gate-s - 2026-10-30

Snapshot: workspace HEAD `a30f6ce7cc2be0bcad008e763e76d7bd6d0d78`; pin file `results/lme/gate_s02.json` (sha256 `5f80e5923edf8200…`); invariant `results/lme/_gate/G1-20261030_101721.json` (`ok: true`, sha256 `5c7df6f6892a608b…`). Auditor model = Composer (cloud Task inherit). Scope: **G1 only** (A01–A04).

Pinned runs audited:

| Arch | Run id | Run `git_sha` | Setting | Artifacts (sha256 prefix / size) |
|---|---|---|---|---|
| A01 | `20261029_160137` | `2a9eec35…` | s | preds `50fe1a3d…` 25311; prompts `9b8f21ab…` 3988421; metrics `f470e91a…` |
| A02 | `20261029_160450` | `2a9eec35…` | oracle | preds `48460811…` 9436; prompts `430258a5…` 173469; metrics `24bce6e9…` |
| A03 | `20261030_101354` | `7e6b87c9…` | s | preds `0b4d297e…` 28692; prompts `f335b03e…` 4050034; metrics `058b289f…` |
| A04 | `20261029_160056` | `2a9eec35…` | s | preds `7849b74a…` 15030; prompts `859a5c0f…` 4409; metrics `cf931242…` |

Purpose: Can these results be trusted as evidence for the stage goal (valid, attributable debug8/S bounds)? | Decision it feeds: may the executor treat G1 (incl. A03 CoN+JSON) as logged and continue toward G5?

Handoff note: executor stated prior G1 audit caveated A03 as CoN-only because JSON was inert, and named the new A03 pin. That framing was disregarded; the claim was re-checked from raw `prompts.md` / configs / predictions.

---

## Verdict

**TRUSTWORTHY WITH CAVEATS** — Yes: G1 may be logged with A03 as **CoN+JSON (both components attributable)**, and the stage may continue toward G5 after this report is saved and dispositions written.

n per arm: **8 in / 8 out / 0 excluded** on A01–A04. Headline accuracies: A01 **5/8**, A02 **5/8**, A03 **6/8**, A04 **1/8**. No PROXY components on these arms (`manifest.proxies: []`). A03 vs A01: answers differ on **4/8**, judge labels on **1/8** (not identical to parent). Expected-value bands hold; gate `G1-20261030_101721.json` is green.

What holds: models pinned, settings correct (A02 oracle, others s), call counts exact (16=16), empty/error rows absent, closed-book A04 behaves as F-NONE, and the prior BLOCKING “JSON inert on F-FULL” is **falsified on the new pin** — every A03 `<memory>` block is a parseable JSON array of `{id,date,text,valid_to}` objects, and CoN instructions plus NOTE lines appear in reader outputs.

Caveat that matters for logging: **do not treat A03’s +1 accuracy as a clean method win** — the flipped item `a89d7624` has a truncated reader completion (no `EVIDENCE:` line; answer ends mid-phrase). Attribution of CoN and JSON still stands.

Blocking, in order of impact:
None.

---

## Issues

### #1 A03 `a89d7624` reader output truncated under CoN — MAJOR
**What's wrong.** On the preference item that accounts for A03’s accuracy gain over A01 (False→True), the reader raw stops mid-answer: there is no `EVIDENCE:` line, and the answer ends at `"…Westword Music Show"` while the preceding NOTE for `s034` lists `"Westword Music Showcase"`. Other A03 questions complete the ANSWER/EVIDENCE format.

**Evidence.**
- `results/lme/A03/20261030_101354/predictions.jsonl` row `a89d7624`: `reader_raw` ends with `…Westword Music Show` (no `EVIDENCE`); ~283 words / 2025 chars after ~46 `NOTE sNNN:` lines.
- Same file, other qids: `EVIDENCE:` present (e.g. `3d86fd0a` → `EVIDENCE: s008`).
- A01 on the same qid completes with `EVIDENCE: s019, s035` and a full answer (`results/lme/A01/20261029_160137/predictions.jsonl`).
- Resolved config still has `reader.max_tokens: 600` (`results/lme/A03/20261030_101354/config.yaml`). CoN asks for a NOTE per record on ~49 full-history sessions → token pressure is expected.
- `finish_reason` is not stored on prediction rows, so length vs early-stop is not proven from the artifact alone; the missing trailer + mid-phrase cut match the length-truncation signature.

**Why it matters for the goal.** Stage goal is attribution, not ranking. CoN and JSON still ran. Severity is MAJOR (not BLOCKING) for this decision because validity/attribution survive; it **does** weaken any ledger claim that “CoN+JSON improved accuracy by +1/8,” and it is a real risk signal for G5 CoN/JSON archs if they ever see very long contexts. Decision context moved this down from catalogue default BLOCKING for >~2% truncations: the purpose question is logging attributable G1 bounds, not crowning A03.

**How it arises.** `methods.con: true` injects INSTR_CON (per-record notes) while `context: F-FULL` feeds ~44–55 sessions; with `max_tokens: 600`, long NOTE lists can consume the budget before EVIDENCE.

**Confidence.** High that the completion is incomplete; medium that the cause is `finish_reason=length` (not logged).

**How to verify or refute.** Re-read `a89d7624` `reader_raw` in the pin; if `EVIDENCE:` is present end-to-end, this finding is wrong. Optionally re-canary A03 with higher `reader.max_tokens` or log `finish_reason` on predictions; if `finish_reason=stop` and EVIDENCE still missing, prefer model non-compliance over truncation.

**Fix direction.** For logging now: note truncated output on `a89d7624`; claim CoN+JSON **attribution**, not a clean accuracy delta. For harness later: persist `finish_reason`; consider CoN note budget / higher max_tokens on F-FULL, or accept CoN-on-full as expensive and rely on G5 retrieve+CoN for the clean ablation.

### #2 `finish_reason` absent from run predictions — MINOR
**What's wrong.** Catalogue check #1 (truncated outputs) cannot be closed from pinned artifacts alone; LLM layer knows `finish_reason` (`lme/llm.py`) but predictions.jsonl does not carry it.

**Evidence.** Prediction keys on G1 rows include `reader_raw`, `answer`, `fallback_used`, etc., but not `finish_reason` (inspected first row of each pin). Writer archs get it via `writer.jsonl` (T04); G1 has empty `writer.jsonl` (expected — no writer LLM).

**Why it matters for the goal.** Does not change G1 attribution; slows verification of #1 and future token-pressure bugs.

**How it arises.** Reader path records text/label, not completion metadata.

**Confidence.** High.

**How to verify or refute.** Grep predictions for `finish_reason`; if present on the pin, refute.

**Fix direction.** Add optional `finish_reason` / `reader_max_tokens` fields on prediction rows (0 cost to past pins; helps G5+).

### #3 `answer_*` ids still stored in `history_session_ids` — MINOR
**What's wrong.** Known T28: raw answer-session ids appear in stored prediction fields. Reader-facing context uses remapped `s000…` (good); stored history lists still leak `answer_*` strings.

**Evidence.** A01/A03 `3d86fd0a`: `history_session_ids` contains `answer_19c24c11` while `reader_context_ids` / prompt memory ids are `s000…`. Prompts.md count of `answer_` is 0 (reader did not see them). Same pattern on A02.

**Why it matters for the goal.** Brief/HANDOFF: reader must not see answer-leaking ids. Reader path is clean; artifact hygiene remains open. Not blocking for G1 log / G5 continue (prior G1 audit same disposition).

**How it arises.** Remap applied to reader context, not to all stored id fields (T28 still open in HANDOFF).

**Confidence.** High.

**How to verify or refute.** `jq -r '.history_session_ids[]' predictions.jsonl | grep answer_`; empty means fixed.

**Fix direction.** T28 as planned; no G1 rerun.

### #4 Resolved `prompts.reader: INSTR_DIRECT_V1` while `con: true` — MINOR
**What's wrong.** A03 `config.yaml` still lists `prompts.reader: INSTR_DIRECT_V1`, which looks like config leakage if read alone. Actual user prompts use CoN via `instructions_for(methods)` keyed off `methods.con`.

**Evidence.** `results/lme/A03/20261030_101354/config.yaml`: `prompts.reader: INSTR_DIRECT_V1` and `methods.con: true` / `json: true`. `prompts.md` instruction block: `Step 1: for each record, write one line 'NOTE <id>:…'`. Code: `lme/prompts.py` `instructions_for` prefers CoN when `methods.get("con")`.

**Why it matters for the goal.** Risk of future auditors/executors trusting the wrong field. Behavior is correct.

**Confidence.** High.

**How to verify or refute.** Diff A01 vs A03 instruction blocks in `prompts.md`; if A03 lacks NOTE steps, refute CoN application.

**Fix direction.** Record effective instruction id in manifest/`prompt_versions` used at runtime, or set `prompts.reader` from `con`/`answer` at resolve time.

### #5 `metrics.writer_items=387` on non-writer A03 — NOTE
**What's wrong.** A03 metrics report `writer_items: 387` with `writer_calls: 0`. This is the sum of assembled session items across 8 questions (55+48+49+47+48+46+50+44=387), from the F-FULL path now routing through `build_items_for_arch` + `assemble_memory` (the JSON fix). Easy to misread as writer-LLM output.

**Evidence.** Metrics file vs JSON object counts in `prompts.md`; `lme/runner.py` aggregates `pipe.write_stats.items_out`.

**Why it matters for the goal.** Naming only; supports that assemble_memory ran (items counted).

**Confidence.** High.

**How to verify or refute.** Sum `{"id":` counts per memory block; mismatch would refute.

**Fix direction.** Rename or document `assembled_items` vs writer parse stats for F-FULL/ORACLE.

### #6 Mixed run `git_sha` within G1 (A03 newer than A01/A02/A04) — NOTE
**What's wrong.** Bounds parents sit on harness commit `2a9eec35…`; A03 pin is `7e6b87c9…` (F-FULL JSON path fix). Intentional A03-only rerun after proxy relabel of older manifests.

**Evidence.** Manifests as in snapshot table; commit `7e6b87c` message documents F-FULL→`assemble_memory` and G1 proxy relabel. A01/A02/A04 manifests carry `proxy_relabel_note` dated 2026-10-30; A03 fresh pin has `proxies: []` without that note.

**Why it matters for the goal.** Like-for-like for A03 vs A01 still valid for the intended variables (`con`/`json`): A01 memory remains non-JSON bracket format; A03 is JSON. Do not attribute other silent code drift between those commits to the method without checking.

**Confidence.** High.

**How to verify or refute.** Diff `2a9eec35..7e6b87c -- lme/` for changes beyond pipeline assemble_memory / retrieve D-TIME / proxy helpers.

**Fix direction.** Ledger note: A03 pin commit ≠ A01 pin commit; comparison variable = CoN+JSON formatting.

---

## What I could not check
- **Exact `finish_reason` on A03 `a89d7624`:** not in artifacts; residual risk that truncation is model stop rather than length (still incomplete output).
- **Human agreement with free judge:** no human labels in inventory; judge leniency on ~2 items already in brief — residual ±2/8 label noise.
- **Byte-identical session text A01 vs A03 after format change:** session counts match per qid; did not diff every session body for silent content drift (low risk given same `data_sha256`).
- **Did not re-execute `check_gate.py`:** trusted saved `G1-20261030_101721.json` and independently rechecked the invariants’ substance on raw files.
- **Prior superseded A03 pin `20261029_160307`:** inspected only as contrast (CoN yes, JSON no); not part of the live pin.

---

## Ambiguities and questions
1. **Log A03 accuracy as 6/8 or as “5–6 with truncated flip”?** Reading A (attribution-first): log 6/8 with a note that the new correct label is on a truncated completion — **preferred for this stage**. Reading B (strict quality): mark `a89d7624` unscored — would make A03 5/7 or force a rerun. **Executor decides for EXPERIMENTS wording;** neither blocks continuing to G5.
2. **Is CoN-on-F-FULL “done” for method learning?** Attribution yes; clean effect-size claim no (n=8, truncation, doubtful gold `370a8ff4`/`0a995998` both still wrong). G5 retrieve+CoN/JSON is the cleaner ablation surface — human/executor already planned that ladder.

---

## Outside the inventory
- Superseded / non-pin A03 dirs: `20261029_160307` (old full), `20261030_101058` (fake 1-q), `20261030_101140` (real canary 1-q). Correctly not pinned; canary not evidence for the group.
- Extra gate files: `G1-20261030_101704.json` (also ok), older G1 gates from 2026-10-29. Live decision should cite `G1-20261030_101721.json` as in the handoff.
- G5 gate/result activity already on disk (`G5-20261030_100600.json`, A34–A37 folders). Out of G1 experiment-audit scope; relevant only as process race context for trajectory / fix_plan (already noted there).

---

## What I checked and found clean
- Count reconcile: debug8 8 qids = 8 prediction rows = metrics.n/n_scored; n_errors=0; no empty answers on any arm.
- Models: every row `reader_model` / `judge_model` match `configs/base.yaml`; `fallback_used=false` on manifests and rows.
- Settings: A02 `oracle` + oracle `data_sha256` `821a2034…`; A01/A03/A04 `s` + S sha `d6f21ea9…` matching on-disk data files.
- Calls: `real_calls=16=estimated_calls`; `cache_hits.write=0` on all four; A03 cold for the JSON fix commit.
- Expected values: A04=1/8; A01=5/8; A02=5/8; A03≠A01 (answers+labels); stop triggers not fired.
- A04 F-NONE: memory `(no records)`, abstain all non-abs, only ABS correct.
- A03 CoN: INSTR_CON in all 8 prompt sections; NOTE lines in reader_raw.
- A03 JSON: `json.loads` succeeds on all 8 memory blocks; old A03 pin and A01 memories are **not** JSON (`[id=s000 | …]`).
- Parent/closed-book inequality: no arm’s (answer, judge) vector equals another’s.
- Proxies: all `[]`; A01/A02/A04 relabel notes present; no unlabelled dense/rerank/graph stand-in on G1.
- No `answer_` strings inside reader `prompts.md` memory.
- Retrieval-empty / first-k fallback: A04 empty by design; A01/A03 full remapped session lists (same ids per qid); A02 short oracle lists — not the T05 `s000..s004`-only failure pattern as a silent fallback.
- Doubtful gold: `370a8ff4` / `0a995998` wrong on A01/A02/A03 as expected; not used as method evidence here.
- Prior BLOCKING “JSON inert” does **not** hold on pin `20261030_101354`.

---

**Verdict:** TRUSTWORTHY WITH CAVEATS — log G1 including A03 as CoN+JSON; continue toward G5. 
**Blocking:** None. 
**Report path:** `spec/stages/s02-debug-gate-s/audits/2026-10-30-audit-experiment-results-G1.md`
