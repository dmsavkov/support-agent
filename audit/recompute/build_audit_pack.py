from __future__ import annotations
import csv, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AUDIT = ROOT / 'audit'
DATA = json.loads((AUDIT / 'recompute/outputs/stress_results.json').read_text(encoding='utf-8'))

def w(rel, text):
    p = AUDIT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text.strip() + '\n', encoding='utf-8')

def pct(x):
    return 'not found' if x is None else f'{x:.1%}'

# Pull a few recomputed anchors.
c1 = DATA['C1_wrong_decomposition']
c2 = DATA['C2_gold']
c3 = DATA['C3_TEMP']
c4 = DATA['C4_overlap_TEMPR4']
c5 = DATA['C5_ERN_NEM']

verdicts = [
 ('C1','Reading, not finding / packing headroom','holds, strengthened by s15','holds-with-caveat; weakened for M','Medium','S failures mostly have ALL gold; M failures often PARTIAL/ABSENT. Gold_fill is imperfect and NEM-only.','claims/C1.md'),
 ('C2','Gold-only oracle overstates headroom','supported','supported, narrow','Medium-high','77%/82% gain in MS+TR; random fillers remove it, but filler control is not token/position matched.','claims/C2.md'),
 ('C3','Scratchpad/TEMP gives small consistent gain','mixed -> small but consistent','holds-with-caveat','Medium-low','Pooled CI excludes 0; every cell is within noise; length/forking/abstention confounds remain.','claims/C3.md'),
 ('C4','Reasoning tokens help and overlap scratchpad','supported, NEM-only','holds-with-caveat','Medium-low','Reasoning verified in s14 R4; gains diagnostic; TEMP+R4 adds little; old REASON runs unverifiable.','claims/C4.md'),
 ('C5','Stronger reader helps less than expected','weakened','holds','Medium','ERN helps mainly M; S/gold-only gaps are noise; ERN no longer runnable.','claims/C5.md'),
 ('C6','Write-time extraction does not pay back','supported (accuracy unproven)','weakened / mis-scoped','Medium','X1/X2 are read-time extraction on dev_x30. Write-time accuracy remains invalid/untested.','claims/C6.md'),
 ('C7','Agents fail at navigation, not reading','weak, exploratory','unsupported as stated','Low','Recomputed logs: most agent failures opened gold but still failed. Bucket label is misleading.','claims/C7.md'),
 ('C8','Query rewriting does not move recall','supported negative','holds-with-caveat','Medium','Tested s14 variants did not produce reader-verified gains; Q2/Q6/Q8 not run; old logs have gaps.','claims/C8.md'),
 ('C9','Accuracy loss on long histories','not shown','correct to not claim','High','No clean S-vs-M degradation curve at fixed pack/reader/prompt.','claims/C9.md'),
 ('M','Methodological validity','supported','holds-with-caveat','Medium','Harness/noise/contamination largely survive; judge/V11 and label validity need caveats.','claims/M-validity.md'),
]

w('00-summary.md', f'''# Paper-core stress test — summary

Conclusion first: the paper thesis is **directionally supported but over-broad**. The strongest surviving claims are C2 (gold-only inflation) and the narrow part of C1 on S. C3/C4 survive only pooled/diagnostic. C6 is mis-scoped. C7 as stated is contradicted by recomputed agent logs.

No LLM calls were made. No held-out 110 was read. Numbers below were recomputed from raw runs; see `recompute/outputs/stress_results.json` and `recompute/stress_recompute.py`.

## Verdict table

| Claim | Stated | Audited | Confidence | Reason | File |
|---|---|---|---|---|---|
''' + '\n'.join(f"| {a} {b} | {c} | **{d}** | {e} | {f} | [{g}]({g}) |" for a,b,c,d,e,f,g in verdicts) + r'''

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
''')

w('plan.md', r'''# Audit plan

## Goal

Validate or falsify `paper-core.md` claims C1-C9 and methodological claims against raw repository evidence. Be hostile: try to break each claim. Add rival explanations beyond the supplied audit lenses.

## Constraints honoured

- 0 LLM/API calls for this audit.
- No held-out 110 questions, answers, or runs read.
- Writes only inside `audit/`.
- Existing reports/results/code not edited.
- Unreproducible numbers are marked `not found`, not estimated.

## Lenses used

Supplied lenses: provenance; run validity; statistics; confounds; alternative explanation; construct validity.

Added lenses:

- **Label validity:** bucket names, check titles, and metric files can be wrong (`evidence_not_opened`, Q3 mislabel, X2 stale metrics).
- **Baseline mixing:** A72 vs A75 method baselines change surviving-gain arithmetic.
- **Factorial confounds:** pack size, token budget, gold position, filler hardness, and prompt/output length must be separated.
- **Replicate non-independence:** reps share questions/packs/seeds; they estimate reader stochasticity, not new-sample generalization.
- **Cost-scope ambiguity:** extract-only vs extract+compose, usable vs attempts vs 429, per-run vs per-arm totals.
- **Provenance drift:** served model, free-route availability, pack sha, prompt version, judge rule/mode, data sha.

## Order

1. Provenance/recompute core numbers.
2. C1/C3/C4, then C2/C5/M, then C6-C9.
3. Lenses, assumptions, alternatives, ideas, proposed experiments.
4. Summary last.
''')

claims = {
'C1.md': ('''# C1 — Reading, not finding / packing headroom

## Claim as stated
**Reading, not finding, limits accuracy — holds, strengthened by s15.** Bigger packs raise gold coverage 47→52→58/61 but accuracy stays flat; gold_fill CUR 31.5/61 vs A72 method 35/61; retrieval on S saturated.

## Audited label
**holds-with-caveat; weakened for M.** Confidence: medium.

## Evidence for

Recomputed wrong-answer decomposition on fresh_v2 CUR r1:

| Reader/pack | Wrong | Wrong ALL-gold | ALL share |
|---|---:|---:|---:|
| NEM S A72 | 14 | 10 | 71% |
| ERN S A72 | 12 | 7 | 58% |
| NEM M A72 | 20 | 10 | 50% |
| ERN M A72 | 15 | 5 | 33% |
| NEM M A75 | 20 | 11 | 55% |
| ERN M A75 | 14 | 6 | 43% |

Older A72 pool120: wrong 49, ALL-gold 32 (65%). Older A72 val40: wrong 9, ALL-gold 7 (78%).

P1 from checks: method ALL 47/PARTIAL 8/ABSENT 6, accuracy 37; pack2x ALL 52, accuracy 38; pack4x ALL 58, accuracy 37.

Gold_fill CUR vs A72 method: rep1 -3 (9W/12L), rep2 -4 (7W/11L); mean 31.5 vs 35.

## Evidence against / gaps

- **M is not saturated in final packs.** Fresh_v2 M CUR wrong answers are often PARTIAL/ABSENT. Older A72 M union61 wrong: ALL 8, PARTIAL 8, ABSENT 9.
- **Baseline mixing.** Gold-only +13 is vs A75 method (32). Gold_fill surviving fraction is computed vs A72 method (35). Do not mix baselines without stating pack k.
- **Gold_fill controls are imperfect.** Mean input tokens: A72 method 14,489; gold_fill 11,858; gold-only 9,301; A75 method 28,520. Session count matched, tokens not matched. Gold positions shuffled. Pack summary: ALL 54, PARTIAL 5, ABSENT 2; one non-_abs row has 6 gold sessions but target k=5.
- **S4 not run.** Dense truncation audit flags A72/A75/A74/A82. Gold position inside truncated units not measured. Saturation claims remain gated.
- **ERN oracle-at-k M +7/+8 remains.** P1 suggests position/set effect, not proof that retrieval never helps.

## Rival explanation

M bottleneck is **evidence presentation**: included sessions, token budget, order, and salience—not recall alone and not reader capacity alone.

## Assumptions used

See `assumptions.md`: session-level gold coverage; pack/order equivalence; token-budget equivalence.

## What would flip the verdict; cheapest test

Token-matched and position-controlled gold_fill. If it beats A72 beyond noise, C1 weakens further. Retrieval-only S4 chunk recall is 0 LLM calls; reader run only if recall gains.

## Suggested paper wording

On S, most CUR failures occur despite all gold sessions being in the pack. On M, missing or partial gold still accounts for roughly half of CUR failures. Ranked pack expansion and random-filler perfect retrieval did not improve NEM CUR on union61, so usable evidence presentation—not recall alone—appears limiting.
'''),
'C2.md': ('''# C2 — Gold-only oracle overstates headroom

## Claim as stated
**Supported (methodological).** Gold-only gave NEM +13 and ERN +11; 77%/82% in multi-session+temporal; with random fillers the gain disappears.

## Audited label
**Supported, narrow.** Confidence: medium-high.

## Evidence for

Recomputed paired flips:

- NEM gold-only vs A75 method: **+13**, 13W/0L. Temporal +7, multi-session +3, knowledge-update +3. MS+TR share **10/13 = 77%**.
- ERN gold-only vs A75 method: **+11**, 12W/1L. Multi-session +5 net, temporal +4. MS+TR share **9/11 = 82%**.
- NEM gold_fill CUR vs A72 method: rep1 -3, rep2 -4.
- NEM gold_fill CUR vs gold-only: rep1 -13, rep2 -14.

## Evidence against / gaps

- Random fillers are easy negatives; ranked hard distractors may differ.
- Token budget not matched; gold position shuffled.
- `_abs` rows and the 6-gold-session row make the pack imperfect.
- NEM-only gold_fill; ERN oracle-at-k M effect not retested.
- MS/TR concentration can be genuine headroom plus leak, not leak alone.

## Rival explanation

Fillers hurt MS/TR by adding counting/ordering noise, while gold-only also removes that noise. The control shows inflation but does not apportion leak vs real retrieval gain by type.

## Assumptions used

Random fillers approximate non-gold pack noise; position shuffling is neutral. Both are questionable; see `assumptions.md`.

## What would flip the verdict; cheapest test

A token-matched, relevance-positioned filler control retaining most of the gold-only gain. Factorial: gold first/shuffled/last × random/ranked fillers.

## Suggested paper wording

Gold-only packs substantially overstate usable retrieval headroom on union61. Most of the gain is concentrated in multi-session and temporal questions and disappears under a random-filler control, although that control is not token- or position-matched.
'''),
'C3.md': ('''# C3 — Scratchpad/TEMP gain

## Claim as stated
**Mixed → small but consistent.** Fresh_v2 per-condition NEM +3/+4/+4, ERN +6/+4/+2; fresh_v1 +1; pooled +24 CI [+14,+35]; ablation suggests listing step is active.

## Audited label
**holds-with-caveat.** Confidence: medium-low.

## Evidence for

Recomputed r1 paired cells and qid-clustered bootstrap exactly match checks:

| Cell | CUR→TEMP | W/L | Net |
|---|---:|---:|---:|
| fv1 NEM | 30→31/40 | 3/2 | +1 |
| fv2 NEM S72 | 21→24/35 | 4/1 | +3 |
| fv2 NEM M72 | 15→19/35 | 5/1 | +4 |
| fv2 NEM M75 | 15→19/35 | 5/1 | +4 |
| fv2 ERN S72 | 23→29/35 | 8/2 | +6 |
| fv2 ERN M72 | 20→24/35 | 5/1 | +4 |
| fv2 ERN M75 | 21→23/35 | 3/1 | +2 |

Bootstrap: fresh_v1 +1 [-3,+5]; fresh_v2 +23 [+13,+33]; pooled +24 [+14,+35].

B3 ablation (union61 M A72 NEM, means): CUR 35.0; TEMP 36.5; SCRATCH 37.0; WORDS 33.5. Temporal means per 16: CUR 4.0; TEMP 6.5; SCRATCH 7.0; WORDS 3.5.

## Evidence against / gaps

- **Every cell is within noise.** Claim rests on pooled CI and pooling choices.
- **Output length.** TEMP mean output tokens 147-177 vs CUR 23-33 in fresh_v2 cells. All recomputed TEMP wins and losses are longer-output than CUR.
- **Judge sees parsed answer only** in `scripts/s14_replay.py`, so scratchpad text itself is not judged. But TEMP answers are often more specific; flip samples include genuine fact corrections and judge-sensitive specificity wins.
- **Abstention.** Fresh_v2 has 5 `_abs`. ERN TEMP over-answers more in S/M72/M75 cells by 1 row each; n too small. Safety unproven.
- **Forking paths.** Ledger has 97 distinct archs with real calls on dev sets. TEMP was selected after extensive dev testing. Fresh_v2 helps, but pooled/post-hoc choices still add researcher degrees of freedom.
- **Mechanism not isolated.** TEMP bundles listing, date/order wording, softer abstention, and longer generation. B3 is dev/NEM/noise.

## Rival explanations

Listing forces evidence scan; temporal wording fixes order; softer abstention converts over-abstentions; longer generation searches more; judge credits specific answers. Current data cannot separate these.

## Assumptions used

Pooled qid bootstrap is the confirmation unit; fresh_v1 can be pooled despite contamination; temp effect transfers across readers/packs.

## What would flip the verdict; cheapest test

A new clean set with pooled CI including 0, or sharp _abs degradation under TEMP. Cheapest mechanism test already partly done in B3; needs fresh-set SCRATCH-only vs TEMP-full.

## Suggested paper wording

TEMP gives a small pooled gain over CUR on fresh_v2, with every individual cell within replicate noise. The gain is concentrated in temporal/multi-session rows. A dev ablation suggests listing records may be the active ingredient on temporal questions, but mechanism and abstention safety remain unproven.
'''),
'C4.md': ('''# C4 — Reasoning tokens help and overlap scratchpad

## Claim as stated
**Supported, NEM-only.** NEM union61 A75 off 32, low 37, high 40; reasoning tokens confirmed; TEMP+reasoning-low adds nothing over TEMP.

## Audited label
**holds-with-caveat.** Confidence: medium-low.

## Evidence for

Reasoning verification from `calls.jsonl` (recomputed):

- S14 R4-low A72/A75: all read calls `reasoning_requested=on`, all predictions nonzero reasoning tokens.
- S14 R4-high A75: all 61 predictions nonzero reasoning tokens.
- S14 TEMP+R4 fresh_v2 packs: all predictions nonzero reasoning tokens; `reasoning_body_dropped=0` in read calls.
- R3: NEM on 127 tokens; ERN on 33 and re-probe 56; off 0.

Overlap on union61 A75 vs CUR:

- TEMP gains: 6 qids. R4-low gains: 7 qids. Intersection: 5 qids. Jaccard 0.625.
- Shared losses include `06878be2` and `gpt4_2d58bcd6`.

TEMP+R4 vs TEMP fresh_v2: S +1 (4W/3L), M72 +3, M75 +3. All around noise.

## Evidence against / gaps

- **Old S12/S13 REASON runs are unverifiable.** Their calls lack reasoning-token fields; sums are 0/not recorded. Do not cite them as applied reasoning.
- **R4-high harness waste.** 72 read calls for 61 predictions; 11 failed length attempts, 10 repeats on `0a995998`. Final predictions are content-sourced, but cost/attempts are dirty.
- **ERN R4 not run.** ERN can produce reasoning tokens, but no ERN accuracy ablation.
- **Overlap is not mechanism.** TEMP and reasoning both increase generated tokens/search. Shared wins may be easier questions.
- Main off/low/high signal is on selected union61, not fresh_v2 CUR reasoning.

## Rival explanation

Both TEMP listing and reasoning-on increase effective search over records and output length. Overlap may be a length/search effect rather than identical reasoning mechanism.

## Assumptions used

`reasoning_tokens > 0` means useful thinking occurred; prediction `correct` isolates reader effect; TEMP+R4 cells match TEMP-only cells.

## What would flip the verdict; cheapest test

Reasoning gain vanishing when tokens verified, or TEMP+R4 significantly beating TEMP on a clean set. ERN R4 cannot be run now if route remains unavailable.

## Suggested paper wording

For NEM on union61 A75, verified reasoning increases accuracy from 32 to 37 (low) and 40 (high), with low-to-high within noise. TEMP+R4 adds little over TEMP on fresh_v2, consistent with partial overlap, but the shared mechanism is not identified.
'''),
'C5.md': ('''# C5 — Stronger reader helps less than expected

## Claim as stated
**Weakened.** Gold-only ERN 48 vs NEM 45; fresh_v2 CUR shows ERN lead mainly on M.

## Audited label
**holds.** Confidence: medium.

## Evidence for

Recomputed fresh_v2 CUR r1 paired ERN-NEM:

| Pack | NEM | ERN | W/L | Net | Concentration |
|---|---:|---:|---:|---:|---|
| S A72 | 21 | 23 | 4/2 | +2 | diffuse tiny; KU -1 |
| M A72 | 15 | 20 | 5/0 | +5 | TR +3, SSU +2 only |
| M A75 | 15 | 21 | 7/1 | +6 | MS +3, SSU +2, TR +1 net |

Gold-only: ERN 48 vs NEM 45 = +3, within ≤5/61 noise.

## Evidence against / gaps

- ERN route removed; historical numbers cannot be extended.
- Free-route drift: ERN served-model checks exist in s14, but old ERN numbers are historical.
- “Less than expected” needs an expected gap; otherwise subjective.
- Per-type cells are thin; M lead is concentrated in few questions/types.

## Rival explanation

ERN may simply be better on M packs because packs are longer/noisier, not because stronger reading removes most failures generally.

## Assumptions used

Same packs/prompts/judge across readers; served model matches requested model.

## What would flip the verdict; cheapest test

A larger representative set showing a large ERN gap. Not runnable while ERN free route is unavailable.

## Suggested paper wording

ERN was better than NEM mainly on M method packs, by a few questions and concentrated in a few types. On S and on gold-only packs, the advantage was within noise.
'''),
'C6.md': ('''# C6 — Write-time extraction does not pay back

## Claim as stated
**Supported (accuracy part unproven).** X1 19/30, X2 20/30 vs TEMP 23/30 at about 540 extract calls each.

## Audited label
**weakened / mis-scoped.** Confidence: medium for X1/X2; low for write-time generalization.

## Evidence for narrow claim

Recomputed:

- X1 extract: n=30, sessions=300, facts=154, gold packed 43, covered 39, recall 0.907, real_calls=533 in `extract-metrics.json`.
- X2 notes: 30 rows, facts=156, packed gold 43, covered 40, real_calls sum from `notes.jsonl` = 535.
- Attempts ledgers corrected: X1 usable 541, X2 usable 535. Do not use doubled first-pass sums.
- Compose vs method TEMP ref 23/30: X1 19/30 net -4; X2 20/30 net -3.
- Loss taxonomy: dropped operand and wrong compose dominate.

A59/A61 invalidity:

- A59-pre real debug8 metrics: n=8, printed accuracy 0.625, real_calls 84, writer_calls 74, parse_ok 48, parse_fail 26, truncated 17, items 5065.
- A61-pre real debug8 metrics: n=8, printed accuracy 0.625, real_calls 64, writer_calls 48, parse_ok 43, parse_fail 5, truncated 0, items 856.
- Findings ledger marks A59/A61 accuracy invalid and withholds it; cost remains.
- Fake perfect runs: A59-pre/A61-pre/A74 debug8 metrics show 8/8 with real_calls=0 and mode=fake. Excluded.

## Evidence against / gaps

- **Mis-scope.** X1/X2 are read-time, question-conditioned extraction. They do not test write-time memory accuracy.
- **X2 artifact bug.** Final folder `extract-metrics.json` says n=8, sessions=80, real_calls=140. `notes.jsonl` proves complete 30-row extraction. Use notes/attempts, not that metrics file alone.
- **W1 not run.** ERN-as-writer test absent.
- **X3-X7 not run.** Type schema, topic extraction, batching, fixed E2, latest-value marking remain untested.
- Extraction recall definition is lower-bound quote containment; paraphrases count as misses.

## Rival explanation

Extraction may fail because per-session recall/passage splitting loses operands, or compose/judge fails on notes. X1/X2 loss taxonomy shows both, not a single cause.

## Assumptions used

Dev_x30 TEMP reference matches pack/prompt/judge; extract calls counted consistently; recall metric approximates usable evidence.

## What would flip the verdict; cheapest test

Extraction beating TEMP at comparable total cost on a clean set. For write-time, first W1 debug8 with zero parse/truncation, then larger valid run.

## Suggested paper wording

Two ERN read-time extraction variants on dev_x30 recovered most packed gold turns but still scored below TEMP on notes, at roughly 535-541 extract calls each before composition. Write-time memory accuracy remains invalid or untested; no cost-benefit claim beyond these variants is supported.
'''),
'C7.md': ('''# C7 — Agentic retrieval fails at navigation, not reading

## Claim as stated
**Weak, exploratory.** G0 7/30, G3 9/30; main failure `evidence_not_opened`; G3 extra tools barely used.

## Audited label
**unsupported as stated.** Confidence: low for the stated causal split; medium that agents score low in this harness.

## Evidence for low agent score

- G0 full30: 7/30 correct.
- G3 full30 combined (head24 + tail6): 9/30 correct.
- G3 extra tools are rare: head24 later_mentions 2, search 2; tail search 1, later_mentions 0 in recompute.

## Evidence against the stated failure split

Recomputed from `agent.jsonl` steps, mapping opened `sNNN` ids through pack remapped ids:

G0 full30 failures (23):

- no gold opened, no gold cited: 10
- opened gold and cited gold, still wrong: 10
- opened gold, did not cite gold: 3

G3 full30 failures (21):

- no gold opened, no gold cited: 8
- opened gold and cited gold, still wrong: 9
- opened gold, did not cite gold: 4

Combined failures: 18 never opened gold; 26 opened gold but still wrong. The recorded bucket `evidence_not_opened` therefore mislabels many opened-gold failures.

## Gaps

- n=30 subset, NEM-only, one harness.
- G3 head hung and was killed; tail was recovered separately.
- Step cap and answer-gate waivers affect behavior.
- G1/G2 not run.

## Rival explanation

Agents fail at both navigation and post-open reading/composition. The bucket taxonomy collapses these into one misleading label.

## Assumptions used

Pack `reader_context_ids_remapped` correctly maps agent `sNNN` ids to original evidence sessions. This mapping is verified by correct rows citing gold.

## What would flip the verdict; cheapest test

An agent that reliably opens gold and still scores low would support reading failure; an agent that opens gold and matches pack reader would support navigation as prior bottleneck. Forced-open-gold test is cheap (~54 calls) but not run here.

## Suggested paper wording

In this NEM agent harness, scores were low and failures were mixed: some agents never opened gold evidence, while many opened and cited gold but still answered wrong. Tool-use failure and post-open reading failure both occur; the recorded `evidence_not_opened` bucket does not separate them reliably.
'''),
'C8.md': ('''# C8 — Query rewriting does not move recall

## Claim as stated
**Supported negative.** Q1/Q3/Q4/Q5/Q7 recall flat; Q3 reader ERN net 0, NEM +2; DECOMP/MULTI fell back 0%.

## Audited label
**holds-with-caveat.** Confidence: medium.

## Evidence for

S14 screens on union61:

- Q3 A75-M: ALL 47→50, ANY 55→57; reader ERN 37/61 net 0 vs CUR, NEM 34/61 vs 32 baseline +2.
- Q1: ALL down on A72-M and A75-M in screens.
- Q4/Q5: flat retrieval screens; no reader run.
- Q7: flat screen; window parser fires rarely in check.

Fallback recomputation/checks:

- DECOMP exact fallback 0% in recoverable logs; no-op plan 7/61 on M union61 runs.
- MULTI exact fallback 0% in recoverable logs.
- HYDE exact 0% where `hyde_texts` recoverable; some early logs lack the field.
- REWRITE/STEPBACK are upper-bound/undetermined.
- D-TIME is undetermined and invalid by forced window.

## Evidence against / gaps

- Q2, Q6, Q8 not run in s14.
- “0% fallback” does not mean useful execution; no-op DECOMP plans equal raw retrieval for 7/61.
- A30 has an early placeholder-like query run; use the real scored run `20261122_022725`, not `20261122_020521`.
- Retrieval recall gains need not convert to accuracy; Q3 is the example.
- C1 circularity risk: “if retrieval already finds gold, queries cannot help” assumes the contested saturation premise.

## Rival explanation

Queries may not help because the pack reader is bottleneck, because generated queries are poor, because fusion dilutes signal, or because screens measure session recall not usable evidence turns. Current data cannot separate these for unrun Q2/Q6/Q8.

## Assumptions used

Session-level ALL/ANY recall is the right screen; fallback definition matches harness behavior; Q0+3 control separates depth from query effect.

## What would flip the verdict; cheapest test

A query method with logged plans, low fallback, recall gain over Q0+3, and reader accuracy gain beyond noise.

## Suggested paper wording

The tested s14 query variants did not produce a reader-verified gain on union61. Historical DECOMP/MULTI parse fallback was 0% in recoverable logs, but no-op plans and missing early logs limit stronger negative claims.
'''),
'C9.md': ('''# C9 — Accuracy loss on long histories

## Claim as stated
**Not shown.** No clean degradation curve was measured.

## Audited label
**correct to not claim.** Confidence: high.

## Evidence

S and M runs differ by set, pack, reader, and selection status. S14 measured S and M scores, recall curves, noise curves, and pack sizes, but did not run a controlled degradation curve holding question, prompt, reader, judge, and pack budget fixed while varying only history length.

## Gaps

History length is confounded with pack size (A72 vs A75), question setting, and missing/partial gold rates. Longer packs also change position and token load.

## Rival explanation

Any S-M gap could reflect retrieval difficulty, pack truncation, reader context load, set composition, or model route differences.

## What would flip the verdict; cheapest test

Same questions/readers/prompts with only haystack length varied and measured accuracy vs length. No such run is in the ledger for this claim.

## Suggested paper wording

Do not claim a long-history degradation effect from these runs; S/M differences are confounded by set, pack, and reader.
'''),
'M-validity.md': ('''# Methodological claims

## Claim as stated

Harness bugs change conclusions; replicate noise is large; no contamination; sets near-natural; judge reliable; fresh sets clean.

## Audited label

**holds-with-caveat.** Confidence: medium.

## Evidence

- Ledger totals: 798 runs; VALID 321; LEGACY_REAL 88; INVALID_ACCURACY 49; EXCLUDED_NO_REAL_CALLS 340. Numbered rows 406; scored accuracy table 396; non-success numbered 10.
- Invalid accuracy: D-TIME 28 runs + A59/A61 family 21 runs in findings ledger.
- Replicate recompute selected pairs: score diffs -3..+3 on n=35, flips 1-3. Operational noise rule ≤3/35 or ≤5/61 is justified as a guardrail, not a universal variance law.
- B1 no-context NEM: non-_abs 0/52 correct; _abs 9/9 correct abstentions. Strong evidence against answer memorization for NEM on union61.
- TVD recomputed by streaming natural S types: fresh_v1 0.038; fresh_v2 0.026; union61 0.075.
- Judge V11 recomputed: 48/50 agree. Disagreements V11-001 and V11-007, both judge incorrect / rater correct. Kappa reported 0.92 in check.

## Gaps

- Contamination test is NEM-only and union61-only. It does not test ERN memorization, judge leakage, prompt leakage, or selection leakage.
- Judge rater is a blind subagent, not a human. Dmitry 10-item spot-check remains open. V11 sample is stratified by judge verdict, not prevalence-natural.
- Reweighting flips no winner, but three noise-threshold crossings remain: ERN TEMP-CUR M72/M75 and gold_fill-A72.
- Fresh_v2 leak-guard overlaps are 0 in selection JSON, but F2 pooled headline includes contaminated fresh_v1. Label pooled results accordingly.
- Label validity failures also belong in methodological threats: agent bucket mislabels, Q3 mislabel in one check, X2 stale metrics file, gold_fill pack imperfections.

## Rival explanation

Validity infrastructure is strong for exclusion/judge-rule tagging, weaker for causal labels derived from buckets and check titles.

## What would flip the verdict; cheapest test

Human judge spot-check and prevalence-weighted judge sample; relabel agent buckets from steps; fix X2/Q3 artifacts. No LLM calls needed for label fixes.

## Suggested paper wording

The ledger excludes fake/invalid runs and tags judge rules, but several derived labels and check artifacts are unreliable. Contamination is ruled out only for NEM no-context answers on union61; judge agreement is good on a small blind-agent sample but not human-verified.
'''),
}

for rel, txt in claims.items():
    w(f'claims/{rel}', txt)

w('lenses/run-validity.md', r'''# Lens: run validity and provenance

## Findings

- Findings ledger is the best provenance source: 798 manifests, validity classes, judge-rule tags, set-status tags.
- Scored accuracy table definition in `scripts/s14_build_ledger.py` is `VALID|LEGACY_REAL`, `n` and `correct` present, `status in (None,'success')`. That yields 396 rows. Do not use `status=='success'` only; many LEGACY_REAL rows have `status=None`.
- Non-success numbered rows are 10, not 91. A first-pass scan that treated `status=None` as failure overcounted; corrected here.
- Reasoning verification is strong only for s14 runs with V4 logging. Older S12/S13 REASON `calls.jsonl` files lack reasoning-token fields and cannot verify applied reasoning.
- R4-high has 11 failed length attempts (`text_source=reasoning_fallback`, `ok=false`) before final content predictions. Accuracy usable; cost/attempts dirty.
- X2 `extract-metrics.json` is stale/partial; `notes.jsonl` is complete.
- A47 raw metrics vs ledger snapshot differ in denominator/status; A47 runs are validation_failed and excluded from scored table, but they illustrate why denominator/status must be checked.

## Impact

Run validity is good enough for s14 scored claims when filtered by ledger rules, but historical labels and a few artifacts cannot be trusted at face value.
''')

w('lenses/confounds.md', r'''# Lens: confounds

## Major confounds

| Confound | Where it bites | Evidence |
|---|---|---|
| Pack baseline mixing | C1/C2 | Gold-only +13 vs A75 method; gold_fill -3.5 vs A72 method. Different k/token budgets. |
| Token budget | C1/C2/P1/S3 | Gold_fill mean input tokens 11,858 vs A72 method 14,489 vs gold-only 9,301 vs A75 method 28,520. |
| Gold position | C1/C2/S2 | Method packs relevance-order gold early; gold_fill shuffles; oracle-at-k puts gold first. |
| Filler hardness | C2/S3/distractor | Random fillers are easy negatives; ranked distractors may hurt differently. Distractor test underpowered/incomplete. |
| Output length | C3/C4 | TEMP output tokens ~150-177 vs CUR ~23-33. Judge sees parsed answer only, but TEMP answers are more specific. |
| Type mix / thin cells | C1-C5 | TVD small overall, but preference/assistant cells often n<5; _abs n=5 on fresh_v2. |
| Model route drift | C5/M | ERN free route removed 2026-12-10; historical ERN cannot be extended. NEM served-model must be checked per run. |
| Set selection | C3/C5 | TEMP selected on dev; fresh_v1 contaminated; union61/hard30/val40/pool120 are diagnostic, not clean. |

## Implication

Several claims need factorial controls, not more narrative. The cheapest decisive controls are token-matched/position-controlled gold_fill and a forced-open-gold agent test.
''')

w('lenses/statistical-validity.md', r'''# Lens: statistics, noise, and forking paths

## Findings

- Paired flips are the right unit for most arm comparisons; pooled TEMP CI must cluster by qid because reader×pack rows share questions.
- Recomputed pooled TEMP: fresh_v2 +23 CI [+13,+33]; v1+v2 +24 CI [+14,+35]. Matches checks.
- Per-cell TEMP effects are all within replicate noise. Significance is pooled-only.
- Replicates share questions and often packs/seeds. They measure reader stochasticity, not independent sampling. Gold_fill reps share the same pack seed.
- Forking paths: ledger search found 97 distinct archs with real calls on dev sets. S14 methods inventory has 54 entries. TEMP selection history plus pooled/subgroup choices require caution.
- Noise rule ≤3/35 or ≤5/61 is operational. Planned `floor(n)=0.082n` gives floor(35)=2.87, so net ≥3 is just above that floor; the operational ±3 rule treats +3 as noise. State which rule is used.

## Implication

Report per-cell, pooled, and replicate results together. Do not upgrade a pooled result into per-condition claims.
''')

w('lenses/judge-and-labels.md', r'''# Lens: judge behaviour and label validity

## Judge

- S14 scoring applies `_abs`-only rule before Ultra judge; judge prompt receives parsed answer only (`scripts/s14_replay.py`).
- Old vs `_abs`-only matters materially: A72 hard30 16/30 old vs 11/30 rescored in per-type report.
- V11 recomputed 48/50 agree. Both disagreements: judge incorrect, rater correct. Rater is blind subagent; human spot-check open.
- TEMP flips include genuine fact corrections and specificity wins. Length alone is not a sufficient rival explanation, but answer specificity can affect judge credit.

## Labels that failed recompute

- Agent bucket `evidence_not_opened`: many rows opened and cited gold but still wrong.
- Q3 title in one NEM check says query rewrite/token-drop; pack and arm card show entity sweep.
- X2 `extract-metrics.json`: n=8 partial/stale; `notes.jsonl` complete.
- Gold_fill pack: not all gold for `_abs` rows; one non-_abs row cannot fit 6 gold sessions in k=5.
- R5 status contradiction: methods says run; audits/fix_plan say pending; no complete artifact found.

## Implication

Do not inherit labels from checks without recomputing from steps/packs/raw logs.
''')

w('lenses/construct-validity.md', r'''# Lens: construct validity

## Measures vs meanings

| Measure | What paper needs it to mean | What it actually measures | Risk |
|---|---|---|---|
| Gold session in pack | Evidence available to reader | Session id present in pack | Evidence turn may be buried, long, or hard to use |
| ALL-gold pack | Reader had fair chance | All evidence sessions included | Position/order/token salience ignored |
| Gold-only gain | Retrieval headroom | Effect of removing distractors and shortening pack | Structure leak + attention simplification |
| Gold_fill | Perfect retrieval ceiling | Gold + random fillers at A72 session count | Token/position/filler-hardness mismatch |
| Extraction recall | Needed facts survived | Quote containment in packed sessions | Paraphrase misses; compose can still fail |
| Correct | True answer quality | Judge label after `_abs` rule | Judge bias, specificity credit, rule version |
| Reasoning tokens >0 | Useful reasoning occurred | Provider reported reasoning tokens | Tokens can be wasted; old runs unlogged |
| Query recall | Query method worked | Session recall screen | Fallback/no-op plans and reader conversion separate |

## Implication

Claims should name the exact construct measured: session coverage, token-matched filler control, parsed-answer judge label, or verified reasoning tokens.
''')

evidence_rows = [
 ('C1 gold coverage 47->52->58 accuracy flat','paper-core C1; s15 P1','P1 pack2x/pack4x runs','spec/stages/s14-closeout/checks/p1/P1-ERN-bigger-pack.md; results/lme/S14-ERN-CURp1__*','recomputed in checks; pack ALL counts from check','match'),
 ('C1 gold_fill CUR 31.5 vs A72 35','paper-core C1','S14-NEM-CURb2 rep1/rep2; S14-NEM-CUR A72 union61','results/lme/S14-NEM-CURb2__union61_A72_gold_fill__rep1/*/predictions.jsonl; rep2; S14-NEM-CUR__union61_A72__rep1','31.5 mean; paired rep nets -3/-4 vs A72','match'),
 ('C1 wrong ALL share fresh_v2','not in paper-core; added stress check','S14 CUR fresh_v2 rep1 runs','results/lme/S14-*-CUR__fresh_v2_*/*/predictions.jsonl','S wrong ALL 17/26; M wrong ALL 32/69','new'),
 ('C2 gold-only +13 NEM +11 ERN','paper-core C2','S14-NEM-CURgold; S14-ERN-CURgold; method A75 CUR','results/lme/S14-NEM-CURgold__*/predictions.jsonl; S14-ERN-CURgold__*/predictions.jsonl','+13 (13W/0L); +11 (12W/1L)','match'),
 ('C2 MS+TR share 77%/82%','paper-core C2','same as above','recompute/stress_recompute.py','NEM 10/13; ERN 9/11','match'),
 ('C3 per-cell TEMP-CUR','paper-core C3','fresh_v1/fresh_v2 CUR and TEMP runs','results/lme/S13-CUR-RERUN__fresh_v1/*; S13-TEMP__fresh_v1/*; S14-NEM/ERN-CUR/TEMPp6hl1 fresh_v2 runs','+1; +3/+4/+4; +6/+4/+2','match'),
 ('C3 pooled CI +24 [+14,+35]','paper-core C3','same cells','audit/recompute/outputs/stress_results.json','recomputed qid bootstrap +24 [+14,+35]','match'),
 ('C3 ablation SCRATCH/TEMP/WORDS','paper-core C3','B3 union61 A72 runs','results/lme/S14-NEM-TEMPb3__*; S14-NEM-SCRATCHb3__*; S14-NEM-WORDSb3__*','means CUR35 TEMP36.5 SCRATCH37 WORDS33.5; TR 4/6.5/7/3.5','match'),
 ('C4 reasoning off/low/high 32/37/40','paper-core C4','S14-NEM-CUR A75; R4low; R4high','results/lme/S14-NEM-CUR__union61_A75__rep1; S14-NEM-CURr4low__*; S14-NEM-CURr4high__*','32/37/40','match'),
 ('C4 reasoning tokens nonzero','paper-core C4','R4 and TEMP+R4 runs','results/lme/S14-NEM-CURr4low__*/calls.jsonl; S14-NEM-CURr4high__*/calls.jsonl; S14-NEM-TEMPp6tr4__*/calls.jsonl','s14 R4 preds all nonzero; old S12/S13 REASON not logged','match with caveat'),
 ('C5 ERN vs NEM fresh_v2','paper-core C5','S14 CUR fresh_v2 rep1','results/lme/S14-NEM-CUR__fresh_v2_*; S14-ERN-CUR__fresh_v2_*','S +2; M72 +5; M75 +6','match'),
 ('C6 X1/X2 scores and extract calls','paper-core C6','X1/X2 notes and compose runs','results/lme/S14-X1-NOTES-ERN__dev_x30__rep1; S14-X2-NOTES-ERN__dev_x30__rep1; S14-ERN-TEMP__dev_x30_*','X1 19/30 extract533; X2 20/30 notes real535','match; X2 metrics file stale'),
 ('C6 A59/A61 invalid','paper-core C6','A59-pre/A61-pre real debug8','results/lme/A59-pre__m_debug8/20261123_013357/metrics.json; A61-pre__m_debug8/20261123_005807/metrics.json','A59 parse26 trunc17; A61 parse5 trunc0','match'),
 ('C7 G0/G3 agent buckets','paper-core C7','S14-G0-NEM full30; S14-G3-NEM full30 head+tail','results/lme/S14-G0-NEM__union61_g0_full30__rep1/*/agent.jsonl; S14-G3-NEM__union61_g3_full30__rep1/*/agent.jsonl; tail','failures opened gold: G0 13/23; G3 13/21','mismatch: bucket label misleading'),
 ('C8 query screens/fallback','paper-core C8','Q screens; A30/A31 query runs','spec/stages/s14-closeout/checks/q-screen/*; checks/fallback-count.md; results/lme/A30__m_union61/20261122_022725/query.jsonl','DECOMP/MULTI exact fallback 0%; DECOMP no-op 7/61','match with caveat'),
 ('M contamination 0/52','paper-core M','B1 noctx NEM','results/lme/S14-NEM-CURb1__union61_noctx__rep1/20261210_230456/predictions.jsonl','non-_abs 0/52; _abs 9/9','match NEM-only'),
 ('M TVD fresh_v1/v2/union61','paper-core M','set files + natural S types','sets/*; data/longmemeval_s_cleaned.json streamed','0.038 / 0.026 / 0.075','match'),
 ('M judge 48/50 kappa .92','paper-core M','V11 packet','analysis/judge_validity/checks/s14-v11/key.jsonl; verdicts.jsonl','48/50 agree by original_judge_label vs rater_label','match'),
 ('M ledger counts','paper-core M','findings ledger','spec/stages/s14-closeout/findings-ledger.json; findings-ledger.md','798 total; 321 VALID; 88 LEGACY; 49 INVALID; 340 EXCLUDED','match'),
 ('Forking paths dev archs','added stress check','findings ledger dev sets','spec/stages/s14-closeout/findings-ledger.json','97 distinct archs with real calls on dev sets','new'),
]
with open(AUDIT/'evidence-index.csv','w',newline='',encoding='utf-8') as fh:
    wr=csv.writer(fh); wr.writerow(['number_cited','where_cited','run_ids','file_paths','recomputed_value','status'])
    for r in evidence_rows: wr.writerow(r)

w('assumptions.md', r'''# Assumptions register

| Assumption | Claims relying on it | Strength | How to test |
|---|---|---|---|
| Session in pack = evidence usable | C1, C2, S2 | Weak | Link evidence-turn recall and gold position to correctness per question |
| Gold_fill approximates perfect retrieval | C1, C2 | Weak | Token-matched, position-controlled, hard-filler factorial |
| Random fillers approximate real distractors | C2, S3, P1 | Weak | Ranked/hard filler control at matched tokens |
| TEMP effect is prompt mechanism, not length/search | C3, C4 | Weak-medium | Length-matched prompts; SCRATCH-only on fresh set; judge answer-length audit |
| Pooled qid bootstrap is confirmation unit | C3 | Medium | Pre-register pool before seeing cells; report per-cell too |
| Fresh_v1 can be pooled with fresh_v2 | C3 | Weak | Report fresh_v2-only primary; treat v1 as sensitivity |
| Reasoning tokens = useful reasoning | C4 | Weak-medium | Accuracy by reasoning-token quartile; overlap matrix; length controls |
| ERN historical route equals current ERN concept | C5 | Weak now | Cannot rerun; scope as historical |
| Extract recall quote-containment = usable facts | C6 | Medium-low | Human/LLM audit of notes vs gold operands; compose-only tests |
| Agent bucket labels are accurate | C7 | **Failed** | Recompute opened/cited gold from steps (done in audit) |
| Query fallback 0% = method ran usefully | C8 | Weak | No-op plan rate; plan quality; reader conversion |
| Judge label = correctness | All | Medium | Human spot-check; prevalence-weighted agreement; rule-version tagging |
| Replicates are independent evidence | C1-C4 | Weak | Cluster by qid/pack seed; report reps as stochasticity only |
| No tuning on fresh_v2 per-item outputs | C3, M | Medium (process claim) | Audit trail/code history; cannot prove from scores alone |
| S4 truncation does not affect saturation | C1 | **Unsupported** | Chunked retrieval recall/run only if gain |
''')

w('alternatives.md', r'''# Rival explanations

| Claim | Strongest rival story | Status | Separating evidence |
|---|---|---|---|
| C1 | M bottleneck is presentation/order/token budget, not reader capacity | **Favoured for M** | Fresh wrong decomposition; P1 vs S2 position effect |
| C2 | Gold-only gain is partly real MS/TR retrieval headroom, partly leak | **Open** | Token/position factorial gold_fill |
| C3 | TEMP wins by longer search/specific answers, not listing mechanism | **Open** | Within-arm length quartiles not monotonic; flip samples show genuine facts; need fresh SCRATCH-only |
| C3 | TEMP wins by softer abstention | **Open** | _abs n too small; ERN over-ans worsens by 1 per cell |
| C4 | Reasoning and TEMP both just add tokens/search | **Open/favoured partial** | Overlap Jaccard .625; TEMP+R4 adds little; length controls missing |
| C5 | ERN lead is M-pack length/noise handling, not general stronger reading | **Favoured narrow** | Per-type concentration; gold-only +3 noise |
| C6 | Extraction fails at compose/judge, not recall | **Partly favoured** | X1/X2 taxonomy: dropped operand + wrong compose both present |
| C7 | Agents fail after opening evidence as much as before | **Favoured; bucket label rejected** | Opened-gold recompute: 26/44 failures opened gold |
| C8 | Queries fail because reader cannot convert recall, not because queries are useless | **Open** | Q3 recall gain without accuracy; Q2/Q6/Q8 missing |
| M judge | Judge credits specificity/length | **Open** | Judge sees parsed answer only; flip sample audit needed at scale |

## Ruled out

- Fake perfect runs as accuracy evidence: ruled out by `real_calls=0` + `mode=fake`.
- A59/A61 accuracy ranking: ruled out by parse/truncation invalidity.
- Old D-TIME accuracy: ruled out by forced window invalidity.
- Row-level pooled CI for TEMP: ruled out by shared qids across readers/packs.
''')

w('ideas.md', r'''# New ideas found while stress-testing

| Idea | Verdict | Reason |
|---|---|---|
| Split C1 by S vs M and by ALL/PARTIAL/ABSENT wrong decomposition | **Pursue in paper wording** | Changes headline from universal reader bottleneck to setting-specific bottleneck |
| Token/position factorial gold_fill | **Pursue** | Only way to separate structure leak, position, token budget, and filler hardness |
| Turn-level evidence usability audit | **Pursue (0 calls)** | Session coverage may overstate usable evidence; link `has_answer` turns to correctness |
| Agent bucket relabelling from steps | **Pursue (0 calls)** | `evidence_not_opened` is false for many opened-gold failures |
| Fresh SCRATCH-only vs TEMP-full with abs-enriched set | **Pursue if mechanism matters** | B3 is dev/noise; fresh mechanism claim currently weak |
| Length-matched prompt controls | **Pursue** | TEMP/R4 both increase tokens; mechanism claims need length separation |
| Prevalence-weighted human judge audit | **Pursue** | V11 is balanced and agent-rated; human spot-check open |
| Chunked dense/reranker S4 retrieval screen | **Defer until runner exists** | Truncation audit flags it mandatory, but no runner; do not claim saturation beyond hybrid |
| Fresh_v3 | **Defer** | Phase A explained gap descriptively; use only if new mechanism question is pre-registered |
| General long-chat claims beyond LongMemEval | **Drop** | External validity not tested |
| ERN extension claims | **Drop** | ERN free route gone; historical only |
''')

w('proposed-experiments.md', r'''# Proposed experiments (not run in this audit)

| Purpose | Claim it could flip | Design | Est. calls |
|---|---|---|---:|
| Token-matched gold_fill factorial | C1, C2 | Same fillers/tokens; gold first vs shuffled vs last; CUR only first | ~330 NEM CUR 1-rep; ~660 with TEMP/2 reps |
| Chunked dense/reranker retrieval recall | C1 saturation | Retrieval-only recall on ≤512-token chunks | 0 LLM; reader ~130 only if recall gains |
| Fresh TEMP mechanism | C3 | CUR vs TEMP vs SCRATCH-only vs WORDS-only, abs-enriched clean set, pre-registered pooled rule | NEM-only ~70×4×2 reps×1.8 ≈ 1000; ERN if route returns |
| Abstention safety | C3 | Abs-enriched clean set; report OVER-ANS by reader/pack | included above |
| Agent forced-open-gold | C7 | Force/seed gold session opening, then answer | ~54 |
| Human judge spot-check | M-validity | Label V11 10 + prevalence sample | 0 LLM if human |
| W1 ERN writer debug8 | C6 write-time | Only if ERN route returns; require 0 parse/trunc | ~50-60 |
''')

w('recompute/README.md', r'''# Recompute

## Run

From repo root:

```bash
python audit/recompute/stress_recompute.py
python audit/recompute/build_audit_pack.py
```

Outputs:

- `audit/recompute/outputs/stress_results.json` — recomputed tables from raw predictions/metrics/calls/agent/query/extract files and ledger.
- `audit/evidence-index.csv` — cited-number provenance.

## Notes

- `stress_recompute.py` is a copy of the scratch recompute used for this audit. It reads existing files only and makes no LLM calls.
- `build_audit_pack.py` regenerates the Markdown/CSV reports in this folder from the recomputed JSON plus checked narrative templates.
- Known first-pass bugs corrected before final numbers: attempts double-counted once; V11 key field corrected to `original_judge_label`; X2 metrics file is stale, so X2 uses `notes.jsonl`.
''')

print('audit pack written')
