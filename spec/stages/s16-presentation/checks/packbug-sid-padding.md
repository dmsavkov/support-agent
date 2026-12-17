# Pack builder bug — unpadded `s{i}` vs A72 `s000` store keys

**Status: confirmed. Builder fixed; prior gold_fill / factorial / dose absolute scores INVALID until re-run.**

## Finding (PR #39 audit)

`scripts/s15_build_dev_packs.py` and `scripts/s16_build_presentation_packs.py` mapped history index `i` → `f"s{i}"`, but A72 `items/*.store.jsonl` keys are zero-padded (`s000`, …). `_render` then missed store/dates → empty `[id=s0 | unknown date]` bodies for gold indices `<100`.

Reproduced: gold_fill 30 empty sessions; dose0 31; each `pres_*` ~31; S14 method/gold-only and s16 `a72_chrono` **0** empty (those use already-padded method remapped ids).

28/61 union61 questions had ≥1 gold evidence index `<100`. Dose0 CUR 31.0 vs gold-only 45 is explained by missing gold text, not (only) distraction.

## Fix (this branch)

- Remap with `s{i:03d}`.
- `_render` refuses missing store keys and empty gold bodies.
- `tests/test_pack_sid_padding.py`.
- Packs rebuilt under new timestamps (0 LLM).

## What still needs LLM re-runs

Cannot “just re-judge”: readers answered without gold text. Batch judge in today’s **72** leftover calls does **not** fit.

Minimal controls after rollover (~usable/day ≈950):

| Cell | Est. calls |
|------|----------:|
| S15 gold_fill CUR+TEMP ×2 | ~400 |
| S16 dose0/2/10 CUR ×2 | ~330 |
| Optional full P1 factorial | large |

Until those land: **do not cite** gold_fill / dose / factorial absolute scores as perfect-retrieval ceilings. Chrono-reorder null (0 empty bodies) remains the clean position evidence.

## Score recalculation

Rebuild packs ≠ new scores. Re-run readers on fixed packs, then re-score with existing `s16_p1_score.py` / `s16_p2_score.py` (and s15 B2).
