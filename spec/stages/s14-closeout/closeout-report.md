# s14 closeout report (SC-5 / A13)

**Stage:** `spec/stages/s14-closeout/` · **Day 7 / Phase 6** (UTC 2026-12-06) · Branch `cursor/s14-closeout-plan-9e75` · **No merge to master.**

Headlines use **fresh_v2** (`set_status: clean`) unless noted. Selected sets (union61, hard30, …) are diagnostic. Cost = usable LLM calls including judge.

**Noise rule:** replicate swings were **±3/35** (> floor 0.082·n). Treat single-run deltas **≤3/35** or **≤5/61** as noise. **Main quantitative findings:** gold-only CUR A75 union61 (**+13** NEM / **+11** ERN) and NEM R4 off→high (**+8** on union61 A75).

**S3 F-link (resolved):** `arm-S3.md` → **F1/F3**, not F2.

---

## Finding labels (lead)

| Finding | Claim (`methods.md`) | Label | Basis |
|---------|----------------------|-------|-------|
| **F1** | reading, not finding / packing headroom | **holds** | S2 + gold-only; gap still open. Distractor ranked-vs-random n≈35 net +2 = **underpowered**, not a refutation. |
| **F2** | prompt fixes do not survive confirmation | **refuted on fresh_v2** | TEMP > CUR both readers; pooled S+M75 n=140 net **+15**, 90% CI **[+7.0, +23.2]** (`checks/hl1/TEMP-vs-CUR-pooled.md`). |
| **F3** | stronger reader removes most failures | **weakened** | ERN gain mostly on **M**; on gold-only packs ERN 48 vs NEM 45 (+3, ≤5/61 noise) — little extra once gold is present. |
| **F4** | extraction / write-time | **refuted (X1/X2 as accuracy win)** | Notes TEMP below method TEMP by ≥3/30. |

---

## 1. Finding 1 — reading vs finding

### What we know
- S2 oracle-at-same-k (fresh_v2): NEM nets inside noise; ERN M +5…+10 directional.
- **Gold-only** A75 union61: NEM **+13**, ERN **+11** vs method (>> 5/61) — main F1 number.
- **By type** (`checks/oracle-gold/union61-A75-gold-by-type.md`): **77% (NEM) / 82% (ERN)** of that net sits in **multi-session + temporal-reasoning**. Flag: gold-only packs can **leak structure** (every session relevant → easy counting/ordering). Treat magnitude as an upper bound on retrieval headroom.
- S3: length does not hurt (NEM); ERN underpowered. Links to **F1/F3**.
- Distractor ranked vs random @ matched +30k: S net 0; pooled overlap n=35 net +2 — **underpowered**, not a refutation of the gold-only gap.

### Label
**Holds.** Gold-only gap remains open; type split warns the gap may be inflated by structure leak on multi/temporal items.

---

## 2. Finding 2 — prompt fixes on confirmation

### What we know
- Claim: prompt fixes do not survive confirmation.
- fresh_v1 (contaminated): TEMP vs CUR net **+1**, 90% CI [−2.9, +4.8] — noise.
- fresh_v2: TEMP > CUR on NEM (×2) and ERN (×1). Deduped pool S+M75 both readers: **n=140, net +15, p=0.004, 90% CI [+7.0, +23.2]** (excludes 0). Including fresh_v1: n=180, net +16, CI [+7.1, +24.9].

### Label
**Refuted on fresh_v2.** TEMP beats CUR for both readers under the operational noise rule / CI. (Per-cell ±3 swings still mean individual packs are not “main findings”; the pooled clean confirmation is.)

---

## 3. Finding 3 — stronger reader

### What we know (fresh_v2 CUR)

| pack | NEM r1/r2 | ERN r1/r2 |
|------|-----------|-----------|
| S A72 | 21/22 | 23/25 |
| M A72 | 15/14 | 20/23 |
| M A75 | 15/13 | 21/18 |

- ERN lift is **mostly M**; S gaps often ≤3 (noise).
- Gold-only: ERN **48** vs NEM **45** — once gold is in the pack, ERN adds little (≤5/61).
- R3: both models produce reasoning_tokens (NEM 127; ERN 33→56) — fair mechanism comparison. ERN R4 never bought.
- R4 off→high NEM union61 A75 **+8** remains a selected-set main signal; high vs low +3 = noise.

### Label
**Weakened.** Stronger reader helps on M method packs; it does not “remove most failures” once retrieval is solved.

---

## 4. Finding 4 — extraction / agents

X1/X2 notes below method TEMP; G0/G3 no confirmed tool gain. Deferred: X5–X7, G1, C1, W1, S4 — budget.

---

## 5. Residual taxonomy

| Bucket | Where |
|--------|--------|
| Retrieval miss | S2 ceiling; gold-only ABSENT/PARTIAL |
| Structure-leak risk on gold-only | multi-session / temporal share of +13/+11 |
| Evidence present, wrong/abstain | S2 ALL-gold; NEM over-abstention on S |
| Extract dropped operand / wrong compose | `checks/x-loss/` |
| Agent never opens evidence | G0/G3 |

---

## 6. Threats to validity

| Threat | Status |
|--------|--------|
| ±3/35 replicate noise | Operational rule above floor(n) |
| Gold-only structure leak | **Flagged** via type split |
| Distractor underpowered | n≈35; not a refutation |
| Selection contamination | fresh_v1 TEMP contaminated; F2 uses fresh_v2 |
| Soft rem / 7-day window | Ended 2026-12-06; rem ~4 |

---

## 7. Phase 6 + post-freeze (final)

| Step | Status |
|------|--------|
| Frozen list (R1 rep2, HL1 TEMP, R4-low A75, report) | **done** (R4 S/M72 cut) |
| ERN R3 reasoning check | **done** — reasoned; fair vs NEM |
| Distractor ranked vs random | **partial / underpowered** — no extension |
| R4-high rep2 | **not run** — no extension |

### Last soft day (2026-12-07) — authorized

See `checks/day8-plan-2026-12-07.md`. Order: TEMP+R4-low NEM M72/M75 → ERN TEMP rep2 (S/M72/M75) → **P1** bigger pack ERN CUR on **union61 M (dev)** 2×/4× → **C1** only if P1 beats CUR above noise and ≥300 rem. New arms **dev only**. Other excluded methods stay deferred: **cannot change a finding**.

Today (2026-12-06): reserve released (`S14_RESERVE=20`); TEMP+R4-low NEM fresh_v2 **S = 25/35** (no clear gain vs TEMP-only; rem 18). M72/M75 tomorrow.

---

## 8. Cost sketch

| Block | ~calls |
|-------|-------:|
| Days 1–6 | ≈4900 |
| Phase 6 + post-freeze Day 7 | ≈896 (rem ≈4) |
| 7-day capacity | ≈6300 |

---

## 9. Open questions

1. Gold-only control that keeps non-gold fillers while guaranteeing gold coverage (structure-leak check).
2. Optional soft day: TEMP+R4-low NEM fresh_v2 (S/M72/M75) + ERN TEMP rep2 — only if approved.
3. Tier 3 reopen — only if asked.

---

## 10. Deferred (tier 3 / cut)

G1a/G1b, G2, C1, X3–X7, W1, S3 1M, S4, S5, L1/L2, Q2/Q6/Q8, ERN R4, distractor M tail, R4-high rep2.
