# DMITRY CONTROL SHEET — personal master file (not for the paper)

*One file for total understanding and control: raw results → my own insights, every question/idea ever raised (tested, blocked, invalidated, skipped, never run), claim-by-claim evidence ledger, and the graveyard. Pulled strictly from canonical repo files; 0 LLM calls made to build it; held-out 110 never opened. Canonical pack: `audit/START-HERE-newcomer.md` (story), `audit/master-stress-table.md` (results), `audit/registry.md` (cite/caveat/do-not-cite), `paper/data/numbers.json` (SSOT).*

---

## Part 1 — Raw-results reading routine (generate your own insights, 30 min)

**Step 1 — Macro scan (5 min): what exists, what's trustworthy.**
- `audit/method-results-inventory.csv` (396 scored runs) + `audit/configuration-inventory.csv` (119 configurations): every method ever touched, with pack/prompt/judge/validity per run. Sort/filter by validity first — never quote INVALID/EXCLUDED rows.
- `spec/stages/s14-closeout/findings-ledger.json`: the 910-run validity filter (VALID 390 / LEGACY_REAL 88 / INVALID_ACCURACY 49 / EXCLUDED 383) + `audit/ledger-supplement.md` (+14 post-freeze runs).
- Sanity: `python audit/recompute/minimal_gates.py` → PASS; `python audit/recompute/check_tables.py` → bad 0.

**Step 2 — Paired numbers (10 min): what's actually proven.**
- `audit/master-stress-table.md`: one row per family — exact paired baseline, split/n, Δ + 90% CI + W/L flips, cost scope, registry status, strongest rival. Read verdict *subject* carefully (e.g. "verbosity rival rejected" ≠ "listing rejected").
- `paper/data/numbers.json`: same numbers machine-readable (generated; `cells._superseded` flags invalid pre-fix cells). Noise floors: ≤3/35, ≤5/61, ≤3/30 = luck.

**Step 3 — Raw model outputs (15 min): see it with your eyes.**
- Human judge check (highest-signal raw reading): `paper/data/judge-flip-sheet.csv` (17 listing-vs-direct flips, arm-blinded; key in `judge-flip-key.csv`) — label flips yourself, compare vs judge.
- Any run: `results/lme/<run-family>/<timestamp>/predictions.jsonl` (one row/question: `correct`, `answer`, `abstained`, `tokens_out`, `reasoning_tokens`) + `calls.jsonl` (costs/finish reasons) + `manifest.json` (mode/pack/prompt).
```powershell
python -c "import json,glob; p=sorted(glob.glob('results/lme/S14-NEM-CURr4low*/**/predictions.jsonl',recursive=True))[-1]; rows=[json.loads(l) for l in open(p,encoding='utf-8') if l.strip()]; print(p, 'correct', sum(str(r.get('correct')).lower()=='true' for r in rows), '/', len(rows))"
python audit/recompute/sync_master_bundle.py   # regenerate headline flips/CIs from raw predictions
python -c "import json; d=json.load(open('spec/stages/s14-closeout/findings-ledger.json')); print(d['summary'])"  # 910-run validity totals
python -c "import csv; rows=list(csv.DictReader(open('audit/registry-insights.csv'))); [print(r['id'], r['status']) for r in rows]"  # every claim status at a glance
python -c "import json; d=json.load(open('paper/data/numbers.json')); print(sorted(d['cells'].keys()))"  # all number cells + _superseded flags
python audit/recompute/abstention_reconcile.py # abstention counts under the single definition
```

## Part 2 — Full question / method / dataset registry (everything, incl. never-run)

Status vocabulary: **Tested** (scored, promotable with caveats) · **Blocked-by-Bug** (code/data bug stopped it) · **Invalidated** (ran, but accuracy must not be cited) · **Proxy-Only** (screening/proxy, never canonical) · **Never-Run** (deferred/omitted — reason given).

| Item | Status | Exact reason if omitted/invalid/blocked | Real data (if any) | Keep in mind |
|---|---|---|---|---|
| Hybrid top-5 pack (A72) / top-10 (A75) retrieval | Tested | — | Baseline for nearly all paired tests | A72=top-5, A75=top-10 sessions |
| Pack expansion 2×/4× | Tested | — | Coverage ALL 47→52→58/61, accuracy flat (ERN) | More pages ≠ more correct |
| BM25 / dense-only screening (S01–S10) | Proxy-Only | Screening era; pre-S12 rule, mixed proxy/smoke slices | No canonical accuracy carried forward | Dense finding (truncation) kept as diagnostic only |
| Dense encoders bge-small / ms-marco-MiniLM | Blocked-by-Bug (silent truncation) | 512-token window; 93.7% of units exceed it | Unit counts only; gold offset unmeasured | Never claim dense quality from S01–S10 |
| Chunked dense / reranker screen **S4** | Never-Run | Deferred; retrieval-only screen not executed | None | Cheapest future retrieval test; do before any dense claim |
| Chronological reorder of identical pack | Tested | — | CUR −3.0, TEMP +1.0 (noise) | CUR baseline single-rep asymmetry |
| Position factorial (first/chrono/last/shuffle × random/hard) | Blocked-by-Bug | Pre-fix packs dropped gold bodies + ~20% token-short | Chrono arm only (valid null) | Full rerun on fixed packs still pending |
| Oracle gold-only pack | Tested (diagnostic) | Structure leak (tiny, 100% relevant) | NEM +13 / ERN +11 vs method packs | Never quote as achievable headroom |
| Gold+fillers: gold_fill / dose0 / dose10 (fixed) | Tested (slim) | — (rebuilt packs) | 41.0 / 44.0 (gate PASS) / 40.5 vs gold-only 45 | Only citable filler cells |
| Full dose curve 0/2/5/10/20 + hard fillers | Never-Run (fixed version) | Pre-fix curve invalid; fixed rerun deferred | Slim endpoints only | "Gradual fade" unproven |
| Direct prompt (CUR) | Tested | — | Baseline everywhere | Single older rep in ablation — cross-date caveat |
| Structured listing (TEMP) | Tested | — | Fresh_v2 pooled +23 [+13,+33]; pilot +1 | Pooled-only claim; ~5× tokens; abstention not cleared |
| Generic scratchpad (SCRATCH) / wording-only (WORDS) | Tested | — | Dev means 37.0 / 33.5 (noise band) | Fresh SCRATCH>brief only on short cell |
| Brief step-by-step (FREE-COT) | Tested | — | 32.5 dev; fresh S 20.5-ish cells | Brief ≠ length-matched |
| Length-matched step-by-step (FREECOTLONG) | Tested | — | 34.0 @159.6 tok_out ≈ TEMP length (dev only) | No length arm on final exam |
| Native reasoning off/low/high | Tested (dev + fresh-low cell) | — | Dev 31.0→38.0→39.5; **fresh_v2 M A72 low 21.5 vs off 14.5 Δ+7.0 CI[+3.5,+11] (#54)** | Fresh *high* never run; #54 low used VL fallback judge (Ultra rejudge 49/49 on baseline) — disclose |
| Old S12/S13 REASON runs | Invalidated | Reasoning tokens not logged/verifiable in old artifacts | Scores exist, mechanism unverifiable | Cite only S14 verified reasoning |
| Read-time extraction X1 / X2 | Tested | — | 19/30 (Δ−4), 20/30 (Δ−3 at floor); ~540 extract calls | X2 *metrics file* stale (n=8) — use notes/attempts |
| Extraction X3–X7 / compose fixes | Never-Run | Deferred after X1/X2 cost result | None | Registry: "W1/X3-X7 not run" |
| Write-time A59 / A61 (+pre) | Invalidated | Free-reader structured-output collapse: A59-pre 26 parse fails, 17 truncations | Cost only (84/64 calls); accuracy withheld | Format failure ≠ concept refuted |
| Write-time screening variants (A13–A26 era, s02 G1–G9 gates) | Proxy-Only | Screening era: per-session CRUD store with `#fN` fact ids + truncation gate (fixed canary 2026-10-30, n=1); debts recorded (A20≡A15 dup, A21 reflect, A18/A19 dense ranking) | Canary/debug8 only; no canonical accuracy carried forward | Do not quote accuracy; eras incomparable post-S12 |
| Write-time W1 (structured writer) | Never-Run | Deferred; needs structured-output-capable writer | None | The honest write-time test |
| Tool agents G0 (basic) / G3 (extended) | Tested | — | 7/30, 9/30; 26/44 failures opened gold | Harness bucket `evidence_not_opened` mislabels — never trust it |
| Forced-open-gold agent test (G0-seeded) | Never-Run | No seeded harness (~480 calls est.) | None | Would split navigation vs reading in agents |
| Query rewrites Q1/Q3/Q4/Q5/Q7 | Tested | — | Reader net 0/+2 (noise) | Screen gains ≠ reader gains |
| Query variants Q2/Q6/Q8 | Never-Run | Deferred in screening | None | Negative scoped to tested variants |
| Stronger reader ERN vs NEM | Tested (historical) | Free route discontinued 2026-12-10 | M +5/+6, S +2, gold-only +3 (noise) | Cannot re-run; historical wording only |
| Paid frontier models | Never-Run | Budget/free-tier scope decision | None | All claims are budget-reader scoped |
| No-context contamination control (B1) | Tested | — | 0/52 non-abs, 9/9 traps refused (NEM) | Scoped to this reader |
| LongMemEval S / M (dev 61, pilot 40, confirm 70) | Tested | — | All headline numbers | Pilot contaminated→retired; confirm clean-but-exposed (66 touching sessions) |
| Held-out 110 | Never-Run (by design) | Sealed; never opened by policy | None (existence only) | Never open/read/use for anything |
| LoCoMo | Proxy-Only | Related-work/screening only; never scored canonically | None in pack | Future cross-benchmark check |
| LegalBench-RAG (s07) | Proxy-Only | Screening-era legal retrieval; excluded from paper claims | Stage artifacts exist under spec/ (protected) | Not evidence for memory claims |
| Robustness slices d12 / date_shift / deletion | Proxy-Only | Screening slices, pre-protocol | No canonical accuracy | Keep out of paper |
| H1 (val80 line) | Never-Run / open | Per `spec/EXPERIMENTS.md`: "H1 val80 still open" | None canonical | Board idea only |
| R5/R6, V1, C1-as-method (board codes) | Never-Run | Not found defined as executed experiments in canonical files | None | Board-only; do not confuse C1-code with audit claim C1 |
| Human judge spot-check | Never-Run (open) | Flip sheet prepared, human labelling incomplete | Blind agreement 48/50 (agent rater) | Judge-critical claims carry this caveat |
| Full 23-question abstention pool | Tested (#54 complete) | FREECOT remain12 not run (prior pool ok) | TEMP Δ+2.5 unsafe, SCRATCH Δ+2.0 unsafe (full 23) | Listing needs abstention guard; do not deploy bare |

| TEMP + reasoning-low combination | Tested | — | Fresh deltas vs TEMP-only +0.5 (S) / +3.5 (M72) / +2.5 (M75), all noise-sized | Overlap ≠ same mechanism |
| Hard fillers (ranked/hard distractor packs) | Blocked-by-Bug | Pre-fix builder dropped 31 gold + 33 filler bodies (registry B2); slim fixed reruns used random fillers only | None valid | Hard-vs-random claim needs fixed rerun |
| Historical query fallback (DECOMP/MULTI) | Invalidated (component) | Exact-match fallback 0%; D-TIME accuracy invalid; early logs partially missing | Fallback rates only | Scope negatives to recoverable logs (registry Q1) |
| Judge batch-vs-single + rerun stability (s06/s13) | Tested (audit) | — | Batch-vs-single agreement checks + fresh_v1 rerun stability in `analysis/judge_validity/` | Aggregates kept; item files removed in cleanup |
| Judge V11 blind check | Tested (audit) | Human spot-check still open | 48/50 vs agent rater; disagree 4% (Phase-0 V11) | Agent rater ≠ human validation |
| Reader config (temp 0, 1200-token cap) | Tested (setting) | — | All S14 cells unless stated | Reasoning arms cap reasoning tokens separately |
| Subset: hard30 (failure-selected) | Proxy-Only | Selected on NEM failures ⇒ selection bias; judge-rule era effects | Diagnostic oracle numbers only (ERN 20/30, NEM 19/30 hard30-oracle) | Never compare to random-set scores |
| Subsets: pool120 / val40 / debug8 / smoke slices | Proxy-Only | Screening-era sizes eras/rules mixed | Diagnostics in ledger only | debug8 = sanity only |
| Subset: dev_x30 (extraction/agents n=30) | Tested (subset) | Subset of union61; results don't transfer to 61 automatically | X1/X2, G0/G3 scores | State n=30 explicitly |
| Type-mix representativeness (TVD) | Tested (audit) | Thin preference/assistant/_abs cells in all sets | TVD: pilot .038, confirm .026, union .075 vs 500-q reference | Report reweighted beside raw if claiming population |
| Fresh-set exposure | Tested (audit) | Leak overlaps 0, but 66 fresh-touching sessions accumulated post-freeze | Exposure count in s16 p0 checks | Say "clean-but-exposed", never "pristine" |
| Replicate calibration | Tested (audit) | — | Same-setup rep diffs 0–3/35 on selected pairs | Basis of the noise floors; reps ≠ new samples |

### S01–S10 stage map (screening era — diagnostics kept, accuracy not revived)

| Stage | What it was | Concrete residue kept in canonical pack |
|---|---|---|
| s02 gates G1–G9 | Canary loops for retrieval/write-time mechanisms (CRUD store, `#fN` ids, truncation gate) | "TRUSTWORTHY WITH CAVEATS on debug8/S (attribution, not ranking)"; debts: A20≡A15, A18/A19 dense ranking |
| s04–s06 advanced/performance | Architecture breadth + batching/judge performance | Batch-vs-single judge checks (aggregates kept) |
| s07 legal retrieval | LegalBench-RAG screening stack (D6-short/route, B1-2000; E4-hyde +4.50 EN confirm, F2-iter flat) | Proxy-only for this paper; **H1 val80 still open** |
| s08–s10 minor/issues/error-analysis | Run hygiene, error taxonomy | Error-bucket taxonomy reused in S13 |
| Phase-0 V1–V12 inventory (2026-12-11) | Zero-call audit of old claims | V6 truncation share 93.7% (S); V5 DECOMP fallback 0%; V11 disagree 4%; INVALID catalog in closeout |

## Part 3 — Claim-by-claim control ledger (Data / + / − / Missing)

**C1/F1 — Reading, not finding (universal).** Data: final-exam short CUR failures 10/14 ALL-gold (non-abs 9/13); long ~10/20 ALL. +: short-history majority survives traps-excluded recount. −: long histories mixed (~half missing gold); S16 factorial support invalid pre-fix. Missing: full fixed factorial/dose rerun. → *Split S vs M always.*
**C2 — Gold-only oracle overstates headroom.** Data: oracle +13 (NEM, 13W/0L); fixed rebuilt gold_fill 41.0, dose10 40.5, dose0 44.0 vs gold-only 45. +: dose0 reproduces oracle (gate PASS); filler drops directionally below gold-only. −: dose drops within ≤5 noise; random (easy) fillers only; A72-vs-A75 baselines must not mix. Missing: full dose curve, hard fillers, TEMP gold_fill. → *Cite fixed slim only.*
**C3/F2 — Listing/scratchpad gain.** Data: fresh_v2 pooled +23 [+13,+33] (NEM +11, ERN-hist +12; cells +2…+6/35); pilot +1 [−3,+5]; abstention prior-14 TEMP +2.0/SCRATCH +2.0 over CUR. +: pooled CI excludes 0; rep2 pooled +24 (not cherry-picked); length-matched dev null. −: per-cell noise; M-weighted pooling; ERN half historical; abstention not cleared; rollout wording must be mixed side-by-side. Missing: fresh length arm, full abs pool. → *Pooled-only, caveats attached.*
**C4 — Reasoning helps (+ overlaps listing?).** Data: dev A75 off 31.0 → low 38.0 (reps +5/+9; rep1 at floor, CI touches 0) → high 39.5 (+8/+9; high−low noise); ~557/854 reasoning tok. +: replicated ×2, token-verified logs, mean CIs exclude 0. −: dev-only; old REASON logs unverifiable; overlap≠mechanism. Missing: fresh_v2 confirmation. → *Exploratory, dev-replicated.*
**C5/F3 — Stronger reader helps less than expected.** Data: ERN−NEM fresh S +2, M72 +5, M75 +6; gold-only +3 (noise). +: M-concentrated pattern consistent. −: route discontinued, historical only. Missing: any modern stronger-reader rerun. → *Historical wording only.*
**C6/F4 — Extraction doesn't pay (mis-scoped title).** Data: X1 19/30 Δ−4 (beyond floor), X2 20/30 Δ−3 (at floor) vs listing 23/30; ~535–541 extract calls; recall 39–40/43. +: high recall yet lost ⇒ composition bottleneck; cost argument decisive. −: X2 accuracy diff is noise by own rule; write-time A59/A61 accuracy invalid (format collapse). Missing: W1, X3–X7. → *Retitle: read-time extraction as tested.*
**C7 — Agents fail at navigation.** Data: G0 7/30, G3 9/30; failures never-opened 18/44 vs opened-and-failed 26/44. +: navigation failures real. −: **as stated, invalidated** — majority opened gold and still failed. Missing: forced-open test. → *Mixed-failure wording only.* (Audit-C7; not S16-C7 reasoning.)
**C8 — Query rewriting doesn't move recall.** Data: screens flat; Q3 reader ERN Δ0 / NEM Δ+2 (noise); DECOMP no-op 7/61. +: end-to-end reader checks done. −: Q2/Q6/Q8 never run; early logs partially missing. Missing: those variants. → *Scoped negative.*
**C9 — Accuracy loss on long histories (degradation curve).** Data: none controlled. +: —. −: S/M comparisons confounded (length, pack, reader). Missing: factorial design. → *Not claimed. Do not state.*
**M-validity (method).** 910 frozen + 14 supplement runs; only 390 VALID. Judge blind 48/50, human check open. Fresh_v2 leak-clean but exposed (66 sessions). → *Every number needs validity class + pack/prompt/judge provenance.*


**S16 numbering crosswalk (stage-internal C* ≠ audit C* — always prefix):** S16-C1 recall-not-lever → slim rerun done, full factorial pending. S16-C2 structure-leak → = audit C2. S16-C3 order-changes-accuracy → not supported (chrono only). S16-C4 gradual fade → slim endpoints only (−3.5, CI [−8,+1] noise). S16-C5 scratchpad-active-ingredient → S-only (fresh S SCRATCH−FREE +5 CI[+1,+9]; M +3 CI[−1,+7]). S16-C6 length-explains-TEMP → not supported (length-matched). S16-C7 reasoning-replicated → dev-replicated, fresh pending (= audit C4). S16-C8 agents-navigation → not_checked (no G0-seeded harness). S16-C9 anatomy → done_with_limits: multi-session + temporal = 20/29 both-wrong residuals, 5 typed hypotheses, **no judge labels / hand agreement** — hypothesis-generating only.
**Costs cheat-sheet (scope-bound, attach to any claim):** pack tokens_in medians 27,789 (10-pack) → 55,914 (2×) → 111,140 (4×); gold-only 9,301 vs method 28,520 (not token-matched); TEMP tok_out ~147–177 vs CUR ~23–33 (~5×); reasoning ~557 (low) / ~854 (high) tokens/q; extraction ~535–541 usable calls/30q (raw logs 533 by role filter — state which count you quote); agents = tool+answer steps/q (judge excluded in Fig.3 scope); write-time costs kept (A59-pre 84, A61-pre 64 calls) with accuracy withheld.
**M1 Harness bugs change conclusions.** Data: 383 excluded + 49 invalid of 910; builder bug; agent-bucket mislabel. +: ledger + minimal gates now mandatory. −: bugs found post-hoc by audit, not by stage gates. Missing: nothing — process fix adopted (G0–G6 in orchestrations).
**M2 Replicate noise is large.** Data: identical-setup rep diffs 0–3/35. +: floors calibrated empirically. −: reps correlated (same questions/models). Missing: true independent replication (needs new questions).
**M3 No contamination (scoped).** Data: B1 no-context NEM 0/52 non-abs. +: benchmark not answerable from question alone. −: ERN/judge/selection leakage untested. Missing: ERN no-context control.
**M4 Sets ≈ natural type mix.** Data: TVD pilot .038 / confirm .026 / union .075. +: confirmation close to 500-q reference. −: thin preference/assistant/_abs cells; thresholds cross easily. Missing: reweighted headline (report beside raw if used).
**M5 Judge reliable (bounded).** Data: V11 48/50 vs agent rater; batch-vs-single + rerun-stability audits. +: answer-only judging limits style bias surface. −: no completed human spot-check; differential (listing-style) bias unaudited. Missing: human flip labelling (sheet prepared).
**M6 "Fresh = clean" wording.** Data: leak overlaps 0; 66 fresh-touching sessions exposed. +: no gold leakage found. −: reuse accumulates tuning exposure. Missing: a truly new confirmation draw for any future headline.
**B1/B2 Builders.** B1 padding bug: old packs 30–31 empty bodies invalid; builder fixed (`c3f84a05`), slim controls scored. B2 hard fillers: 31 gold-empty + 33 filler-empty pre-fix; fixed builder exists, hard cells **never rerun** — any hard-vs-random sentence is currently unsupported.
**T1 Truncation.** 93.7%/93.4% units >512 (A72/A75); gold offset unmeasured; S4 chunked screen never run. Dense claims blocked until then.
**Q1 Historical query fallback.** DECOMP/MULTI exact fallback 0% (Phase-0 V5), DECOMP no-op 7/61, D-TIME invalid. Early decomposition logs partially missing — scope negatives to recoverable logs.
**A1 Agent bucket label.** `evidence_not_opened` invalidated: opened-gold failures G0 13/23, G3 13/21 (within-failure splits in Part 3 C7). Recompute from steps always.
**X1 Stale X2 artifact.** `extract-metrics.json` says n=8 / ~140 calls vs notes-based 535 usable calls; resume/chunk artifact. Use notes.jsonl/attempts; never quote the stale metrics file.
**F1–F4 (S14 closeout labels).** F1 reading-bottleneck = C1 ∧ caveat. F2 "prompt fixes don't survive" = **superseded label** → mixed side-by-side (pilot +1, confirm +23 pooled secondary). F3 stronger-reader = C5 historical. F4 extraction/write-time = C6 (read-time tested, write-time unproven). When citing F-labels, cite the C-row wording instead.

## Part 4 — Graveyard & landmines (never forget)

1. **`s5` vs `s005` builder bug** — unpadded session IDs silently emptied gold bodies (28/61 questions, indices <100). All pre-fix gold_fill/dose/factorial absolute scores **invalid/retracted**; fixed slim cells only.
2. **512-token silent truncation** — dense encoders saw first 512 tokens of 93.7% of units (S01–S10 diagnostic; gold offset unmeasured; S4 chunked screen never run).
3. **Write-time parse collapse** — A59-pre: 26 parse failures + 17 truncations on free reader; A61 similar. Accuracy invalid, cost kept. Format failure ≠ concept refuted.
4. **S12 abstention-rule break** — hard30 16/30 (old) → 11/30 (new). All pre-rule scores non-comparable; ~half the ledger predates it.
5. **ERN route removed 2026-12-10** — stronger-reader claims frozen as history; cannot extend.
6. **Ledger reality** — 910 frozen (VALID 390 / LEGACY 88 / INVALID 49 / EXCLUDED 383) + 14 supplement = 924 effective. Most runs in a messy project are unusable; unlabelled numbers are not results.
7. **Held-out 110 sealed** — never opened, by design, so a future honest test exists. Any accidental touch destroys its value.
8. **Agent bucket mislabel** — harness `evidence_not_opened` counts opened-gold failures as navigation failures (26/44). Recompute from steps, never trust bucket names.
9. **Stale artifacts** — X2 `extract-metrics.json` (n=8) vs real 535-call notes; G3 absent from frozen ledger/inventory (in supplement); old S12/S13 REASON logs lack token fields.
10. **Abstention flip-flop (resolved)** — old pooled-11 tags (TEMP ok / SCRATCH unsafe) superseded by single-definition recount in `audit/abstention-reconciliation.md`: both +2.0, safety **not cleared**. Wrap-up TEMP Δ+2.5 not reproducible — superseded.
11. **Provider quota stops** — remain12 TEMP run died at 9/12 rows (HTTP 429); free-route availability is a permanent experimental constraint, not an excuse to impute missing cells.
12. **F2 label instability** — "refuted" → "mixed/side-by-side" official wording; pooled +23 is secondary. Quoting either alone misleads.
13. **Judge limits** — LLM judge, answer-only; blind 48/50 vs agent rater; human spot-check unfinished. A listing-style judge bias would inflate C3.
14. **Replicate illusion** — replicates measure reader randomness, not new samples; ≤3/35 and ≤5/61 floors bind every claim, pooled or not.
15. **Hard-filler empties (B2)** — pre-fix hard packs lost 31 gold + 33 filler bodies; no valid hard-vs-random comparison exists in HEAD history.
16. **Selection-biased subsets** — hard30 was selected on NEM failures (oracle numbers on it are diagnostic only); debug8/smoke slices are sanity checks, never evidence.
17. **Thin cells everywhere** — preference/assistant/_abs slices are raw k/n only; percentages on them mislead. `dev_x30` (n=30) results don't transfer to n=61 automatically.
18. **Judge artefacts** — X2 stale metrics file (n=8), batch-vs-single variation, and the unfinished human flip labelling: quote judge numbers with the 48/50-agent-rater bound attached.
19. **Cross-era incomparability** — S12 abstention rule, S13 TEMP-default reversal (fragile, one contested qid), F2 label flip (refuted→mixed): any number needs its era/rule named.
20. **Cost-scope traps** — extraction counts exclude compose+judge (state scope); agent Fig.3 steps exclude judge; gold-only packs are token-*unmatched* (9,301 vs 28,520); ERN-era costs are historical (route gone).


## Appendix — External cross-check (`academ-finish` / Gemini elaboration, pre-#54) + your Q3–Q19 distilled

*Source folder `C:\Users\Dmitry\Downloads\academ-finish` (4 files: Gemini breakdown review, 793-line elaboration, 2 question notes) — an external synthesis of this pack, **not** canonical. Cross-checked 2026-12-20; its two valid catches are fixed above (per-cell noise wording is correct in the paper, not in Gemini's table; C2 "pure structure leak" wording softened in draft §3.1 to match fixed #41 cells). Answers below use canonical data only.*

- **Q3 Runs mention?** Yes — draft Appendix C + ledger (910 frozen + supplement). Lead with insights; counts belong in appendix/methods, not headlines.
- **Q4 Human spot-check benefit?** Now done on flips: **34/34 agreement, no arm bias** (PR #56) — directly answers the judge-bias objection on flip items. Prevalence sample still open.
- **Q5 S→M ALL-gold-wrong share: selection or model?** Both confounded: S and M are *different questions* over archives of ~45 vs ~500 sessions. Fresh NEM CUR: S wrong 14 (ALL 10), M wrong 20 (ALL 10) — the ALL *count* is similar, denominator grows because more M failures lack gold (retrieval from a 10× larger pool at same k=5). Not a clean model property; question-mix + archive-size confound. Do not claim "accuracy degrades with length" causally (C9 not claimed).
- **Q6 Retrieval accuracy vs model accuracy wording?** Say precisely: tested methods barely change *end-to-end accuracy*; pack expansion changes *coverage* (ALL 47→58/61) without accuracy gain. Retrieval recall itself was only screen-measured in S01–S10 (proxy).
- **Q7 Fresh_v2 > fresh_v1 because models better?** No evidence for a model change: same readers/packs; pilot was contaminated/retired and its listing delta was +1 (noise) vs confirmation +23 pooled. Set difference + sampling noise is the parsimonious read; pilot not pooled into headline.
- **Q8 Extraction understanding (correct this):** X1/X2 = read-time: for each packed session, extract fact notes, then compose the answer **from the notes** (coverage 39–40/43 packed gold measured) — *not* notes + full retrieved pack. Write-time (A59/A61) = extract at ingestion, before questions: never validly scored (parse collapse, debug8 only). So: read-time extraction *was* measured and lost on cost; write-time memory was *not measured* — "unproven" ≠ "refuted."
- **Q11 Same retriever/k, why S≠M?** Same k, different denominator: top-5 from 45 sessions vs top-5 from ~500 — recall@5 mechanically lower on M, distractors harder (more topically similar sessions), and questions differ. Pack *contents* differ even at identical k and retriever.
- **Q12 +23 from TEMP or dataset change?** TEMP: the +23 is a *within*-fresh_v2 paired delta (same questions/packs, prompt only changed) — a dataset change cannot manufacture a paired delta. Dataset matters for *generalisability* (pilot disagrees), which is why wording is mixed/side-by-side.
- **Q13 Overall retrieval accuracy?** Coverage (ALL-gold in pack): A72 union61 47/61 (77%), 2× 52/61, 4× 58/61; fresh_v2 derived per-cell in numbers.json F1 decomposition. We pursued recall in screening (S01–S10) but canonical claims use coverage only as diagnosis — no standalone retrieval-accuracy headline.
- **Q14 Document noise floors?** Yes, pre-committed in draft §2 + story §3 (≤3/35, ≤5/61, ≤3/30) with replicate calibration (0–3/35). Documenting them *before* results is the rigor point — keep.
- **Q15 Length vs k?** Two different manipulations: archive length S-vs-M (confounded, C9 not claimed) vs pack k expansion within M (flat accuracy despite coverage ↑). Quote only the second as causal.
- **Q16 Landmines fixed or just documented?** Both, per item: builder fixed + slim reruns scored; abstention recomputed single-definition + completed pool; agent buckets recomputed from steps; ledger regenerated-classified. Appendix documentation: draft Appendix C/F + registry do-not-cite list (this sheet Part 4 mirrors it).
- **Q18 Gold forced into k=5 on M — score ≈ S?** Not directly estimable: S and M are different questions. Closest canonical anchors (different sets, do not compare as paired): gold-only on union61-M = 45/61; S method-pack fresh = 21/35. A same-questions M-gold answered-vs-S test was never run.
- **Q19 Held-out 110?** Keep sealed. fresh_v2 confirmation + pilot side-by-side already carry the claims; opening held-out would destroy the only clean future test for ~zero marginal rigor.
