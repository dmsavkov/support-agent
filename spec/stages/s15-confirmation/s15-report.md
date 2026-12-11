# s15 confirmation report

Four cheap checks after s14 closeout. **ERN free route 404 — ERN arms halted; all new cells are NEM-only.** Phase C skipped. Labels below are **proposals only** — `closeout-report.md` was not edited.

## 1. One-line verdicts

| Phase | Verdict |
|-------|---------|
| **A** | TEMP−CUR v1(+1) vs v2(+23) gap is **explained by set composition** (M packs + MS/TR share); Phase C not run. |
| **B1** | No-context non-`_abs` **0/52** → **contamination ruled out** for NEM on union61. |
| **B2** | Gold-only +10 over A72 **does not survive** random fillers (gold_fill CUR **31.5** ≈ A72 **35**, within noise) → structure leak was the “ceiling”. |
| **B3** | TEMP−CUR on union61 A72 is **+1.5 (noise)**; any TR lift is **mostly scratchpad**, not TEMP wording. |
| **C** | **Skipped** (A explained). |

## 2. Proposed label / limitation changes (diff-style; do not apply silently)

```diff
 F1 | reading, not finding / packing headroom | holds
-  Basis: S2 + gold-only; gap still open.
+  Basis: S2 + gold-only still show a reading gap, but s15 gold_fill
+  (gold + random haystack fillers to A72 session count) puts NEM CUR at
+  31.5/61 vs A72 method 35/61 and gold-only 45/61. Propose: keep label
+  **holds**, revise ceiling text — cite gold_fill (≈ method) as the real
+  “perfect retrieval” upper bound; treat gold-only +10/+13 as structure-leak
+  inflated, not packing headroom.

 F2 | prompt fixes do not survive confirmation | refuted on fresh_v2
-  (unchanged label)
+  Keep **refuted on fresh_v2** (qid-boot CI still the confirmation unit).
+  Propose addenda: (1) Phase A — v1 vs v2 magnitude gap is composition
+  (M + MS/TR), not an unexplained setup bug; (2) Phase C not required;
+  (3) on selected union61, TEMP−CUR mean +1.5 ≤5/61 noise; (4) B3 —
+  working ingredient looks like scratchpad listing, not temporal wording.
+  Do **not** upgrade the label via a fresh_v3 run.

 F3 | stronger reader removes most failures | weakened
+  No s15 change (ERN halted). Note: cannot re-confirm ERN cells in s15.

 F4 | extraction / write-time | refuted (X1/X2 as accuracy win)
+  No s15 change.

 Limitations / threats
-  Gold-only structure leak | Flagged via type split
+  Gold-only structure leak | **Confirmed (s15 B2)** — gold_fill ≈ method;
+    gold-only magnitude not a usable F1 ceiling.
+  ERN free model unavailable (2026-12-10) | s15 ERN arms halted; NEM-only
+  union61 TEMP effect | within replicate noise on A72 (s15 B3)
+  Selection contamination (union61) | **Ruled out** for NEM (s15 B1
+    non-`_abs` 0/52)
```

## 3. Results tables

### Phase A (0 LLM calls)

| pool | TEMP−CUR net | note |
|------|-------------:|------|
| fresh_v1 NEM | +1 | S-only |
| fresh_v2 all cells | +23 | M share of net 0.61; MS+TR share 0.78 |
| fresh_v2 S only (NEM+ERN) | +9 | |
| Fairer S: v1 NEM / v2 NEM S / v2 ERN S | +1 / +3 / +6 | |

### Phase B1 — no context (CUR, 1 rep)

| model | all | non-`_abs` | `_abs` correct abstain | real_calls | tokens_in / out |
|-------|----:|-----------:|-----------------------:|-----------:|----------------:|
| NEM | 9/61 | **0/52** | **9/9** | 61 | 10540 / 1464 |
| ERN | — | — | — | 0 | halted (404) |

Non-`_abs` questions answered correctly without context: **none**.

### Phase B2 — gold + random fillers (2 reps)

| arm | r1 | r2 | mean | real_calls | tokens_in | tokens_out r1/r2 |
|-----|---:|---:|-----:|-----------:|----------:|-----------------:|
| CUR gold_fill | 32 | 31 | **31.5** | 98 / 96 | 723343 | 1744 / 1523 |
| TEMP gold_fill | 34 | 35 | **34.5** | 102 / 100 | 726088 | 8597 / 8731 |
| CUR A72 method (existing) | 35 | — | 35 | 106 | 883807 | 1885 |
| CUR A75 gold-only (existing) | 45 | — | 45 | 113 | — | — |

Surviving fraction of gold-only gain (+10): **~0** (gold_fill within noise of A72).

### Phase B3 — TEMP ablation on A72 (2 reps; CUR reused)

| arm | r1 | r2 | mean | Δ vs CUR | real_calls | tokens_out r1/r2 |
|-----|---:|---:|-----:|---------:|-----------:|-----------------:|
| CUR | 35 | — | 35.0 | 0 | 106 | 1885 |
| TEMP | 35 | 38 | 36.5 | +1.5 | 109 / 108 | 10476 / 9036 |
| SCRATCH | 39 | 35 | 37.0 | +2.0 | 106 / 106 | 7136 / 6997 |
| WORDS | 35 | 32 | 33.5 | −1.5 | 111 / 111 | 2252 / 2185 |

Temporal-reasoning means: CUR 4.0 / TEMP 6.5 / SCRATCH 7.0 / WORDS 3.5 (per 16).

## 4. Still open

- Type-mix skew addendum (0 calls): `checks/type-mix-skew.md` — **no winner flips**; three noise-threshold crossings only (ERN TEMP−CUR M A72/A75; gold_fill−A72). TVD vs natural: fresh_v1 0.038, fresh_v2 0.026, union61 0.075.
- ERN s15 cells (B1–B3) if a free ERN route returns — not substituted.
- Optional: one more gold_fill replicate family on a second reader, or a matched token-budget filler pack (this run matched **session count**).
- F2 mechanism on **fresh** sets: scratchpad-only vs TEMP-full was only measured on union61.
- Human V11 judge spot-check (carried from s14 Phase 0).
- Whether to rewrite closeout F1 ceiling text after review of these proposals.

## Appendix — paths

- Plan / brief: `spec/stages/s15-confirmation/plan.md`, `brief.md`
- Phase A: `checks/phase-a-v1-vs-v2.md`, `.json`
- B1: `checks/b1-noctx.md`
- B2: `checks/b2-gold-fill.md`
- B3: `checks/b3-temp-ablation.md`
- ERN halt: `checks/ern-halt.md`
- Type-mix skew: `checks/type-mix-skew.md`, `.json`; script `scripts/s15_type_mix_skew.py`
- Runs under `results/lme/S14-NEM-{CUR,TEMP}b{1,2,3}*`, `S14-NEM-{SCRATCH,WORDS}b3*`, packs `S15-PACK-A72-M__union61_A72_gold_fill`, `S14-PACK-A72-M__union61`
