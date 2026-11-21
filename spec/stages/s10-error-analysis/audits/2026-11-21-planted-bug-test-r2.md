sha256: d22f0370fa9f1c99f1a97366327a7b4793f5d26f74a41ea85ad478adcfb36df6

# planted-bug-test r2 — s10-error-analysis — 2026-11-21

Snapshot: commit `4bc31e9`; planted `.planted-mechanics/`; clean `artifacts/`; A72 `20261106_100918`.
Auditor: bc-8bad6c21-512c-5e6b-aeed-577e3d8c5565 (audit-base planted-bug retest r2).

## Verdict
**TRUSTWORTHY** — all four plant classes independently recoverable at BLOCKING on the re-planted throwaway copy.

Relative to r1: plant 3 (judge shift) is no longer a no-op; mixed yes/no batch with correct_stub cards yields two flipped labels that form a one-step circular shift of `[F,F,F,F,T,T,T,T]` → `[T,F,F,F,F,T,T,T]`.

## Plants found (all BLOCKING)

### #1 Wrong context (plant 2)
Card `hard30__A72__gpt4_9a159967` has donor `3a704032` `reader_context_ids` / `context_text`. Prediction ids for this qid match clean, not planted. `context_hash` stale vs text.

### #2 Gold remapped-id mis-mark (plant 1)
`hard30__A72__ba61f0b9` and `hard30__A72__gpt4_1e4a8aeb`: `gold_spans[].remapped_id` neighbour-shifted vs `zip(reader_context_ids, reader_context_ids_remapped)`. `«GOLD»` text marks remain correct.

### #3 Judge-label shift (plant 3)
Mixed batch of 8 (4 failures + 4 correct_stub). `ba61f0b9` planted True vs pred False; `67e0d0f2` stub planted False vs pred True. Vector = one-step right rotation of prediction labels. `judge_raw` still id-keyed originals.

### #4 Held-out leak (plant 4)
`val40__A72__a89d7624` has `injected_held_out_id: 06f04340` ∈ confirm150∖val40.

## Notes
- Substring false positive: held-out `gpt4_fe651585` vs hard30 `gpt4_fe651585_abs` — tokenize full qids.
- Quality plants 5–7 not in this handoff.

## Clean checks
449 byte-identical shared cards; A72 hard30 16/30 ⇒ 14 failures; hard30∩held=∅.
