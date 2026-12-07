# S14 Days 1–6 ledger (pre–Phase 6)

UTC days **2026-11-30 … 2026-12-05**. Soft day = `max(usable, attempts−429)` against approved cap 1000 − reserve 100 → **900 usable/day**. Unused daily quota is lost at **03:00 MSK** (UTC 00:00); Day 7 still receives a fresh 900.

Noise floor for a scored cell: **floor(n) = 0.082·n** (plan §6). A delta “exceeds floor” only if |Δ| > floor(n).

---

## 1. Requests spent per day / 900

| Day (UTC) | usable | attempts | 429 | spent | rem /900 |
|-----------|-------:|---------:|----:|------:|---------:|
| 1 · 2026-11-30 | 821 | 1033 | 212 | **821** | 79 |
| 2 · 2026-12-01 | 727 | 880 | 152 | **728** | 172 |
| 3 · 2026-12-02 | 859 | 1082 | 220 | **862** | 38 |
| 4 · 2026-12-03 | 876 | 1000 | 119 | **881** | 19 |
| 5 · 2026-12-04 | 834 | 882 | 47 | **835** | 65 |
| 6 · 2026-12-05 | 763 | 830 | 55 | **780** (remote) | **120** (stop ≥50) |
| **sum D1–D6** | | | | **≈4907** | |

Day-6 burn completed (a→d): gold-only oracle NEM+ERN, Q4/Q5 screens, NEM R4-high, X1/X2 loss taxonomy. Soft remaining **120** (≥50 stop).

---

## 2. Per-arm scoreboard (scored reader / agent arms)

Requests = usable LLM calls recorded in `attempts-*.jsonl` for that arm tag (includes judge). Baselines are the paired method/control named in the Δ column. Cells with n&lt;30 are marked diagnostic.

### Tier-1 / headline-adjacent

| Arm | req | n | score | baseline | Δ | floor(n) | &gt;floor? |
|-----|----:|--:|------:|----------|--:|---------:|:--------:|
| R1 ERN CUR fresh_v2 S A72 rep1 | ~69 | 35 | 23/35 | — (headline cell) | — | 2.87 | — |
| R1 ERN CUR fresh_v2 S A72 rep2 | ~69 | 35 | 25/35 | rep1 23/35 | +2 | 2.87 | no |
| R1 ERN CUR fresh_v2 M A72 rep1 | ~62 | 35 | 20/35 | — | — | 2.87 | — |
| R1 ERN CUR fresh_v2 M A72 rep2 | ~61 | 35 | 23/35 | rep1 20/35 | +3 | 2.87 | yes |
| R1 ERN CUR fresh_v2 M A75 rep1 | ~62 | 35 | 21/35 | — | — | 2.87 | — |
| R1 ERN CUR fresh_v2 M A75 rep2 | ~64 | 35 | 18/35 | rep1 21/35 | −3 | 2.87 | yes |
| R1 NEM CUR fresh_v2 S A72 | ~65 | 35 | 21/35 | — | — | 2.87 | — |
| R1 NEM CUR fresh_v2 M A72 | ~59 | 35 | 15/35 | — | — | 2.87 | — |
| R1 NEM CUR fresh_v2 M A75 | ~59 | 35 | 15/35 | — | — | 2.87 | — |
| **S2 ERN** oracle−method (all-rows ALL) S/A72 rep1 | ~69 | 35 | net **+4** | method CUR | +4 | 2.87 | **yes** |
| **S2 ERN** oracle−method M/A72 rep1 | ~67 | 35 | net **+8** | method CUR | +8 | 2.87 | **yes** |
| **S2 ERN** oracle−method M/A75 rep1 | ~68 | 35 | net **+7** | method CUR | +7 | 2.87 | **yes** |
| **S2 NEM** oracle−method S/A72 | ~65 | 35 | net **−1** | method CUR | −1 | 2.87 | no |
| **S2 NEM** oracle−method M/A72 | ~62 | 35 | net **+2** | method CUR | +2 | 2.87 | no |
| **S2 NEM** oracle−method M/A75 | ~62 | 35 | net **+1** | method CUR | +1 | 2.87 | no |
| **S3 NEM** +30k harm (primary) | ~noise arms | 39 | net **−1** (oracle 21 vs noise 22) | oracle same qids | −1 | 3.20 | no → *length does not hurt* |
| **S3 NEM** +100k harm | ~ | 39 | net **−3** | oracle | −3 | 3.20 | no → *length does not hurt* |
| **S3 ERN** +30k harm | ~ | 39 | net **+3** | oracle | +3 | 3.20 | no → *no harm shown (underpowered)* |
| **S3 ERN** +100k harm | ~ | 39 | net **+4** | oracle | +4 | 3.20 | yes on raw Δ but p n.s. → *underpowered* |
| R2 ERN hard30 oracle A72 | ~54 | 30 | 20/30 | capacity probe | — | 2.46 | — |
| R2 NEM hard30 oracle A72 | ~54 | 30 | 19/30 | same | — | 2.46 | — |

Full S2 / S3 cell tables: `checks/s2/S2-{ERN,NEM}-report.md`, `checks/s3/S3-{ERN,NEM}-report.md`.

### Tier-2 scored arms

| Arm | req | n | score | baseline | Δ | floor(n) | &gt;floor? |
|-----|----:|--:|------:|----------|--:|---------:|:--------:|
| Q3 ERN CUR A75 union61 | ~112 | 61 | 37/61 | CUR method 37/61 | **0** | 5.00 | no |
| Q3 NEM CUR A75 union61 | ~108 | 61 | 34/61 | CUR method 32/61 | **+2** | 5.00 | no |
| NEM R4-low A75 union61 | ~108 | 61 | 37/61 | NEM CUR 32/61 | **+5** | 5.00 | no (Δ=floor) |
| NEM R4-low A72 union61 | ~100 | 61 | 37/61 | NEM CUR 35/61 | **+2** | 5.00 | no |
| NEM R4-low hard30 oracle | ~ | 30 | 24/30 | NEM hard30 19/30 | **+5** | 2.46 | **yes** |
| X1 notes TEMP ERN dev_x30 | extract~541 + compose~56 | 30 | 19/30 | method TEMP 23/30 | **−4** | 2.46 | **yes** (worse) |
| X2 notes TEMP ERN dev_x30 | extract~535 + compose~55 | 30 | 20/30 | method TEMP 23/30 | **−3** | 2.46 | **yes** (worse) |
| G0 NEM agent union61/30 | ~319 | 30 | 7/30 | — (agent floor) | — | 2.46 | — |
| G3 NEM agent union61/30 | ~402 | 30 | **9/30** | G0 7/30 | **+2** | 2.46 | no |

### Day-6 burn (this pass)

| Arm | req | n | score | baseline | Δ | floor | >floor? |
|-----|----:|--:|------:|----------|--:|------:|:-------:|
| Gold-only CUR NEM A75 union61 | 113 | 61 | 45/61 | method 32/61 | **+13** | 5.0 | **yes** |
| Gold-only CUR ERN A75 union61 | 114 | 61 | 48/61 | method 37/61 | **+11** | 5.0 | **yes** |
| NEM R4-high A75 union61 | 107 | 61 | 40/61 | R4-low 37/61 · off 32/61 | +3 / **+8** | 5.0 | no / **yes** |
| Q4/Q5 screens (A72+A75) | 0 | 61 | recall flat | Q0 | 0 | — | no pass |
| X1/X2 loss taxonomy | 0 | — | labelled | — | — | — | `checks/x-loss/` |

Reports: `checks/oracle-gold/union61-A75-gold-CUR.md`, `checks/r4/NEM-R4-high-A75-full.md`, `checks/q-screen/*-Q45*`.

---

## 3. Tier 1 & Tier 2 item status (`plan.md`)

### Tier 1 — must finish

| Item | Status | Reason |
|------|--------|--------|
| Phase 0 (0 req) | **done** | Harness, packs, plants, tests landed Day 0–1. |
| R3 probe | **done** | NEM+ERN × reasoning off/on; NEM shows reasoning_tokens&gt;0. |
| R1 CUR NEM + ERN on fresh_v2 | **done** | First replicates Day 1; ERN rep2 Day 1; NEM rep2 Day 7 (S 22 / M72 14 / M75 13). |
| ERN replicate 2 | **done** | S/M A72/A75 rep2 on Day 1. |
| R2 Ernie cores | **done** | union61 A72/A75 + hard30 oracle ERN; NEM hard30 control done. |
| S2 oracle-at-same-k both readers | **done** | Reports in `checks/s2/`; ERN shows retrieval headroom on M; NEM nets inside floor on primary cells. |
| S3 noise curve (+30k,+100k) both readers | **done** | Reports in `checks/s3/`; NEM: length does not hurt; ERN: underpowered / no harm claim. S3 1M point stays Tier 3. |
| Phase 6 HL1 ×2 + final R4 | **partial → done under freeze cuts** | TEMP NEM ×2 done; TEMP ERN ×1 done (rep2 cut); R4-low A75 done (S/M72 cut: rem 69 < est 70). See Day-7 status. |
| R1 NEM rep2 on fresh_v2 | **done** (Day 7) | S 22 / M72 14 / M75 13. |

### Tier 2 — fill order

| Item | Status | Reason |
|------|--------|--------|
| (a) X1 | **done** | Extract recall high; TEMP notes 19/30 fails ≥ TEMP−2 vs 23/30. |
| (b) X2 | **done** | 20/30 vs method 23/30 (−3); +1 vs X1; still fails pass rule. Loss taxonomy: `checks/x-loss/X1-X2-losses-vs-TEMP.md`. |
| (c) X5 | **cut** | Batching runner not wired beyond level-1; Day-7 reserve. |
| (d) X6 | **cut** | No dedicated extract variant; Day-7 reserve. |
| (e) Q1–Q8 retrieval-recall screen | **partial** | Q1/Q3/Q7 Day 3; Q4/Q5 Day 6 (0-call, no pass). Q2/Q6/Q8 deferred — planner harness missing (`q-screen/Q2-Q6-Q8-deferred.md`). |
| (e′) top query arms → reader | **partial** | Q3 only; net 0 ERN / +2 NEM (inside floor). |
| (f) G3 + G0 | **done** | G0 7/30; G3 9/30 (+2, inside floor). |
| (g) R4 low on dev | **done** (NEM) | A75 +5 / A72 +2 / hard30 +5. Day-6 R4-high 40/61 (+3 vs low, inside floor; +8 vs off). Freeze low for Phase 6. |
| (h) S4 chunked retrieval screen | **cut** | No chunked reindex runner; V6 truncation audit already mandatory. |

### Tier 3 (deferred — recorded, not run unless reopened)

G1a/G1b, G2, C1, X3/X4/X7, W1, S3 1M, S5, L1/L2, NEM-extractor X variants — **cut / deferred — budget**.

---

## 4. Why ~10 scored arms in 6 days (one paragraph)

Six days produced about ten fully scored arms because **per-arm request cost under the 900 soft day was the binding constraint**, not idle engineering time and not a pure wait queue. After Tier 1 bought R1/S2/S3 (~2k calls), each Tier-2 reader cell still cost ~110 usable calls and extract/agent arms ate ~1.0k + ~0.7k more; ERN 429 backoffs stretched wall clock so days ended RPM-starved with leftover soft quota that could not buy another scored cell. Engineering time mattered for harness gaps (X5/X6/S4/Q2 planners), but the throughput math — ~2 calls/qid including judge, 61-qid sets, two readers — is what capped the scoreboard at ~10.

---

## 5. Pointers

- Attempts ledgers: `checks/attempts-2026-11-30.jsonl` … `attempts-2026-12-05.jsonl`
- S2/S3 tables: `checks/s2/`, `checks/s3/`
- Q screens: `checks/q-screen/`
- Phase 6 freeze: `checks/phase6-freeze-2026-12-05.md`
