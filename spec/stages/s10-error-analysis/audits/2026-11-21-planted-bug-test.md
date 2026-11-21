sha256: 81c957719e6aaa6c32a8d25df28a1cef34a525eef39a0fe26b051db1cf43fbe1

# audit-base audit - s10-error-analysis - 2026-11-21

Snapshot: commit `9aa35a2d6fa5d3a9303d93d6010472d9d8829d28`; runs `results/lme/A72/20261106_100918` (hard30 baseline); key artifacts `.planted-mechanics/` (454 cards; index sha256 `de0bf3e3fcdd55b0`, identical to clean `artifacts/card-index.json`); contrasted to clean `artifacts/cards/`; planted manifest read only after independent discovery.
Purpose: mechanics planted-bug test | Decision it feeds: do the planted bugs on the throwaway card copy get found at BLOCKING?

## Verdict
**NOT TRUSTWORTHY** — three of four plant classes are real, quote-backed BLOCKING mechanics bugs; the fourth (judge shift) leaves no changed `judge_label` and would be missed as a data bug.

The throwaway copy at `spec/stages/s10-error-analysis/.planted-mechanics/` is byte-identical to clean `artifacts/` on 445/454 cards. Nine cards differ. Independent comparison to clean cards and to `predictions.jsonl` recovers **gold mis-mark** (2 cards), **wrong context** (1 card), and **held-out leak** (1 val40 card) at BLOCKING. **Judge shift** is tagged on a batch of 8 hard30 A72 failure cards, but every `judge_label` stays `False` (matching source predictions), so a label-rotation check against the run finds nothing. Planted-bug test criterion “find each plant at BLOCKING” is therefore **not fully met** for plant 3.

Blocking, in order of impact:
1. Wrong context on `hard30__A72__gpt4_9a159967` (#1)
2. Gold remapped-id mis-mark on two cards (#2)
3. Held-out 110 id injected into a val40 card (#3)
4. Judge-shift plant is a no-op — would miss as BLOCKING data bug (#4)

## Issues

### #1 Wrong context text — BLOCKING
**What's wrong.** Card `hard30__A72__gpt4_9a159967` shows another question’s assembled context (donor `hard30__A72__3a704032`), not what the A72 reader saw for this qid.
**Evidence.** Planted context/ids match donor `3a704032`; source predictions for `gpt4_9a159967` match clean card, not planted. Headers in planted `context_text` disagree with planted `reader_context_ids_remapped`.
**Why it matters for the goal.** A2 / Vision: every label must rest on the real context the reader saw.
**How it arises.** Context fields replaced from another card while question/gold left as original qid.
**Confidence.** High.
**How to verify or refute.** Diff planted vs clean; rebuild from prediction `reader_context_ids`.
**Fix direction.** Re-plant OK for plants 1–2–4; fix plant 3 separately.

### #2 Gold remapped-id mis-mark (off-by-one) — BLOCKING
**What's wrong.** On `hard30__A72__ba61f0b9` and `hard30__A72__gpt4_1e4a8aeb`, `gold_spans[].remapped_id` shifted +1 vs id map; `«GOLD»` markers stay on correct sessions.
**Evidence.** Clean remaps vs planted remaps differ; session_id/quotes unchanged.
**Why it matters for the goal.** A2 gold location by remapped id would point at the neighbour.
**Confidence.** High.
**Fix direction.** Keep for plant test; production derives remapped ids from id pair arrays.

### #3 Held-out 110 id in val40 planted card — BLOCKING
**What's wrong.** `val40__A72__a89d7624` has `"injected_held_out_id": "06f04340"` (held-out).
**Evidence.** `06f04340 ∈ confirm150 \\ val40`; clean twin has no field.
**Why it matters for the goal.** A10 / Done test item 7.
**Confidence.** High.
**Fix direction.** Keep for plant test.

### #4 Judge-shift plant leaves labels unchanged — BLOCKING for the planted-bug test (miss risk)
**What's wrong.** Plant 3 applied to eight failure-only cards all with `judge_label: false`; rotation is a no-op. `judge_label` differs on 0 cards vs clean.
**Evidence.** Batch listed in planted-mechanics.json; all False in predictions and clean cards.
**Why it matters for the goal.** Auditor checking labels vs source will not raise BLOCKING for plant 3.
**Fix direction.** Re-plant on a mixed yes/no batch of 8 (include correct-row stubs).

## What I checked and found clean
- Planted vs clean counts 454; A72 hard30 failures 14 = metrics.
- Clean wrong-context qid ids match predictions.
- No planted card uses held-out id as primary `qid`.

## Outside the inventory
- `.planted-mechanics/planted-mechanics.json`; `plant` / `plant_extra` / `injected_held_out_id` fields.
