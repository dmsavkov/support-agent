# s14 closeout report (SC-5 / A13)

**Stage:** `spec/stages/s14-closeout/` · **Day 7 / Phase 6** (UTC 2026-12-06) · Branch `cursor/s14-closeout-plan-9e75` · **No merge to master.**

This report labels Findings 1–4 and threats to validity from audited runs. Headlines use **fresh_v2** (`set_status: clean`) only. Selected sets (union61, hard30, dev_x30) are diagnostic. Cost = usable LLM calls including judge unless noted. Noise floor: **floor(n)=0.082·n**. Open Dmitry Q: `arm-S3` F-link (**F1/F3 vs F2**).

Ledger: `findings-ledger.md` / `.json`. Day spend: `checks/days1-6-ledger.md`. Phase 6 freeze: `checks/phase6-freeze-2026-12-05.md`.

---

## Finding labels (lead)

| Finding | Label | One-line basis |
|---------|-------|----------------|
| **F1 — reading, not finding (S)** | **directional** | S2 all-rows oracle headroom small on NEM; ERN S +2/+4 vs method with bound > floor — not confirmed saturation. ALL-gold ordering cells often “no gain”. |
| **F1 / packing on M** | **directional** | S2 ERN M all-rows nets **+5…+10** (retrieval headroom). Gold-only union61 CUR: NEM +13, ERN +11 vs method (>> floor). Q3 reader inside floor. |
| **F2 — prompt fixes on clean sets** | **directional → leaning confirmed (TEMP/NEM)** | HL1 TEMP NEM ×2 on fresh_v2: S **24–25**/35, M72 **18–19**, M75 **19–20** vs CUR **13–22** (nets ≈+3…+7, > floor; stable across reps). ERN TEMP / R4 still running. s13 TEMP-on-fresh_v1 remains unsupported. |
| **F3 — stronger reader (ERN)** | **directional → leaning confirmed on M** | fresh_v2 CUR: ERN beats NEM on M (e.g. A72 20–23 vs 14–15); S weaker (+2–4). Both readers have ≥2 replicates. Exact paired ALL-gold sign tests: see `checks/r1/`. |
| **F4 — extraction / write-time** | **refuted (as-run) for X1/X2 gain** | X1/X2 extract recall high, but TEMP-on-notes **19/30** and **20/30** vs method TEMP **23/30** (worse beyond floor). Write-time / X5–X7 deferred — budget. |

---

## 1. Finding 1 — reading vs finding

### What we know
- **S2 oracle-at-same-k** (fresh_v2, CUR): reports in `checks/s2/`. NEM all-rows nets −1…+2 (mostly ≤ floor). ERN all-rows S +2…+4; M A72 +5…+8; M A75 +7…+10 (bounds > floor → headroom not excluded).
- **S3 noise** (`checks/s3/`): NEM — length does not hurt; ERN — no harm shown (underpowered). **Open:** F-link F1/F3 vs F2.
- **Gold-only** A75 union61 (Day 6): NEM 45/61 (+13), ERN 48/61 (+11) vs method CUR.

### Label
**Directional** on S (reader errors with evidence present; saturation not confirmed). **Directional** that M still has retrieval/packing headroom (ERN S2 + gold-only).

---

## 2. Finding 2 — prompts on clean confirmation

### What we know
- s13: TEMP not supported on fresh_v1 (retired).
- Phase 6 HL1 TEMP NEM **×2** on fresh_v2: S 24–25, M72 18–19, M75 19–20 (`checks/hl1/TEMP-NEM-both-reps.md`); flips ≤1 row between reps.
- R4-low NEM on union61 (diagnostic): +5 on A75 (at floor); R4-high +3 vs low (inside floor) → freeze **low** for fresh_v2 (in flight on fresh_v2).

### Label
**Directional / leaning confirmed** for TEMP on NEM/fresh_v2 (two replicates, lift > floor). Hold full **confirmed** until ERN TEMP and optional blind-rater.

---

## 3. Finding 3 — stronger reader

### What we know (fresh_v2 CUR, correct/35)

| pack | NEM r1 | NEM r2 | ERN r1 | ERN r2 |
|------|-------:|-------:|-------:|-------:|
| S A72 | 21 | 22 | 23 | 25 |
| M A72 | 15 | 14 | 20 | 23 |
| M A75 | 15 | 13 | 21 | 18 |

Cost ~59–69 usable calls per 35-row arm. ERN 429 retries inflate wall time, not soft spend the same way.

### Label
**Directional**, stronger on M than S. Treat as **confirmed on M** only after the R1 paired ALL-gold tables in `checks/r1/` are read as passing A6; this closeout cites the raw scores above.

---

## 4. Finding 4 — packing, extraction, agents

### What we know
- X1/X2: high extract recall; compose below method TEMP (`checks/x1/`, `checks/x2/`, `checks/x-loss/`).
- Q1–Q8 screen: only Q3 to reader; net 0 ERN / +2 NEM (inside floor). Q4/Q5 flat. Q2/Q6/Q8 deferred (planner).
- G0 7/30; G3 9/30 (+2, inside floor).
- X5/X6/S4/G1/C1/W1: **deferred — budget (tier 3 / cut)**.

### Label
Extraction-as-notes **refuted** as an accuracy win on dev_x30. Agent tools **no confirmed gain**. M packing headroom remains (F1).

---

## 5. Residual taxonomy (reader / extract errors)

| Bucket | Where seen |
|--------|------------|
| Retrieval miss (gold absent/partial in pack) | S2 ceiling rows; gold-only ABSENT/PARTIAL 4/61 |
| Evidence in pack, wrong/abstain answer | S2 ALL-gold discordants; NEM over-abstention on S (R1 notes) |
| Extract dropped operand | X1/X2 coffee-mug qty; cough timeline (`checks/x-loss/`) |
| Wrong compose / judge fragility | X1 `ef9cf60a`; `_abs` answered instead of abstain |
| Wrong item / double-count | X1 plants 4 vs gold 3 |
| Agent never opens evidence | G0/G3 `evidence_not_opened` dominant |

---

## 6. Threats to validity

| Threat | Status |
|--------|--------|
| Judge errors / hedged answers | Known; Ultra free; false positives noted in R1 audit |
| Selection contamination | Mitigated: headlines = fresh_v2 only; leak guard |
| Run-to-run noise | floor(n); replicates; NEM R1 rep2 ±1–2 rows |
| Embedding truncation | V6 audit mandatory; S4 screen cut (no runner) |
| Silent fallbacks | Query fallback logging; Q6 not re-run |
| Fake/cached / wrong model | Pack-only excluded; ERN `INVALID_MODEL` stop; dirty-tree refuse |
| Daily soft leftover lost | Confirmed Day 6; Phase 6 still got full Day-7 900 |

---

## 7. Phase 6 execution (live)

| Step | Status |
|------|--------|
| NEM R1 rep2 | **done** (`checks/r1/NEM-R1-rep2.md`) |
| HL1 TEMP NEM ×2 | **done** (S 24–25, M72 18–19, M75 19–20) |
| HL1 TEMP ERN ×1 | **in flight** (rep2 cut — budget; soft ~328 at start of ERN block) |
| Final R4-low on fresh_v2 | **queued** after ERN TEMP (as many packs as soft allows) |
| Blind-rater | not run this closeout (tooling) — flips tables only |

Soft remaining tracked in `attempts-2026-12-06.jsonl`.

---

## 8. Cost sketch (usable calls, incl. judge)

| Block | ~calls |
|-------|-------:|
| Days 1–6 scored work | ≈4900 |
| Phase 6 NEM R1 rep2 | ≈186 |
| Phase 6 HL1 TEMP (NEM×2 + ERN as fit) | ≈370–550 |
| Phase 6 R4-low | ≈0–186 |
| **7-day soft capacity** | **≈6300** |

---

## 9. Open questions

1. **Dmitry:** `arm-S3.md` finding link — **F1/F3 or F2**?
2. Does TEMP ERN on fresh_v2 replicate the NEM TEMP lift?
3. Does R4-low on fresh_v2 hold the union61 diagnostic +5?
4. Reopen X5/X6/Q2 planners only if Dmitry reopens Tier 3.

---

## 10. Methods deferred (tier 3 / cut)

G1a/G1b, G2, C1, X3/X4/X5/X6/X7, W1, S3 1M, S4, S5, L1/L2, NEM-extractor X, Q2/Q6/Q8 planners — **deferred — budget**. See `methods.md` status column and `fix_plan.md` §F.
