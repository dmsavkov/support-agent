# fix_plan — s07-legal-retrieval

Deviations from `plan.md` (recorded before acting) and audit issue verdicts (CONFIRMED / REFUTED + evidence).
Where this file and `plan.md` disagree, this file wins.

## Open items
- [done] Prep and unit tests. `checks/prep.json`: SHA256 ok, 0 span mismatches, 544/544 Russian passages located, 8 duplicate passages, 45 short docs, grid-fit 0.3757 / 0.583 / 0.7674. Splits written.
- [done] v1a scoring and both v1a audits. Gate stays outside ±1 on four cells; the reference is the harness reference, not the field guide.
- [done] Prefix probe. `checks/dense-prefix.json`: one query and one passage, dim 1024, prefix not doubled, cosine 0.7455, 0 LLM calls. D3/D4 val80 scoring started after that.
- [done] Harness baseline accepted; D6 split; debug16 side-by-side; debug16 audit TRUSTWORTHY WITH CAVEATS; inspect tops fixed to full mini; predictions labeled/deduped; confirm200 on D6-short / D6-route / B1-2000 (+ reference).
- [done] Wave 2 (0 LLM) justified by reference EN shared-index classes FC4=25 FC2=24 FC5=8 FC6=6 FC9=15 FC3=0: B5/B6 (FC4), D5/E2 (FC2), F1 (FC5/FC6), B4/G2/G3/G4 (FC9). val80 in `checks/wave2.md`; confirm200 winners B5-parent + B4-sent in `checks/confirm200.md`.
- [done] v1b code + FakeLLM/EVREC/proxy + 1 VL canary/method (6/300 calls after C2 re-canary). Judge = Ultra single-mode (D9); no batched-judge sweeps. Ladder pin `checks/v1b-ladder.json` (assembled from 210755+212411).
- [done] Audits: wave2 results r1; v1b mechanics r1; v1b results r1; trajectory r1 → **ADJUST** (mid-v1b hold, not done-test close).
- [done] Human escalation closed (AP5): stack = D6-short / D6-route / B1-2000; mid-v1b hold lifted after s06 Ultra@8; **no A17 waiver**.
- [open] AP6 **(b) confirm200 done** (819/870): E4 EN **+4.50**; F2 EN **+0.12** (flat). Leftover 51. H1 val80 still deferred. Post-confirm audit / trajectory re-check; human accept E4 winner vs F2 non-confirm on EN.

## Deviations
| ID | Date | What | Why / evidence | Status |
|---|---|---|---|---|
| D1 | 2026-11-01 | `legal/*.py` was started before `plan.md` and `fix_plan.md` existed. | Process miss. The approved design was only in the chat. This plan freezes that design; the modules already on disk follow it (`legal/arms.py`, `legal/metric.py`, `legal/load.py`, `legal/pipeline.py`, and the chunk/tokenize/corpus helpers). No further behaviour change until it is recorded here first. | done |
| D2 | 2026-11-01 | The plan says stop and do not start wave-1 when mini recall@64 is outside ±1. Four cells are outside. The reference stays fixed-500 / overlap 0 / bm25s Lucene / `\w+` / Snowball. Wave-1 BM25 arms still run on that written reference. | `checks/gate.json` (run `results/legal/gate/20261031_232452`, 0 LLM calls). EN: PrivacyQA 48.30 (48.2), ContractNLI 65.11 (65.0), MAUD 4.74 (5.4), All 34.38 (35.0) inside ±1; CUAD 45.79 vs 48.1 (2.31 outside). RU Snowball, short docs dropped: ContractNLI 56.42 vs 54.9, CUAD 35.23 vs 38.4. RU raw: ContractNLI 46.77 (47.2) inside; CUAD 23.12 vs 24.6. Precision@64 is 0.17–1.58, so the metric is not double-counting. Probes that were not adopted: `method=robertson` ContractNLI 63.17; bm25s stopword tokenizer 66.56; recursive-500 CUAD 41.29 (further away); overlap 100 CUAD 48.36 but that changes the written reference; single-document CUAD 88.4. The user asked to finish the build rather than wait on a retune. | done |
| D3 | 2026-11-01 | fastembed 0.7's `query_embed` / `passage_embed` for `intfloat/multilingual-e5-large` do not add `query: ` / `passage: `. `legal/dense.py` adds each prefix once. A string that already starts with the prefix is left as-is. | The model card in `fastembed/text/pooled_embedding.py` says prefixes are necessary. `OnnxTextEmbedding.query_embed` only forwards the raw string. Doubling would happen if both layers added it. Recorded before the wrapper change. Probe: `checks/dense-prefix.json` (dim 1024, doubled false). val80 scores: `checks/dense.md`. | done |
| D4 | 2026-11-01 | Human accepts the reference as the harness baseline. The four mini-gate cells outside ±1 stay documented and are not retuned. | User message 2026-11-01 19:11 Europe/Moscow. Cells: EN CUAD 45.79 vs 48.1; RU Snowball ContractNLI 56.42 vs 54.9; RU Snowball CUAD 35.23 vs 38.4; RU raw CUAD 23.12 vs 24.6. | done |
| D5 | 2026-11-01 | Split old D6-doc1 into D6-route (route only, full query) and D6-short (route + query text after `;`). D6-doc1 stays held as the historical short name. | Results audit #3: MAUD full-query-on-routed 43.8 vs shortened 57.8. One-factor registry: D6-route changes `route`; D6-short parents on D6-route and changes `query`. | done |
| D6 | 2026-11-01 | Run debug16 side-by-side, then confirm200 on the top 2–3 arms, before v1b. Rewrite stored `predictions.jsonl` with `index`/`arm` and drop duplicate rows. | User message 2026-11-01 19:11 Europe/Moscow. confirm200 table: `checks/confirm200.md`. | done |
| D7 | 2026-11-01 | B6-semantic uses adjacent-sentence token Jaccard cuts, not embedding similarity. | Embedding every mini document on each val80 pass was too slow for the wave; lexical cuts keep the arm one-factor and 0-call. | done |
| D8 | 2026-11-01 | Wave 2 + v1b build after human confirm200 stop. | User message 2026-11-01 23:25 Europe/Moscow: wave2 fully, confirm200 winners, v1b code/FakeLLM/EVREC/proxy/1 canary/method, no batched-judge sweeps until s06 validates. | done |
| D9 | 2026-11-02 | v1b canary models: executor = `nvidia/nemotron-3.5-super-vl:free` (fallback Ultra free); judge = `nvidia/nemotron-3-ultra-550b-a55b:free`. Gemma free abandoned for this stage. | User 2026-11-02 ~00:06 Europe/Moscow: Gemma doesn't work; Ultra primary judge; VL primary executor. Probe: both Gemma-4 free ids upstream-429 Google AI Studio shared pool; gemma-3 unpaid 404. `configs/base.yaml` judge still lists Gemma — s07 canaries do not use it. | done |
| D10 | 2026-11-02 | F1 splice into top-k; D5 rerank full pool keep=k; C2 role=query; v1b advances `budget_day.json`. | Wave2 results audit #1/#2 and v1b mechanics #1/#2. Rescored D5/F1 val80; re-canaried C2 (call 6). | done |
| D11 | 2026-11-02 | Gated v1b scoring on D6-short stack after s06 Ultra batch-8 validation. Ladder: smoke4 (stop on any infra/parse) → debug16 EN (promote if beat D6-short or named FC fix ≤5 pp recall loss) → val80 EN+RU promoted only (H1 Ultra@8) → confirm200 once for top 1–2. Caps: stage 500 (`v1b_gated_calls.json`) + day soft 750 / hard 950. Stop if >10% parse/infra (post-smoke) or reference guards fail. No A17 waiver. Driver: `legal/v1b_score.py`. | User 2026-11-02 ~00:45 Europe/Moscow (AP5). Real ladder 2026-11-02: 419/500; E4/F2 val80 done; confirm200 not started (headroom). | open |
| D12 | 2026-11-02 | After gated results audit r1: RU headline uses `drop_short` (match D6); promote needs ≥0.5 pp beat or paired target-FC drop vs baseline; merge phase check JSON across per-method runs; label preds `arm=method`; split `llm_calls_method` vs stage. | Audits #1/#2/#5/#6/#7. Fair RU deltas E4 −1.47 / F2 +4.95. Corrected promote would HOLD C2/E3. | done |

## Audit verdicts

Metric/adapter audit r1, [s07 metric audit](bc-3006e277-ae9e-5f4f-95e9-93d14720b8a0), model Grok 4.7, snapshot `36d50d9`. Saved as `audits/2026-11-01-planted-bug-test.md` and `audits/2026-11-01-audit-base-metric-adapter-r1.md`. Planted-bug verdict: TRUSTWORTHY. Metric verdict: TRUSTWORTHY WITH CAVEATS. No BLOCKING issue in live code.

| Issue | Verdict | Evidence |
|---|---|---|
| Planted off-by-one, EN offsets on RU, double-counted overlap | CONFIRMED in the fixtures; REFUTED in live code | The three fixture hashes in the planted report. Live English 10,928/10,928 span slices match the answer. Live Russian 0/544 English-offset slices match the needle. `char_scores` on the overlapping unit case is 1.0. Fixtures stay in tree so those hashes remain checkable. |
| #1 Four gate cells outside ±1 | CONFIRMED | Same deltas as D2 and `checks/gate.json`. Reference definition stays. These cells are not the published-baseline distance. |
| #2 `predictions.jsonl` has two unlabeled copies of each query | CONFIRMED | Smoke4 PrivacyQA `privacy_qa:0167` recall@64 is 0.5860864040660737 then 0.4272554002541296. Writer now sets `index` (`source` or `all`) and `arm`. Files already under `results/legal/` were not rewritten, because the v1a results audit is reading them. Headlines stay in `metrics.json`. A naive mean of a jsonl is the wrong number. |
| #3 Headline `fc8_short_doc` is 0 after short docs are dropped | CONFIRMED | `summarize` now counts that flag, and `excluded_short`, on the pre-drop rows. Stored `metrics.json` files still have the old zero. `unfiltered_n` was already beside the headline. |
| #4 Failure-class coverage sums overlapping chunks twice | CONFIRMED as a code path; no damage on the reference | `failure._covered_len` now merges. Reference windows do not overlap, so the stored labels are unchanged. A unit test locks the overlapping case as FC5. |

Results audit r1, [s07 v1a results audit](bc-1fbac7cf-cb8d-5f23-818f-dbe17229dc64), model Grok 4.7, snapshot `b47bfc8` (result bytes unchanged at `d5bc5c4`). Saved as `audits/2026-11-01-audit-experiment-results-v1a-r1.md`. Verdict: TRUSTWORTHY WITH CAVEATS. No BLOCKING issue. v1b stays stopped for a human look.

| Issue | Verdict | Evidence |
|---|---|---|
| #1 Four mini-gate cells outside ±1 | CONFIRMED | `results/legal/gate/20261031_232452/metrics.json` `pass: false`. Same four cells as D2. Tables now call this the harness reference. |
| #2 Two unlabeled indexes per val80 file; `all` is not the mean of the source cells | CONFIRMED | Reference English: first copy mean recall@64 40.48, second copy 33.53, and `metrics.json` all is 33.5324. Stored jsonl left byte-for-byte. `checks/wave1.md` and `checks/dense.md` now label the columns. Future rows already carry `index`. |
| #3 D6 MAUD mixes routing with a shorter query | CONFIRMED | Auditor rescore: full query inside the routed document, MAUD 43.82; D6 as run, 57.85. Router hit the gold document on 79/80. The why now splits those two effects. The stored arm was not rerun. `pipeline._routed` notes the second change. |
| #4 Class whys omit counts, and FC5 matches section ids in other documents | CONFIRMED | `maud:1113` recall 0, while `section 7.1` is in another MAUD file. 4 of 9 per-benchmark FC5 labels are that shape. Whys now cite the shared-index transitions (B1-2000 FC4→ok 21; D6 FC4→ok 24 and FC2→ok 16; E5 FC2→ok only 2). `failure.classify` now ignores section ids outside the gold file. Stored labels were not relabeled. No debug16 run; the spot check used the val80 rows the auditor read. |
| #5 Russian fc8 flag is 0, and D3/D4 omit unfiltered recall | CONFIRMED | Dropped val80 id `legalbench-rag-8fae7d75-c219-47de-a075-8892dcedff40`. D3 CUAD 19-row headline 72.9, 20-row mean 69.5, now written in `checks/dense.md`. Stored metrics were not re-stamped. |

Debug16 results audit r1, [s07 debug16 results audit](bc-d12e3fc4-ee82-515a-ae5c-d2e3529a3622), snapshot `fad83c6` (predictions later labeled at `b1b89ff`). Saved as `audits/2026-11-01-audit-experiment-results-debug16-r1.md`. Verdict: TRUSTWORTHY WITH CAVEATS. confirm200 on D6-short, D6-route, B1-2000 is justified. No BLOCKING issue for that pick.

| Issue | Verdict | Evidence |
|---|---|---|
| #1 Inspect tops used the debug16-only corpus while scores used the full mini | CONFIRMED | `inspect._ranked_for` indexed `_select` docs; `score_all` indexed all language mini docs. ContractNLI `…27e81751…` D6-route: stored R=0 FC1, inspect top1 was gold with overlap 0.80. Fixed: tops use the full mini; write-up regenerated with `--reuse-json`. Stored debug16 metrics were not rescored. |
| #2 EN D6-short vs D6-route overall gap is weak; MAUD gap is the split | CONFIRMED | MAUD +14.0 [+4.3, +25.8]; EN all +3.7 [−0.3, +8.3]. RU favors route 95.0 vs 91.2. Both D6 arms stay on confirm200. |
| #3 debug16 win counts are directional only | CONFIRMED as NOTE | Exact 4/8/9/11 on EN; val80 preserves order. |
| #4 Dual-index predictions at fad83c6 | CONFIRMED as NOTE | `b1b89ff` kept one `index=all` row per qid. |
| #5 D6 can regress a reference win via router FC1 | CONFIRMED as NOTE | `…27e81751…` reference R=1, both D6 R=0 on full corpus. Keeps B1-2000 in confirm200. |
| #6 plan.md still listed monolithic D6-doc1 as ready | CONFIRMED | plan.md updated to D6-route / D6-short ready, D6-doc1 held. |

Wave2 results audit r1, [s07 wave2 results audit](bc-dc328aee-826c-53e8-8814-fea8190aada2), snapshot `c51f611`. Saved as `audits/2026-11-01-audit-experiment-results-wave2-r1.md`. Verdict: TRUSTWORTHY WITH CAVEATS. Keep B5/B4 confirm arms. No BLOCKING.

| Issue | Verdict | Evidence |
|---|---|---|
| #1 F1-xref append-then-cut@64 is a no-op | CONFIRMED; fixed (D10) | First EN val80 identical to reference 80/80. After splice into top-k: EN all 33.0 (`20261101_212358`). |
| #2 D5 candidates=50 cannot change recall@64 set | CONFIRMED; fixed (D10) | First run matched reference. After pool=100 keep=64: EN all 36.9 (`20261101_212325`). |
| #3 Dual index in metrics vs shared predictions | CONFIRMED as NOTE | Same shape as v1a #2; `all` recomputed from shared predictions. |
| #4 FC5/FC2 labels unstable at R=0 | CONFIRMED as NOTE | Rescore flips; coarse B5 class moves still huge. |
| #5 B4 EN val80 CI crosses 0 | CONFIRMED as NOTE | RU justified the pick; confirm200 EN CI positive. |
| #6 B6 lexical PROXY | CONFIRMED as NOTE | D7. |
| #7 No per-run manifest | CONFIRMED as MINOR | Not fixed this round. |
| #8 B5 token budget ~6× | CONFIRMED as NOTE | Informational. |

v1b mechanics audit r1, [s07 v1b mechanics audit](bc-846c0787-630c-5f52-942a-dbe16d924d2d), snapshot `c51f611`. Saved as `audits/2026-11-01-audit-base-v1b-mechanics-r1.md`. Verdict: TRUSTWORTHY WITH CAVEATS. No BLOCKING.

| Issue | Verdict | Evidence |
|---|---|---|
| #1 C2 role=write uncacheable | CONFIRMED; fixed (D10) | Remapped to `query`; re-canary cached under `cache/llm/legal/query/` (`c918eafd…`). |
| #2 Day budget not updated | CONFIRMED; fixed (D10) | `_add_stage_calls` now calls `lme.budget_day.add_calls`. Day file `2026-11-01` count 6. |
| #3 Stale Gemma labels | CONFIRMED as MINOR | Pin is `checks/v1b-ladder.json` / `20261101_212441`; older Gemma-null ladders superseded. |
| #4 Per-canary Budget object | CONFIRMED as MINOR | Stage file still gates; OK for one-call canaries. |
| #5 No aggregate cache hit rate | CONFIRMED as MINOR | Deferred. |
| #6 Judge never canaried | CONFIRMED as NOTE | Intentional until s06 batched judge validates. |
| #7 EVREC-degraded label | CONFIRMED as NOTE | Correct labelling. |

v1b results audit r1, [s07 v1b results audit](bc-43fd7d7e-df04-519f-8852-918c4b8b39b2), snapshot `1db2d76`. Saved as `audits/2026-11-01-audit-experiment-results-v1b-r1.md`. Verdict: TRUSTWORTHY WITH CAVEATS. Stop before debug16/val80 LLM scoring. No BLOCKING.

| Issue | Verdict | Evidence |
|---|---|---|
| #1 Pin is merged composite | CONFIRMED; labelled | `pin_kind=assembled`, `assembled_from=[210755,212411]`, `new_calls_this_pin=1`. |
| #2 Day ledger first five retroactive | CONFIRMED as MINOR | D10 hook live going forward; day count reconciled to 6. |
| #3 No aggregate cache hit rate | CONFIRMED as MINOR | Deferred. |
| #4 H1 read cache not replayed | CONFIRMED as MINOR | Decide before H1 sweeps. |
| #5 EVREC shape-only | CONFIRMED as NOTE | Labels correct. |
| #6 Judge unused / sweeps blocked | CONFIRMED as NOTE | Intentional. |

Trajectory audit r1, [s07 trajectory](bc-312224c9-4b42-5389-b660-9ba9d5681b52), snapshot `1db2d76`. Saved as `audits/2026-11-01-audit-trajectory-final-r1.md`. Verdict: **ADJUST** (mid-v1b hold). Recommended alternative (a): stop real calls; append EXPERIMENTS; human names ≤3 stack; await s06.

| Issue | Verdict | Evidence |
|---|---|---|
| #1 Premature close vs done test | CONFIRMED | Relabelled mid-v1b hold; done-test not claimed. |
| #2 Five confirm200 arms vs A17 | CONFIRMED; escalate | D6/D8 authorized; needs human ≤3 pick or A17 waiver. |
| #3 EXPERIMENTS empty for s07 | CONFIRMED; fixed this close | Rows appended under Legal retrieval. |
| #4 v1b results audit missing at freeze | CONFIRMED then fixed | File now saved. |
| #5 plan.md edited after freeze | CONFIRMED as MINOR | fix_plan wins on conflict. |
| #6 Stale Gemma ladders | CONFIRMED as MINOR | Pin is VL-only checks copy. |
| #7 Gate outside field guide | CONFIRMED as NOTE | D4 harness baseline. |
| #8 Wave2 skipped debug16 | CONFIRMED as NOTE | 0-call arms; D8. |

## Approvals
| ID | Date | What | Why / evidence | Status |
|---|---|---|---|---|
| AP1 | 2026-11-01 | Chat approval of the prep design: rename to `s07-legal-retrieval`, link fixes, wave-1 registry, reference = fixed 500 / bm25s / Snowball, union metric. | User message 2026-11-01 02:02 Europe/Moscow. | done |
| AP2 | 2026-11-01 | Start commit `db323e6db1851dc8ddc45a5a9766fbfc8ee1d6c4` | Commit that adds `plan.md`. | done |
| AP3 | 2026-11-01 | Accept reference as harness baseline; split D6; debug16 → audit → confirm200; rewrite jsonl; stop before v1b. | User message 2026-11-01 19:11 Europe/Moscow. Done through confirm200; v1b waits. | done |
| AP4 | 2026-11-02 | Ultra primary judge; VL primary executor for v1b canaries (Gemma free abandoned). | User message 2026-11-02 ~00:06 Europe/Moscow. | done |
| AP5 | 2026-11-02 | Lift mid-v1b hold. Stack arms: D6-short, D6-route, B1-2000. No A17 waiver. Run gated v1b (D11) on next UTC-day budget after 00:00 UTC. | User message 2026-11-02 ~00:45 Europe/Moscow. s06 Ultra@8 validated. | done |
| AP6 | 2026-11-02 | Trajectory ADJUST option **(b):** raise gated stage to **870** and run confirm200 EN for **E4-hyde + F2-iter**. Approve day soft→hard **950** for UTC 2026-11-02 (`results/lme/_budget/approvals.json`). No A17 waiver; do not spend leftover on C2/E3/H1 pilots. | User 2026-11-02 ~12:48 Europe/Moscow: “try (b)… left 50 calls”. | done |

## SPEC-CHANGE
| ID | Date | What | Why / evidence | Status |
|---|---|---|---|---|
| SC1 | 2026-11-01 | Brief and orchestration links retargeted to `context/01_b/LEGAL-TRACK.md` and `LEGAL-METHODS.md`. Stage folder renamed from `s07-legalbench`. | The relative links resolved under `spec/stages/`, where those files are not. `legalbench` is a different benchmark. Approved in the same message as AP1. | done |
| SC2 | 2026-11-01 | `spec/stages/s06-performance/brief.md` link retargeted to `context/v2/CHEAP-EVAL.md`. | Same class of broken relative link. User asked for this fix in that message. s06 has no fix_plan yet; the edit is only the URL. | done |
