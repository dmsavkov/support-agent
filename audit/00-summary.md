# Paper-core stress test — summary

Conclusion first: the paper thesis is **directionally supported but over-broad**. The strongest surviving claims are C2 (gold-only inflation) and the narrow part of C1 on S. C3/C4 survive only pooled/diagnostic. C6 is mis-scoped. C7 as stated is contradicted by recomputed agent logs.

No LLM calls were made. No held-out 110 was read. Numbers below were recomputed from raw runs; see `recompute/outputs/stress_results.json` and `recompute/stress_recompute.py`.

## Registry

Start here for current state: `registry.md` (cite / caveat / do-not-cite / rerun queue), `registry-insights.csv`, `registry-artifacts.csv`. Regenerate with `python audit/recompute/build_registry.py`.

## Verdict table

| Claim | Stated | Audited | Confidence | Reason | File |
|---|---|---|---|---|---|
| C1 Reading, not finding / packing headroom | holds, strengthened by s15 | **holds-with-caveat; weakened for M** | Medium | S failures mostly have ALL gold; M failures often PARTIAL/ABSENT. Gold_fill is imperfect and NEM-only. | [claims/C1.md](claims/C1.md) |
| C2 Gold-only oracle overstates headroom | supported | **supported, narrow** | Medium-high | 77%/82% gain in MS+TR; random fillers remove it, but filler control is not token/position matched. | [claims/C2.md](claims/C2.md) |
| C3 Scratchpad/TEMP gives small consistent gain | mixed -> small but consistent | **holds-with-caveat** | Medium-low | Pooled CI excludes 0; every cell is within noise; length/forking/abstention confounds remain. | [claims/C3.md](claims/C3.md) |
| C4 Reasoning tokens help and overlap scratchpad | supported, NEM-only | **holds-with-caveat** | Medium-low | Reasoning verified in s14 R4; gains diagnostic; TEMP+R4 adds little; old REASON runs unverifiable. | [claims/C4.md](claims/C4.md) |
| C5 Stronger reader helps less than expected | weakened | **holds** | Medium | ERN helps mainly M; S/gold-only gaps are noise; ERN no longer runnable. | [claims/C5.md](claims/C5.md) |
| C6 Write-time extraction does not pay back | supported (accuracy unproven) | **weakened / mis-scoped** | Medium | X1/X2 are read-time extraction on dev_x30. Write-time accuracy remains invalid/untested. | [claims/C6.md](claims/C6.md) |
| C7 Agents fail at navigation, not reading | weak, exploratory | **unsupported as stated** | Low | Recomputed logs: most agent failures opened gold but still failed. Bucket label is misleading. | [claims/C7.md](claims/C7.md) |
| C8 Query rewriting does not move recall | supported negative | **holds-with-caveat** | Medium | Tested s14 variants did not produce reader-verified gains; Q2/Q6/Q8 not run; old logs have gaps. | [claims/C8.md](claims/C8.md) |
| C9 Accuracy loss on long histories | not shown | **correct to not claim** | High | No clean S-vs-M degradation curve at fixed pack/reader/prompt. | [claims/C9.md](claims/C9.md) |
| M Methodological validity | supported | **holds-with-caveat** | Medium | Harness/noise/contamination largely survive; judge/V11 and label validity need caveats. | [claims/M-validity.md](claims/M-validity.md) |

## How objective evidence was collected

1. Read `paper-core.md` and `claims-audit.md` lenses, but added lenses beyond them: label/bucket validity, baseline mixing, token/position factorial confounds, replicate non-independence, cost-scope ambiguity, and provenance drift.
2. Read s14 closeout, s15 confirmation checks, findings ledger, per-type report, truncation/fallback/context checks, and `analysis/repo-report.md`.
3. Recomputed from raw files only:
   - paired flips from `predictions.jsonl` for CUR/TEMP, ERN/NEM, gold-only, gold_fill, reasoning, X1/X2;
   - wrong-answer decomposition by `gold_pack_status` and older `evidence_ids` vs `reader_context_ids`;
   - gold_fill pack positions from `S15-PACK-A72-M__union61_A72_gold_fill/.../predictions.jsonl`;
   - agent opened/cited gold by mapping `open_session` args through pack `reader_context_ids_remapped`;
   - reasoning verification from `calls.jsonl` (`reasoning_tokens`, `reasoning_requested`, `reasoning_body_dropped`, `text_source`);
   - output lengths from prediction `tokens_out`;
   - contamination B1 from predictions; TVD by streaming `data/longmemeval_s_cleaned.json`;
   - judge V11 from `key.jsonl`/`verdicts.jsonl` using `original_judge_label` vs `rater_label`;
   - replicate diffs, attempts ledgers, extract metrics/notes, query fallback files.
4. Corrected two first-pass scan bugs before using numbers: attempt ledgers were double-counted once; V11 first used the wrong key field. Corrected extract calls are X1 usable 541 and X2 usable 535.

## Biggest new findings beyond the supplied audit directions

- Agent bucket `evidence_not_opened` is misleading: most G0/G3 failures opened gold.
- X2 `extract-metrics.json` is stale/partial (n=8) while `notes.jsonl` is complete (30 rows).
- Gold_fill pack is not a clean perfect-retrieval control: token-mismatched, position-shuffled, `_abs` rows not all-gold, one non-_abs row has 6 gold sessions but k=5.
- C1 must be split by setting: S supports reading bottleneck; M still has substantial PARTIAL/ABSENT failures.
- TEMP/R4 overlap may be output-length/search overlap, not proven same mechanism.
- 97 distinct archs have real calls on dev sets in the ledger: forking-paths risk is larger than a single pooled CI suggests.

## Expansion files

- `evidence-inventory.md` — objective inventory over all scored runs/configurations collected so far.
- `method-results-inventory.csv` — 396 scored runs enriched with reader/prompt/reasoning/unit/k/store/rank/order/dense/pack provenance.
- `configuration-inventory.csv` — aggregated configuration groups.
- `patterns.md` — cross-run pattern analysis with counter-evidence and paper-wording conclusions.
- `recompute/expand_evidence.py` + `recompute/outputs/expanded_results.json` — reproducible expansion builder/output.
- `alternatives.md` and `ideas.md` now include expansion addenda linked to these patterns.

## Post-S16 revision

See `post-s16-addendum.md`. Critical change: S15 gold_fill and S16 factorial/dose packs were built with unpadded session ids (`s{i}`) against zero-padded store keys (`s000`...), dropping gold bodies for 28/61 questions. Their absolute scores must not be cited as perfect-retrieval ceilings until rebuilt and rerun. S16 chrono-reorder of real A72 packs is null; FREE-COT was brief rather than length-matched; SCRATCH is flagged unsafe on the pooled-11 `_abs` probe; fresh_v2 has 66 recorded exposure sessions. Official F2 is now **mixed** side-by-side, not a single pooled headline.

## Sub-agent prompt audit

See `subagent-prompt-audit.md`: why S15/S16 executors missed the pack-builder bug (new-code-path gates and raw-render assertions were not carried forward), what the S14 audit agents did well, and a reusable handoff template with validity gates, negative controls, and planted-bug additions.

## S15/S16 hard review

See `s15-s16-review.md`: prioritized missed bugs beyond the builder id mismatch (dose0 negative-control failure, hard-filler empties, token-band miss, FREE-COT length miss, fresh exposure, unscored P4/P5/P6), quantified inflation, and irreducible constraints separated from fixable bugs.

## Minimal gates filled in

- `minimal-audit-gates.md` — G0-G6 post-execution checklist with pass rules.
- `recompute/minimal_gates.py` — runnable rendered-pack gate; currently FAILs gold_fill/dose/factorial packs and PASSes method/gold-only/chrono-reorder packs.
- Stage orchestration implementations (canonical; generic `.cursor` submodule intentionally untouched, pointer restored): `spec/stages/s14-closeout/orchestration.md` §8.1, `spec/stages/s15-confirmation/orchestration.md`, `spec/stages/s16-presentation/orchestration.md`.
- `spec/stages/s15-confirmation/checks/posthoc-validity-gates.md` and `spec/stages/s16-presentation/checks/posthoc-validity-gates.md` — retroactive gate results and citation rules.
