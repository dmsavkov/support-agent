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
| Native reasoning off/low/high | Tested (dev) | — | 31.0 → 38.0 → 39.5 (union61 A75) | Fresh confirmation never run |
| Old S12/S13 REASON runs | Invalidated | Reasoning tokens not logged/verifiable in old artifacts | Scores exist, mechanism unverifiable | Cite only S14 verified reasoning |
| Read-time extraction X1 / X2 | Tested | — | 19/30 (Δ−4), 20/30 (Δ−3 at floor); ~540 extract calls | X2 *metrics file* stale (n=8) — use notes/attempts |
| Extraction X3–X7 / compose fixes | Never-Run | Deferred after X1/X2 cost result | None | Registry: "W1/X3-X7 not run" |
| Write-time A59 / A61 (+pre) | Invalidated | Free-reader structured-output collapse: A59-pre 26 parse fails, 17 truncations | Cost only (84/64 calls); accuracy withheld | Format failure ≠ concept refuted |
| Write-time screening variants (A13–A26 era) | Proxy-Only | S01–S10 screening; no canonical scored rows carried forward | Not found as scored canonical runs | Do not quote accuracy |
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
| Full 23-question abstention pool | Partially run | Provider quota (429) stopped TEMP remain12; SCRATCH remain12 never started | CUR remain12 clean; see reconciliation | Safety NOT cleared until finished |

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
