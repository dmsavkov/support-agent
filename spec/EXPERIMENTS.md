# Experiments Log

Append-only. Never rewrite past rows; correct with a new row that references the old ID.
A row is written only after `audit-experiment-results` (or the stage orchestration says the batch does not need it).

## Debug gate

| ID | Date | Goal / Hypothesis | Set | Key Config | Main Metric | Delta | Verdict | Run ID | Evidence | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A02-debug8 | 2026-10-28 | Oracle context is an upper bound; abstention item refused | debug8 | reader nemotron-3.5-super-vl:free, judge laguna-s-2.1 | acc 0.75 (6/8) | — | Promising | A02/20261028_165357 | `results/lme/A02/20261028_165357` | TR 11 vs 15 weeks; MS clothing 2 vs 3 |
| A02-rejudge-free | 2026-10-28 | Free judge labels match paid on stored A02 answers | debug8 | judge laguna-s-2.1:free | acc 0.75 | 0 vs paid | Keep | A02/20261028_165357 | `…/rejudge_free.json` | 0 reader calls |
| stage2-S-debug8 | 2026-10-28 | All 46 arches Gate0+Gate1 on S (A02 oracle) | debug8 | setting=s, free reader+judge | A01/A03/A05=0.75; A04=0.125; fact writers ~0.125 | vs closed book | Promising / mixed | A01–A46 latest real | `analysis/story/index.html` | n=8 smoke only |
| stage2-closeout | 2026-10-29 | Live replay A26/A43/A44 after budget day | debug8 | free judge; B-CRUD batched | all 0.125 | — | Done | A26/001443, A43/005326, A44/005031 | those run dirs | A43 needed `batch: true` |
| stage2-S-debug8-INVALID | 2026-10-29 | Prior Gate1 rows invalid as method evidence | debug8 | cites HANDOFF T01–T11 | — | — | Invalid | refs stage2-S-debug8 | `context/v1/HANDOFF-technical-issues-stage2.md` | writers=A04; ablations no-ops |
| s02-G1-bounds | 2026-10-29 | G1 bounds after harness fix | debug8 | pinned gate_s02 | A01/A02/A03=0.625; A04=0.125 | — | Keep (caveats) | see Key Config | old G1 audit | superseded for A03 by s02-G1-bounds-v2 |
| s02-G1-bounds-v2 | 2026-10-30 | G1 after A03 JSON path fix | debug8 | A03=`20261030_101354`; A01/A02/A04 prior | A01/A02=0.625; A03=0.75; A04=0.125 | vs A01 | Keep (caveats) | see Key Config | `audits/2026-10-30-audit-experiment-results-G1.md` | A03 CoN+JSON both live; +1/8 on truncated `a89d7624` — attribution yes, clean acc delta no |
| s02-G1-A02-oracle-note | 2026-10-31 | Labelling fix for s02-G1-bounds-v2 | debug8 | — | — | — | Note | see Key Config | `audits/2026-10-31-audit-experiment-results-all-groups.md` | A02=0.625 in G1-v2 is **oracle** setting, not S; do not mix into S figures |
| s02-G2-retrieval | 2026-10-29 | G2 retrieval after harness fix | debug8 | pinned | A05=0.625 A09=0.75 A06=0.5 | vs A04 | Keep (caveats) | pins G2 | `audits/2026-10-29-audit-experiment-results-G1-G2.md` | PROXY dense/rerank; A10 λ=0.7 from resolved config |
| s02-G3-units | 2026-10-29 | G3 units/store-all | debug8 | pinned git_sha 2a9eec35 | A11/A17/A25=0.625 A12=0.375 | — | Partial keep | pins G3 | `audits/2026-10-29-audit-experiment-results-G3-G4.md` | A11/A12/A17 OK; A25 PROXY relabeled + positional core note; group NOT TRUSTWORTHY until clean |
| s02-G4-query | 2026-10-29 | G4 query add-ons | debug8 | pinned git_sha 2a9eec35 | A29/A30/A31=0.75; A27=0.625; A28 hold | — | Partial keep | see Key Config | old G4 audit | superseded for A28 by s02-G4-query-v2 |
| s02-G4-query-v2 | 2026-10-30 | G4 after A28 harness fix | debug8 | A28=`20261030_101258`; A27/A29–A31 prior pins | A27/A28=0.625; A29/A30/A31=0.75 | vs A07 | Keep (caveats) | see Key Config | `audits/2026-10-30-audit-experiment-results-G4.md` | A28 ≠A07 on 2/8; A27 answers≡A07 retrieval≠; A29 hyde_texts missing on old pin; warm A28 query cache |
| s02-A28-D-TIME | 2026-10-29 | D-TIME must change retrieval vs A07 | debug8 | pin A28/20261029_162541 | retrieval identical 8/8 | vs A07 | Invalid / hold | A28 old pin | audit G4 #2 | superseded by s02-A28-D-TIME-v2 |
| s02-A28-D-TIME-v2 | 2026-10-30 | D-TIME filter always-on + ≤28d clamp | debug8 | A28/20261030_101258 | retrieval ≠ A07 on 2/8; acc 0.625 | vs A07 | Keep (caveats) | see Key Config | G4 audit 2026-10-30 | empty `370a8ff4`; moved `26bdc477`; no TR lift claim; warm query cache |
| s02-A03-json-v2 | 2026-10-30 | F-FULL honours json via assemble_memory | debug8 | A03/20261030_101354 | acc 0.75; JSON in prompts | vs A01 | Keep (caveats) | see Key Config | G1 audit 2026-10-30 | CoN+JSON attributable; truncated flip on `a89d7624` |
| s02-G5-context | 2026-10-30 | G5 context ablations vs A07 | debug8 | A32–A33 prior; A34–A37=`20261030_1036*` | A32/A35–A37=0.625; A33=0.75; A34=0.5 | vs A07 | Keep (caveats) | see Key Config | `audits/2026-10-30-audit-experiment-results-G5.md` | A35 JSON live null answers; A33=k10+position compound; no ranking on n=8; A37 nested memory tags |
| s02-G6-answer | 2026-10-30 | G6 answer/abstain vs A07 | debug8 | A38–A41=`20261030_1206*`/`1207*`/`1208*`/`1209*` | all 0.625 | vs A07 | Keep (caveats) | see Key Config | `audits/2026-10-30-audit-experiment-results-G6.md` | A38 CoT prompt null; A39 verbal conf live; A40 SC diversifies 4/8; A41 score conf live thr never fires; no accuracy claims |
| s02-G7-canary | 2026-10-30 | G7 writer canary smoke (1-qid) | canary `3d86fd0a` | A13=`134013`…A24=`134306` | n=1 only | — | Canary OK (caveats) | see Key Config | `audits/2026-10-30-audit-experiment-results-G7.md` | TRUSTWORTHY WITH CAVEATS; A20≡A15 methods; no pin/Keep/debug8 |
| s02-G8-canary | 2026-10-30 | G8 after CRUD trunc→per-session→`#f0` fix | canary | A18=`163623` A19=`164240` A21=`154406` A22=`154419` A23=`154425` A26=`154433` | n=1; trunc=0; multi-`#fN` store | — | Canary OK (caveats) | see Key Config | `audits/2026-10-30-audit-experiment-results-G8.md` | `#f0` fixed; A18/A19 abstain w/ recall=1.0 (dense); A21 reflect debt; no pin/Keep |
| s02-G9-canary | 2026-10-30 | G9 after `#f0` fix | canary | A42=`154800` A43=`164305` A44=`164318` A45=`155106` A46=`155117` | A43/A44 correct IE; trunc=0; store 575 | — | Canary OK (caveats) | see Key Config | `audits/2026-10-30-audit-experiment-results-G9.md` | TRUSTWORTHY WITH CAVEATS; A44 D-TIME gate FP vs verbal; A46 graph abstain; no pin/Keep |
| s02-G3-units-v2 | 2026-10-31 | G3 after A25 PROXY label + final closeout audit | debug8 | pins unchanged; A25 proxies=[dense=hash256] | A11/A17/A25=0.625 A12=0.375 | — | Keep (caveats) | see Key Config | `audits/2026-10-31-audit-experiment-results-all-groups.md` | Supersedes NOT TRUSTWORTHY on s02-G3-units for PROXY labelling; still attribution-only |
| s02-closeout | 2026-10-31 | Honest close: G1–G6 debug8 attribution; G7–G9 canary-only | debug8 + canary | scoped closure per final audit | — | — | Done (scoped) | see Key Config | `audits/2026-10-31-audit-experiment-results-all-groups.md` | Not brief done-test; debts carried to s04 |
| s04-phase1-evrec-screen | 2026-10-31 | D1 real backends + EVREC screen (0 calls) | debug8 | A47/A72/A48–A51 fastembed; A22 graph_walk; mode=proxy | EVREC A47=1.00 A72=0.875 A06=0.50 A07=0.75 | vs stand-ins | Screen only | see Key Config | `results/lme/_evrec/table.md` | Not accuracy; phase-1 audit pending before human stop |
| s04-phase1-evrec-screen-v2 | 2026-10-31 | Correction: phase-1 EVREC screen after audit r1 | debug8 | Okapi+fastembed; A72 baseline; EVREC≠accuracy | EVREC A47=1.00 A72=0.875 A06=0.50 A07=0.75 | vs stand-ins | Screen only (WITH CAVEATS) | see Key Config | `audits/2026-10-31-audit-experiment-results-r1.md`; `results/lme/_evrec/table.md` | Supersedes premature s04-phase1-evrec-screen; A22 degraded not ranked; bm25s deferred |
| s04-phase2-free-ultra-screen | 2026-10-31 | Phase-2 free ultra debug8 screen (D5/D4) | debug8 | reader=nemotron-3-ultra-550b-a55b:free judge=laguna-s-2.1:free; A47@1200 A72/A62@600 | A47=A72=A62=0.75 (6/8) | 0 vs each other | Screen only (WITH CAVEATS) | A47/231155 A72/230800 A62/230923 | `audits/2026-10-31-audit-experiment-results-phase2.md` | No ranking; EVREC cannot falsify D4 answers; A62 TR truncated at 600; paid runs discarded; A53 skipped (see `_evrec/phase2_a53_skip.md`); post-audit A63/A64@1200 also 0.75 not in this row |
| s04-phase3-free-ultra-screen | 2026-10-31 | Phase-3 free ultra D3 screen (A59 b10 + A61 L1-tree) | debug8 | ultra:free+laguna:free; A59 write≈9/Q trunc=19; A61 L1 only | A59=A61=A72=0.75 (6/8) | 0 vs A72 | Screen only (WITH CAVEATS) | A59/005434 A61/231906 A72/230800 | `audits/2026-10-31-audit-experiment-results-phase3.md` | No claim; A61≠C-TREE v0.2; A59 fails A7 band; no B-CONSOL/FACTSFIRST; EVREC-degraded excluded; stop b3/b1; trajectory ADJUST |

| s05-deletion-smoke3 | 2026-10-31 | Deletion mutation: gold→abstention, EVREC=0, ids unchanged | smoke3 | seed=42; A72 canary; FakeLLM+proxy | EVREC 0.0; canary acc 1.0 | −1.0 vs clean | Keep (caveats) | A72__deletion_smoke3/20261031_123755 | `audits/2026-10-31-audit-experiment-results-deletion_smoke3-r1.md` | TRUSTWORTHY WITH CAVEATS; harness failure_class fixed post-audit; debug8 kept-subset only |
| s05-distractors-smoke3 | 2026-10-31 | Distractors: frozen survivors + 1 insert; EVREC flat | smoke3 | seed=42; A72 canary | EVREC 1.0; canary acc 1.0 | 0 vs clean | Keep (caveats) | A72__distractors_smoke3/20261031_124023 | `audits/2026-10-31-audit-experiment-results-distractors_smoke3-r1.md` | TRUSTWORTHY WITH CAVEATS; A59 clean+distractors canaries under Gemma landed |
| s05-noise-smoke3 | 2026-10-31 | Noise L1–L2 non-evidence; evidence frozen | smoke3 | seed=42; A72+A59 canaries | EVREC 1.0; canary acc 1.0 | 0 vs clean | Keep (caveats) | A59__noise_smoke3/20261031_124504 | `audits/2026-10-31-audit-experiment-results-noise_smoke3-r1.md` | TRUSTWORTHY WITH CAVEATS; A59 write-cache batch miss D5 |
| s05-date_shift-smoke3 | 2026-10-31 | Date shift +400d kept subset | smoke3 kept 2/3 | seed=42; A72 canary | EVREC 1.0 on kept | 0 vs clean-kept | Keep (caveats) | A72__date_shift_smoke3/20261031_125309 | `audits/2026-10-31-audit-experiment-results-date_shift_smoke3-r1.md` | TRUSTWORTHY WITH CAVEATS; drop>25% — no full-split claim |
| s05-d12-smoke3 | 2026-10-31 | D12 paraphrase mutation; labels kept after 70b3 rewrite | smoke3 | seed=42; A72+A59 canaries | EVREC 1.0; canary acc 1.0; A59 write hits 6 | 0 vs clean | Keep (caveats) | A59__d12_smoke3/20261031_172224 | `audits/2026-10-31-audit-experiment-results-d12_smoke3-r2.md` | TRUSTWORTHY WITH CAVEATS; A72 Gemma 26b; A59 lightning after Gemma 429 (D6) |
| s05-longmemeval-m | 2026-10-31 | M ID reuse + gold presence + EVREC vs clean | m_smoke3/debug8 | setting=m; FakeLLM+proxy; A72 canary | EVREC Δ0 vs clean; canary acc 1.0 | 0 | Keep (caveats) | A72__m_smoke3/20261031_160249 | `audits/2026-10-31-audit-experiment-results-longmemeval-m-r1.md` | TRUSTWORTHY WITH CAVEATS; canary judge Gemma 31B |
| s05-locomo | 2026-10-31 | LoCoMo thin adapter + stratified ladders + full EVREC | smoke3/debug10/val100/full | A72B proxy; scored-only EVREC; cat5 skipped; A72 canary | full EVREC 0.870 n_scored=1536; canary acc 1.0 | N/A (transfer) | Keep (caveats) | A72__locomo_smoke3/20261031_171749 | `audits/2026-10-31-audit-experiment-results-locomo-r3.md` | TRUSTWORTHY WITH CAVEATS; canary judge lightning after Gemma upstream 429 (D6) |
| s02-G7-ultra-partial | 2026-10-31 | G7 debug8 on ultra after VL down; ≤200 post-UTC | debug8+canary | A13=`230249` A14=`000100` A24=`234049`; A15/A16/A20 canary | A13 acc 0.375 parse_fail 14%; A14 full; A24 full | — | Partial (caveats) | `audits/2026-10-31-audit-experiment-results-G7-ultra-partial.md` | TRUSTWORTHY WITH CAVEATS; no pin; A20≡A15; A15/A16 canary-only |

| s02-G7-ultra-partial | 2026-10-31 | G7 debug8 on ultra after VL down; ≤200 post-UTC | debug8+canary | A13=`230249` A14=`000100` A24=`234049`; A15/A16/A20 canary | A13 acc 0.375 parse_fail 14%; A14 full; A24 full | — | Partial (caveats) | `audits/2026-10-31-audit-experiment-results-G7-ultra-partial.md` | TRUSTWORTHY WITH CAVEATS; no pin; A20≡A15; A15/A16 canary-only |
| s06-sc7-val40-six | 2026-11-01 | SC7 six-arm val40 under batched Ultra judge size 8; batch.read=0 | val40 | reader VL free; judge Ultra free; batch.judge=8; spent 310/500; day_count 528 | A72 0.775; A47 0.750; A64 0.750; A62 0.725; A30 0.725 PROXY; A63 0.625 | vs A72 | Keep (caveats) | A72/163235 A47/163701 A62/164100 A64/164715 A63/165218 A30/165832 | `audits/2026-11-01-audit-trajectory-sc7-step3-r1.md`; `checks/val40-six-summary.json` | TRUSTWORTHY WITH CAVEATS; A30 PROXY dense=hash256 (not fastembed peer); A63 n_parse_fallback=11 / infra_error=5 — do not eliminate on this alone; git_dirty=true mid-sweep; D7 size-8 shuffle caveat inherited |
| s06-sc7-a30-fastembed | 2026-11-01 | A30 val40 re-run with dense_backend=fastembed (AP6 3A); prior hash256 PROXY was 0.725 | val40 | reader VL free; judge Ultra free; batch.judge=8; query D-DECOMP; dense=fastembed; rrf_k=60; real_calls=45 (40 query rows transport-cached from PROXY run; 40 read + 5 judge real) | acc 0.775 (31/40) Wilson95 [0.625,0.877]; ties A72; MS ability 0.625 (was 0.50 PROXY) | +0.050 vs PROXY; 0 vs A72 | Keep (caveats) | A30/20261101_203129 | `results/lme/A30/20261101_203129`; methods-status AP6 | proxies=[]; net vs A72: help gpt4_9a159967 (United), hurt 71017276 (aunt chandelier weeks abstain); day_count 573 after run |

Conclusion: G1–G6 audited **TRUSTWORTHY WITH CAVEATS** on debug8/S (attribution, not ranking). G7–G9 **1-qid canary loops complete** (experiment+trajectory; G9 traj **CONTINUE**). Harness: per-session B-CRUD, truncation gate, unique `#fN` ADD ids, `store.jsonl` dumps. Open debts before any debug8/pin: A20≡A15, A21 reflect, A18/A19 dense ranking, A44 D-TIME gate carve-out. **No G7–G9 debug8 fulls / pins / Keep until human asks** (no val40). Merge vehicle: PR #11 (resolve vs master).

## Legal retrieval (s07)

| ID | Date | Goal / Hypothesis | Set | Key Config | Main Metric | Delta | Verdict | Run ID | Evidence | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| s07-gate-harness | 2026-11-01 | Reproduce field-guide BM25; accept harness if outside ±1 | mini gate | fixed-500 / bm25s Lucene / Snowball; 0 LLM | EN all 34.4; 4 cells outside ±1 | vs field guide | Keep harness (D4) | gate/20261031_232452 | `audits/2026-11-01-audit-experiment-results-v1a-r1.md`; `checks/gate.md` | Not published-baseline distance |
| s07-v1a-wave1 | 2026-11-01 | One-factor BM25/dense arms vs harness on val80 | val80 | B1/B2/B3/C1/D2/D3/D4/D6-route/D6-short; 0 LLM | EN all: D6-short ≫ route ≫ B1 ≫ ref 33.5 | vs reference | Keep (caveats) | see `checks/wave1.md` | `audits/2026-11-01-audit-experiment-results-v1a-r1.md` | Dual-index `all` ≠ source mean |
| s07-debug16 | 2026-11-01 | Side-by-side tops for D6/B1 before confirm200 | debug16 | full-mini inspect tops; 0 LLM | EN MAUD short−route +14 | — | Keep both D6 | see `checks/debug16-inspect.md` | `audits/2026-11-01-audit-experiment-results-debug16-r1.md` | Inspect corpus bug fixed |
| s07-wave2 | 2026-11-01 | Class-justified wave2 on val80 | val80 | B4/B5/B6/D5/E2/F1/G2/G3/G4; 0 LLM | EN all B5 54.0; RU B4 67.2 | vs ref 33.5/48.0 | Keep B5/B4 confirm | see `checks/wave2.md` | `audits/2026-11-01-audit-experiment-results-wave2-r1.md` | F1/D5 first cuts no-ops; fixed D10 then rescored |
| s07-confirm200 | 2026-11-01 | Held-out confirm for wave1+wave2 winners | confirm200 | D6-short/route, B1-2000, B5, B4 + ref; 0 LLM | EN all short 85.0 > route 80.1 > B1 64.2 > B5 48.9 > B4 39.4 > ref 34.4 | — | Keep (caveats); ≤3 stack TBD | see `checks/confirm200.md` | wave2 + debug16 audits | A17 five-arm / two-round stretch → human |
| s07-v1b-canary | 2026-11-01 | FakeLLM→EVREC/proxy→1 VL canary/method | canary | VL executor; Ultra judge unused; cap 300 | 6/300 real calls; 5 methods canaried | — | Canary OK (caveats) | v1b/20261101_212441 (assembled) | `audits/2026-11-01-audit-experiment-results-v1b-r1.md` | No debug16/val80 LLM scoring until s06; mid-v1b hold |
| s07-v1b-gated-prep | 2026-11-01 | Prep gated v1b after AP5 hold lift | smoke4 FakeLLM | stack D6-short; Ultra judge@8; stage cap 500; VL executor | FakeLLM smoke4 all five OK; 0 calls | — | Prep | checks/v1b-gated-smoke4-en-fake.json | `checks/v1b-gated-plan.md`; fix_plan AP5/D11 | Real ladder after 00:00 UTC next day |
| s07-v1b-gated-val80 | 2026-11-02 | Gated v1b on D6-short after hold lift | smoke4→debug16→val80 | VL exec; Ultra@8; stage 419/500; day 419 | E4 EN +6.80; F2 EN +1.02 (CI×0); E4 RU fair −1.47; F2 RU fair +4.95 | vs D6-short | Keep (caveats) | E4/…/011214 F2/…/015342 + RU | results+trajectory audits 2026-11-02 | then AP6 (b) confirm |
| s07-v1b-gated-confirm200 | 2026-11-02 | AP6 (b) confirm200 EN E4+F2 | confirm200 | stage 819/870; day 819/950 | E4 **+4.50** (89.55); F2 **+0.12** (85.17) | vs D6 85.05 | Keep E4; F2 flat | E4/…/104538 F2/…/122653 | `checks/v1b-gated-status.md` | E4 confirms val80; F2 EN non-lift; leftover 51 |

Conclusion (s07): Stack **D6-short / D6-route / B1-2000**. Gated v1b: **E4-hyde** confirmed on EN (+4.50); **F2-iter** flat on EN confirm (+0.12). H1 val80 still open.

## s08 correction

The s02 G7 Ultra reader line appears twice in earlier tables; treat the later row as the canonical pin and the earlier duplicate as a bookkeeping error (do not delete history).


## s11-m-eval (closed — trajectory ADJUST hygiene applied)

| ID | Date | Goal / Hypothesis | Set | Key Config | Main Metric | Delta | Verdict | Run ID | Evidence | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| s11-m-union61-tierA | 2026-11-22 | M-scale accuracy for Tier A (+ Day-1 cheap) vs A72 | m_union61 | reader VL:free; judge Ultra:free@8; LME_ALLOW_PAID=0; real-only pins | A62 37/61; A72/A64 36; A82/A05/A47 35; A81/A48 34; A75 33; A30 30; A63 26 | A62 +1 vs A72; A63 −10 | Keep (caveats); A74 deferred | see `checks/accuracy-table-m-union61.json` | validity TRUSTWORTHY WITH CAVEATS; day spend 789/1000; A74 fake ready | fake siblings excluded; reserve rule blocked A74 |
| s11-m-failure-codes | 2026-11-22 | M failure taxonomy vs s10; ASM rise? | A72/A82 M fails + unique light | 85 cards; 8 blind coders; κ=1.0 on n=25 | ASM 39/85 overall; A72 hard30-id ASM 5/14→11/16 S→M | ASM share up on hard30 screen | Keep (caveats) | cards + `card-to-category.json` | quality audit TRUSTWORTHY WITH CAVEATS | Vision 2 medium-high; A74/S6 not in this row |

Conclusion (s11 Day-3): A62 still leads (37/61). A74 34/61 mid-pack. Tier B: A78 32/61, A50 31/61, A76 30/61. Both `pre` debug8 tied A72 5/8 → **NO_SCALE**. Day-3 spend 710/1000 (= manifest sum). Trajectory ADJUST → hygiene pass; stage closeable.

| s11-day3-a74-s6-tierb | 2026-11-23 | Finish A74 + pre scale gate + Tier B leftover | m_union61 / m_debug8 | free VL+Ultra; LME_ALLOW_PAID=0 | A74 34/61; A61-pre=A59-pre=5/8 NO_SCALE; A78 32; A50 31; A76 30 | vs A72 36/61 | Keep (caveats); pre dead this window | A74/004209; A61-pre/005807; A59-pre/013357; A50/031538; A78/032719; A76/051941 | `checks/s6-pre-debug8-scale.json`; accuracy-table | day spend 710; trajectory pending |



## s12-reader-fix (closed — trajectory ADJUST hygiene applied)

Reader-only replay on saved A72 contexts; `_abs`-only abstention rule; free Nemotron VL reader + Ultra judge. Validity TRUSTWORTHY WITH CAVEATS; trajectory ADJUST→hygiene. Day-1 833 / Day-2 771 of 1000.

| ID | Date | Goal / Hypothesis | Set | Key Config | Main Metric | Delta | Verdict | Run ID | Evidence | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| s12-abs-rescore-A72 | 2026-11-24 | Non-`_abs` abstention → wrong | hard30/val40/pool120 | rule:abstention | hard30 16→11/30 | −5 | Keep | A72 pins | `checks/abstention-rescore.json` | Five named hard30 flips |
| s12-mini-CUE | 2026-11-24 | Mid no-illegal vs HARD | mini OVER-ABS+guard | CUE abs_soft | OVER-ABS 12/23; conv 5/5 | +5 correct vs CUR | Keep (caveats) | S12-CUE__mini/20261124_003656 | `checks/s4-mini-summary.json` | OPEN5 winner; HARD falsifier fired |
| s12-hard30-TEMP | 2026-11-24 | Temporal/no-illegal screen | hard30 | temp_noabs | 21/30 strict 16/22 | +6 strict vs A72 10/22 | Promising | S12-TEMP__hard30/20261124_011731 | `checks/s5-hard30-summary.json` | Screen only |
| s12-hard30-CON | 2026-11-24 | CoN-style screen | hard30 | con_noabs | 19/30 strict 14/22 | +4 strict | Promising | S12-CON__hard30/… | same | → pool120 |
| s12-hard30-COMB | 2026-11-24 | Combined stack screen | hard30 | comb | 16/30 strict 13/22 | +3 strict | Promising (dominated) | S12-COMB__hard30/… | same | Worse than TEMP by 3 strict |
| s12-hard30-ENUM | 2026-11-24 | Enumerate list-then-compose | hard30 | enum | 10/30 strict 8/22 | −2 | Dead | S12-ENUM__hard30/… | same | |
| s12-hard30-JSON | 2026-11-24 | JSON-CALC no eval | hard30 | json_calc | 6/30 strict 5/22 | −5 | Dead | S12-JSON__hard30/… | same | parse_fail 0; accuracy dead |
| s12-hard30-A71 | 2026-11-24 | Oracle routing bound | hard30 | route oracle | 15/30 strict 12/22 | +2 | ORACLE only | S12-A71__hard30/… | same | Not deployable |
| s12-hard30-A53 | 2026-11-24 | Rules routing after A71 go | hard30 | route rules | 15/30 strict 12/22 | +2 | Optional later | S12-A53__hard30/20261124_020711 | same | Not in ≤3 survivors |
| s12-pool120-TEMP | 2026-11-25 | TEMP vs CUR re-score | pool120 ALL-gold n=100 | temp_noabs | 87/100 | **+21 [13,29]** | **Winner** | S12-TEMP__pool120/20261125_002144 | `reader-fix-report.md`; validity-r1 | Primary carry to val40 |
| s12-pool120-CON | 2026-11-25 | CON vs CUR | pool120 ALL-gold | con_noabs | 82/100 | +16 [7,25] | Promising | S12-CON__pool120/20261125_014517 | same | Second carry |
| s12-pool120-COMB | 2026-11-25 | COMB vs CUR | pool120 ALL-gold | comb | 80/100 | +14 [6,23] | Keep (dominated) | S12-COMB__pool120/20261125_033318 | same | Skip as 3rd independent |
| s12-pool120-CUR | 2026-11-25 | Re-judge A72 answers | pool120 | reuse+Ultra | 69/120 (ALL-gold 66/100) | vs old 71 | Baseline | S12-CUR__pool120/20261125_001427 | same | Arm comparison baseline |


## s13-reader-robustness (in progress)

Reader-only replay on saved packs; reader `nvidia/nemotron-3.5-super-vl:free`, Ultra judge, `_abs`-only abstention rule, `LME_ALLOW_PAID=0`. Primary board = val40 ALL-gold answerable (n=30); selection-clean n=22 (excl. hard30 ∪ mini). Mechanics audits r1/r2 and validity audit TRUSTWORTHY WITH CAVEATS. Day-1 count so far 542 of 1000 (counted calls only).

| ID | Date | Goal / Hypothesis | Set | Key Config | Main Metric | Delta | Verdict | Run ID | Evidence | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| s13-A-CUR-RERUN | 2026-11-26 | Fresh direct read (noise control) | val40 | direct, no reasoning | ALL-gold 22/30; all40 30/40 | baseline | Baseline | S13-CUR-RERUN__val40/20261126_005159 | `checks/s4-val40-summary.md` | equals saved A72 text on 38/40 |
| s13-A-TEMP | 2026-11-26 | Temporal prompt, no abstention illegal | val40 | temp_noabs | 26/30; clean 18/22; all40 34/40 | +4/0 (p=0.125); clean +3/0 | **Promising** (frozen-rule top arm) | S13-TEMP__val40/20261126_010412 | same; `audits/2026-11-26-audit-experiment-results-r1.md` | 2 of 4 wins shared by all arms; cause not isolated |
| s13-A-CON | 2026-11-26 | CoN-style notes | val40 | con_noabs | 24/30; clean 16/22 | +3/1 (net +2) | Promising | S13-CON__val40/20261126_021229 | same | second by net |
| s13-A-SCRATCH-SOFT | 2026-11-26 | Generic scratchpad + soft abstention | val40 | scratch_soft | 23/30; clean 16/22 | +2/1 (net +1) | Keep (weak) | S13-SCRATCH-SOFT__val40/20261126_012137 | same | longest answers, smallest gain: scratchpad alone does not explain TEMP |
| s13-A-REASON-CUE | 2026-11-26 | Native reasoning + soft abstention | val40 | abs_soft, reasoning, 800 | 23/30; clean 16/22 | +2/1 (net +1) | Keep (weak) | S13-REASON-CUE__val40/20261126_014134 | same | 1 truncation (a89d7624), wrong in all arms |
| s13-A-COMB | 2026-11-26 | Combined stack | val40 | comb | 22/30; clean 17/22 | +2/2 (net 0) | Dead (dominated) | S13-COMB__val40/20261126_022152 | same | loses 2 overlap rows by abstaining |
| s13-B1-TEMP | 2026-11-26 | Does TEMP hold on harder M packs (A72-M, same 61 questions; robustness, not confirmation: selection-clean n=0) | m_union61 (A72 packs) | temp_noabs vs fresh CUR-RERUN (direct) | ALL-gold answerable 25/34 vs 22/34; all61 33/61 vs 31/61 | +3 (6/3, p=0.51); all-n +2 (7/5); OVER-ABS 4 -> 0; temporal-reasoning +3 | Directional only (inside reader noise: fresh vs saved CUR on same packs differ on 11/61 answers, 5 label flips) | S13-TEMP__m_union61/20261126_030455 | `checks/s5-b1-summary.md` | median answer/gold length 2.0 vs 1.0; ASM 19 vs 17 |
| s13-B2-A75 | 2026-11-27 | Does TEMP hold on the deeper A75 M pack (same 61 questions; robustness only) | m_union61_a75 (60 run, 5d3d2817 excluded) | temp_noabs vs fresh CUR-RERUN | ALL-gold 31/42 vs 24/42 | +7 (9/2, p=0.065); all-n +8 (10/2) | **Promising** (not Winner): no selection-clean board | S13-TEMP__m_union61_a75/20261127_001710 | `checks/s5-b2-a75-summary.md`; noise floor `checks/s5-b-extras.json` (fresh vs saved CUR: 4 flips, net 2) | temporal +4 of +7; 1 blind disagreement (a89d7624, judge wrong / blind right) |
| s13-B2-A82 | 2026-11-27 | Same as B2-A75 on the A82 pack | m_union61_a82 (61) | temp_noabs vs fresh CUR-RERUN | ALL-gold 29/39 vs 25/39 | +4 (4/0, p=0.125); all-n +4 | **Promising (weak)**: 3 of 4 wins also on A75, not a replication | S13-TEMP__m_union61_a82/20261127_012315 | `checks/s5-b2-a82-summary.md`; noise (1 flip, net 1) | inside A82 noise is small but the win count is only 4 |
| s13-B3-E2-A75 | 2026-11-27 | Extract-then-compose (E2) vs direct and vs TEMP | m_union61_a75 (60) | extract all pages then compose with TEMP instr | vs CUR 24/42 (same); vs TEMP 2 wins / 9 losses | vs CUR 0 (5/5, p=1.0); vs TEMP -7 (p=0.065) | **Marginal** (no gain over CUR; worse than TEMP) | S13-E2__m_union61_a75/20261127_014051 | `checks/s5-b3-summary.md`; `checks/s5-b-extras.json` | 18 abstentions (TEMP 12); 2 extractions hit 1200-token cap |
| s13-B4-D2-deepgold | 2026-11-27 | Per-session extraction then compose on deep-gold (rank >= 4) questions | deep_gold_a75 (12, descriptive) | one extraction per session (10) + compose | CUR 3/12, TEMP 7/12, E2 5/12, D2 1/12 | D2 vs CUR -2 (0/2) | **Failed as implemented** (extractor under-recall: 5/12 NONE). Not "Dead" in general | S13-D2__deep_gold_a75/20261127_020146 | `checks/s5-b4-summary.md` | 3 of 12 seen in smoke; n=12 no sign-test claim |
| s13-C1-TEMP | 2026-11-28 | Does TEMP beat direct on fresh40 | fresh40 (ALL-gold, n=40) | TEMP vs fresh CUR-RERUN | 39/40 vs 36/40 | +3 (3/0, p=0.25); +2 (2/0, p=0.50) without doubtful-gold 3fdac837 | **Promising (weak), replication only.** NOT independent: fresh40 is the s12 pool120 development set; s12 gave +4 (4/0) on the same qids | S13-TEMP__fresh40/20261128_002835; S13-CUR-RERUN__fresh40/20261128_002231 | `checks/dayC-log.txt`; `audits/2026-11-28-audit-experiment-results-c1-validity.md`; `checks/c1-blind-agreement.json` (30/30 blind-judge agreement) | 0 OVER-ABS; 202 calls (smoke3 12, debug8 30, fresh40 160); TEMP answers longer (scratchpad), cause not isolated |
| s13-L1-leak-guard | 2026-11-28 | Which s12-s13 eval sets overlap development sets by question id | smoke3, debug8, val40, hard30, mini, pool120, union61, deep_gold_a75, fresh40 | `lme/leak_guard` (exact id + `_abs` twin) against pool120, hard30, mini, val40, union61, held-out 110 | fresh40 vs pool120 40/40 exact; hard30 vs pool120 21; union61 vs pool120 21; smoke3/debug8 inside val40; no set touches the held-out 110 by exact id (twins: val40 2, hard30 1, mini 1, pool120 1, union61 3) | n/a | **Guard live; fresh40 fails it.** Development sets overlap themselves by design | 0 calls | `checks/leak-guard-report.{json,md}`; `tests/test_s13_leak_guard.py` (planted-bug check: dropping pool120 from the bans fails 2 tests) | replay now refuses any `fresh*` set that overlaps (SC7) |
| s13-L2-fresh-N | 2026-11-28 | Can a fresh set of >= 25 S questions be built from saved packs | full500 minus the six ban sets | `scripts/s13_fresh_n.py` | 230 pass the guard by exact id (218 with twins excluded); saved packs exist for 160 of 500 questions (pool120 120, hard30/mini/val40/union61 the rest); **0 of the 230 have a saved pack**; held-out 110 have 0 packs; pool120 qids all fail the guard | N = 0 | **STOP (N < 25, no padding).** A fresh set needs new packs (retrieval + memory build), which the replay-only rule forbids | 0 calls | `checks/fresh-n-report.json` | type mix of the 218 guard-passing questions, for sizing a future pack build: temporal 57, multi-session 55, single-session-user 34, knowledge-update 33, single-session-assistant 25, preference 14 |
| s13-L3-pooled | 2026-11-28 | TEMP vs CUR-RERUN across every scored board, deduped by question id | val40 30, A72-M 34, A75-M 42, A82-M 39, fresh40 40 (primary boards) | pooled sign test, one outcome per qid (sign of summed TEMP-minus-CUR over its boards) | boards: val40 4/0, A72-M 6/3, A75-M 9/2, A82-M 4/0, fresh40 3/0; 185 board rows = 86 independent qids; pooled 17/4 (net +13, p=0.007); excluding val40 qids 10/2 (net +8, p=0.039); fresh40 only 3/0 (p=0.25) | n/a | **Descriptive only, no new claim.** All five boards are contaminated for TEMP (labelled in the table) | 0 calls | `checks/pooled-temp-vs-cur.{json,md}` (`scripts/s13_pooled.py`) | p values describe these questions only; reader noise (A75 4 flips) and the bundled prompt are not addressed |
| s13-F1-fresh-v1 | 2026-11-28 | Does TEMP beat CUR on a set no selection has touched, and which component drives it | fresh_v1: 40 S questions, stratified by type (KU 6, MS 10, SSA 5, SSP 3, SSU 6, TR 10; 4 `_abs`), guard-passing (disjoint from pool120, hard30, mini, val40, union61, held-out 110); primary board 32 (ALL-gold, answerable) | fresh A72 packs (production config, no tuning); reader-only replay of CUR-RERUN x2, TEMP x2, SCRATCH-ONLY, TEMP-WORDS-ONLY; free reader and judge; SC8 pre-registered | primary 32: CUR 24/24, TEMP 26/25, SCRATCH-ONLY 27, WORDS-ONLY 28; all 40: CUR 30/30, TEMP 31/29, SCRATCH-ONLY 32, WORDS-ONLY 32 | TEMP vs CUR on primary +2 (3/1, p=0.62) and +1 (3/2, p=1.00); SCRATCH-ONLY +3 (3/0); WORDS-ONLY +4 (5/1); blind-adjusted +1/+1, +2, +2 | **Inconclusive; frozen rule 1 = NO (not supported).** NO is decided by one contested `_abs` item (`80ec1f4f_abs`); with blind labels rule 1 would be YES at rank level (p=1.0). No component identifiable; abstention clause, recency line and a neutral-rewording control untested | S13-{CUR-RERUN,CUR-RERUN-2,TEMP,TEMP-2,SCRATCH-ONLY,TEMP-WORDS-ONLY}__fresh_v1 (see `checks/fresh-v1-report.json`); packs A72/20261128_104257 | `checks/fresh-v1-report.{json,md}`; `checks/fresh-v1-blind-agreement.json` (29/34); `audits/2026-11-28-audit-experiment-results-fresh-v1.md`; `reader-close-note.md`; `fix_plan.md#SC8` | `_abs` over-answered CUR 0/0, TEMP 1/2, SCRATCH-ONLY 1, WORDS-ONLY 2 of 4; over-abstention 4/4, 3/1, 3, 0; median answer 13 chars (CUR) vs 68/57.5 (TEMP); reader noise: CUR 0 flips, TEMP 1 primary / 2 of 40; 535 calls (pack 46, gates 42, scored 447), ledger 202 -> 737; fresh_v1 now on the ban list; twin pair 80ec1f4f inside the set (n about 39) |
| s14-R3 | 2026-11-30 | Do reasoning toggles work on both readers (R4 feasibility) | 1 qid (3d86fd0a) | NEM and ERN, reasoning off / low (`max_tokens`=800) | toggle changes reasoning tokens for both models | mechanism only | Mechanism confirmed (not a benefit) | S14-R3-probe | `checks/R3-result.md` | 1 qid; ERN cells needed a re-run after 429 bursts (5 usable, 9 HTTP requests) |
| s14-R1 | 2026-11-30 | F3: is ERN better than NEM as reader (CUR prompt) | fresh_v2: S (A72-S), M (A72-M), M (A75-M), 35 rows each | NEM vs ERN rep1 and rep2, judge Ultra, reasoning off | correct of 35: S 21 vs 23/25; A72-M 15 vs 20/23; A75-M 15 vs 21/18 | ALL-gold net rep1/rep2: S +3/+4 (n=29, p=0.375); A72-M +5/+7 (n=23, p=0.062); A75-M +5/+2 (n=24, p=0.125) | F3 on S **refuted** (weaker of ALL-gold and all-rows); F3 on M **directional**; nothing confirmed | S14-{NEM,ERN}-CUR__fresh_v2_{s_A72,m_A72,m_A75}__rep{1,2} | `checks/r1/R1-report.md`; `audits/2026-11-30-audit-experiment-results-p1a-r1.md` | NEM has no replicate; most S wins are NEM wrong abstentions; judge has false positives on hedged ERN answers; only 5 `_abs` rows |
| s14-S2-ERN | 2026-11-30 | F1: is ERN saturated at the pack k (oracle-at-same-k vs method pack) | fresh_v2 S, A72-M, A75-M (35 rows each; ALL-gold n 29/23/24) | ERN CUR on oracle packs vs R1 rep1 method packs | ALL-gold oracle-method net: S 0 (3/3), A72-M +2 (2/0), A75-M +2 (3/1) | upper90 3.59 / 2.00 / 3.79 vs floor 2.38 / 1.89 / 1.97 | **Saturation not shown** (bound > floor at this n; not evidence of headroom). All-rows gains (+4, +8, +7) are retrieval-miss rows | S14-ERN-CUR__fresh_v2_{s_A72,m_A72,m_A75}_oracle__rep1 | `checks/s2/S2-ERN-report.md` | NEM side pending (Day 2); about 68 requests per arm |
| s14-S2-NEM | 2026-12-01 | F1: is NEM saturated at the pack k (oracle-at-same-k vs method pack) | fresh_v2 S, A72-M, A75-M (ALL-gold n 29/23/24) | NEM CUR on oracle packs vs R1 method packs | ALL-gold oracle-method net: S -1 (2/3), A72-M 0 (0/0), A75-M -1 (0/1) | upper90 2.53 / 0.00 / 0.80 vs floor 2.38 / 1.89 / 1.97 | **Saturated on both M packs; S not shown (2.53 vs 2.38)** | S14-NEM-CUR__fresh_v2_{s_A72,m_A72,m_A75}_oracle__rep1 | `checks/s2/S2-NEM-report.md` | all-rows gains +/-1..2 are retrieval-miss rows; no NEM replicate |
| s14-R2 | 2026-12-01 | Do ERN cores on known packs match NEM; do hard30 failures survive oracle evidence | union61 (A72-M, A75-M), hard30 oracle (A72 ranking) | ERN CUR x3, NEM CUR on hard30 oracle; NEM union61 reused from S13 | correct: ERN union61 38/61 (A72), 37/61 (A75); hard30 oracle ERN 20/30, NEM 19/30; NEM union61 31/61, 31/60 | ERN-NEM +7 / +6; A75-A72 -1 (ERN) vs 0 (NEM) | diagnostic only; hard30 failures not reader-limited (<=22/30); M-retrieval-not-saturated condition not met | S14-{ERN,NEM}-CUR__{union61_A72,union61_A75,hard30_oracle_A72}__rep1 | `checks/r2/` | selection sets; single runs; no NEM rerun |
| s14-S3-ERN | 2026-12-01 | F2: does adding distractor sessions (+30k, +100k tokens) to an oracle pack hurt ERN | fresh_v2_noise40 (20 S + 20 M; primary n=39 gold-fixed) | oracle pack vs oracle + noise, paired by qid | correct oracle 32/39; noise 29 (+30k), 28 (+100k) | harm net +3 (7/4, p=0.55) at +30k; +4 (7/3, p=0.34) at +100k; upper90 7.3-7.7 vs floor 3.2 | **No harm shown (underpowered)** at both points | S14-ERN-CUR__fresh_v2_noise40_{s,m}_n{30k,100k}__rep1 | `checks/s3/S3-ERN-report.md` | NEM S3 in progress (Day 3); oracle points from a different run session; S100k nearly whole haystack |
| s14-Q-screen | 2026-12-01 | F2: do rule-based query methods raise gold-session coverage of the A72-M/A75-M packs | union61 (n=61, diagnostic), 0 calls | Q1 predicted-type templates; Q3 +3 BM25 sessions appended; Q7 window filter; control Q0+3 (baseline ranking 3 sessions deeper) | A75-M: ALL 47 -> Q3 50, Q1 44, Q7 47; ANY 55 -> Q3 57. A72-M: ALL 37 -> Q3 44 (Q0+3 44), Q1 35 | A75-M Q3 vs Q0+3: ALL +3, ANY +2; A72-M Q3 vs Q0+3: ALL 0, ANY +2 | Q3 to reader (queued Day 3); Q1 and Q7 not | `results/lme/S14-PACK-A75-M__union61-sweep3` (pack only) | `checks/q-screen/` | session-level recall, not evidence-turn recall; Q7 parser fires on 1/61 |
| s14-S2-ERN-v2 | 2026-12-01 | F1: does perfect retrieval at the same k help ERN (oracle-at-same-k vs method pack) | fresh_v2 S, A72-M, A75-M (35 rows each) | ERN CUR; oracle vs R1 rep1 and rep2 method packs | all rows, oracle-method net vs rep1/rep2: S +4 (7/3) / +2 (5/3); A72-M +8 (8/0) / +5 (5/0); A75-M +7 (8/1) / +10 (11/1) | joint upper90 7.7 / 11.0 / 10.4 (rep1) vs floor 2.87; ALL-gold rows (same sessions, reorder only) +0, +2, +2 vs rep1 | Oracle headroom on M (p 0.008, 0.039 vs rep1; 0.06, 0.006 vs rep2), not shown on S; ALL-gold reading is an ordering control, not a saturation test | S14-ERN-CUR__fresh_v2_{s_A72,m_A72,m_A75}{,_oracle}__rep{1,2} | `audits/2026-12-01-audit-experiment-results-p1b-r1.md`, `checks/s2/S2-ERN-report.md` | supersedes s14-S2-ERN; baseline replicate noise 7.6-16% |
| s14-S2-NEM-v2 | 2026-12-01 | F1: does perfect retrieval at the same k help NEM | fresh_v2 S, A72-M, A75-M | NEM CUR; oracle vs R1 method packs | all rows net: S -1 (3/4), A72-M +2 (3/1), A75-M +1 (2/1); ALL-gold: -1 (2/3), 0 (0/0), -1 (0/1) | joint upper90 all rows 2.35 / 4.62 / 3.33 vs floor 2.87; ALL-gold 1.87 / 0.97 / 0.39 vs 2.38 / 1.89 / 1.97 | No oracle gain observed for NEM (not significant); not a saturation test | S14-NEM-CUR__fresh_v2_{s_A72,m_A72,m_A75}{,_oracle}__rep1 | audit p1b r1, `checks/s2/S2-NEM-report.md` | supersedes s14-S2-NEM (drops "Saturated"); single replicate |
| s14-R2-v2 | 2026-12-01 | Do ERN cores on known packs differ from NEM on identical packs; do hard30 failures survive oracle evidence | union61 (A72-M, A75-M), hard30 oracle (A72 ranking) | ERN CUR; NEM from S13 reruns (identical prompt_sha256 on all 61 / 60 rows); hard30 oracle both readers | ERN 38/61 (A72), 37/61 (A75); NEM 31/61, 31/60; hard30 oracle ERN 20/30, NEM 19/30 | ERN-NEM paired by qid: +7 (8/1, p 0.039) A72, +6 (9/3, p 0.146) A75; hard30 failures 10 and 11, 8 shared | diagnostic only (selected on NEM failures, different sessions, single runs) | S14-ERN-CUR__{union61_A72,union61_A75,hard30_oracle_A72}__rep1, S14-NEM-CUR__hard30_oracle_A72__rep1, S13-CUR-RERUN__{m_union61,m_union61_a75} | audit p1b r1, `checks/r2/` | supersedes s14-R2; "not reader-limited" withdrawn, R5 pending |
| s14-S3-ERN-v2 | 2026-12-01 | F2: does distractor length hurt ERN | fresh_v2_noise40 (primary n=39) | oracle pack vs oracle + noise | oracle 32/39; +30k 29; +100k 28 | harm net +3 (7/4, p 0.55), +4 (7/3, p 0.34); upper90 7.3-7.7 vs floor 3.2 | No harm shown (underpowered); up to about 7 of 39 rows of harm not excluded | S14-ERN-CUR__fresh_v2_noise40_{s,m}_n{30k,100k}__rep1 | audit p1b r1, `checks/s3/S3-ERN-report.md` | supersedes s14-S3-ERN (F-link F2 kept); oracle points are from a different day; refusal-like answers are in 2 of 4 S 30k harms |
| s14-S3-NEM | 2026-12-02 | F2: does distractor length hurt NEM | fresh_v2_noise40 (primary n=39) | oracle pack vs oracle + noise | oracle 21/39; +30k 22; +100k 24 | harm net -1 (2/3, p 1.0) at +30k; -3 (1/4, p 0.375) at +100k; upper90 2.53 / 0.84 vs floor 3.20 | **Length does not hurt** (frozen arm-S3 rule) at both points | S14-NEM-CUR__fresh_v2_noise40_{s,m}_n{30k,100k}__rep1 | `checks/s3/S3-NEM-report.md` | oracle points from earlier session; S100k nearly whole haystack; M-only underpowered |
| s14-S3-NEM-v2 | 2026-12-02 | F2: does distractor length hurt NEM | fresh_v2_noise40 (primary n=39) | oracle pack vs oracle + noise | oracle 21/39; +30k 22; +100k 24 | harm net -1 (2/3, p 1.0) at +30k; -3 (1/4, p 0.375) at +100k; upper90 2.53 / 0.84 vs floor 3.20 | **Length does not hurt** (frozen arm-S3 rule) at both points | S14-NEM-CUR__fresh_v2_noise40_{s,m}_n{30k,100k}__rep1 | `audits/2026-12-02-audit-experiment-results-p1b-r2.md`, `checks/s3/S3-NEM-report.md` | supersedes s14-S3-NEM (adds audit path); oracle points from earlier session; S100k nearly whole haystack; M-only underpowered; do not read as "length helps" |

## s14-NEM-Q3-v1 (2026-12-02, diagnostic)

- **Setup:** NEM CUR on A75-M union61 method pack vs Q3 sweep3 pack (61 paired).
- **Result:** baseline 32/61 → Q3 34/61 (net +2; gain 5 / loss 3).
- **Reading:** small diagnostic move; ERN Q3 reader still the planned card cell after X1.

## s14-NEM-R4-low-v1 (2026-12-02, diagnostic)

- **Setup:** NEM CUR `reasoning.max_tokens=800` vs off.
- **hard30 oracle A72:** off 19/30 → R4-low 24/30 (**net +5**; reasoning_tokens mean ~555, all 30 nonzero).
- **A75 union61 lim50:** off 28/50 → R4-low 33/50 (**net +5**; mean ~548, all 50 nonzero). Full 61 deferred (Day 3 headroom).
- **Reading:** R4-low looks promising on NEM; promote needs full union61 + ERN cell Day 4+.

## s14-NEM-R4-low-A75-full (2026-12-03)

- Off 32/61 → R4-low 37/61 (net +5); mean reasoning_tokens=566.6.
- Completes Day 3 lim50 (+5) on full set. See `checks/r4/NEM-R4-low-A75-full.md`.

## s14-NEM-R4-low-A72 (2026-12-03)

- Off 35/61 → R4-low 37/61 (**net +2**); mean rt≈496; all 61 nonzero.
- Direction matches A75 +5 / hard30 +5; smaller on A72. See `checks/r4/NEM-R4-low-A72-full.md`.

## s14-NEM-TEMP-A75 (2026-12-03, diagnostic)

- CUR 32/61 → TEMP 34/61 (**net +2**; gain 6 / loss 4).
- See `checks/temp/NEM-TEMP-A75.md`.

## s14-ERN-Q3-v1 (2026-12-03)

- ERN CUR A75 method 37/61 → Q3 sweep3 37/61 (net 0; gain/loss in checks/q3/ERN-Q3-report.md).
- NEM Day3 diagnostic was +2 on same set family.

## s14-X1-ERN-dev_x30-v1 (2026-12-03)

- Extract recall 39/43; TEMP compose on notes 19/30 vs method TEMP ref 23/30 (net −4).
- High extract recall did not lift TEMP accuracy on this 30-qid set. See checks/x1/.

## 2026-12-04 — S14 Day 5 parallel ERN+NEM

- **Setup:** Soft day open usable 0/900 (approvals 1000). Drivers: X2 ERN extract on A75-M/dev_x30; NEM G0 lim30 on union61.
- **Observation (t≈1–2 min):** ERN first call HTTP 429 (65s backoff); NEM completed several qids with 0×429. Soft day usable shared.
- **Delta:** Confirms Day-3 pool probe — free RPM appears per-model; day quota shared.
- **Architecture:** G3 variant added to `s14_agent_run.py` (JSON-tool loop; Controller.allowed_tools = G3 set).

## 2026-12-04 — S14 Day 5 G0 full30 + X2 mid

- **G0 NEM full30:** 7/30 (23.3%); buckets correct 7 / evidence_not_opened 23. Mean opens 4.7, steps 7.2. Soft browse nudge insufficient as floor on union61.
- **X2 ERN extract (mid 5/30):** session-level recall 9/10 so far; ERN free RPM 429s slow throughput but progressing.
- **Parallel:** NEM finished G0 while ERN crawled — separate RPM pools confirmed under load.
- **Next:** G3 NEM smoke; X2 compose when extract completes.

## 2026-12-04 — G3 search date TypeError + X2 hang resume

- **Bug:** G3 `search` with ISO string `start`/`end` → TypeError in `Store.search` (date vs str). Crash at lim15 qid 6 after model finally used `search`.
- **Fix:** coerce in Controller via `_as_date` / `_as_keywords`.
- **X2:** 9/30 then hung ~26m on socket; resume from notes pack. Session recall mid **13/14**.

## 2026-12-04 — G3 lim15b 7/15; X2 mid-arm stale est

- **G3 NEM lim15b:** 7/15; tool steps dominated by open_session/answer; search rare; no later_mentions/neighbors.
- **X2:** quota_stopped at 10/30 — mid-arm used full start est_left while parallel NEM raised spent. Fix: recompute remain_est each mid-arm check.

## 2026-12-04 — X2 TEMP compose partial 11/16

- **Compose:** ERN TEMP on 16 X2 notes → **11/16**. X1 notes TEMP was 19/30; method TEMP ref 23/30.
- **Extract:** 18/30 mid (after chunk3 hang); recall still very high (~24/25 logged). ERN free RPM + occasional hung HTTP remain the bottleneck.

## 2026-12-04 — S14 Day 5 close

- Soft day ~834 usable / ~29 remaining — stop further burns.
- **G0 NEM 7/30**; **G3 NEM lim15b 7/15** (search rare; no later_mentions/neighbors).
- **X2:** extract 22/30 recall 28/30; TEMP compose on 16 notes **11/16**.
- Architecture deltas: G3 date coerce; X2 mid-arm remain_est; notes pack all-done on resume.

## 2026-12-05 — X2 full extract+TEMP compose

- **X2 extract:** 30/30; recall 40/43.
- **X2 TEMP compose:** **20/30**. Delta vs X1 notes TEMP 19/30 = **+1**; vs method TEMP ref 23/30 = **−3**.
- High extract recall again did not close the gap to method TEMP ref (same pattern as X1: 19/30 vs 23/30).

## 2026-12-05 — NEM G3 full30 = 9/30

- **G3 NEM full30:** 9/30 (head24 hung → tail6). Buckets: correct 9 / evidence_not_opened 21.
- Tools: later_mentions×2, search×3, neighbors×0 — G3 surface almost unused; **+2 vs G0 7/30**.
- **X2 closed:** TEMP 20/30 (+1 vs X1 notes 19/30; −3 vs method TEMP 23/30).

## 2026-12-05 — Day 6 Phase 6 freeze

- Soft remaining ~465 held. Tier 2 cut: X5/X6/S4 screen not run (runners missing / Day-7 reserve).
- Locked diagnostics: X2 TEMP 20/30; G3 9/30; G0 7/30; X1 TEMP 19/30.
- Phase 6 list frozen in `checks/phase6-freeze-2026-12-05.md`.

## 2026-12-05 — Day 6 pre–Phase 6 burn (soft leftover → stop ≥50 rem)

- **Policy correction:** daily unused soft is lost at 03:00 MSK; Phase 6 still gets Day-7's 900. Spent Day-6 leftover a→d; final soft remaining **~120**.
- **Gold-only oracle** A75 union61 CUR: NEM **45/61** (+13 vs method 32); ERN **48/61** (+11 vs 37). Floor 5.0 — both exceed. Pack ALL 57 / PARTIAL 2 / ABSENT 2.
- **Q4/Q5 screen** (0-call): A75 and A72 recall flat vs Q0 (no pass). Q2/Q6/Q8 deferred (planner).
- **NEM R4-high** (reasoning.max_tokens=3000): **40/61** vs low 37 (+3, inside floor) vs off 32 (+8). Fix: completion `max_tokens = 1200 + rmax`.
- **X1/X2 losses vs TEMP:** taxonomy in `checks/x-loss/` (dropped operand / wrong compose / wrong item).
- **Ledger:** `checks/days1-6-ledger.md` (day spend, per-arm Δ vs floor, Tier 1/2 status including S2/S3).
- Architecture: `gold_only` packs; `standing_pack` Q4/Q5; R4-high max_tokens budget.

## 2026-12-07 — Day 8 soft closeout (last soft day)

- TEMP+R4-low NEM fresh_v2: S **25/35** (Day-7 extra 100); M72/M75 **22/35**. No clear gain vs TEMP-only.
- ERN TEMP rep2: S **29**, M72 **25**, M75 **22** — S lift stable; M mixed vs CUR reps.
- **P1** ERN CUR bigger pack on union61 (dev): pack2× **38/61** (net +1), pack4× **37/61** (net 0) vs method CUR **37**; ALL 52 / 58; med tokens ≈56k / 111k vs 28k. Noise; does not change F1 (gold-only still the packing signal). Limitation: ERN oracle-at-k M +7/+8 likely position/set, not presence.
- **C1 skipped:** rem ~353 but P1 failed net>5 gate. Soft spent ~547 / 900.
- Evidence: `checks/p1/P1-ERN-bigger-pack.md`, `checks/p1/C1-skip.md`, `closeout-report.md`.

## 2026-12-07 — F2 qid-bootstrap (0 calls)

- Replaced row-level n=140 Jeffreys CI with **qid-clustered bootstrap** (resample qids; keep all reader×pack rows together). Pool fresh_v1+v2: n_qids=110, net +24, 90% CI **[+14, +35]**. Per-cell deltas in `checks/hl1/TEMP-vs-CUR-pooled.md`.

## 2026-12-11 — Phase 0 V1–V12 inventory (0 calls)

- Inventory: `checks/phase0-V1-V12-inventory.md`. V6 share >512 = **93.7%** S (gold position not measured). V5 DECOMP exact fallback **0%**; brief 14/61 not reproduced. V11 disagree **4%** (spot-check open). INVALID catalog marked in `closeout-report.md`. **No F1–F4 label changes.**

