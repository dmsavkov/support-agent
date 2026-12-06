# s14 closeout report (SC-5 / A13)

**Stage:** `spec/stages/s14-closeout/` · **Day 7 / Phase 6** (UTC 2026-12-06) · Branch `cursor/s14-closeout-plan-9e75` · **No merge to master.**

This report labels Findings 1–4 and threats to validity from audited runs. Headlines use **fresh_v2** (`set_status: clean`) only. Selected sets (union61, hard30, dev_x30) are diagnostic. Cost = usable LLM calls including judge unless noted.

**Noise rule (post-freeze):** replicate swings on fresh_v2 were **±3/35**, larger than floor(n)=0.082·n (2.87 at n=35). Treat single-run deltas **≤3/35** or **≤5/61** as noise. **Main findings** under this rule: **gold-only** CUR A75 union61 (**+13** NEM / **+11** ERN vs method) and **R4 off→high** NEM A75 union61 (**+8**). Smaller single-run lifts (TEMP, R4-low, ERN−NEM on S) stay directional only.

Open Dmitry Q: `arm-S3` F-link (**F1/F3 vs F2**).

Ledger: `findings-ledger.md` / `.json`. Day spend: `checks/days1-6-ledger.md`. Phase 6 freeze: `checks/phase6-freeze-2026-12-05.md`.

---

## Finding labels (lead)

| Finding | Label | One-line basis |
|---------|-------|----------------|
| **F1 — packing / gold-only (main)** | **confirmed (selected set)** | Gold-only A75 union61: NEM **45/61 (+13)**, ERN **48/61 (+11)** vs method — both >> 5/61 noise. S2 ERN M all-rows +5…+10 directional on clean. |
| **F1 — reading on S** | **directional** | S2 NEM nets inside noise; ERN S +2/+4 ≤ noise under ±3 rule. |
| **F2 — TEMP / R4 prompts** | **directional** | TEMP NEM ×2 lifts often +3…+7 (borderline vs ±3); R4-low fresh_v2 A75 **19** = TEMP, not above. Not a main finding under the ±3 rule. |
| **F3 — stronger reader (ERN)** | **directional on M** | CUR M gaps often >3 rows; S gaps ≤3. **ERN R3 did produce reasoning_tokens (33→56)** — ERN vs NEM-reasoning is a fair mechanism comparison (`checks/r3/ERN-reasoning-tokens.md`). ERN R4 never bought. |
| **F3 / R4 off→high (main)** | **signal on selected** | NEM R4-high A75 union61 **40/61** vs off **32/61 (+8)** > 5/61. R4-high vs low +3 = noise; freeze stayed low for clean. |
| **F4 — extraction / write-time** | **refuted (as-run) for X1/X2 gain** | Notes TEMP **19/30** / **20/30** vs method TEMP **23/30** (worse by ≥3). |

---

## 1. Finding 1 — reading vs finding

### What we know
- **S2 oracle-at-same-k** (fresh_v2, CUR): `checks/s2/`. NEM nets −1…+2 (noise). ERN S +2…+4 (noise under ±3); M +5…+10 (directional).
- **S3 noise** (`checks/s3/`): NEM — length does not hurt; ERN — underpowered. **Open:** F-link F1/F3 vs F2.
- **Gold-only** A75 union61 (Day 6): NEM **+13**, ERN **+11** vs method CUR — **main F1 finding**.
- **Distractor test** (post-freeze): NEM ranked vs random @ matched +30k — S net **0**, pooled overlap n=35 net **+2** (noise under ±3). M random incomplete (15/20). `checks/distractor/`. Does **not** yet explain gold-only.

### Label
**Confirmed** packing/retrieval headroom on the selected gold-only probe. **Directional** on clean S2 M. S saturation not confirmed.

---

## 2. Finding 2 — prompts on clean confirmation

### What we know
- Phase 6 HL1 TEMP NEM **×2**: S 24–25, M72 18–19, M75 19–20 vs CUR.
- TEMP ERN **×1**: S 29, M72 24, M75 23 (rep2 cut).
- R4-low fresh_v2 A75: **19/35** (matches TEMP; S/M72 cut, rem 69 < est 70).
- Under ±3/35: TEMP is suggestive, not a main lock.

### Label
**Directional** for TEMP. Hold stronger language only if replicates keep the lift above the ±3 swing.

---

## 3. Finding 3 — stronger reader / reasoning

### What we know (fresh_v2 CUR, correct/35)

| pack | NEM r1 | NEM r2 | ERN r1 | ERN r2 |
|------|-------:|-------:|-------:|-------:|
| S A72 | 21 | 22 | 23 | 25 |
| M A72 | 15 | 14 | 20 | 23 |
| M A75 | 15 | 13 | 21 | 18 |

- **R3:** NEM reasoning_tokens=127; ERN=33 (later re-probe 56). Fair to compare reasoning mechanism across readers.
- **R4:** NEM only. off→high **+8** on union61 A75 is a **main** selected-set signal; high vs low +3 is noise.

### Label
ERN stronger on M is **directional** (some cells >±3). Reasoning fairness caveat: **not** needed — ERN did reason in R3.

---

## 4. Finding 4 — packing, extraction, agents

### What we know
- X1/X2: high extract recall; compose below method TEMP (`checks/x-loss/`).
- Q1–Q8: only Q3 to reader; nets inside ≤5/61 noise. Q4/Q5 flat.
- G0 7/30; G3 9/30 (+2, noise).
- X5/X6/S4/G1/C1/W1: **deferred — budget**.

### Label
Extraction-as-notes **refuted** as an accuracy win on dev_x30. Agent tools **no confirmed gain**.

---

## 5. Residual taxonomy (reader / extract errors)

| Bucket | Where seen |
|--------|------------|
| Retrieval miss (gold absent/partial in pack) | S2 ceiling; gold-only ABSENT/PARTIAL |
| Evidence in pack, wrong/abstain answer | S2 ALL-gold discordants; NEM over-abstention on S |
| Extract dropped operand | X1/X2 coffee-mug qty; cough timeline |
| Wrong compose / judge fragility | X1 `ef9cf60a`; `_abs` answered |
| Wrong item / double-count | X1 plants 4 vs gold 3 |
| Agent never opens evidence | G0/G3 `evidence_not_opened` |

---

## 6. Threats to validity

| Threat | Status |
|--------|--------|
| Run-to-run noise | **Upgraded:** use ±3/35 / ±5/61 as operational noise, not only floor(n) |
| Judge errors / hedged answers | Known; Ultra free |
| Selection contamination | Headlines = fresh_v2; gold-only / R4 main cells are selected |
| ERN “no reasoning” | **Refuted** by R3 (33/56 tokens) |
| Soft rem < next-arm estimate | Phase 6 frozen list stopped rem ~69; post-freeze distractor/R4-high-rep compete for leftover |

---

## 7. Phase 6 execution (frozen list — done)

| Step | Status |
|------|--------|
| NEM R1 rep2 | **done** — S 22, M72 14, M75 13 |
| HL1 TEMP NEM ×2 | **done** — S 24–25, M72 18–19, M75 19–20 |
| HL1 TEMP ERN ×1 | **done** — S 29, M72 24, M75 23 (rep2 cut) |
| Final R4-low on fresh_v2 | **partial** — A75 **19/35**; S/M72 cut |
| SC-5 report | **this file** |

### Post-freeze (after frozen list, if soft remains)

| Step | Status |
|------|--------|
| 1. ERN R3/R2 reasoning tokens (0 calls) | **done** — ERN reasoned; fair vs NEM |
| 2. NEM distractor ranked vs random (S3 qids) | **partial** — S 20/20 (net 0 vs ranked); M 15/20 (soft cut); pooled net +2 = noise |
| 3. NEM R4-high A75 union61 rep2 | **blocked** — rem **4** at stop; needs ~107; 7-day window ends 2026-12-06 |

### Phase 6 HL1 / R4 scoreboard (fresh_v2)

| arm | S A72 | M A72 | M A75 |
|-----|------:|------:|------:|
| NEM CUR r1/r2 | 21/22 | 15/14 | 15/13 |
| NEM TEMP r1/r2 | 24/25 | 19/18 | 19/20 |
| ERN CUR r1/r2 | 23/25 | 20/23 | 21/18 |
| ERN TEMP r1 | **29** | **24** | **23** |
| NEM R4-low | — (cut) | — (cut) | **19** |

---

## 8. Cost sketch (usable calls, incl. judge)

| Block | ~calls |
|-------|-------:|
| Days 1–6 | ≈4900 |
| Phase 6 frozen list | ≈831 |
| Post-freeze distractor B (NEM random S+partial M) | ≈65 (S 38 + M 27) |
| Soft rem at stop | **4** |
| Post-freeze R4-high rep2 | ≈107 (**blocked**) |
| **7-day soft capacity** | **≈6300** (UTC 2026-11-30 … 2026-12-06) |

---

## 9. Open questions

1. **Dmitry:** `arm-S3.md` finding link — **F1/F3 or F2**?
2. Distractor A−B net: does similarity explain gold-only, or is it still length-irrelevant?
3. Extend soft past 2026-12-06 for R4-high rep2 + distractor M if S-only finishes tonight?
4. Reopen Tier 3 only if Dmitry asks.

---

## 10. Methods deferred (tier 3 / cut)

G1a/G1b, G2, C1, X3/X4/X5/X6/X7, W1, S3 1M, S4, S5, L1/L2, NEM-extractor X, Q2/Q6/Q8 planners, ERN R4 — **deferred — budget**.
