# P1 — bigger pack on M (ERN CUR, union61 dev)

**Verdict:** larger packs raise gold-in-pack ALL (47 → 52 → 58) and tokens ≈2×/4×, but **accuracy stays at method CUR**. Neither arm clears the C1 gate (need net >5 on n=61).

| arm | n | correct | paired net vs CUR | med tokens_in | gold-in-pack ALL / P / A |
|-----|--:|--------:|------------------:|--------------:|-------------------------|
| Method CUR A75 | 61 | **37** | — | **27 789** | 47 / 8 / 6 |
| P1 pack2× | 61 | **38** | **+1** (wins 3 / losses 2) | **55 914** | **52 / 5 / 4** |
| P1 pack4× | 61 | **37** | **0** (wins 5 / losses 5) | **111 140** | **58 / 2 / 1** |

- Floor(61)≈5.0; operational noise ≤5/61. Both nets are noise.
- Runs: `S14-ERN-CURp1__union61_A75_pack2x__rep1` (112 calls), `…_pack4x__rep1` (112 calls). Packs: `S14-PACK-A75-M__union61-pack2x/20261206_195308`, `…-pack4x/20261206_195331`.
- Set status: **selected** (dev). Never scored on `fresh_v2`.

## Interpretation

More gold in the pack (ALL up to 58/61) did **not** lift ERN CUR above method. Contrast gold-only (+11): presence of gold alone is not enough when distractors remain — or method packing already captured the readable cases. Directional only; does not change F1 (gold-only gap still the main packing signal).

**Limitation (closeout):** because P1 reaches ALL **58**/61 with flat accuracy, the ERN oracle-at-k **+7/+8 on M** (S2) is read as a **position/set** effect (oracle session order / composition), **not** as evidence that gold presence was the missing factor.

## C1 gate

After P1: soft rem ≈**353** (≥300), but P1 did **not** beat CUR above noise → **C1 skipped**.
