# s14 closeout report (SC-5 / A13)

**Stage:** `spec/stages/s14-closeout/` · **Day 8 closeout complete** (UTC 2026-12-07) · Branch `cursor/s14-closeout-plan-9e75` · **No merge to master.**

Headlines use **fresh_v2** (`set_status: clean`) unless noted. Selected sets (union61, hard30, …) are diagnostic. Cost = usable LLM calls including judge.

**Noise rule:** replicate swings were **±3/35** (> floor 0.082·n). Treat single-run deltas **≤3/35** or **≤5/61** as noise. **Main quantitative findings:** gold-only CUR A75 union61 (**+13** NEM / **+11** ERN) and NEM R4 off→high (**+8** on union61 A75).

**S3 F-link (resolved):** `arm-S3.md` → **F1/F3**, not F2.

**Phase 0:** V1–V12 inventory in `checks/phase0-V1-V12-inventory.md` (0 calls).

### INVALID / do-not-cite (accuracy)

| Class | Kept out of accuracy claims | Key file |
|-------|-----------------------------|----------|
| **INVALID_ACCURACY** | All **D-TIME** (forced window); all **A59/A59-pre/A61/A61-pre** (parse/trunc) — 49 runs, cost kept | `findings-ledger.md` §4 |
| **EXCLUDED_NO_REAL_CALLS** | Any `real_calls=0` / fake / proxy / pack-only — **340** runs | `findings-ledger.md` §1 |
| **Contaminated (diagnostic only)** | fresh40; fresh_v1; TEMP on val40 / union61* | ledger `set_status` |
| **Not measured** | V6 **where gold sits** inside >512-token units; V11 Dmitry spot-check | `truncation-audit.md`; `s14-v11/report.md` |

---

## Finding labels (lead)

| Finding | Claim (`methods.md`) | Label | Basis |
|---------|----------------------|-------|-------|
| **F1** | reading, not finding / packing headroom | **holds** | S2 + gold-only; gap still open. Distractor ranked-vs-random n≈35 net +2 = **underpowered**, not a refutation. |
| **F2** | prompt fixes do not survive confirmation | **mixed** | fresh_v1 **+1** [−3, +5] noise; fresh_v2 **+23** [+13, +33]; report **side by side**, pooled CI secondary (`checks/hl1/TEMP-vs-CUR-pooled.md`). |
| **F3** | stronger reader removes most failures | **weakened** | ERN gain mostly on **M**; on gold-only packs ERN 48 vs NEM 45 (+3, ≤5/61 noise) — little extra once gold is present. |
| **F4** | extraction / write-time | **supported** | X1/X2 below method TEMP by ≥3/30 at ~540 extract calls each; write-time accuracy **unproven** (W1 deferred). |

---

## 1. Finding 1 — reading vs finding

### What we know
- S2 oracle-at-same-k (fresh_v2): NEM nets inside noise; ERN M +5…+10 directional.
- **Gold-only** A75 union61: NEM **+13**, ERN **+11** vs method (>> 5/61) — main F1 number.
- **By type** (`checks/oracle-gold/union61-A75-gold-by-type.md`): **77% (NEM) / 82% (ERN)** of that net sits in **multi-session + temporal-reasoning**. Flag: gold-only packs can **leak structure** (every session relevant → easy counting/ordering). Treat magnitude as an upper bound on retrieval headroom.
- S3: length does not hurt (NEM); ERN underpowered. Links to **F1/F3**.
- Distractor ranked vs random @ matched +30k: S net 0; pooled overlap n=35 net +2 — **underpowered**, not a refutation of the gold-only gap.
- **P1 (Day 8):** ERN CUR pack2×/4× raised gold ALL 47→52→**58**/61 with **no** accuracy lift (38/37 vs CUR 37). Limitation: ERN oracle-at-k **+7/+8 on M** is therefore likely a **position/set** effect (oracle session order / composition), **not** mere gold presence.

### Label
**Holds.** Gold-only gap remains open; type split warns structure leak; P1 shows ranked expansion ≠ oracle gain on M.

---

## 2. Finding 2 — prompt fixes on confirmation

### What we know
- Claim: prompt fixes do not survive confirmation.
- **Side by side (qid-boot 90% CI):** fresh_v1 (contaminated) net **+1** [−3, +5] — **noise**; fresh_v2-only net **+23** [+13, +33] — TEMP > CUR. Report these two; do not collapse to one headline.
- **Per-cell (TEMP−CUR r1):** fv1 NEM +1; fv2 NEM S/M72/M75 **+3/+4/+4**; ERN S/M72/M75 **+6/+4/+2** (`checks/hl1/TEMP-vs-CUR-pooled.md`).
- **Pooled CI (secondary):** v1+v2 n_qids=110, net +24, CI [+14, +35]. Retired: row-level n=140 Jeffreys CI.

### Label
**Mixed.** fresh_v1 noise; fresh_v2 supports TEMP. Side-by-side first; pooled CI secondary.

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

### What we know
- X1/X2 notes TEMP below method TEMP by **≥3/30**, each at ~**540** extract calls — extraction does not beat the direct reader at this cost.
- Write-time accuracy **unproven**: A59/A61 marked INVALID; **W1** deferred.
- G0/G3 no confirmed tool gain. Deferred: X5–X7, G1, S4 — budget. **C1 skipped** on Day 8 (P1 gate failed).

### Label
**Supported.** X1/X2 lose to method TEMP at high extract cost; write-time remains unproven (W1 deferred).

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

## 6. Threats / limitations

| Threat | Status |
|--------|--------|
| ±3/35 replicate noise | Operational rule above floor(n) |
| Gold-only structure leak | **Flagged** via type split |
| Distractor underpowered | n≈35; not a refutation |
| Selection contamination | fresh_v1 TEMP contaminated; in F2 pool but alone is noise |
| Row-level pooled CI | **Retired** — use qid-clustered bootstrap |
| **P1 vs oracle-at-k on M** | P1 ALL→**58**/61, accuracy flat → ERN S2 M **+7/+8** likely **position/set**, not gold presence |
| **Dense/reranker unsafe (V6)** | **93.7%** units >512; **S4 not run** → dense/reranker accuracy **unsafe to cite**; **hybrid A72** packs still citable (BM25 full text) |
| V6 gold offset | **not measured** (where gold sits inside truncated units) |
| **V11 judge** | 4% disagreement (not primary threat); human spot-check open |
| Soft rem / 7-day + Day 8 | Soft days closed 2026-12-07; rem ~353 unused (C1 not gated in) |

### Phase 0 one-liner (V1–V12)

All V-checks **done** except: V6 gold-position **not run**; V11 human spot-check **open**; V5 D-TIME fallback **undetermined** (accuracy already INVALID). Detail: `checks/phase0-V1-V12-inventory.md`.

---

## 7. Phase 6 + Day 8 (final)

| Step | Status |
|------|--------|
| Frozen list (R1 rep2, HL1 TEMP, R4-low A75, report) | **done** (R4 S/M72 cut) |
| ERN R3 reasoning check | **done** — reasoned; fair vs NEM |
| Distractor ranked vs random | **partial / underpowered** — no extension |
| R4-high rep2 | **not run** — no extension |
| Day-7 extra-100 TEMP+R4 NEM S | **done** — **25/35** (`checks/r4/NEM-TEMP-R4-low-fresh-v2-S.md`); vs TEMP-only +1/0 = no gain |
| Day 8 TEMP+R4 NEM M72/M75 | **done** — 22/35, 22/35 |
| Day 8 ERN TEMP rep2 | **done** — S29 / M72:25 / M75:22 |
| Day 8 **P1** bigger pack ERN CUR (dev) | **done** — pack2× **38/61**, pack4× **37/61** vs CUR 37; nets +1 / 0 = noise (`checks/p1/P1-ERN-bigger-pack.md`) |
| Day 8 **C1** | **skipped** — P1 failed accuracy gate; rem ~353 (`checks/p1/C1-skip.md`) |

See `checks/day8-plan-2026-12-07.md`. New arms stayed **dev only**. Other excluded methods remain deferred: **cannot change a finding**.

**P1 takeaway (F1):** raising gold-in-pack ALL 47→58 and tokens ≈2×/4× did not beat method CUR. Gold-only (+11) remains the packing headline; ranked expansion alone is not enough. Combined with S2, ERN oracle-at-k on M is read as **position/set**, not presence.

**TEMP+R4-low NEM fresh_v2 (all three packs):** S **25/35** (Day-7 reserve); M72/M75 **22/35**. No clear gain vs TEMP-only on any pack (±3 noise).

---

## 8. Cost sketch

| Block | ~calls |
|-------|-------:|
| Days 1–6 | ≈4900 |
| Phase 6 + post-freeze Day 7 | ≈896 (rem ≈4) |
| Day 8 soft (TEMP+R4 M + ERN TEMP + P1) | ≈547 of 900 |
| 7-day + soft-day capacity | ≈7300 approvals window |

---

## 9. Open questions

1. Gold-only control that keeps non-gold fillers while guaranteeing gold coverage (structure-leak check).
2. What oracle packing position/set feature drives ERN M +7/+8 if presence alone (P1) does not.
3. Tier 3 reopen — only if asked.

---

## 10. Deferred (tier 3 / cut)

G1a/G1b, G2, **C1** (gate failed), X3–X7, W1, S3 1M, S4, S5, L1/L2, Q2/Q6/Q8, ERN R4, distractor M tail, R4-high rep2 — reason **cannot change a finding** / budget.
