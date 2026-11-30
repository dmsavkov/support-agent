# S13 Close-out Diagnosis (12-point audit)

**Date**: 2026-11-29  
**Scope**: Exhaustive 0-call diagnosis of 12 close-out/rerun points provided by user.  
**Repo**: `D:\Coding\VSCFiles\IndependentProjects\AI\support-agent` (git).  
**Method**: Inspected stage docs/audits/checks, run metrics/predictions/manifests, configs, and core code (`lme/emb.py`, `lme/write.py`, `lme/retrieve.py`, `lme/pipeline.py`, `lme/query.py`, `lme/s13_methods.py`). No new LLM calls. No files modified except this report.

## Executive summary

| # | Point | Status | Action |
|---|---|---|---|
| 1 | Truncation audit (512 cut, gold position) | Missing | 0-call audit script + report |
| 2 | Context-noise curve (~400 calls) | Missing | Pre-register design, then run |
| 3 | Stronger reader on frozen packs (~300 calls) | Not started, gated | Needs chat approval + cost estimate |
| 4 | `findings.md` ledger | Missing | Create ledger with validity/contamination status |
| 5 | Separate reporting for `_abs` and question type | Partial | Standardize report generator/output |
| 6 | 50-item hand audit of judge | Missing | Create blinded 50-item packet + score |
| 7 | Dense/reranker arms (A74, cross-encoder) 512 cut | Plausible, un-audited | Do point 1; rerun retrieval-only recall on chunked units if confirmed |
| 8 | D2 1/12, extractor returned no notes on 5 qids | Confirmed broken | Mark invalid for method quality; fix extraction/instrumentation before rerun |
| 9 | E2 lost to TEMP 2-9, undecided | Confirmed score, cause undecided | 0-call raw-output audit before rerun |
| 10 | A59/A61 write-time memory; A59-pre 26 parse fails/17 trunc | Confirmed A59-pre; A61-pre also has parse fails | Mark accuracy invalid, keep cost; hard-stop on write parse/trunc |
| 11 | fresh40, TEMP val40/M selection-contaminated | Confirmed | Relabel everywhere; no rerun; fresh-v1 already settled TEMP |
| 12 | Old judge rule tables; A72 hard30 16/30->11/30 | Confirmed; ledger/audit still needed across all tables | Build judge-rule ledger and rescore/diff key tables |

## Cross-cutting facts

- **S13 closeout**: `spec/stages/s13-reader-robustness/reader-close-note.md` - “Keep TEMP as the default reader: NO, under the frozen rule (SC8) - fragile/not supported”. H1/S4/R5/R6, E2/D2 fixes, Phase D not started. `fresh_v1` on leak-guard ban list.
- **Contamination controls now exist**: SC7 added `lme/leak_guard.py`, `scripts/s13_leak_guard.py`, tests; replay refuses `--set fresh*` unless disjoint. fresh40 was inside s12 pool120 (AC1-1). fresh-v1 was selected with leak guard and retired.
- **Judge/rule sensitivity is real and quantified in places**: `spec/EXPERIMENTS.md` logs `s12-abs-rescore-A72` hard30 16→11/30; `spec/stages/s12-reader-fix/reader-fix-report.md` and brief/plan document old-vs-new abstention rule. Other audits also show rule/judge flips (AE1-2, AE2-5, AB3-4, AF1-1). A full ledger of which tables use which judge/rule is still missing.
- **A59-pre has conflicting debug8 runs**: `20261122_043133` is 8/8, `real_calls=0`, no parse/trunc - fake/cached-looking. `20261123_013357` is 5/8, `real_calls=84`, `writer_parse_fail=26`, `writer_truncated=17` - real and matches point 10.

## Extra verifications performed

- **D2 notes confirmed** (`results/lme/S13-D2__deep_gold_a75/20261127_020146/predictions.jsonl`): 5 abstained qids (`720133ac, gpt4_98f46fc6, 32260d93, e4e14d04, gpt4_21adecb5`) all have `n_extract_calls=10`, `extract_truncated=0`, `notes='(no relevant notes were extracted)'`.
- **E2 truncation confirmed** (`results/lme/S13-E2__m_union61_a75/20261127_014051/predictions.jsonl`): 2 rows with `extract_truncated=1`, `extract_finish=['length']`, `extract_tokens_out=[1200]` (`06878be2, ce6d2d27`), matching AE2-3.
- **A61-pre debug8 real run** (`results/lme/A61-pre__m_debug8/20261123_005807/metrics.json`): `n=8, acc=0.625, real_calls=64, writer_parse_fail=5, writer_truncated=0`. Another dir `20261122_043128` has `real_calls=0`, 8/8 - not decision-grade.
- **A74 config/behavior**: `configs/archs/A74.yaml` uses `session_pieces=true, piece_tokens=400, dense_backend=fastembed, store=C-HYBRID, rank=E-RRF`. `lme/emb.py` has no explicit token-chunking/truncation guard; bge-small max sequence is 512 tokens, so truncation risk is plausible.
- **Judge validity system exists**: `analysis/judge_validity/` and `scripts/judge_validity.py` now provide canonical bundles/index; existing evidence is small/stage-specific (no 50-item hand audit).

---

## Detailed point diagnosis

### 1) Truncation audit (no LLM calls)
**Status**: Missing.

**Evidence**
- `lme/emb.py`: `FastembedEmbedder` uses `BAAI/bge-small-en-v1.5`; `_load_or_embed` passes texts to fastembed with no token-length check/chunking.
- `lme/retrieve.py`: `ItemIndex` embeds `item.key` for all items; no 512-token guard.
- `lme/pipeline.py`: `_token_windows`/`_session_piece_items` split by whitespace tokens (`piece_tokens=400` default) - not model tokens.
- No truncation-audit artifact found in `spec/stages/s13-reader-robustness/checks`.

**Reasoning**
- Encoder truncation can silently drop evidence in long sessions/pieces/facts, confounding dense/reranker results. The audit should measure model-token lengths under the actual tokenizer/model and locate gold evidence relative to cut/chunk boundaries.

**Gaps/Risks**
- No existing script/output. Unknown fraction affected. Rerunning dense/reranker without this may repeat confounded results.

**Recommended action**
- Create 0-call script (e.g. `scripts/audit_truncation_512.py`) producing CSV+MD: unit type, item id, model tokens, over_512, gold-in-unit, gold-offset, truncated_by_encoder/chunk boundary. Run on relevant A72/A74/A59 stores and saved packs.

### 2) Context-noise curve (~400 calls)
**Status**: Missing.

**Evidence**
- No `*noise*curve*` artifact in s13 checks. S13 closeout did not run H1/S4/R5/R6/E2-D2 fixes/Phase D; no noise-curve artifact either.

**Reasoning**
- Measures reader robustness to irrelevant/noisy context on frozen packs. Needs pre-registered x-axis (k, distractors, shuffle, compression), primary metric, _abs/type splits, and stop rule to avoid spending 400 calls without decision value.

**Gaps/Risks**
- Unspecified design risks inconclusive spend.

**Recommended action**
- Write short design doc first (set, conditions, budget, metrics, decision rule), then run. Prefer contamination-clean frozen set.

### 3) Stronger reader on frozen packs (~300 calls)
**Status**: Not started; explicitly gated.

**Evidence**
- `spec/stages/s13-reader-robustness/brief.md` A10: Phase D not started without chat approval; cost estimate first.
- `reader-close-note.md`: Phase D not started.

**Reasoning**
- Useful for isolating reader capability on frozen packs, but policy/budget gate applies. Must compare under same judge/rule and clean set.

**Gaps/Risks**
- Running without approval violates stage constraints; easy to conflate model and prompt effects.

**Recommended action**
- Prepare pre-registered 300-call matrix and cost estimate; request explicit chat approval before any paid/stronger-model run.

### 4) `findings.md` ledger
**Status**: Missing.

**Evidence**
- Repo search for `findings.md` (excluding .git/.venv/node_modules) returned none.

**Reasoning**
- Stage docs exist, but no single ledger tracks claim validity/contamination/supersession. This causes stale numbers to be reused.

**Gaps/Risks**
- Invalid A59-pre accuracy, contaminated fresh40/val40/M confirmation claims, and old-judge-rule tables can leak into future decisions.

**Recommended action**
- Create `findings.md` (suggest `analysis/findings.md` or stage-local + index) with fields: id, claim, metric, scope, evidence path, judge_rule, contamination, status, superseded_by, notes, date.

### 5) Separate reporting for `_abs` questions and for each question type
**Status**: Partial.

**Evidence**
- S13 summaries include `_abs ok`, `OVER-ANS`, and per-type net deltas (`s5-b3-summary.md`, `s5-b4-summary.md`, `reader-close-note.md`).
- Inventory files (`analysis/results_inventory/*`) are aggregate; no first-class per-type/_abs breakdown.

**Reasoning**
- Overall accuracy can hide abstention regressions and type-specific behavior. Reporting must be standardized and machine-readable.

**Gaps/Risks**
- Inconsistent reporting allows cherry-picking.

**Recommended action**
- Add a standard report artifact per scored run: `by_question_type.csv`, `abs_report.csv`, and a Markdown summary. Wire into summarizer/inventory.

### 6) A 50-item hand audit of the judge
**Status**: Missing.

**Evidence**
- `analysis/judge_validity/index.csv` contains 13 canonical + 7 legacy entries total; largest canonical blind sample is 74 but not described as “50-item hand audit”; no 50-item hand-audit artifact found.
- Existing targeted checks: S13 AE1-1 12 items; AF1-6 34 discordant answers with process caveats.
- S10 has spotcheck tooling (`scripts/s10_judge_spotcheck.py`, `analysis/s10/judge_spotcheck.py`) but no confirmed 50-item completed persistent artifact in this pass.

**Reasoning**
- Needed for judge confidence. 50 items should be stratified (type, _abs, close/long/disputed, win/loss) and blinded.

**Gaps/Risks**
- Small/discordant-only samples overestimate or mischaracterize agreement.

**Recommended action**
- Use `scripts/judge_validity.py new-packet --n 50 --seed ...` on selected predictions; collect human/independent labels; score and index. Record judge model/prompt/rule/rater identity.

### 7) Dense and reranker arms (A74, cross-encoder and similar ones) - 512 cut
**Status**: Plausible, un-audited.

**Evidence**
- `configs/archs/A74.yaml`: session pieces + fastembed dense + hybrid RRF.
- `lme/emb.py`: no explicit truncation/chunk handling; fastembed bge-small model has 512-token limit.
- `lme/retrieve.py`: cross-encoder reranker exists; no token-length guard visible.
- `results/lme/A74__m_debug8/20261123_013357/metrics.json` sampled: 8/8, `real_calls=0` - not decision-grade.

**Reasoning**
- If inputs are truncated, dense/reranker arms are evaluated under corrupted evidence. Retrieval-only recall reruns can be cheap if no LLM calls.

**Gaps/Risks**
- Need to confirm actual encoder truncation behavior and affected gold-bearing units. “0 calls for recall” applies to retrieval metrics; end-to-end accuracy still requires reader/judge.

**Recommended action**
- Complete point 1. If confirmed, rerun A74/cross-encoder and similar arms on chunked units; report recall@k/MRR/nDCG deltas before end-to-end reruns.

### 8) D2 - 1/12, extractor returned no notes on 5 questions
**Status**: Confirmed broken as method-quality result.

**Evidence**
- `spec/stages/s13-reader-robustness/checks/s5-b4-summary.md`: D2 1/12, 5 over-abstentions, net -2.
- `results/lme/S13-D2__deep_gold_a75/20261127_020146/metrics.json`: `n=12, n_correct=1, n_abstained=5, accuracy=0.0833, real_calls=139, parse_fail=0`.
- Predictions: 5 abstained rows all have `notes='(no relevant notes were extracted)'`, `n_extract_calls=10`, `extract_truncated=0`.
- Fix plan AE2-3: “D2 Failed as implemented (extractor under-recall; NONE sentinel on 5/12)”.

**Reasoning**
- D2 compose sees notes only (`lme/s13_methods.py`), so all-NONE extraction makes answering impossible. Score reflects extraction failure, not extract-then-compose potential.

**Gaps/Risks**
- n=12 descriptive subset; 3 smoke-seen qids; subset not clean confirmation.

**Recommended action**
- Mark run invalid for method-quality; keep as diagnostic. Before rerun: inspect raw per-session extracts for those 5 qids, adjust extraction (prompt/cap/splitting/merge), and add assertion blocking all-NONE on deep-gold unless explicitly justified.

### 9) E2 - lost to TEMP 2-9
**Status**: Confirmed score; cause undecided.

**Evidence**
- `spec/stages/s13-reader-robustness/checks/s5-b-extras.json`: `e2_vs_temp_allgold wins=2, losses=9, net=-7, sign_p=0.0654296875, n=42`.
- `spec/stages/s13-reader-robustness/checks/s5-b3-summary.md`: E2 24/42 ALL-gold vs TEMP 31/42.
- Fix plan AE2-3: 2 E2 rows hit 1200-token cap; extraction truncation column not surfaced; not re-run.

**Reasoning**
- Net -7 suggests real disadvantage, but could be extraction loss, truncation, note compression, compose behavior, or judge noise. Raw-output audit required before rerun.

**Gaps/Risks**
- No cause-labeled audit artifact. Contaminated M board prevents clean confirmation.

**Recommended action**
- 0-call audit for 11 disagreement rows (2 wins, 9 losses): compare E2 notes, TEMP context/answer, gold evidence, truncation flags. Label root cause before spending rerun budget.

### 10) A59/A61 write-time memory methods - A59-pre parse/trunc failures
**Status**: Confirmed for A59-pre; A61-pre also shows parse failures.

**Evidence**
- `results/lme/A59-pre__m_debug8/20261123_013357/metrics.json`: `n=8, accuracy=0.625, real_calls=84, writer_calls=74, writer_parse_ok=48, writer_parse_fail=26, writer_items=5065, writer_truncated=17`.
- `results/lme/A59-pre__m_debug8/20261122_043133/metrics.json`: `real_calls=0`, 8/8, no parse/trunc - fake/cached-looking; exclude.
- `results/lme/A61-pre__m_debug8/20261123_005807/metrics.json`: `n=8, accuracy=0.625, real_calls=64, writer_parse_fail=5, writer_truncated=0`.
- `spec/stages/s11-m-eval/audits/2026-11-23-audit-trajectory-close.md`: explicitly records A59-pre parse dirt; “parse/truncation as a stop even if accuracy ties”.

**Reasoning**
- Write-time parse/truncation corrupts memory store; downstream accuracy is invalid. Cost is real and should be retained.

**Gaps/Risks**
- A61 full/debug8 coverage not fully audited here; same failure mode plausible. Need run-level validity flags in ledger.

**Recommended action**
- Mark affected accuracy numbers invalid; keep cost. Add hard gate: writer_parse_fail_rate/truncation_rate threshold => NO_SCALE/INVALID. Fix extraction schema/chunking/batching before reruns.

### 11) fresh40 and TEMP val40/M numbers selection-contaminated
**Status**: Confirmed.

**Evidence**
- `fix_plan.md` AC1-1/SC7: fresh40 subset of s12 pool120 dev set; leak guard added; `--set fresh40` refused.
- `fix_plan.md` PN-B0/AE1-1/AE2-2: val40 became selection data; M has no selection-clean board (n_clean=0), robustness-only.
- `reader-close-note.md`: fresh-v1 settled TEMP as NO under frozen rule (fragile/not supported); earlier pooled numbers not confirmation.

**Reasoning**
- Selection contamination inflates apparent gains. fresh-v1 provides the clean replacement signal; rerunning contaminated sets adds no independent evidence.

**Gaps/Risks**
- Old tables may still be read as confirmation without relabeling.

**Recommended action**
- Relabel in findings ledger, summaries, and any inventory/leaderboard views: `selection_contaminated` or `superseded`. Do not rerun contaminated sets.

### 12) Old judge rule tables; A72 hard30 16/30->11/30
**Status**: Confirmed (specific figure); ledger coverage still missing.

**Evidence**
- `spec/EXPERIMENTS.md:92`: `s12-abs-rescore-A72 ... hard30 16→11/30 | −5 | Keep ... Five named hard30 flips`.
- `spec/stages/s12-reader-fix/reader-fix-report.md:18`: A72 hard30 **16/30** old judge -> **11/30** new abstention rule; 5 named flips.
- `spec/stages/s12-reader-fix/brief.md:33,86,119` and `plan.md:18`: same 16/30->11/30; rescore artifact `s12-reader-abs/checks/abstention-rescore.{json,md}`.
- Additional rule/judge sensitivity: AE1-2, AE2-5, AB3-4, AF1-1 in `s13/fix_plan.md`; pool120 saved-answer rejudge 71/120 -> 69/120 in s12 report.

**Reasoning**
- Rule changes invalidate cross-table comparison. The 16->11 shift is material; every reported number needs judge model, prompt, rule version, and rescored/legacy status.

**Gaps/Risks**
- No single ledger verifies all current tables use the fixed rule. Historical docs may retain old numbers by design, but current summaries/inventory can mislead if not labeled.

**Recommended action**
- Build judge-rule ledger: run/table, set, judge model, prompt id, rule version (`_abs` exact rule, tolerance), rescored yes/no, artifact path, status. Diff key tables (A72 hard30, A72 pool120, M boards, fresh-v1) and mark old-rule numbers as superseded.

---

## Recommended next actions (priority order)

1. **Judge-rule ledger/audit (P12)** - 0-call first pass, rescore where needed. Block stale judge-rule numbers.
2. **Findings ledger (P4) + contamination/invalid labels (P10,P11)** - make current status unambiguous.
3. **Truncation audit (P1)** - 0-call; prerequisite for dense/reranker decisions (P7).
4. **D2/E2 raw-output audits (P8,P9)** - 0-call; identify mechanical vs method failure before reruns.
5. **50-item judge hand audit (P6)** - labeling effort, no judge-model spend required beyond existing predictions.
6. **Standardize _abs/type reporting (P5)** - low-cost reporting hygiene.
7. **Retrieval-only recall reruns for dense/reranker (P7)** - after P1 confirms truncation.
8. **Context-noise curve / stronger reader (P2,P3)** - only with pre-registered design; P3 requires chat approval.

## Evidence index

- S13: `spec/stages/s13-reader-robustness/fix_plan.md`, `reader-close-note.md`, `brief.md`, `checks/s5-b3-summary.md`, `checks/s5-b4-summary.md`, `checks/s5-b-extras.json`, audits under `audits/`.
- S11: `spec/stages/s11-m-eval/audits/2026-11-23-audit-trajectory-close.md`.
- S12: `spec/stages/s12-reader-fix/reader-fix-report.md`.
- Runs: `results/lme/S13-D2__deep_gold_a75/20261127_020146/*`, `results/lme/S13-E2__m_union61_a75/20261127_014051/predictions.jsonl`, `results/lme/A59-pre__m_debug8/20261123_013357/metrics.json`, `results/lme/A61-pre__m_debug8/20261123_005807/metrics.json`.
- Code: `lme/emb.py`, `lme/retrieve.py`, `lme/pipeline.py`, `lme/write.py`, `lme/s13_methods.py`, `lme/query.py`.
- Judge validity: `analysis/judge_validity/README.md`, `analysis/judge_validity/index.csv`, `analysis/judge_validity/report.md`, `scripts/judge_validity.py`.
