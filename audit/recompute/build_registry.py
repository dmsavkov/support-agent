from __future__ import annotations
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AUDIT = ROOT / 'audit'

# id, system, item, status, evidence, affected_by, next_action, priority
insights = [
 ('F1','s14 finding','Reading, not finding / packing headroom','current_with_caveat','closeout F1 holds; fresh wrong ALL-gold S high, M mixed; P1 flat','gold_fill/dose builder bug; S4 not run','Do not restate ceiling until builder fix + rerun','P0'),
 ('F2','s14 finding','Prompt fixes do not survive confirmation','superseded_label','closeout now mixed: fresh_v1 +1 [-3,+5], fresh_v2 +23 [+13,+33], pooled secondary','fresh exposure; pooled choice','Always report side-by-side; pooled secondary only','P1'),
 ('F3','s14 finding','Stronger reader removes most failures','current_with_caveat','ERN mostly M; gold-only ERN-NEM +3 noise','ERN gone; route drift','Historical only; no extension','P2'),
 ('F4','s14 finding','Extraction/write-time does not beat direct reader at cost','current_with_caveat','X1/X2 below TEMP ~540 extract calls; write-time unproven','X2 metrics stale file; W1 not run','Scope to X1/X2 read-time; W1 only if reopened','P1'),
 ('C1','audit/paper-core','Reading not finding (universal)','weakened_for_M','S wrong ALL high; M wrong PARTIAL/ABSENT ~half','builder bug; session-vs-turn construct','Split S vs M in all wording','P0'),
 ('C2','audit/paper-core','Gold-only oracle overstates headroom','holds_with_caveat_slim_rerun_done','Type share 77/82%; fixed slim gold_fill41.0/dose10 40.5 vs gold45 and vs A72 35','full dose curve + TEMP gold_fill pending','Cite fixed slim only; do not revive pre-fix ceilings','P0'),
 ('C3','audit/paper-core','TEMP/scratchpad small consistent gain','holds_with_caveat','Mixed side-by-side: fresh_v2 pooled +23 [+13,+33] (NEM +11, ERN-historical +12), pilot +1 noise; per-cell noise; length-matched CoT null on dev (#43)','length confound; abs safety; forking paths','Fresh mechanism/abs run if claiming mechanism','P1'),
 ('C4','audit/paper-core','Reasoning helps and overlaps TEMP','holds_with_caveat_strengthened_low','Official p4-reasoning.md after #43: off31.0 low38.0 high39.5 (reps40,39); low-off/high-off CIs exclude0; high-low +3/0 noise','fresh confirm deferred','Do not upgrade to confirmed until fresh_v2 CUR reasoning runs','P1'),
 ('C5','audit/paper-core','Stronger reader helps less than expected','current_with_caveat','ERN M +5/+6, S +2, gold-only +3','ERN gone','Historical wording only','P2'),
 ('C6','audit/paper-core','Write-time extraction does not pay back','mis_scoped','X1/X2 are read-time dev extracts; A59/A61 invalid accuracy','W1/X3-X7 not run','Retitle to tested read-time variants','P1'),
 ('C7','audit/paper-core','Agents fail at navigation not reading','invalidated_as_stated','Recomputed: 26/44 failures opened gold and still wrong','harness bucket label wrong','Use mixed-failure wording; forced-open test if pursued','P1'),
 ('C8','audit/paper-core','Query rewriting does not move recall','current_with_caveat','Q screens flat; Q3 reader net0/+2; DECOMP/MULTI fallback0% exact','Q2/Q6/Q8 not run; no-op plans','Scope to tested variants/recoverable logs','P2'),
 ('C9','audit/paper-core','Accuracy loss on long histories','not_claimed_correctly','No controlled degradation curve','confounded S/M comparisons','Do not claim without factorial design','P3'),
 ('S16-C1','s16 docs','Recall not lever; presentation/reading are','slim_rerun_done_full_factorial_pending','Master #41 slim fixed controls: dose0 44.0 vs gold45 PASS; gold_fill41.0 dose10 40.5; chrono null valid','full factorial/dose curve not rerun; token band deferred','Rerun full factorial/dose only if needed; cite chrono + slim','P0'),
 ('S16-C2','s16 docs','Gold-only gain is structure leak','slim_rerun_done_with_caveat','Fixed slim: gold_fill41.0 dose10 40.5 vs gold-only45 (within ~5) and vs A72 35 (+6/+5.5 borderline)','full dose curve + TEMP gold_fill still pending','Cite fixed slim only; do not revive pre-fix ceilings','P0'),
 ('S16-C3','s16 docs','Order/position changes accuracy','not_supported_chrono_only','Chrono reorder null; factorial contrasts noise','factorial packs buggy/token-short','Cite chrono arm only; rerun factorial if needed','P1'),
 ('S16-C4','s16 docs','Distraction gradual fade','slim_rerun_done_full_curve_pending','Fixed dose0->dose10 drop -3.5 CI[-8,1] within noise; full fixed curve (2/5/20+hard) deferred','pre-fix curve invalid; slim endpoints only','Run full fixed dose curve if fade claim needed','P0'),
 ('S16-C5','s16 docs','Scratchpad listing is active ingredient','current_with_caveat_S_only','Fresh S SCRATCH-FREE +5 CI[1,9]; M +3 CI[-1,7]; union +4.5; #43 FREECOTLONG length-matched 34.0 does not recover listing 36.5','abs risk; full abs pool partial','Finish full abs pool if safety claimed','P1'),
 ('S16-C6','s16 docs','TEMP gains explained by more text/CoT','not_supported_length_matched','FREECOTLONG tok_out159.6~TEMP159.9 scores34.0 vs CUR35.0/TEMP36.5 (#43 p3-freecot-long)','all deltas inside noise floor','Cite length-matched null; length alone insufficient','P1'),
 ('S16-C7','s16 docs','Reasoning replicated/confirmed lever','replicated_dev_partial','Off31.0 low38.0 high39.5 (reps40,39) in p4-reasoning.md after #43; high-off CI excludes0','fresh_v2 confirm deferred','Fresh CUR reasoning confirm if budget; keep exploratory until then','P1'),
 ('S16-C8','s16 docs','Agents fail mainly navigation','not_checked','p5-agents.md: no G0-seeded harness; ~480 calls > remaining day; P0 relabel mixed','stage incomplete','Wire/run G0-seeded x2 (~480) or keep not_checked','P2'),
 ('S16-C9','s16 docs','Failure anatomy typed hypotheses','done_with_limits','p6-anatomy: MS+TR 20/29 residuals; 5 hypotheses; no judge labels/hand agreement','descriptive only; fresh residuals not pooled','Hand-label top hypotheses if pursued','P2'),
 ('M1','methodological','Harness bugs change conclusions','current','383 excluded,49 invalid after ledger regen (910 runs); builder bug; label bugs','ongoing','Keep findings-ledger + minimal gates','P1'),
 ('M2','methodological','Replicate noise large','current_with_caveat','Rep diffs 0-3/35 selected pairs','reps not independent samples','Keep operational noise rule','P2'),
 ('M3','methodological','No contamination','current_with_caveat','B1 NEM non-abs0/52','ERN/judge/selection not tested','Scope to NEM no-context','P2'),
 ('M4','methodological','Sets near-natural type mix','current_with_caveat','TVD v1.038 v2.026 union.075','thin cells; threshold crossings','Report reweighted beside raw','P2'),
 ('M5','methodological','Judge reliable','current_with_caveat','V11 48/50 agent rater','human spot-check open','Human/prevalence audit if judge-critical','P1'),
 ('M6','methodological','Fresh sets clean','superseded_wording','Leak overlaps0 but 66 fresh sessions exposed','exposure accumulation','Call fresh_v2 clean-but-exposed; new set for new headlines','P1'),
 ('B1','builder','Pack id padding drops gold bodies','fixed_and_slim_rerun_done','Old packs 30-31 empty invalid; builder fixed c3f84a05; slim fixed controls dose0 44.0/gold_fill41.0/dose10 40.5 scored #41','historical absolute scores stay invalid; full factorial pending','Cite fixed slim cells only','P0'),
 ('B2','builder','Hard fillers extra empties','fixed_builder_rerun_pending','Old hard packs 31 gold-empty +33 filler-empty; builder fixed/rebuilt; slim controls used random fillers only','hard cells still need rerun on fixed packs','Rerun hard cells if hard-vs-random claimed','P0'),
 ('T1','truncation','512-token truncation risk','current_incomplete','A72/A75 93.7/93.4% units>512; gold offset not measured','S4 not run','Chunked retrieval screen before dense claims','P1'),
 ('Q1','query','Historical query fallback','current_with_caveat','DECOMP/MULTI exact0; no-op7/61; D-TIME invalid','early logs missing','Scope negatives to recoverable logs','P2'),
 ('A1','agents','Bucket evidence_not_opened misleading','invalidated_label','Opened-gold failures G0 13/23 G3 13/21','harness classify','Relabel in paper/checks','P1'),
 ('X1','extraction','X2 metrics file stale','invalidated_artifact','extract-metrics n=8 vs notes30 rows real535','resume/chunk artifact','Use notes/attempts; regenerate metrics','P2'),
]

artifacts = [
 ('analysis/repo-report.md','report','current_with_caveat','Pre-S15/S16 exhaustive s14-era report','Add pointer to audit/registry + post-s16 addendum; do not cite s15/s16 from it','P2'),
 ('audit/00-summary.md','audit summary','current','Verdict table + expansion links','Keep as entry point; update after P4 scoring','P1'),
 ('audit/post-s16-addendum.md','audit addendum','current','S16 revision + builder bug strategy','Supersede pre-s16 C2 wording','P0'),
 ('audit/s15-s16-review.md','audit review','current','Prioritized S15/S16 missed bugs + inflation','Use as rerun queue source','P0'),
 ('audit/subagent-prompt-audit.md','audit workflow','current','Why subagents missed bug; prompt gates','Use template for future executors','P1'),
 ('audit/minimal-audit-gates.md','gate checklist','current','G0-G6 gates','Wire into orchestration handoffs','P1'),
 ('audit/recompute/minimal_gates.py','script','current','Runnable G0 pack gate','Run before any pack-based scoring','P0'),
 ('audit/recompute/stress_recompute.py','script','current','Raw recompute for audit numbers','Rerun after builder fix','P1'),
 ('audit/recompute/expand_evidence.py','script','current_with_caveat','Inventory builder based on pre-S16 ledger','Regenerate after findings-ledger regen','P2'),
 ('spec/stages/s14-closeout/findings-ledger.md','ledger/report','current_regenerated','Regenerated 2026-12-17 cleanup: 910 runs (VALID390 LEGACY88 INVALID49 EXCLUDED383); regenerate again before citing totals after new runs','Regenerate before citing totals','P1'),
 ('spec/stages/s14-closeout/findings-ledger.json','ledger data','current_regenerated','910-run snapshot after S15/S16 additions; 0 unreadable manifests','Regenerate from results/lme after stage close','P1'),
 ('spec/stages/s14-closeout/orchestration.md','stage plan','current_with_addendum','S14 subagent graph + new §8.1 gates','Canonical for s14-style future stages','P1'),
 ('spec/stages/s15-confirmation/orchestration.md','stage plan addendum','current','Post-hoc S15 gates/citation rules','Use for S15 rerun','P0'),
 ('spec/stages/s16-presentation/orchestration.md','stage plan addendum','current','Post-hoc S16 gates/citation rules','Use for S16 rerun','P0'),
 ('spec/stages/s15-confirmation/s15-report.md','stage report','partially_invalidated','B1 citable; B3 directional; B2 pre-fix ceiling invalid, fixed slim scored in S16 p2-controls-fixed','Do not cite pre-fix B2; use fixed slim cells','P0'),
 ('spec/stages/s16-presentation/checks/p0-*.md','stage checks','current','Agent relabel/cost/fresh/position descriptive audits','Cite as audits not causal proof','P1'),
 ('spec/stages/s16-presentation/checks/p1-presentation.md','stage check','partially_invalidated','Chrono arm valid null; factorial cells token-short + buggy packs (INVALID banner on master)','Cite chrono only; rerun factorial if needed','P0'),
 ('spec/stages/s16-presentation/checks/p2-dose.md','stage check','invalidated_control_fixed_slim_separate','Pre-fix dose curve invalid; fixed slim scored separately in p2-controls-fixed.md','Cite fixed slim only; full curve pending','P0'),
 ('spec/stages/s16-presentation/checks/p2-controls-fixed.md','stage check','current_slim','Dose0 44.0 vs gold45 gate PASS; gold_fill41.0 dose10 40.5','Cite fixed slim cells only','P0'),
 ('spec/stages/s16-presentation/checks/p3-freecot.md','stage check','current_with_caveat','Brief CoT only; length target missed','Superseded for length question by p3-freecot-long','P1'),
 ('spec/stages/s16-presentation/checks/p3-freecot-long.md','stage check','current','FREECOTLONG 34.0 tok_out159.6~TEMP159.9; vs CUR -1.0 vs TEMP -2.5 (#43)','Cite as length-matched null for C6','P1'),
 ('spec/stages/s16-presentation/checks/p3-abs.md','stage check','fragile','Pooled-11 reuse; SCRATCH unsafe by rule','See p3-abs-wrapup for partial remain12','P1'),
 ('spec/stages/s16-presentation/checks/p3-abs-wrapup.md','stage check','partial','CUR remain12 24/24 correct; TEMP remain partial (429 stop); SCRATCH/FREE remain12 not run (#43)','Finish abs pool before safety claims','P1'),
 ('spec/stages/s16-presentation/checks/p4-remainder.md','stage note','superseded_by_checks','P4 scored partial; P5 not_checked; P6 done; report written','See p4-reasoning/p5-agents/p6-anatomy/s16-report','P1'),
 ('spec/stages/s16-presentation/checks/p4-reasoning.md','stage check','current_partial','Off31.0 low38.0 high39.5 (40,39 after #43); low/high-off CIs exclude0','Fresh confirm pending; keep exploratory','P1'),
 ('audit/master-stress-table.md','stress bundle','current','One-row-per-family synced table after #41/#43 with paired baselines/CIs/costs','Regenerate via sync_master_bundle.py after new runs','P1'),
 ('audit/recompute/sync_master_bundle.py','script','current','Folds #41/#43 into paper/data/numbers.json + recomputes flips/CIs from raw predictions','Rerun after any new scored run','P1'),
 ('spec/stages/s16-presentation/checks/p5-agents.md','stage check','not_checked','No G0-seeded harness; ~480 calls > remaining day','Wire/run G0-seeded x2 or keep not_checked','P2'),
 ('spec/stages/s16-presentation/checks/p6-anatomy.md','stage check','current_with_limits','MS+TR 20/29 residuals; 5 hypotheses; no judge labels/hand agreement','Hand-label top hypotheses if pursued','P2'),
 ('spec/stages/s16-presentation/s16-report.md','stage report','current_proposals','C1-C9 proposals only; FREE brief-CoT; fresh exposed; F2 mixed wording','Review before applying label changes','P1'),
 ('analysis/results_inventory/*','generated inventory','current_regenerated','Regenerated during cleanup (methods=206 sets=118 evaluations=719 evaluations_real=254)','Regenerate with scripts/build_results_inventory.py after new runs','P2'),
 ('analysis/judge_validity/*','judge audit','current_with_caveat','V11 agent 48/50; human spot-check open','Human audit if judge-critical','P1'),
 ('analysis/s13_closeout_diagnosis.md','diagnosis','historical','S13-era 12-point closeout','Historical only; superseded by s14/s15/s16+audit','P3'),
 ('analysis/query_extraction_diagnosis.md','diagnosis','current_with_caveat','D2/E2 bucket mechanism still useful','Scope to s13 D2/E2 + X1/X2 taxonomy','P2'),
 ('analysis/reasoning_and_formatters_diagnosis.md','diagnosis','partially_outdated','Reasoning unverified then; now R3/R4/rep2 verified in s14','Update with P4 scoring','P2'),
 ('docs/audit/paper-core.md','claim ledger','current_s16_numbering','S16 C1-C9 mapping differs from user attached numbering','Always state numbering system','P1'),
]

with open(AUDIT/'registry-insights.csv','w',newline='',encoding='utf-8') as fh:
    wr=csv.writer(fh); wr.writerow(['id','system','item','status','evidence','affected_by','next_action','priority']); wr.writerows(insights)
with open(AUDIT/'registry-artifacts.csv','w',newline='',encoding='utf-8') as fh:
    wr=csv.writer(fh); wr.writerow(['path','type','status','notes','next_action','priority']); wr.writerows(artifacts)

md = f'''# Registry — analyses, results, insights, and cleanup state

Single index over what we have concluded, what is outdated/wrong, what is incomplete, and what to do next. Machine-readable companion files:

- `registry-insights.csv` ({len(insights)} insight/claim rows)
- `registry-artifacts.csv` ({len(artifacts)} artifact rows)

Status vocabulary: `current`, `current_with_caveat`, `superseded`, `invalidated`, `outdated_needs_rerun`, `incomplete_not_run`, `historical_only`, `irreducible_limit` (in CSVs, finer statuses are used).

## Cite these now (with caveats)

| ID | Item | Safe wording |
|---|---|---|
| F1 | S reading bottleneck | Most S CUR failures occur with ALL gold in pack; M is mixed |
| F2 | TEMP vs CUR | **Mixed/side-by-side**: fresh_v1 +1 noise; fresh_v2 +23; pooled secondary |
| F3 | Stronger reader | ERN helps mainly M; historical only (ERN gone) |
| F4 | Extraction cost | X1/X2 read-time lose to TEMP at ~540 extract calls; write-time unproven |
| C4-low/high | Reasoning low/high (NEM) | After #43: off 31.0, low 38.0, high 39.5 (reps 40,39) on union61 A75; official `p4-reasoning.md`; fresh confirm still pending, keep exploratory |
| M1/M2 | Harness/noise | Ledger filtering + ±3/35 operational noise are necessary before citing any number |

## Do not cite until fixed/rerun

| Item | Why | Fix |
|---|---|---|
| S15 B2 / S16 P2 pre-fix absolute scores | Old packs dropped gold bodies (unpadded ids); fixed slim dose0/gold_fill/dose10 scored (#41) | Cite fixed slim only; full curve still needs fixed rerun |
| S16 P1 factorial absolute scores | Same builder bug + ~20% token shortfall | Rerun full factorial on fixed packs if needed; chrono-reorder arm citable as null |
| A59/A61 accuracy, D-TIME accuracy, fake/proxy `real_calls=0` scores | Invalid/excluded by ledger rules | Keep cost only; never rank accuracy |
| Old S12/S13 REASON runs as reasoning evidence | Reasoning tokens not logged/verified | Use only S14 R3/R4 verified runs |

## Outdated / superseded

- F2 headline “refuted on fresh_v2” → official closeout now **mixed**, pooled secondary.
- Row-level TEMP CI → retired; use qid-clustered bootstrap.
- Attached `paper-core.md` C1-C9 numbering → S16 `docs/audit/paper-core.md` renumbers claims; always state numbering system.
- `analysis/results_inventory/*` and findings-ledger totals → regenerated in cleanup (910 runs); regenerate again after new runs before citing totals.
- `analysis/repo-report.md` → pre-S15/S16 exhaustive report; keep for S14 inventory, use this registry + addenda for current state.

## Incomplete — should be analyzed or explicitly closed

| Priority | Gap | Cheapest next step | Est. calls |
|---|---|---|---:|
| P0 | Builder fix + slim gold_fill/dose rerun | Done on master (#40 fix/rebuild, #41 slim scored); full curve/factorial still pending | slim done; full curve extra |
| P1 | Fresh reasoning confirmation | Dev P4 done incl. high rep2 (#43); fresh_v2 CUR reasoning still pending | fresh extra |
| P1 | Full 23-qid abs pool | Wrap-up partial: CUR remain12 clean, TEMP remain stopped (429); SCRATCH/FREE remain12 not run | set-dependent |
| P1 | Length-matched FREE-COT | Done (#43): FREECOTLONG 34.0 @159.6 tok_out ≈ TEMP length, does not recover listing gain | done |
| P1 | Human judge spot-check | Complete Dmitry sheet / prevalence sample | 0 LLM if human |
| P2 | S4 chunked dense/reranker screen | Retrieval-only recall first | 0 retrieval; reader only if gain |
| P2 | P5 forced-open agent + P6 anatomy | Score existing plans or mark not checked | ~54 + judge-label calls |

## Proposed cleanup structure (do not rewrite history)

```text
registry-insights.csv      # claims/findings with status + next action (this file's data)
registry-artifacts.csv     # every major analysis artifact with status
registry.md                # human index: cite / caveat / do-not-cite / rerun queue
00-summary.md              # audit verdicts (entry point)
post-s16-addendum.md       # S16 revision log
s15-s16-review.md          # prioritized missed-bug review
minimal-audit-gates.md     # G0-G6 gates
evidence-inventory.md      # generated objective inventory (regenerate, don't hand-edit)
recompute/                 # scripts + outputs; regenerate CSV/JSON from raw runs
```

Rules:

1. **Never edit frozen stage reports to fix status.** Add registry/addendum rows pointing to superseding artifacts.
2. **Generated inventories are regenerated, not hand-patched.** Findings ledger → results inventory → repo-report addendum.
3. **Claim IDs are stable by system.** Prefix conflicts: `F*` (S14), `C*` (user paper-core), `S16-C*` (S16 docs).
4. **Every cited number needs:** run id, pack/prompt/reasoning, judge rule/mode, set status, validity class.
5. **Invalidated items stay visible** with `do-not-cite` status; do not delete history.

## Irreducible constraints (not cleanup tasks)

- ERN free route gone; ERN claims are historical.
- Small n (35/61), thin `_abs`/preference/assistant cells, replicate non-independence.
- LLM judge without completed human spot-check.
- LongMemEval synthetic construct; session-level gold ≠ usable evidence.
- Free-model route drift and daily quota.

## Immediate cleanup queue

1. Builder fix + slim rerun landed on master (`c3f84a05` fix/rebuild, `#41` slim scored); full dose/factorial rerun only if needed (P0).
2. P4 reasoning scored incl. high rep2 (`p4-reasoning.md`, #43); fresh confirmation only if budget allows (P1).
3. Finish abs pool if safety claims needed (P1). Length-matched FREE-COT done (#43, null for length rival).
4. Findings ledger + results inventory regenerated in cleanup; regenerate again after S16 closes (P2). Repo-report addendum added (`analysis/repo-report-addendum.md`).
5. Human judge spot-check if judge validity becomes load-bearing (P1/P2).
'''
(AUDIT/'registry.md').write_text(md, encoding='utf-8')
print('registry written', len(insights), len(artifacts))
