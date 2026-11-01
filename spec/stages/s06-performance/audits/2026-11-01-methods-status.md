# Methods status — s06-performance

Regenerable from repo artifacts only (no new runs).  
Primary sources: `configs/archs/*.yaml`, `configs/base.yaml`, `spec/stages/s06-performance/{brief,plan,fix_plan,orchestration}.md`, `checks/val40-six-summary.json`, `checks/validation/{ultra,vl}/summary.json`, `checks/answerer-validation/summary.json`, `checks/session-progress.json`, `results/lme/<arch>/<run>/{manifest,metrics,predictions,calls}.json(l)`, `spec/EXPERIMENTS.md` row `s06-sc7-val40-six`, audits AV5–AV9.  
Wilson 95% intervals below are derived from each run’s `n_correct`/`n` (same formula as `lme.metrics.wilson_interval`).  
Snapshot: branch `cursor/s06-performance-paths-436e` after AV9; day budget `results/lme/_budget/budget_day.json` = `{"day":"2026-11-01","count":528}`.

---

## 1. Summary

**Conclusion.** On val40 under the SC7 Ultra batched judge (size 8), the hybrid baseline **A72 is still ahead** at **31/40 = 0.775**. Dense-only A47 and calibrated-abstention A64 tie at 0.750; temporal A62 and PROXY decomposition A30 sit at 0.725; enumerate-count A63 drops to 0.625 with heavy parse/infra noise. No lever beat A72 on this n=40 slice; Wilson intervals all overlap. Batching the **judge** is validated enough to score with (D7 caveat); batching the **answerer** is rejected (`batch.read` stays 0). Stage hygiene is closed (AV9 CONTINUE); the open work is **human Done-test review**, not more free calls today.

What was tried: SC7 judge rejudge (Ultra then VL), answerer batch probe, partial batched debug8 sweep of several s04 method-card arms, then six-arm val40 (310/500 calls). What is ahead: human review of Done test + standing caveats; any next science needs a new fix_plan row and a new UTC-day budget. Still open: whether Done-test item 5 is accepted as “val40 six supersedes every method-card debug8”; whether to ever pay for A59/A61 val40; whether A30 should be re-run with fastembed before ranking it with peers. Next step: **you** accept or reject the Done-test reading and pick (or defer) follow-on arms — agent should not start new real calls on 2026-11-01.

---

## 2. Methods table

Legend for status: **run** = finished real eval in this stage (or cited prior rung); **held** = registered, deliberately not started here; **dropped** = rejected for live use; **ready** = config exists, not exercised in s06 science; **blocked** = cannot run under current policy/budget.

Cost columns for val40 use `manifest.real_calls` / `real_calls_by_role` and sums from `calls.jsonl` (`tokens_in`, `tokens_out`, `latency_ms`). Tokens and latency are **per question** = total / `n` (n=40 on val40, n=8 on debug8).

### 2.1 SC7 val40 six (deepest science this stage)

| id | short name | what it is | settings vs parent | target failure / hypothesis | status | deepest rung | headline | cost | verdict | audit |
|---|---|---|---|---|---|---|---|---|---|---|
| **A72** | hybrid baseline | Real Okapi BM25 + fastembed bge-small fused with RRF; sessions as units; direct answer. Example: retrieve top-5 sessions by hybrid score, ask the reader once. | Parent **A07**. Differs: `store=C-HYBRID`, `rank=E-RRF`, `rrf_k=60`, `dense_backend=fastembed`, `answer=G-DIRECT`, `k=5`, `pool=50`, `order=relevance`. | Reference retrieval baseline (s04). | **run** (SC7) | **val** n=40 scored (`results/lme/A72/20261101_163235`) | **0.775** (31/40), Wilson95 **[0.625, 0.877]**; by ability IE 0.875 / MS 0.625 / KU 0.625 / TR 0.75 / ABS 1.0 (`metrics.json`) | 45 calls (read 40, judge 5); ~14079 in / ~36 out tok/q; ~2150 ms/q | **keep** as reference | AV7 full recompute of labels; AV9 hygiene |
| **A47** | dense store | Dense-only store (no BM25), top-k by embedding. Same reader stack as A72 on val40. | Parent **A06**. Differs: `store=C-DENSE`, `rank=E-TOPK` (no `rrf_k`), `dense_backend=fastembed`. | Real dense beats hash stand-in on evidence recall (EVREC was PROXY in s04). | **run** | **val** n=40 (`A47/20261101_163701`) | **0.750** (30/40) **[0.598, 0.858]**; TR 0.625 vs A72’s 0.75 | 45 calls; ~13941 / ~45 tok/q; ~2008 ms/q | **inconclusive** vs A72 (−1/40, intervals overlap) | AV7 |
| **A62** | temporal answer | Hybrid retrieve + chrono order + date tags + temporal answer prompt. Meant to help “what happened first / how many days ago”. | Parent **A72**. Differs: `order=chrono`, `dates=F-DATES`, `answer=G-TEMPORAL`. | TR / temporal-reasoning errors. | **run** | **val** n=40 (`A62/20261101_164100`) | **0.725** (29/40) **[0.572, 0.839]**; **TR ability 0.50** (worse than A72) | 45 calls; ~14105 / ~48 tok/q; ~2386 ms/q; `n_parse_fallback=1` | **drop** as default add-on on this val40 (hurts TR it targeted) | AV7 |
| **A64** | calibrated abstention | Hybrid + verbal confidence + abstain if below threshold. | Parent **A72**. Differs: `answer=G-CALIB`, `verbal=true`, `abstain=true`, `abstain_threshold=0.4`. | Wrong answers on thin evidence → prefer abstention_error over evidence_present_wrong. | **run** | **val** n=40 (`A64/20261101_164715`) | **0.750** (30/40) **[0.598, 0.858]**; abstained 9 vs A72’s 10; fcc abstention_error 1 vs A72’s 2 | 45 calls; ~14114 / ~53 tok/q; ~3108 ms/q | **inconclusive** (−1/40 vs A72) | AV7 |
| **A63** | enumerate-count | Hybrid with larger k and aggregate “list then count” answer; session dedupe. | Parent **A72**. Differs: `k=20`, `answer=G-AGG`, `dedupe_session=true`. | Multi-session counting / aggregation misses. | **run** (noisy) | **val** n=40 (`A63/20261101_165218`) | **0.625** (25/40) **[0.470, 0.758]**; `n_parse_fallback=11`; fcc infra_error **5**, abstention_error 6 | 45 calls but **~53089 in-tok/q** (≈3.8× A72) and ~5385 ms/q | **drop / do not rank** without a clean re-run footnote | AV7 MAJOR #2 |
| **A30** | query decomposition | Hybrid + LLM query decomposition before retrieve. | Parent **A07**. Differs: `query=D-DECOMP`; **no** `dense_backend` → harness default **hash256** (`manifest.proxies=["dense=hash256"]`). `budget.max_calls=32`. | MS counting via better queries. | **run** but **PROXY** dense | **val** n=40 (`A30/20261101_165832`) | **0.725** (29/40) **[0.572, 0.839]**; MS ability **0.50** (below A72 0.625) | **85** calls (query 40 + read 40 + judge 5); ~13522 / ~74 tok/q; ~2923 ms/q | **inconclusive** as retrieval peer; **keep only as decomp appendix** with PROXY tag | AV7 #1; EXPERIMENTS `s06-sc7-val40-six` |

Shared val40 pin (all six manifests): `set=sets/val40.json`, reader `nvidia/nemotron-3.5-super-vl:free`, judge `nvidia/nemotron-3-ultra-550b-a55b:free`, `batch_judge=8`, `batch_read=0`, `status=success`. Summary file: `checks/val40-six-summary.json` (spent **310**/500).

### 2.2 Held / skipped by SC7 (registered, not val40’d here)

| id | short name | what it is | settings vs parent | hypothesis | status | deepest relevant rung | headline (prior, not s06 val40) | cost note | verdict | audit |
|---|---|---|---|---|---|---|---|---|---|---|
| **A59** | extract+batch+consol | Fact units, batched extract N=10, consolidate, facts-first into hybrid. | Parent **A72**. Differs: `unit=A-FACT`, `write=B-EXTRACT`, `batch=true`, `batch_n=10`, `consol=true`, `facts_first=true`, `facts_theta=0.05`, `k=10`, `max_calls=80`. | Writer-side memory quality. | **held** (SC7: hundreds of writer calls on val40) | debug8 prior `A59/20261031_005434` Laguna: **0.75** (6/8), 88 calls | not re-scored under Ultra/VL in s06 | val40 estimate ≫ cap | **hold** | none this stage (excluded by SC7) |
| **A61** | session tree | Two-layer C-TREE retrieve (L1 session + L2 period). | Parent **A72**. Differs: `store=C-TREE`, `tree=true`, `fanout=8`, `layers=2`, `tree_top_p=2`, `batch_n=10`, `max_calls=120`. | Hierarchical memory. | **held** (same writer/cost reason) | debug8 prior `A61/20261030_231906` Laguna: **0.75** (6/8), 54 calls | EXPERIMENTS phase3 caveats (≠ full C-TREE v0.2 claim) | expensive | **hold** | none this stage |
| **A13** | summary units | Batched summary writer. | Parent A11; `unit=A-SUMMARY`, `write=B-BATCH`, `batch_n=3`, `max_calls=200`. | MS overview vs IE loss. | **held** (SC3/SC7 skip writers) | s02 ultra-partial debug8 cited elsewhere; **no s06 val40** | — | — | **hold** | none |
| **A15** | facts extract | Fact extract batch_n=3; arch yaml still pins lightning/Gemma judge overrides. | Parent A14; `unit=A-FACT`, `write=B-EXTRACT`, `k=10`. | Facts-only vs IE wording. | **held** | canary-era only in s06 policy | — | judge overlay stale vs SC6 | **hold** | none |
| **A16** | KV+time facts | Dated KV extract; chrono order. | Parent A14; `unit=A-KVTIME`, chrono order. | TR/KU dating. | **held** | canary-era | — | same | **hold** | none |
| **A00–A46 except A30** | early hybrid tweaks | Mostly hash256-era arms; Laguna cluster notes in fix_plan SC7. | various | early ablations | **held** (deliberate SC7 scope) | prior debug8 exists off-stage | most ~0.625 per fix_plan note (not re-verified here) | — | **out of s06 scope** | none |

### 2.3 Partial s06 batched debug8 sweep (pre-SC7 / soft-cap session)

From `checks/session-progress.json` + latest success folders. Judge flipped mid-queue from VL to Ultra (see caveats). n=8 always; Wilson intervals wide — treat as smoke, not ranking.

| id | short name | vs A72 | status | deepest | headline | cost | verdict | audit |
|---|---|---|---|---|---|---|---|---|
| A72 | hybrid | — | **run** d8 | debug `A72/20261101_103141` | 0.75 (6/8); judge **VL** | 9 calls | keep baseline | mechanics / session log |
| A48 | cross-encoder rerank | `rank=E-RERANK`, `rerank_backend=crossencoder` | **run** d8 | `A48/20261101_103258` | 0.625 (5/8); judge VL | 9 | inconclusive (n=8) | none deep |
| A49 | chrono+dates, G-DIRECT | `order=chrono`, `dates=F-DATES` | **run** d8 | `A49/20261101_103354` | 0.625; VL | 9 | inconclusive | none deep |
| A50 | MMR | `rank=E-MMR`, `mmr_lambda=0.7` | **run** d8 | `A50/20261101_103516` | 0.625; VL | 9 | inconclusive | none deep |
| A51 | compact sessions | `compact=true` | **run** d8 | `A51/20261101_103913` | 0.625; judge **Ultra** | 13 | inconclusive | none deep |
| A52 | rules classifier | `routing.rules=true` | **run** d8 | `A52/20261101_104033` | 0.625; Ultra | 9 | inconclusive | none deep |
| A53 | rules+route | `routing.rules=true` (route step) | **run** d8 | `A53/20261101_104607` | 0.625; Ultra | 9 | inconclusive | none deep |
| A54 | LLM classifier | `routing.llm=true` (+1 call/Q) | **run** d8 | `A54/20261101_104136` | 0.625; Ultra | 17 | inconclusive | none deep |
| A56 | step-back query | `query=D-STEPBACK` | **run** d8 | `A56/20261101_104331` | 0.625; Ultra | 17 | inconclusive | none deep |
| A71 | oracle routing | `routing.oracle=true` (**ORACLE** upper-bound; not a deployable method) | **run** d8 | `A71/20261101_104458` | 0.625; Ultra | 9 | not for accuracy tables | none deep |
| **A60** | A59+validity intervals | Parent **A59** + `validity=true` | **run** d8 | `A60/20261101_104808` | **0.375** (3/8); Ultra; writer-heavy | **88** calls (write 79, read 8, judge 1); ~mean latency 31.6 s/call | **drop / revisit** — worse than A59’s prior 0.75 Laguna d8 | session-progress only |

### 2.4 Stage infrastructure (not “methods”, but what s06 actually shipped)

| id | what | status | result | verdict | audit |
|---|---|---|---|---|---|
| Batched judge Ultra | Rejudge frozen 80 vs Laguna; sizes 16→8→4; shuffle | **run** | size 8: **78/80=0.975**; shuffle named-qid fail on `a89d7624` → **D7 keep 8**; `checks/validation/ultra/summary.json` total_real **92** | **keep size 8 as scoring pin** via `--batch-judge 8`; base default restored to 0 (AV8) | AV5 full; AV9 |
| Batched judge VL | Comparison only | **run** | size 16: **80/80**; size 8 failed named lenient → chosen_size **16**; total_real **36** (`checks/validation/vl/summary.json`) | comparison-only (D8); live judge stays Ultra | AV5 |
| Batched answerer | Pack 16 then 8 frozen reader prompts | **run** / **dropped** for live | size 16 parse miss; size 8 exact **2/8**; `batch.read` stays 0 (`checks/answerer-validation/summary.json`, 2 real calls) | **drop** | AV6 |
| Rule judge / three-pass / ledger | Harness | **run** (FakeLLM + canary path) | mechanics WITH CAVEATS | keep | mechanics r1; planted-bug test |

---

## 3. What we learned

### Verified (from val40 predictions + metrics)

1. **A72 remains the best point estimate on this val40 under Ultra batch-8.** Nobody gained more than +1 net question vs A72; A63 lost 6. Intervals overlap — this is not a crowning study (`val40-six-summary.json`, AV7).

2. **A62’s temporal stack did not help TR here — it hurt.** Ability TR 0.50 vs A72 0.75. Concrete hurts:
   - `gpt4_7de946e7` (“Which health issue first, persistent cough or skin tag removal?”): A72 → “The persistent cough” (correct); A62 → “The skin tag removal”.
   - `gpt4_65aabe59` (“smart thermostat vs mesh network first?”): A72 → smart thermostat; A62 → mesh network first.  
   Source: `predictions.jsonl` in `A72/20261101_163235` and `A62/20261101_164100`.

3. **A47 dense is nearly tied, not better.** Net −1 vs A72. Help: `gpt4_9a159967` (“Which airline did I fly with most in March and April?”, gold United): A72 → American Airlines (`assembly_drop`); A47 → United Airlines. Hurts are abstentions on solvable TR (`gpt4_1e4a8aeb` gardening→tomato days; `gpt4_468eb063` Emma days). Dense retrieval fixed one assembly miss and lost two by over-abstaining.

4. **A64 abstention calibration did not lift accuracy.** Same 30/40 as A47; sole exclusive hurt vs A72: `gpt4_1e4a8aeb` answered “1 day” instead of “6 days” (`evidence_present_wrong`) — calibration did not abstain when it should have, and mis-counted when it answered.

5. **A63 aggregate path is unsafe to interpret as “aggregation fails.”** 11/40 `parse_fallback`, 5 `infra_error`, 17 abstentions, ~3.8× input tokens/q. Several A72-correct KU/IE items become boilerplate abstention (`eace081b` Hawaii/Oahu; `4b24c848` H&M tops). That is harness/reader fragility under G-AGG, not a clean method comparison (AV7 #2).

6. **A30 decomposition is a PROXY peer.** `dense=hash256` while others use fastembed. It uniquely fixes `ba61f0b9` (“How many women on Rachel’s team?”, gold 6): A72→“5 women”, A30→“6”. It also matches A47 on the airline question. But it **hurts MS** (`67e0d0f2` courses: A72→20 correct, A30→12) and loses TR/KU items to abstention/assembly — so the hypothesis “decomp helps MS counting” is **not** supported on this val40 (MS ability 0.50 vs A72 0.625).

7. **A60 + validity on debug8 collapsed** to 0.375 with 88 calls vs A59’s earlier Laguna 0.75 — writer-side change under Ultra/VL is not a free upgrade (`A60/20261101_104808`).

### Suspected (not proven)

- Ultra batch-8 remaining sensitivity on preference qid `a89d7624` (D7 shuffle) may still flip edge preference items; A59 was the shuffle flip participant and is outside this val40 set.
- A63’s token blow-up suggests the aggregate prompt packs far more context (k=20) and the reader collapses to abstention; a single-mode or smaller-k re-run might recover score — **not tested**.
- A30 with fastembed might move MS — **not tested**; current 0.725 mixes decomp with hash dense.

---

## 4. Failure-class picture

From each val40 `metrics.json` → `failure_class_counts` (wrong items only; correct = n_correct). ABS ability is 8/8 on every arm.

| class | A72 (ref) | A47 | A64 | A62 | A30 PROXY | A63 |
|---|---:|---:|---:|---:|---:|---:|
| correct | 31 | 30 | 30 | 29 | 29 | 25 |
| evidence_present_wrong | 7 | 6 | 8 | 9 | 5 | 5 |
| abstention_error | 2 | 4 | 1 | 2 | 3 | 6 |
| assembly_drop | 1 | 0 | 1 | 0 | 3 | 0 |
| infra_error | 0 | 0 | 0 | 0 | 0 | **5** |
| n_parse_fallback (metric) | 0 | 0 | 0 | 1 | 0 | **11** |
| n_abstained | 10 | 12 | 9 | 10 | 11 | 17 |
| retrieval_fail (metric) | 2 | 4 | 2 | 2 | 5 | 0 |
| reading_fail (metric) | 8 | 6 | 8 | 9 | 6 | 15 |

**Unaddressed / still dominant:** `evidence_present_wrong` remains the main miss class on the leading arms (reader has evidence, answer wrong) — none of A47/A62/A64/A30 cleared it. Retrieval miss is small on A72/A62/A64 (2) and higher on A47 (4) and PROXY A30 (5). Preference/IE edge cases and TR day-counting still move individual flips. Writer-side memory (A59/A61/A60) and true multi-hop assembly were **not** stressed on val40 this stage.

---

## 5. Deviations and caveats

- **SC7 replaced** the brief’s “debug8 every method-card arm” and “val40 next stage” with Ultra/VL rejudge + answerer probe + six-arm val40 (fix_plan SC7; O5 cancelled; AV9 Done-test item 5 = PASS only under supersession reading).
- **Judge stack:** SC6 moved live judge to Ultra free; Gemma path abandoned (D4 cancelled). Early debug8 arms A72/A48–A50 in session-progress were scored by **VL** as judge; later arms by Ultra — not comparable as one table.
- **D7:** Ultra size 8 kept despite named-qid shuffle failure on `a89d7624` (`checks/validation/ultra/summary.json` `chosen_note`, `shuffle_supplement.position_ok=false`).
- **D8:** VL comparison-only; live judge Ultra.
- **D9 / AV6:** answerer batching rejected; `batch.read=0`.
- **AV8:** `configs/base.yaml` `batch.judge` restored to **0**; scoring pin is CLI `--batch-judge 8` / `pass-rules.sc7.json` (not the default).
- **A30 PROXY:** hash256 dense vs fastembed peers — do not rank without the tag (AV7).
- **A63 noise:** parse/infra — do not eliminate/crown from this single run (AV7).
- **git_dirty=true** on all six val40 manifests (committed mid-sweep).
- **Day soft band:** AP5 ~300–500 free; day count **528** after val40 — no more real arms that UTC day (AV7/AV9).
- **Stale / dirty WT (not in the logged six):** untracked `results/lme/A51/20261101_1037*`, early `A72/20261101_00*`, `A72__s06_smoke3/`, `checks/session-progress.pre-nemotron.json` (called out in stage-close audits).
- **Stale freeze file:** `checks/pass-rules.json` still Gemma-era; SC7 overlay is `pass-rules.sc7.json` (AV5 #5 / AV8 #6).
- **A15/A16 yaml** still carry lightning/Gemma judge overrides from merge — unused by SC7 but A1-adjacent if someone runs them blindly.
- **Skipped rungs:** no confirm/full; no EVREC refresh this stage (prior EVREC remains PROXY from s04); no A59/A61 val40.

---

## 6. Open decisions for you

1. **Accept Done-test item 5 under SC7 supersession (val40 six instead of every method-card debug8)?**  
   - Options: (A) accept AV9 reading; (B) demand remaining method-card debug8 (A59/A61/…) before stage close.  
   - **Recommend A** — SC7 froze the arm list and audits already ran on that freeze; finishing every card now reopens budget without changing the val40 conclusion.

2. **Treat A72 as the carry-forward baseline for the next stage?**  
   - Options: (A) yes; (B) also keep A47/A64 as near-ties for a paired confirm; (C) re-run A63 clean before deciding.  
   - **Recommend A + optional B** — point estimate leader with clean infra; B only if you want a cheap confirm set. Skip C unless you care about aggregate methods specifically.

3. **Re-run A30 with `dense_backend: fastembed` before any peer ranking?**  
   - Options: (A) re-run (~85 calls); (B) leave as PROXY appendix forever; (C) drop decomp.  
   - **Recommend A when budget allows** — current MS regression may be hash dense, not decomp; without it the lever is uninterpretable.

4. **Ever schedule A59 / A61 val40?**  
   - Options: (A) defer to a writer-budget stage; (B) pay now (hundreds of calls); (C) drop.  
   - **Recommend A** — SC7 excluded them for cost; debug8 under Laguna was already 0.75 tied with A72, so val40 is not urgent relative to reader-side `evidence_present_wrong`.

5. **Keep Ultra `batch.judge=8` scoring pin despite D7 shuffle caveat?**  
   - Options: (A) keep (status quo); (B) force size 4; (C) single-mode judge for confirm.  
   - **Recommend A** for sweep scoring; use **C** only for a small confirm set if you distrust preference edges.

6. **Answerer batching?**  
   - Options: (A) leave off; (B) redesign prompts/packer and re-test.  
   - **Recommend A** for now — real evidence failed (2/8 match); redesign is a new stage slice.

7. **A60 validity path?**  
   - Options: (A) drop; (B) diagnose writer 0.375 debug8; (C) ignore until A59 val40.  
   - **Recommend A or C** — do not build on 3/8 without a failure analysis you explicitly request.

---

*End of report. To regenerate: re-read the paths listed in the header; recompute Wilson from `metrics.json`; re-diff `predictions.jsonl` judge_label vs A72 for flip examples; do not launch new runner calls.*
