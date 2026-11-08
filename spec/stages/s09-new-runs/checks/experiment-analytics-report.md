# Experiment Analytics Report — s09 hard-set + exploration batch

Sources: committed run folders under `results/lme/` and `results/legal/`, plus stage checks (`main-g1.md`, `main-g2.md`, `legal-e4.json`, `legal-real.md`, `explore-*.md`). All figures below are taken from those artifacts. Values not present in artifacts are marked **Not tracked**.

---

## 1. Executive Summary

- Evaluated LongMemEval hard30 answer accuracy across baseline A72, G1/G2 arms, and the running-more-2 exploration set (A01–A04, A48, A50, A81, A82, A74, A61); and legal hard40 retrieval/reading on the honest `D6-short-twinB-fb` stack (0-call chunk/retriever comps, E4 HyDE, H1 reading, E3/F2, routed D3/D4, HyDE-cached G3/F1/E2).
- **Best main answer run:** A02 (oracle gold sessions) and A82 (turn units) both **18/30 (0.600)** on hard30 — highest observed accuracy; A02’s edge is ideal evidence (not a deployable retriever). **Best deployable-screen main:** A62 / A59 at **17/30 (0.567)**, net **+1** vs A72 — no formal CANDIDATE. **Best legal retrieval screen:** E4-hyde **R@16 = 71.8254** on hard40 (vs paired base **41.5161**); formal legal CANDIDATE still failed (guard ΔR@4 = **−0.488**).

---

## 2. Selected Evaluation Metrics (Rationale)

- **Judge accuracy (n/30 or yes-rate):** Primary decision metric for main (Ultra batched judge on hard30) and legal H1 (judge_yes_rate on hard40). Directly measures end-task correctness under the stage’s free VL reader + Ultra free judge.
- **McNemar net (wins − losses vs A72 / vs base H1):** Load-bearing for CANDIDATE rules and pairwise movement; absolute accuracy alone hides label churn.
- **Guard losses / guard ΔR@4:** Hard constraint in stage rules (0 guard losses main; no guard drop > 0.25 R@4 legal). Blocks promotion even when mean lifts.
- **R@4 / R@16 / R@64 (legal):** Character-recall at fixed k on val80 corpus; R@16 is the stage’s paired Δ screen; R@4 stresses early precision; R@64 is coverage ceiling.
- **Real LLM calls:** Soft/hard UTC day budget (750/950); separates cheap 0-call retrieval from expensive readers/builders (A61, A59).
- **Latency / peak VRAM / param count:** **Not tracked** in these manifests.

---

## 3. Comparative Results Matrix

### 3a. Main — hard30 (`sets/lme-hard30.json`, hash `19457d1e27a623c6`)

| Run ID / Variant | Config / Delta | Acc (n/30) | Net vs A72 | Guard losses | Real calls | Status / Verdict |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| A72 `20261106_100918` | hybrid RRF baseline (rerun; matches prior 16/30) | **0.533 (16/30)** | — | — | 34 | **Baseline** (E1 band 8–12 missed) |
| A62 | temporal REASONING prompt | 0.567 (17/30) | **+1** (4/3) | 0 | 34 | Keep (best G1; not CANDIDATE) |
| A63 | REASONING all rows | 0.367 (11/30) | −5 | 1 | Not tracked in table row* | Drop |
| A38 | G-COT | 0.367 | −5 | 0 | Not tracked in table row* | Drop |
| A41 | abstention-heavy | 0.333 | −6 | 0 | Not tracked in table row* | Drop |
| A64 | verbal conf gate | 0.400 | −4 | 0 | Not tracked in table row* | Drop |
| A80 | G-VERIFY second read | 0.300 | −7 | 0 | Not tracked in table row* | Drop |
| A79 | SC n=3 + fastembed | 0.333 | −6 | 0 | Not tracked in table row* | Drop |
| A75 | A72 k=10 | 0.467 | −2 | 0 | 34 | Drop |
| A76 | decomp + k=10 | 0.500 | −1 | 0 | Not tracked in table row* | Drop |
| A47 | (G2) | 0.400 | −4 | 0 | Not tracked in table row* | Drop |
| A77 | HyDE + fastembed | 0.500 | −1 | 0 | Not tracked in table row* | Drop |
| A78 | multi-query + fastembed | 0.467 | −2 | 1 | Not tracked in table row* | Drop |
| A73 | | 0.333 | −6 | 1 | Not tracked in table row* | Drop |
| A59 | | 0.567 (17/30) | **+1** (4/3) | 0 | **358** | Keep screen / costly |
| A01 | full history | 0.467 (14/30) | −2 (5/7) | Not tracked | 34 | Drop vs A72 |
| A02 | **oracle gold sessions** | **0.600 (18/30)** | **+2 (6/4)** | Not tracked | 34 | Oracle ceiling (not retrieval) |
| A03 | full + Chain-of-Note | 0.533 (16/30) | 0 (6/6) | Not tracked | 34 | Neutral |
| A04 | closed book | 0.033 (1/30) | −15 (1/16) | Not tracked | 34 | Drop (sanity floor) |
| A48 | cross-encoder rerank | 0.400 (12/30) | −4 (2/6) | Not tracked | 34 | Drop |
| A50 | MMR | 0.433 (13/30) | −3 (1/4) | Not tracked | 34 | Drop |
| A81 | rounds + fastembed | 0.467 (14/30) | −2 (4/6) | Not tracked | 34 | Drop |
| A82 | **turns + fastembed** | **0.600 (18/30)** | **+2 (6/4)** | Not tracked | 34 | Keep (best non-oracle explore) |
| A74 | session pieces | 0.467 (14/30) | −2 (5/7) | Not tracked | 34 | Drop |
| A61 | hierarchical tree | 0.433 (13/30) | −3 (3/6) | Not tracked | **218** | Drop (costly, worse) |

\*G1/G2 `main-*.md` tables record acc/wins/losses/guard_losses; per-arm `real_calls` for those rows were not copied into the check tables (A72/A75/A59/A62 calls verified from manifests where cited above).

**CANDIDATE rule (main):** net ≥ +5 and 0 guard losses — **no arm met it.** Held-out 110: **not run**.

### 3b. Legal — hard40 retrieval (val80 corpus) & H1

| Run ID / Variant | Config / Delta | R@4 | R@16 | R@64 | LLM calls | Status / Verdict |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| D6-short-twinB-fb (E4 paired base) | honest stack used for E4 Δ | 15.4859 | 41.5161 | 76.2933 | 0 | Baseline for E4 Δ |
| D6-short-twinB-fb `20261107_133057` | remeasure in explore 0-call | 13.362 | 38.2303 | 67.5305 | 0 | Explore baseline (differs from E4 pair — see §5) |
| E4-hyde `20261106_154507` | HyDE queries on twinB-fb | **45.9073** | **71.8254** | **92.1964** | 40 (query) | Strong retrieval; **not** formal CANDIDATE |
| B3-2000-twinB-fb | clause chunks 2000 | 28.3113 | **64.4003** | 88.0739 | 0 | Keep (best 0-call chunk) |
| B5-parent-twinB-fb | parent chunks | 31.9449 | 64.0182 | 86.859 | 0 | Keep |
| B4-sent-twinB-fb | sentence chunks | 20.8681 | 43.7626 | 80.6283 | 0 | Mild |
| D5-minilm-twinB-fb | MiniLM rerank | 26.9529 | 47.3394 | 73.7333 | 0 | Mild |
| D3-e5-twinB-fb | routed dense-e5 | 27.3862 | 46.014 | 74.2412 | 0 (CPU-heavy) | Mild vs BM25 |
| D4-rrf-twinB-fb | routed hybrid-e5 | 21.5965 | 47.6079 | 72.2601 | 0 (CPU-heavy) | Mild |
| G3-mmr-twinB-fb | MMR assemble | 14.5088 | 38.0966 | 65.9004 | 0 | Drop / flat |
| F1-xref-twinB-fb | xref expand | 13.362 | 38.2303 | 67.5305 | 0 | Flat vs explore base |
| E2-template-twinB-fb | query templates | 5.6262 | 26.8517 | 59.3416 | 0 | Drop |
| E3-decomp | decomp on twinB-fb | 20.5275 | 44.9948 | 72.1331 | 40 | Mild vs explore base |
| F2-iter | iterative retrieval | 26.2774 | 40.7174 | 78.2136 | 40 | Mild R@4; R@16 ~base |
| HyDE+D6-short-twinB-fb | cached E4 texts, 0 new LLM | 41.6461 | 67.3348 | 88.6379 | 0 | Keep (confirms HyDE) |
| HyDE+G3 / +F1 / +E2 | HyDE + factor | R@16 65.5838 / 67.3348 / 63.8482 | | | 0 | No clear add over HyDE alone |
| H1 on twinB-fb base | VL read + Ultra judge | judge_yes **75.0%** (30/40) | — | — | ~45 (40 read + 5 judge) | Baseline read |
| H1 on E4 tops | same reader on E4 hits | **75.0%** (30/40); McNemar 6–6 | — | — | 40 read + 5 judge | Flat vs base H1 |
| H1 on B1-2000 | read on B1-2000 tops | **62.5%** (25/40) | — | — | ~45 | Worse than twinB/E4 H1 |

**Legal CANDIDATE:** mean ΔR@16 hard36 = **+33.677 pp** (E4), but guard `legalbench-rag-7806ec9e-…` ΔR@4 = **−0.488** (< −0.25) → **fail**. Held-out: **not run**.

---

## 4. Key Patterns & Causal Dynamics

- **Consistent Wins (observed):**
  - **Query rewriting (HyDE / E4):** largest legal R@16 lifts (71.8 E4; 67.3 cached HyDE replay).
  - **Larger/structured chunks (B3-2000, B5-parent):** R@16 ≈ 64 on hard40 without LLM.
  - **Turn-level memory units (A82):** ties oracle A02 at 18/30 on hard30.
  - **Oracle evidence (A02):** confirms headroom above A72 (16→18).
- **Degradation / Regressions (observed):**
  - Closed book A04 → 1/30.
  - Rerank/MMR/tree on main (A48/A50/A61) and most G1/G2 prompts below A72.
  - E2 templates on twinB-fb hard40 → R@16 26.9.
  - H1 on B1-2000 → 62.5% vs 75% on twinB/E4 tops.
  - E4 retrieval lift **does not** move H1 yes-rate (75% = 75%, McNemar 0).
- **Causal Read (hypothesis, not a measured mechanism):** Score gaps track *whether gold evidence enters the reader window* (oracle/turns/HyDE/chunks) more than *how the reader is prompted* (G1/G2 nets ≤ +1). E4’s R@16 gain without H1 gain is consistent with remaining errors being answer/span selection after retrieval, or judge saturation — **not directly instrumented**.

---

## 5. Anomalies & Failure Modes

- **E1 stop breach:** A72 hard30 = **16/30** twice (expected screen band 8–12); stage continued by human instruction.
- **Baseline twinB-fb R@k mismatch:** E4 pair records base R@4/16/64 = **15.4859 / 41.5161 / 76.2933**; explore remeasure `20261107_133057` = **13.362 / 38.2303 / 67.5305**. Same arm name, different runs — do not pool without reconciling.
- **Formal CANDIDATE failures** despite strong screens: main nets ≤ +2; legal one guard ΔR@4 −0.488.
- **A61 cost spike:** 218 real calls vs 34 for store-all peers; accuracy still 0.433.
- **A59 cost:** 358 real calls for net +1.
- **D3/D4 CPU:** e5-large within long MAUD docs; val80 dense split skipped; route fallback forced to BM25 to avoid full-corpus embed.
- **Missing telemetry:** latency, VRAM, tokens/sec, per-arm wall time — **Not tracked**.
- **Evaluation leakage:** hard30 ∩ held-out 110 = 0 (by construction); hard40 ⊂ val80. Screen caveat remains: hard sets are not confirmation sets.
- **Paid Ultra reader (G3):** never run.

---

## 6. Recommended Next Moves

1. **H1 on B3-2000-twinB-fb and/or HyDE+twinB tops** (hard40) — expected info: whether chunk/HyDE R@16 lifts convert to judge yes-rate (E4 failed to); ~45 calls each.
2. **Reconcile twinB-fb baseline R@k** (re-score E4’s base folder vs explore folder on identical code/corpus) — expected info: remove 3–9 pp baseline ambiguity before any legal claim.
3. **A82 ablations on hard30** (k, pool, session vs turn mix) — expected info: whether 18/30 is stable or judge noise; ~34 calls per arm.
4. **Defer** A14/A16/A22/A23/A18/A19 builds and C2 until (1) shows a reading win; held-out 110 only if a formal CANDIDATE appears.

---

## Artifact index (primary)

| Track | Path |
|---|---|
| Main explore table | `spec/stages/s09-new-runs/checks/explore-main.md` |
| Main G1/G2 | `checks/main-g1.md`, `checks/main-g2.md` |
| Legal E4 | `checks/legal-e4.json`, `results/legal/v1b/E4-hyde/en/legal-hard40/20261106_154507/` |
| Legal H1 | `checks/legal-real.md` |
| Legal 0-call + dense | `checks/explore-legal0.md`, `checks/explore-leftovers.md` |
| HyDE comps | `checks/explore-hyde-comps.md` |
