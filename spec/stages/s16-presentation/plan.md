# plan — s16 presentation, mechanism and failure anatomy

**Status:** ACTIVE. Branch `cursor/s16-presentation-mechanism-9e75`, base `master`. Brief wins on conflict.  
**Claims:** `docs/audit/paper-core.md` (C1–C9). Reconstituted at stage start (file was missing); freeze this mapping for pre-regs.  
**Reader:** NEM only. **Held-out 110:** never. **CUR/TEMP prompt text:** unchanged.  
**Soft day:** approvals 1000 − reserve 100 ≈ 900 usable (UTC). Prefer finishing a whole phase before starting the next.

## 0. Pre-registration lock

Written **before any s16 LLM call**. Changing a rule after seeing results requires a dated entry in §12 Change-log with reason; the original rule stays visible.

Noise floors: **≤3/35**, **≤5/61**, **≤3/30**. Primary inference uses **per-question paired flips** (arm B − arm A) and a **question-clustered bootstrap 90% CI**. Replicate means are descriptive; they do not multiply n.

---

## Phase 0 — zero-call groundwork (no LLM)

| Deliverable | Output |
|-------------|--------|
| Turn-level position audit | `checks/p0-position-audit.md` (+ `.json`) |
| Fresh-set exposure count | `checks/p0-fresh-exposure.md` |
| Agent G0/G3 relabel | `checks/p0-agent-relabel.md` |
| Cost-scope table | `checks/p0-cost-scope.md` |
| Human judge sheet (10 items) | `artifacts/judge-sheet-dmitry.md` (labels hidden) |

**Prediction:** among ALL-gold wrongs, deeper gold / later answer turns associate with errors more on M than S.  
**Decision:** descriptive only (0-call); feeds Phase 1/6 design. Does not alone change C1–C9.  
**Claim link:** informs C3 / C9 design.

---

## Phase 1 — presentation factorial (priority 1) → C3, C1

### Setup

- Set: **union61 M**. Token budget: match **A72 method pack** mean tokens_in (state exact band in the pack manifest; target ±5% of method median).
- Factorial packs (new builder modes): gold position ∈ {**first**, **chrono**, **shuffled** (reuse s15 seed family), **last**} × fillers ∈ {**random** non-gold, **hard** = top-ranked non-gold from A72 retriever}.
- Plus practical arm: **A72 method pack reordered chronologically** (same sessions, date order) vs normal relevance order.

### Arms (NEM)

| Cell | Prompt | Reps |
|------|--------|-----:|
| 4 positions × 2 filler kinds | CUR | 2 |
| gold-first × random; chrono × random | TEMP | 2 |
| A72 method chrono-reorder vs A72 method normal | CUR, TEMP | 2 each |

### Pre-registered

| Item | Value |
|------|--------|
| **Prediction** | Gold-first and chrono beat shuffled/last by **>5/61** under CUR; hard fillers hurt more than random at matched count; chrono reorder of method A72 beats normal by **>5/61** or CI excludes 0. |
| **Decision rule** | Primary: mean paired Δ (treatment − shuffled or − normal A72) on union61; 90% qid-boot CI. **C3 supported** if any pre-registered position contrast’s CI excludes 0 and |Δ| > 5/61. **C3 not supported** if all such contrasts are within noise. Compare position effect size to TEMP−CUR on the same packs (descriptive). |
| **fresh_v2 gate** | If method **chrono − normal** on union61 supports C3, confirm on **fresh_v2 M A72**, CUR+TEMP × 2 reps (pre-registered confirmation). Else skip confirmation. |
| **Changes** | Supports C3 → strengthen “presentation matters” under C1. Falsifies C3 → weaken position rival; C1 then rests more on reading/mechanism (C5–C7). |

---

## Phase 2 — distraction dose curve (priority 2) → C2, C4

### Setup

- union61 M; **gold placed first**; random fillers: **0, 2, 5, 10, 20**.
- Also **0 and 10** with **hard** fillers.
- Token note: 0 = gold-only (short); higher doses approach A72 length — state tokens per dose.

### Arms

CUR × each dose × 2 reps (hard: 0 and 10 only).

### Pre-registered

| Item | Value |
|------|--------|
| **Prediction** | Accuracy falls **gradually** with filler count (C4); by 10–20 random fillers, CUR is within **5/61** of A72 method (C2). Hard fillers at 10 ≤ random at 10. |
| **Decision rule** | Fit descriptive curve (acc vs n_fillers). **C4 supported** if drop from 0→2 is **≤ half** of drop from 0→20 (no cliff at first distractors) **or** monotonic fade with ≥2 steps of ≥3/61. **C4 not supported** if 0→2 already lands within 5/61 of the 20-filler (or A72) level. **C2 reinforced** if dose≥10 mean within 5/61 of A72 CUR; **C2 weakened** if dose≥10 still ≥ gold-only − 5 and ≫ A72. |
| **Changes** | C4 supported → distraction is real alongside structure leak. C4 not supported → structure leak dominates C2. |

---

## Phase 3 — TEMP mechanism and safety (priority 3) → C5, C6

### New arm

**FREE-COT:** instruction = think step by step *briefly*, then answer; **no** listing requirement; **no** TEMP temporal/abstention rules; target output length ≈ TEMP (~150 tokens out). Wire as new prompt constant **without editing** CUR/TEMP strings. (Existing `INSTR_COT_V1` is a starting point; adjust only if needed to hit the length target — log prompt sha.)

### Arms

| Block | Set / pack | Arms | Reps |
|-------|------------|------|-----:|
| Dev | union61 M A72 | CUR, TEMP, SCRATCH, WORDS (**reuse s15**), FREE-COT × 2 | 2 for FREE-COT; reuse others |
| Confirm | fresh_v2 S A72, M A72 | SCRATCH, FREE-COT × 2 (CUR/TEMP exist) | 2 |
| Abs probe | all `_abs` **not** in held-out 110 | CUR, TEMP, SCRATCH, FREE-COT on S A72 & M A72 | 2 |

Abs probe: list reused vs newly run qids in the check. Safety metric = **over-answer rate** on `_abs`.

### Pre-registered

| Item | Value |
|------|--------|
| **Prediction** | FREE-COT ≈ CUR (within 5/61) and **below** SCRATCH/TEMP on union61; SCRATCH ≥ TEMP ≥ WORDS on TR; FREE-COT over-answer on `_abs` ≤ CUR. |
| **Decision rule** | On union61: **C6 supported** if FREE-COT − CUR CI excludes 0 and |Δ| > 5/61 **and** FREE-COT ≥ TEMP − 3/61. **C6 not supported** if FREE-COT within noise of CUR. **C5 reinforced** if SCRATCH − FREE-COT > 5/61 (listing beats mere CoT). Abs: **TEMP/SCRATCH/FREE-COT unsafe** if over-answer − CUR > 3 on the abs pool (or CI excludes 0 against CUR). Confirmation: same FREE-COT vs CUR rule on each fresh_v2 cell. |
| **Changes** | C6 supported → TEMP story is length/CoT; weaken C5. C6 not + SCRATCH>FREE-COT → C5 holds. Abs unsafe → limitation on TEMP family. |

---

## Phase 4 — reasoning (priority 4) → C7

### Arms

| Block | Detail |
|-------|--------|
| Dev | union61 A75: reasoning **off / low / high**, **rep 2** (rep 1 exists). Every “on” call must log **nonzero** `reasoning_tokens` or the arm **fails loudly**. |
| Confirm | fresh_v2 M A72: CUR off/low/high × 2 reps |
| Overlap | Per-qid matrix: TEMP win ∩ reasoning win ∩ FREE-COT win on shared qids |

### Pre-registered

| Item | Value |
|------|--------|
| **Prediction** | high − off > 5/61 on union61 A75 (mean of 2 reps); low − off ≤ 5/61; fresh_v2 confirms high − off CI excludes 0. Overlap with TEMP/FREE-COT is partial (<70% of high’s unique wins). |
| **Decision rule** | **C7 supported** if (high − off) CI excludes 0 and mean |Δ| > 5/61 on union61 **and** the fresh_v2 confirmation agrees (CI excludes 0 or same sign with |Δ| > 3/35). **C7 not supported** otherwise. Overlap ≥70% of high’s wins also fixed by TEMP → “same mechanism” note (does not alone flip C7). |
| **Changes** | C7 supported → reasoning is a real lever beside presentation. Not supported → drop R4 as headline. |

---

## Phase 5 — agents with gold open (priority 5) → C8

### Arms

G0 harness, **30** questions, 2 reps:

- **G0-seeded:** gold sessions already open in agent context at start; tools still available.
- Compare to existing **G0** and pack **CUR** on the same 30.

### Pre-registered

| Item | Value |
|------|--------|
| **Prediction** | G0-seeded within **3/30** of CUR; G0 stays ≪ CUR. |
| **Decision rule** | **C8 supported** if CUR − G0-seeded ≤ 3/30 (navigation was the gap). **C8 not supported** if CUR − G0-seeded > 3/30 (reading/composition still broken after open). |
| **Changes** | Supported → agent work focuses on navigation. Not → reading after open is the agent bottleneck. |

---

## Phase 6 — failure anatomy (priority 6) → C9

### Procedure

1. Collect wrongs from best NEM arms (**TEMP** and best Phase 1 cell) on union61 + fresh_v2 where **all gold in pack**.
2. Primary cause label via judge model (one of: missed evidence; wrong count/agg; wrong date/order; outdated value; over-abs/over-ans; question misread; judge/gold problem).
3. Hand-check **20**; report agreement.
4. Emit **3–5 new hypotheses**, each with verdict **test next / defer / drop** and cheapest test.

### Pre-registered

| Item | Value |
|------|--------|
| **Prediction** | MS+TR dominate residual errors; ≥2 actionable hypotheses survive. |
| **Decision rule** | **C9 supported** if a single primary cause covers ≥30% of labeled wrongs **or** ≥3 typed hypotheses are listed with cheapest tests. Distribution is reported regardless. |
| **Changes** | Feeds next stage backlog; does not silently drop ideas. |

---

## Cost sketch (NEM, ~1.7 calls/qid usable)

| Phase | Rough usable calls | Notes |
|-------|-------------------:|-------|
| 0 | 0 | |
| 1 | ~8×61×2 + chrono 4×61×2 ≈ **1500** | may span 2 soft days; factorial first |
| 2 | ~7×61×2 ≈ **850** | |
| 3 | FREE-COT 61×2 + confirm 2×35×2×2 + abs pool ≈ **600–900** | reuse s15 |
| 4 | union61 rep2×3 + fresh 35×3×2 ≈ **400** | |
| 5 | 30×2 ≈ **100** | |
| 6 | judge labels only | small |

Run **in priority order**; stop cleanly at day boundary.

## Layout

```
docs/audit/paper-core.md
spec/stages/s16-presentation/
  brief.md
  plan.md
  s16-report.md          # after phases
  checks/p0-*.md
  checks/p1-*.md …
  artifacts/judge-sheet-dmitry.md
scripts/s16_*.py
```

## Change-log

| When (UTC) | Change | Why |
|------------|--------|-----|
| 2026-12-11 | Created plan + reconstituted `docs/audit/paper-core.md` | Brief required C1–C9 mapping; file was absent on master |
| 2026-12-16 | Dose builder: uncapped filler pool (`k=64`); re-run dose 5/10/20 random + dose10 hard as tag `p2b`. Decision rules unchanged. | First dose packs capped fillers at method session count (~5), so dose5/10/20 were identical; curve invalid above 2 fillers. |
