# m-eval-report — s11-m-eval

**Status:** closed for scored work. Trajectory **ADJUST** → hygiene applied (`audits/2026-11-23-audit-trajectory-close.md`). No further OpenRouter spend planned.  
**Pins:** real folders only (`checks/accuracy-table-m-union61.json`). Fake siblings exist and must not be scored.  
**UTC spend:** ≈431 (2026-11-21) + 789 (2026-11-22) + Day-3 ledger **710**/1000; soft ≤800/day; `LME_ALLOW_PAID=0`.

---

## Direct answers (Vision)

1. **S→M on the same 61 ids.** Frozen A72-M is **36/61 (0.590)** vs reconstructed S union61 **40/61 (0.656)** (−6.6 pt). Cheap Tier A arms on M sit in a **~43–61%** band (best A62 37/61; weak A63 26/61). On the shared hard30 screen, every compared arm drops vs its S hard30 pin (A72 −6.7 pt, A82 −13.3 pt). **n=61; pairwise M deltas of a few points are within ~6 pt SE — do not crown a winner.**

2. **Did ASM/retrieval rise on M?** **Yes on the A72 hard30-id screen.** S wave1: ASM **5/14** fails (36%). M deep codes on the same 30-id slice: ASM **11/16** fails (69%). Full M A72 (all 61): ASM **14/25**. A82 M: **17/26**. Example below. Question-level and arm-level kept apart (`checks/s-vs-m-a72-hard30-categories.json`).

3. **Expensive / `pre` cost.** Native A61 smoke1 **56 calls**, parse stubs → **no native scale**. Native A59 smoke1 **failed** twice. **A59-pre** smoke1 **11** / **A18-pre** smoke1 **69** correct. EVREC@P=50: any **0.967** / all **0.934**. S6 debug8: **A61-pre 5/8** (64 calls) and **A59-pre 5/8** (84 calls) — both **tie A72 5/8 → NO_SCALE** (`checks/s6-pre-debug8-scale.json`). No `pre` union61.

4. **Carry forward / dead / later.** Carry: **A72**, **A62**, **A64/A05/A47/A82**. Screen-only S for A82/A75/A81. Dead this window: **native A59**, **native A61 scale**, **`pre` scale**, weak Tier B (**A50/A78/A76** all ≤32/61). Built for later: native writer fixes, A22/A77.

---

## What we know (observations)

### Accuracy table (REAL `m_union61` only)

| Arm | Run | Correct | Acc | Calls |
|---|---|---|---|---|
| A62 | `…/20261122_020710` | 37/61 | 0.607 | 69 |
| A72 | `…/20261121_204850` | 36/61 | 0.590 | 69 |
| A64 | `…/20261122_022126` | 36/61 | 0.590 | 69 |
| A05 | `…/20261122_014329` | 35/61 | 0.574 | 69 |
| A47 | `…/20261122_014924` | 35/61 | 0.574 | 69 |
| A82 | `…/20261122_000607` | 35/61 | 0.574 | 69 |
| A48 | `…/20261122_015530` | 34/61 | 0.557 | 69 |
| A81 | `…/20261121_225445` | 34/61 | 0.557 | 69 |
| A74 | `…/20261123_004209` | 34/61 | 0.557 | 69 |
| A75 | `…/20261121_224720` | 33/61 | 0.541 | 69 |
| A78 | `…/20261123_032719` | 32/61 | 0.525 | 175 |
| A50 | `…/20261123_031538` | 31/61 | 0.508 | 122 |
| A30 | `…/20261122_022725` | 30/61 | 0.492 | 122 |
| A76 | `…/20261123_051941` | 30/61 | 0.492 | 122 |
| A63 | `…/20261122_021325` | 26/61 | 0.426 | 69 |

Reader/judge: free nemotron VL / Ultra; A72-M reader frozen to S A72 prompts. Batch judge 8. Packed `prompts.md` + `reader_raw` present on scored runs (validity audit).

### S comparison (honest scope)

| Arm | S pin | S score | M hard30 slice | Note |
|---|---|---|---|---|
| A72 | val40∪hard30 reconstructed | **40/61 (0.656)** | 14/30 (0.467) vs S hard30 16/30 | Only arm with full-61 S |
| A82 | hard30 18/30 | screen | 14/30 (0.467) | No S val40 |
| A75 | hard30 14/30 | screen | 12/30 (0.400) | No S val40 |
| A81 | hard30 14/30 | screen | 12/30 (0.400) | No S val40 |
| A62 | hard30 17/30 | screen | 14/30 (0.467) | |

Validity caveats applied: fake 61/61 folders excluded; A82/A75/A81 labelled **hard30-screen**; Day-1 cost from manifests / fix_plan, not today’s rolling `budget_day.json` alone.

### Retrieval ceiling (0-request)

EVREC hybrid on `m_union61` (not an accuracy number): P50 any **0.967** / all **0.934** — pass stop rule before write spend.

### Error cards (S7 wave1)

- 85 deterministic cards (deep A72+A82 + unique light losses). Blind open-coding 8 batches.  
- Quality audit: **TRUSTWORTHY WITH CAVEATS**, 0/10 unsupported quotes.
- Second-rater (Cursor, 0 OR): Cohen's κ **1.000** on 25 (25/25); stop &lt;0.4 clear.  
- Mapped primaries (s10 seed map): **ASM 39, TEMP 11, OVER-ABS 10, OVER-ANS 9, AGG 8, STALE 6, GOLD 2**.  
- **A72 arm-level (all 61):** ASM 14, AGG 3, OVER-ANS 3, OVER-ABS 2, TEMP 2, GOLD 1 (of 25 fails).  
- **A82 arm-level (all 61):** ASM 17, TEMP 3, AGG 2, … (of 26 fails).  
- **A72 hard30-id S→M (paired screen):** S ASM 5/14 → M ASM 11/16; fails-both 11 ids; only-M fails 5; only-S fails 3.

**Example (A72 / `06878be2`, ASM / RET-MISS).** `gold_status: GOLD_ABSENT`; auto `assembly_drop`. Reader invents a photography-accessory answer from non-gold context (`reader_raw` begins “Based on your photography setup…”). Coder: gold evidence not in packed context — retrieval miss, not reader arithmetic.

### Cost (ledger vs estimate)

| Kind | Estimate (harness) | Real calls | Note |
|---|---|---|---|
| Typical Tier A union61 | 122 | **69** | batch judge 8 |
| A30 union61 | 183 | **122** | extra query calls |
| A61 native smoke1 | ~55 | **56** | success; empty L1/L2 stubs → no scale |
| A59 native smoke1 | ~96 | 56 then 18 | **validation_failed** ×2 |
| A59-pre smoke1 | ~12 | **11** | success |
| A18-pre smoke1 | ~69 | **69** | success |
| A61-pre debug8 | 64 | **64** | 5/8 = A72; NO_SCALE |
| A59-pre debug8 | 56 fake / 96 est | **84** | 5/8 = A72; NO_SCALE |
| A74 union61 | 69 | **69** | 34/61 |
| Day 2026-11-22 ledger | ≤800 soft / 1000 hard | **789** | A74 deferred |
| Day 2026-11-23 ledger | ≤800 soft / 1000 hard | **710** | A74+S6+Tier B complete |

---

## Reasoning

On S, s10 found retrieval near-saturated and the reader as the bottleneck. M multiplies history (~500 sessions). EVREC@50 still high, so gold is usually *findable* in the top-50 hybrid pool — but the **packed reader context** after k=5 (and assembly) often drops gold (`GOLD_ABSENT` / RET-MISS cards). That is why ASM dominates A72/A82 failure cards even when pool-level EVREC looks fine.

Accuracy bands are tight. Claiming “A62 beats A72 on M” from 37 vs 36 is noise. The hard30 screen shows a consistent S→M drop for every arm we can pair — enough to say **M hurts these cheap hybrid readers**, not enough to rank methods finely.

Expensive native write on M is either **too fragile on free VL** (A59) or **parse-dirty** (A61). The `pre` path cleared cost/EVREC gates but **debug8 did not beat A72** (both 5/8) — same miss pattern as A72 on the three fail ids — so there is no evidence to scale `pre` this window.

---

## Conclusion (confidence)

| Claim | Confidence | Would change if… |
|---|---|---|
| A72-M is a trustworthy frozen baseline for later replay | **High** | validity caveats violated (fake pin, missing contexts) |
| Cheap arms lose ~7–13 pt on hard30 vs S | **Medium-high** | S val40 runs appear for A82/A75/A81 and reverse the story |
| ASM share of A72 hard30-id failures rose S→M (5/14 → 11/16) | **Medium-high** (small n; different coding waves) | re-code S+M with one taxonomy pass |
| Native A59/A61 not scalable this window | **High** | free-route stability + parse fix |
| `pre` usable at scale | **Low this window** | a later debug8 (or better writer) beats A72 on the same 8 ids |

**Recommendations:** (1) Keep A72 contexts for reader-replay. (2) Prefer A62/A64-style hybrids for M pilots; drop A63 and Tier B weak arms. (3) Do **not** scale `pre` without a clear debug8 win. (4) Do not advertise full-61 S for hard30-only arms.

---

## Open / next

1. Reader-replay stage: freeze A72-M pin `results/lme/A72__m_union61/20261121_204850`.
2. Optional later: light-code A74/Tier B unique losses (not required for Vision 2).
