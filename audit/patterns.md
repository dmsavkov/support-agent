# Pattern analysis across runs

Only patterns supported by at least two independent runs/groups are listed. Strength is qualitative: strong / medium / weak. Counter-evidence is explicit.

## P1 — TEMP > CUR is pooled-real but per-cell weak

- **Pattern:** TEMP beats CUR in most fresh_v2 cells; pooled qid CI excludes 0.
- **Evidence:** fresh_v2 cells +3/+4/+4 NEM and +6/+4/+2 ERN; pooled +23 CI [+13,+33]; v1+v2 +24 CI [+14,+35] (`audit/recompute/outputs/stress_results.json`, `spec/stages/s14-closeout/checks/hl1/TEMP-vs-CUR-pooled.md`).
- **Strength:** medium.
- **Counter-evidence:** every cell ≤ noise threshold operationally; fresh_v1 alone +1 CI [-3,+5]; ERN M75 only +2.
- **Implication:** claim pooled TEMP gain, not uniform per-condition gain.

## P2 — Reasoning and TEMP overlap in wins, but mechanism is unseparated from length/search

- **Pattern:** TEMP and R4-low gains intersect heavily on union61 A75.
- **Evidence:** TEMP gains 6, R4-low gains 7, intersection 5, Jaccard 0.625; TEMP+R4 vs TEMP fresh_v2 nets +1/+3/+3.
- **Strength:** medium-low.
- **Counter-evidence:** TEMP and reasoning both increase output tokens; no length-matched control; ERN R4 absent.
- **Implication:** say “consistent with overlap,” not “same mechanism.”

## P3 — Reading failure dominates on S; presentation failure remains large on M

- **Pattern:** ALL-gold share among wrong answers is high on S, lower on M.
- **Evidence:** fresh_v2 CUR wrong ALL shares: S 71% NEM / 58% ERN; M 33-55%. Older A72 pool120 wrong ALL 65%; A72 val40 78%; A72 M union61 wrong ALL 32%.
- **Strength:** strong for split-by-setting statement.
- **Counter-evidence:** session-level ALL is not turn-level usability.
- **Implication:** C1 must be split S vs M.

## P4 — More gold coverage does not reliably convert to accuracy

- **Pattern:** ranked expansion and random-filler perfect retrieval fail to improve accuracy despite more/better-positioned gold in some controls.
- **Evidence:** P1 ALL 47→58 with accuracy 37→38→37; gold_fill CUR means 31.5 vs A72 35; S3 noise +30k/+100k no clear harm; Q3 retrieval gain without reader gain.
- **Strength:** medium.
- **Counter-evidence:** S2 ERN oracle M +7/+8; gold-only +11/+13. Position/token/filler controls differ.
- **Implication:** retrieval quality is not scalar recall; presentation matters.

## P5 — Extraction loses operands or compose fails; recall alone does not predict accuracy

- **Pattern:** X1/X2 have high packed-gold recall but lower accuracy than TEMP reference.
- **Evidence:** X1 recall 39/43, score 19/30 vs TEMP 23/30; X2 notes covered 40/43, score 20/30. Taxonomy: dropped operand + wrong compose in both.
- **Strength:** medium for X1/X2 only.
- **Counter-evidence:** X2 metrics file stale; dev_x30 only; write-time not tested validly.
- **Implication:** extraction claims need recall + compose + cost together.

## P6 — Agents fail both before and after opening evidence

- **Pattern:** agent failures split between never opening gold and opening/citing gold then answering wrong.
- **Evidence:** G0 failures 23 = 10 no-gold + 13 opened-gold. G3 failures 21 = 8 no-gold + 13 opened-gold.
- **Strength:** medium within this harness; low generalizability.
- **Counter-evidence:** n=30, NEM-only, harness hang/cap effects.
- **Implication:** replace “navigation not reading” with mixed failure statement.

## P7 — Invalid/fake runs are not rare edge cases; provenance filtering changes conclusions

- **Pattern:** large fractions of historical folders are excluded/invalid; judge-rule retagging moves headline baselines.
- **Evidence:** ledger 340 EXCLUDED_NO_REAL_CALLS, 49 INVALID_ACCURACY, 244 old vs 162 abs_only numbered rows; A72 hard30 16→11 under `_abs`-only in per-type report.
- **Strength:** strong.
- **Counter-evidence:** ledger itself depends on manifest/status rules; status=None legacy rows need care.
- **Implication:** every number needs validity + judge rule + set status + pack/prompt/reasoning provenance.

## P8 — Cost without gain is family-specific, not universal

- **Pattern:** write-time invalid runs, X1/X2 extraction, P1 expansion, agents, and query reader tests spend many calls with no accuracy win; reader prompt/reasoning gains are comparatively cheap in calls but expensive in output tokens.
- **Evidence:** ledger family calls/q in `audit/evidence-inventory.md`; X1/X2 ~535-541 extract calls before compose; P1 med tokens ~2x/4x with flat accuracy; G0/G3 attempts in checks.
- **Strength:** medium.
- **Counter-evidence:** cost scopes differ (extract-only vs total, attempts vs usable, per-run vs per-arm). Do not sum incompatible scopes.
- **Implication:** report cost scope explicitly; “expensive” needs denominator.

## P9 — Label/bucket validity is a first-order threat, not a footnote

- **Pattern:** several derived labels contradict raw steps/files.
- **Evidence:** agent `evidence_not_opened` mislabels opened-gold failures; Q3 mislabelled as rewrite in one check; X2 extract-metrics stale; gold_fill pack not all-gold for some rows; R5 status contradiction.
- **Strength:** strong for the specific labels.
- **Counter-evidence:** underlying raw runs often allow correction.
- **Implication:** audit labels from raw steps/packs before citing check titles/buckets.

## Conclusions for paper wording

1. Split C1 by S vs M.
2. Treat gold-only as inflated upper bound, not ceiling.
3. State TEMP as pooled gain with per-cell noise and abstention caveat.
4. State reasoning as NEM-only diagnostic overlap, not proven mechanism.
5. Scope extraction to X1/X2 read-time variants; write-time remains invalid/untested.
6. Replace agent navigation claim with mixed failure statement.
7. Scope query negative to tested variants and recoverable logs.
8. Put provenance/label-validity threats in main limitations, not only appendix.

## Post-S16 pattern updates

- **P10 — Pack-builder id mismatch can manufacture a null.** S15/S16 gold_fill/dose/factorial packs built with unpadded `s{i}` ids miss zero-padded store keys `s000...`, rendering empty gold bodies for 28/61 questions. Dose0 scores 31.0 vs gold-only 45/61. Strength: strong for the artifact; invalidates filler/dose absolute scores until rebuilt.
- **P11 — Position is not a large causal lever for method packs.** S16 chrono-reorder of real A72 pack: CUR -3.0, TEMP +1.0, CIs include 0. Observational P0 deeper-gold-worse on M is likely difficulty confounding. Strength: medium.
- **P12 — Listing beats brief CoT, but length-matched CoT remains untested.** FREE-COT tokens_out 45.9 vs TEMP 159.9 on union61; fresh S SCRATCH-FREE +5.0 CI [1.0,9.0], M +3.0 CI [-1.0,7.0]. Strength: medium-low.
- **P13 — Fresh sets accumulate exposure.** S16 P0 counts 66 fresh-touching sessions. Leak-clean is not the same as untouched/single-use. Strength: strong as process fact.

Full reasoning and strategy change: `post-s16-addendum.md`. Hard S15/S16 review with prioritized missed bugs and inflation estimates: `s15-s16-review.md`.
