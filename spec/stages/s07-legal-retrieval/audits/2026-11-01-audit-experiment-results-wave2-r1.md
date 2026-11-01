sha256: 4ffec72a03d29973f5d308ea63686e707acfaa13d0010ba12f17108c55faf89a

# audit-experiment-results audit - s07-legal-retrieval - 2026-11-01

Snapshot: commit `c51f611303cf829447569520bada6ae41ea866df`; scope wave-2 val80 + confirm200 for B5-parent / B4-sent (vs wave-1 confirm arms). Key artifacts (sha256):

| Run | metrics.json | predictions.jsonl |
|---|---|---|
| B5-parent en val80 `20261101_202958` | `15d2605881299385…aa959` | `a3dd24bedc729041…ae113` |
| B5-parent en confirm200 `20261101_205343` | `22179e62bd0008db…c6aa9` | `762c513acff5d5ed…0efb74` |
| B5-parent ru val80 `20261101_205146` | `26e2485d6757eb1c…db3d1` | `e966fefcfccbacd1…a0db3c` |
| B5-parent ru confirm200 `20261101_205350` | `5f10eb22a139d628…a5461` | `1de858593f824c4c…bb3d1b` |
| B4-sent en val80 `20261101_202926` | `11fdc4e065e61c6e…b83cd` | `5984aeffd30de650…41fe3` |
| B4-sent en confirm200 `20261101_205421` | `9ba3aa2e958d17e4…4aa41` | `48123249054bcd7e…3c9a5` |
| B4-sent ru val80 `20261101_205141` | `b97aabd7518307e6…7e16e` | `ecc4b472df0e9f82…181ec` |
| B4-sent ru confirm200 `20261101_205428` | `d3b1c531abd06db2…690b0` | `0d4446a097a15c08…726befd` |
| reference en val80 `20261031_233224` | `80ae5a4669aabde5…30f68` | `bba2573adbfc6a4b…7928ad` |
| D5-minilm en val80 `20261101_205106` | `49800fd92f767b32…5cb4d4` | `d28f867c338588df…803a5a` |
| F1-xref en val80 `20261101_203100` | `bbf328418b9b2ef0…ed965f` | `f9edbf32e746ac5c…f16a` |

Also audited: remaining wave-2 val80 runs under `results/legal/{B6-semantic,E2-template,G2-budget,G3-mmr,G4-trim}/`; wave-1 confirm200 for D6-short / D6-route / B1-2000 / reference; `checks/wave2.md` + `wave2.json`; `checks/confirm200.md`; `legal/{arms,pipeline,rerank,xref,chunk,assemble,metric}.py`; splits `val80.json` / `confirm200.json`.

Purpose: Can these results be trusted as evidence for the stage’s goal? | Decision it feeds: are wave-2 val80 numbers and confirm200 winner picks trustworthy enough to keep B5-parent / B4-sent as wave-2 confirm arms and move on?

Auditor model: inherit (Cursor cloud run `bc-dc328aee-826c-53e8-8814-fea8190aada2`; `run-info.originalModelName` was null). Handoff named the agent `audit-experiment-results`; this report does not adopt executor “why” text until after independent recomputation.

## Verdict
**TRUSTWORTHY WITH CAVEATS** — yes: keep **B5-parent** and **B4-sent** as the wave-2 confirm200 arms and move on; their shared-index recall numbers recompute cleanly, beat the reference with uncertainty that does not cross zero on the slices that justified the picks, and confirm200 reproduces the same ordering story. Do not treat the rest of the wave-2 grid as equally informative: **F1-xref** and **D5-minilm** are structural no-ops for recall@64.

n per arm (in / out / excluded): EN val80 80/80/0 for every wave-2 arm; RU val80 40/40 with headline n=39 (1 short doc excluded); EN confirm200 200/200/0; RU confirm200 100/100 with headline n=98 (2 short). `llm_calls=0` everywhere checked. PROXY: **B6-semantic** is a labelled lexical stand-in for embedding semantic chunking (code + `wave2.md` + fix_plan D7); no other wave-2 component is a stub.

Headline deltas (shared-index recall@64, paired vs reference, 5000-draw bootstrap 95% CI, points):

| Comparison | Δ | 95% CI | n |
|---|---:|---|---:|
| B5-parent − ref, EN val80 | +20.51 | [+12.71, +28.68] | 80 |
| B4-sent − ref, RU val80 | +19.15 | [+6.56, +30.83] | 39 |
| B4-sent − ref, EN val80 | +5.61 | [−1.48, +12.72] | 80 |
| B5-parent − ref, RU val80 | +8.12 | [−6.89, +22.44] | 39 |
| B5-parent − ref, EN confirm200 | +14.50 | [+9.47, +19.53] | 200 |
| B4-sent − ref, EN confirm200 | +4.96 | [+0.62, +9.31] | 200 |
| B5-parent − ref, RU confirm200 | +17.27 | [+8.98, +25.57] | 98 |
| B4-sent − ref, RU confirm200 | +18.76 | [+11.68, +25.95] | 98 |
| B5 − B1-2000, EN confirm200 | −15.25 | [−20.95, −9.72] | 200 |
| B5 − D6-short, EN confirm200 | −36.13 | [−42.60, −29.45] | 200 |

So: B5 is the clear new EN arm; B4 is the clear new RU arm; both beat reference on held-out confirm200; neither challenges B1/D6. That matches a “keep as wave-2 confirm arms, do not promote over wave-1 winners” reading.

Blocking, in order of impact:
None for the stated decision (keep B5/B4 confirm arms).

## Issues

### #1 F1-xref cannot affect top-64 — MAJOR
**What's wrong.** `expand_xref` appends up to 4 chunks to the end of a pool of 100; the pipeline then takes `ranked[:64]`. Appended xref chunks never enter the scored set. On EN val80, F1 matches reference on every k∈{1,4,16,64} metric for all 80 queries (`tok64_diff=0`, `any_k_metric_diff=0`); RU val80 is fully identical including failure labels (40/40). The table line “F1 matches reference 33.5” is numerically true and mechanistically uninformative.
**Evidence.** `legal/pipeline.py` sets `pool = 100` when `expand != "none"`, calls `expand_xref(...)` which returns `ranked + added`, then `ranked[:k]` with `k=64`. Paired bootstrap Δrecall@64 vs reference = +0.00 [+0.00,+0.00], W/L/T=0/0/80. Fresh in-memory rescore of three qids with `.venv` matched saved F1 recalls.
**Why it matters for the goal.** A11/A13 require a real one-factor test tied to FC5/FC6. This arm did not test expand. Severity is MAJOR (not BLOCKING) for this handoff because the decision is about B5/B4, not promoting F1; it would be BLOCKING for any “F1 does nothing / stack F1” claim.
**How it arises.** Expand runs before the cut but only appends; the cut discards the tail.
**Confidence.** High. Refuted if a run shows non-zero token or recall@64 diffs vs reference on the same split with this code path, or if expand inserts into the head.
**How to verify or refute.** Diff F1 vs reference predictions (`jq` on `k` fields). Read `expand_xref` return and the `[:k]` after it. A fix that splices xref hits into the top-k (or expands before retrieval) should move at least tokens@64 on some queries.
**Fix direction.** Insert expanded chunks by score / replace weak tail slots before the k cut; re-run val80 before any FC5/FC6 conclusion.

### #2 D5-minilm cannot change recall@64 — MAJOR
**What's wrong.** MiniLM reranks only the BM25 top-50 of a pool of 100, then concatenates BM25 51–100 and cuts at 64. The top-64 *set* is exactly the BM25 top-64 set. Recall@64 (and precision@64 / tokens@64) cannot move. Observed: 80/80 queries identical recall@64 vs reference; Δ=+0.00. Mid-k recall/tokens do move (rerank reorders 1–50), which proves the model ran, but the headline metric cannot.
**Evidence.** `legal/rerank.py` `candidates=50`, `keep=pool` (100); `pipeline.py` then `ranked[:64]`. Bootstrap W/L/T=0/0/80 on recall@64. Classes in `metrics.json` differ from reference only via FC5↔FC2/FC6 boundary relabels that also appear under F1 (pool=100 vs reference pool=64), not via coverage changes.
**Why it matters for the goal.** Wave-2 justified D5 on FC2; reporting “D5 matches reference on all” as a negative result overstates a metric that was frozen by construction. MAJOR for grid honesty; not BLOCKING for keeping B5/B4.
**How it arises.** Rerank window ⊂ top-64; nothing outside BM25@64 can enter.
**Confidence.** High on the set-identity argument; medium that this was unintentional (pool=100 looks like an attempt to allow movement that the cut undoes).
**How to verify or refute.** Recompute set equality of chunk ids at 64 with and without rerank, or temporarily set `candidates=100` / `pool>64` with rerank over the full pool and see whether recall@64 can move.
**Fix direction.** Rerank at least the full top-64 (better: pool≫64, keep=64 from reranked pool); re-run before any D5 claim.

### #3 Dual index in metrics vs shared-only predictions; examples can disagree with `all` — MAJOR
**What's wrong.** `metrics.json` per-source cells are from per-benchmark indexes; `summary.all` and `predictions.jsonl` are shared mini index only (`run.py` comment: “Predictions keep the shared-index rows only”). Per-source example qids in metrics can show a different primary class than the shared-index prediction for the same qid. Readers who treat wave2.md’s privacy/cuad columns and the `all` column as one experiment, or who cite per-source examples as shared-index failures, will mis-attribute.
**Evidence.** B5-parent EN val80: metrics privacy R@64=86.30 vs micro-mean of shared-index privacy rows=84.87; cuad metrics 67.40 vs shared micro 57.36. ContractNLI example `legalbench-rag-e238fb8e-…` is listed under FC2 in metrics examples but shared-index prediction has `failure=ok`, R@64=1.0 (recompute matched). Prior v1a audit (#2) already flagged unlabeled dual indexes; wave-2 fixed labeling on predictions (`index=all`) but still mixes both indexes in one metrics file and in `wave2.md` tables without per-cell index tags beyond the prose line in wave2.md.
**Why it matters for the goal.** Intent is failure-class explanation. Mixing oracle-per-source examples into a shared-corpus story invents mechanism. Severity stayed MAJOR (decision about B5/B4 uses shared `all`, which I recomputed from predictions).
**How it arises.** One run writes `score_sources` + `score_all` into one summary for the table layout.
**Confidence.** High.
**How to verify or refute.** For any metrics example qid, compare `predictions.jsonl` failure/recall; if they match, this issue is overstated for that row. Check whether wave2.md documents the dual index (it does in one sentence).
**Fix direction.** Tag every metrics block with `index=source|all`; put examples only next to the index they came from; or write both prediction streams with `index` set.

### #4 FC5 vs FC2 primary labels are unstable at recall=0 — MAJOR
**What's wrong.** On reference EN val80, saved `maud:1113` is FC5; a fresh shared-index rescore of the same arm/code/data yields FC2 with identical R@64=0 and identical tokens@64. F1’s only diffs vs reference are four such failure flips with zero metric change. Class counts near the FC5/FC2/FC6 boundary are not reliable enough for fine “why” claims.
**Evidence.** Independent `.venv` rescore of `reference` / `F1-xref` / `D5-minilm` on `maud:1113`. `failure.py` chooses FC5 when `mentioned` else FC2 at recall≤0; BM25 pool size (64 vs 100) and tie order can flip section-id overlap without changing coverage.
**Why it matters for the goal.** A13 wants class counts vs reference. Coarse moves (B5: FC4 25→1, ok 15→39 on shared-index) are huge and trustworthy; boundary FC5 counts are not.
**How it arises.** Discrete rules on top of tie-sensitive retrieval; pool differs when expand/rerank/assemble ≠ defaults.
**Confidence.** High that labels disagree across rescore; medium on exact tie mechanism.
**How to verify or refute.** Rescore reference val80 twice; count FC5/FC2 flips at R=0. If zero flips with fixed seed/pool, lower severity.
**Fix direction.** Freeze pool=64 for class assignment even when a later stage uses a wider pool; or report FC5/FC2 as a single “miss on gold doc” bucket for headlines.

### #5 B4 EN val80 alone would not clear a winner bar — NOTE (severity raised from noise only because confirm200 was already run)
**What's wrong.** B4-sent was sent to confirm partly as “best new RU arm” (justified: RU val80 Δ=+19.2, CI excludes 0). On EN val80 the paired CI crosses 0 (+5.6 [−1.5,+12.7]). confirm200 later shows a small but CI-positive EN gain (+5.0 [+0.6,+9.3]). The pick is fine retrospectively; the val80 EN evidence was weak.
**Evidence.** Bootstrap table in Verdict. Per-source EN val80 W/L/T for B4 vs ref includes privacy 6/9/5 (net loss on PrivacyQA).
**Why it matters for the goal.** confirm200 must not choose methods (A17). Here val80 chose B4 for RU; confirm validated. No process breach. NOTE for future winner gates: require CI≠cross-0 on the language that justifies the arm, or accept exploratory confirm.
**Confidence.** High on the CI; the process reading is medium.
**How to verify or refute.** Recompute paired bootstrap on B4 EN val80; if lo>0, this note is wrong.
**Fix direction.** Document winner rule: language-specific CI, then one confirm200.

### #6 B6-semantic is a labelled PROXY for embedding semantic chunking — NOTE
**What's wrong.** `chunk.py` `semantic_spans` uses adjacent-sentence token Jaccard, not embeddings. That is a real one-factor chunk change, but not the method name’s usual meaning.
**Evidence.** Docstring in `legal/chunk.py` lines 172–178; `wave2.md` deviation line; fix_plan D7. EN val80 Δ=−7.6 [−15.3,−0.5] vs reference — a real loss for this lexical proxy.
**Why it matters for the goal.** ARCHITECTURE tags PROXY when a stand-in runs; here the label lives in prose, not `manifest.proxies` (legal runs have no manifest). Acceptable as NOTE because it is disclosed.
**Confidence.** High.
**How to verify or refute.** Grep for embedding calls in the B6 path; if present, this is wrong.
**Fix direction.** Rename arm or set an explicit PROXY flag in metrics payload.

### #7 No resolved per-run config/manifest beside metrics — MINOR
**What's wrong.** Wave-2 run folders contain only `metrics.json`, `predictions.jsonl`, and sometimes `summary.md`. No frozen arm dict, commit, or command. Arm semantics must be recovered from current `legal/arms.py` + code.
**Evidence.** `find results/legal/B5-parent -type f`. Catalogue item 18 / REFORMS reproducibility.
**Why it matters for the goal.** Enough exists to audit today at this commit; weaker if arms.py changes later.
**Confidence.** High.
**How to verify or refute.** List run directories for `config.yaml` / `manifest.json`.
**Fix direction.** Write `arm` JSON + git sha into each run folder at score time.

### #8 B5 token budget is ~6× reference — NOTE
**What's wrong.** Shared-index mean tokens@64: reference 6634 vs B5-parent 40377 (EN val80). Parent windows are scored as returned text; overlap across hits inflates the sum. Recall gain is real (PrivacyQA W/L/T 17/1/2, mean Δ=+57.8 pt on that source) but not free.
**Evidence.** `metrics.json` `summary.all.tokens_mean`; open-coding sample shows large PrivacyQA 0→1 flips with `fc9=true` (found but buried under low precision).
**Why it matters for the goal.** Brief cares about tokens in context. Stacking B5 with long-chunk or routed arms needs an explicit budget comparison; for “keep confirm arm” it is informational.
**Confidence.** High.
**How to verify or refute.** Recompute mean tokens from predictions `k.64.tokens`.
**Fix direction.** Report unique-char or unique-token union; cap parent window strictly at 500 chars before scoring.

## What I could not check
- **Official char-metric equality to LegalBench-RAG known case (A4)** for these runs: out of scope for a results wave; relied on prior metric audit. Risk: shared systematic bias across arms (comparisons still valid).
- **Full retrieved chunk texts for every query:** predictions omit spans; I could only rescore a small qid sample live (3 + 8) with `.venv`, not re-derive all 80×arms from artifacts alone. Risk: slim writer bug on an unscored arm — mitigated by sample matches and aggregate recompute from stored per-query recalls.
- **D5 ONNX weight identity / cache corruption:** rerank clearly changed mid-k tokens, so the model ran; did not hash the ONNX cache. Risk: low for recall@64 (structurally fixed).
- **Template held-out seen vs unseen for E2:** E2 is a clear shared-index disaster (EN all 13.7; CUAD shared recalls all 0.0/20); held-out split not rechecked here. Risk: does not affect B5/B4.
- **Auditor model id:** host returned `originalModelName: null`.

## Ambiguities and questions
1. **“Keep B5/B4 as confirm arms” vs “promote toward reading/v1b stack.”** Numbers support keeping them in the confirm200 ledger below D6/B1. They do **not** support replacing D6-short/route. Executor should state which.
2. **Is wave-2 “done” if F1/D5 never actually tested their factors?** For the B5/B4 decision, yes. For must-have A11 grid completeness on FC5/FC2 rerank/expand, no — needs a code fix + rerun (human/executor call).
3. **B4 target FC9:** FC9 is a flag (`recall≥0.95` & `precision<0.05`), not a primary miss class. B4’s shared-index story is mixed EN / strong RU, not a clean FC9 precision win (P@64 0.59→0.52). Prefer describing B4 as short-chunk RU recall, not “FC9 solved.”

## Outside the inventory
- `results/legal/v1b/` ladder stamps (`20261101_205523`, `210030`, `210755`) and `_budget/v1b_calls.json` — v1b activity concurrent with this snapshot; not scored in this audit.
- Wave-1 / dense / gate dirs under `results/legal/` — used only as comparison baselines where named.
- No extra unlisted wave-2 val80 stamp folders for the audited arms (single run each).

## What I checked and found clean
- Inventory section `orchestration.md#results-audit-audit-experiment-results-per-phase` present; brief goal/intent/A11–A13/A17 readable.
- Split disjointness: smoke4∩debug16∩val80∩confirm200 = ∅; val80 EN prediction qids == split ids (80); confirm200 EN identical across reference/B4/B5/B1/D6 (200).
- EN/RU ID parity on RU subsets; RU headline drops short docs (val80 n=39, confirm n=98) consistently.
- `validate_arms()`: every wave-2 arm changes exactly one declared factor vs parent.
- Aggregates: micro-mean of shared-index prediction recall@64 matches `metrics.summary.all` for all audited arms; `wave2.md` / `confirm200.md` `all` cells match metrics to 0.1.
- `llm_calls=0` on all wave-2 val80 + B4/B5 confirm200 metrics.
- Precision@64 remains ≪1–2% on fixed/sentence arms (no metric blow-up); G2 higher P with 2k token budget is expected.
- E2 negative result is real and large (EN Δ=−19.9 [−29.0,−10.5]); not hollow.
- G2/G3/G4/B6 move tokens and/or recall vs reference (not identical ablations), aside from G3 RU mean recall tying reference while tokens differ.
- confirm200 was not used to *choose* B5/B4 (val80 first); confirm ranks them below wave-1 winners — consistent with A17 spirit for this add-on.
- Independence surface: legal track results only; no main-track `results/lme` writes inspected as part of these runs.
- Error-analysis (~20 B5 + ~21 B4 shared-index rows): B5 gains concentrate on PrivacyQA 0→1 with fc9; regressions exist but are outnumbered; B4 shows both large CUAD regressions and large RU-relevant gains — matches the bootstrap story, not a cherry-pick.

---

Verdict: **TRUSTWORTHY WITH CAVEATS** — keep B5-parent and B4-sent as wave-2 confirm arms; fix F1/D5 before trusting those arms’ “why.”
Blocking: **None** (for this decision).
Report path: return-only (executor should save as `spec/stages/s07-legal-retrieval/audits/2026-11-01-audit-experiment-results-wave2-r1.md` with `sha256:`).
