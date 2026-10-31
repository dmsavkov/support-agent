# audit-experiment-results audit - s04-advanced - 2026-10-30

Snapshot: workspace HEAD ref `cursor/s04-phase1-d1-evrec-823a` @ `2f8f353b4a717f9d4e021f268ddaa49d0ea07bf5` (auditor could not run `git rev-parse` in Ask mode; SHA from `.git/refs/heads/…`). Claimable free real runs: `A47/20261030_231155` (manifest `git_sha` `22f0e9c9…`), `A72/20261030_230800` (`c714303f…`), `A62/20261030_230923` (`c714303f…`). Key artifacts: those three run dirs (`metrics.json`, `manifest.json`, `config.yaml`, `predictions.jsonl`, `calls.jsonl`); EVREC proxies `A62|A63|A64|A52|A72/20261030_21324*` and `A71/20261030_213323` (ORACLE); `results/lme/_evrec/rules_classifier_s500.json`; discard dirs `A72/20261030_221842`, `A62/20261030_222746`, A47 `validation_failed` runs. Handoff summary `phase2_free_ultra.md` read last and disregarded as evidence.

Purpose: Can these phase-2 free-only real debug8 results be trusted as evidence for the stage goal? | Decision it feeds: may they be logged in EXPERIMENTS.md and used to choose next configs?

## Verdict
**TRUSTWORTHY WITH CAVEATS** — the three free-only real debug8 accuracies recompute as 6/8=0.75 with free reader+judge on every row, complete n=8 denominators, no PROXY components, and paid/validation_failed runs correctly excluded; they are usable as **screen-only** ledger rows (A11: no accuracy claim from debug8), not as a ranking or a closed D5 “no branch wins” verdict.

**n per arm:** A47/A72/A62 claimable real — in 8 / out 8 / excluded 0 (`n_errors=0`, `n_scored=8`). Headline delta: A47−A72=0, A62−A72=0 on identical item outcomes (wrong on `370a8ff4` TR and `0a995998` MS only); binomial SE at p=0.75, n=8 ≈ 15 pts — effect is within noise. **PROXY:** none on claimable real runs (`manifest.proxies=[]`); EVREC/ORACLE proxies are tagged and must stay out of accuracy columns.

Blocking, in order of impact:
1. None for logging the three free screens as non-claim rows.

(Process/caveat issues below are MAJOR, not blocking for a screen ledger line.)

## Issues

### #1 EVREC cannot falsify answer-side D4 branches — MAJOR
**What's wrong.** Phase-2 “no branch beat parent → skip D5 step 2” rests on EVREC ties at 0.875 for A62/A63/A64/A52/A71 vs A72. P-PROXY scores evidence-in-context and returns gold when evidence is present (`reader_raw`: `EVREC hit=True correct=True`). Changing `answer` to `G-TEMPORAL` / `G-AGG` / `G-CALIB` does not change that score. So EVREC is structurally blind to the D4 methods under test.

**Evidence.** Proxy metrics: `A62|A63|A64|A52/20261030_21324*` and `A72/20261030_213259` all `evidence_recall: 0.875`, `source_tag: EVREC`; `A71/20261030_213323` same with `source_tag: ORACLE`. Proxy predictions show FakeLLM gold copy, not temporal/agg prompts. Plan §2.2 and METHODS H-ROUTE still say keep a branch only if it beats the parent on its type — that needs an answer-sensitive measure (real debug8 or a different proxy). Only A62 got a free real run; A63/A64 did not.

**Why it matters for the goal.** Intent: “Branch test over classifier test; skip classifiers if no branch wins.” Declaring no win from EVREC alone overclaims and can wrongly kill D4/D5 before answer quality is tested. Severity lowered from BLOCKING → MAJOR because decision is screen logging, and free real A62 also tied A72 at 0.75 (partial corroboration for temporal only).

**How it arises.** EVREC was designed for retrieval screening (phase 1). Phase 2 reused it for answer/routing branches whose mechanism is mostly prompt/order overlays.

**Confidence.** High. Refute if an answer-aware step-1 table exists that this inventory missed.

**How to verify or refute.** Diff `answer` / prompts across A62 vs A72 proxy `predictions.jsonl` (expect identical FakeLLM bodies). Confirm A63/A64 have no free real debug8 folders. Refute if a per-type real or judge-based step-1 table shows a branch win.

**Fix direction.** Treat EVREC ties as “retrieval overlays did not lift evidence recall.” Do not close D4/D5 on that alone. If keeping the skip, say: “A62 free real did not beat A72; A63/A64 untested on real accuracy.” Optionally re-screen A63/A64 with free real (max_tokens≥1200) before phase 3 spend priorities.

### #2 Reader `max_tokens` mismatch across claimable free runs — MAJOR
**What's wrong.** A72 and A62 free success configs resolve `reader.max_tokens: 600`; A47 success resolves `1200` (after base.yaml bump for ultra reasoning). A62 TR `370a8ff4` hits exactly 600 out tokens and truncates mid-sentence; A47 TR used 792 tokens and finished (still wrong: ~12 vs gold 15).

**Evidence.** 
- `A72/20261030_230800/config.yaml` and `A62/…/config.yaml`: `max_tokens: 600` 
- `A47/20261030_231155/config.yaml`: `max_tokens: 1200` 
- `A62/.../calls.jsonl` line for `370a8ff4`: `"tokens_out": 600`; answer ends mid-phrase 
- `A47/.../calls.jsonl` same qid: `"tokens_out": 792` 
Current `configs/base.yaml` comments the 1200 headroom for ultra.

**Why it matters.** Unfair arm budgets on the compared variable’s sibling (reader length). Here all three still score 0.75 with the same two wrong items, so the headline tie is not an artifact of a false winner — but A62’s G-TEMPORAL test on TR is truncated and underpowered.

**How it arises.** Base max_tokens raised between A72/A62 (~23:09–23:11 UTC) and A47 (~23:13).

**Confidence.** High.

**How to verify.** Compare resolved `config.yaml` `reader.max_tokens` and `calls.jsonl` `tokens_out` per run. Refute if A62 TR finish_reason was not length / tokens_out < max.

**Fix direction.** Re-run A62 (and ideally A72) at 1200 before any “G-TEMPORAL does not help” process conclusion. Ledger rows must note max_tokens per run.

### #3 n=8, zero delta, single seed — MAJOR for ranking / NOTE for screen ledger
**What's wrong.** Accuracies are 0.75±~0.15 SE; item matrix is identical across A47/A72/A62 (6T/2F). No CI, one seed. Brief A11 forbids accuracy claims from debug8.

**Evidence.** Metrics all `n_correct: 6`, `accuracy: 0.75`. Per-item `judge_label` false only on `370a8ff4` and `0a995998` for all three arms.

**Why it matters.** Cannot choose a winner or claim frontier movement. Fine as “free ultra screen: all three 6/8.”

**Confidence.** High.

**Fix direction.** EXPERIMENTS row: Verdict Screen only / no claim; Notes must say n=8, free ultra, no ranking.

### #4 A62 call-count vs `calls.jsonl` mismatch — MINOR
**What's wrong.** Manifest `real_calls: 17`, `read: 9`; `calls.jsonl` has 16 lines (8 read + 8 judge). Predictions per-item `calls.read` sum to 8.

**Evidence.** `A62/20261030_230923/manifest.json` vs 16-line `calls.jsonl`.

**Why it matters.** Cost A9 / trajectory accounting slightly off; accuracy denominator unaffected.

**How it arises.** Likely an unlogged retry or counter path around length/reasoning (see `lme/llm.py` length retry). Not fully traced without runtime logs.

**Confidence.** Medium.

**Fix direction.** Trace `Budget.after_call` vs calls.jsonl append; reconcile before budget audits.

### #5 Paid and validation_failed runs must stay discarded — NOTE (clean)
**What's wrong.** Nothing — discard policy matches data.

**Evidence.** `A72/20261030_221842` and `A62/20261030_222746`: `reader_model` resolved to `nvidia/nemotron-3.5-super-vl` (paid id without `:free`), `fallback_used` true on A47 failed paid path. A47 `20261030_230216` etc. `status: validation_failed` / `n_errors≥1`. Claimable three all show `…:free` for reader and judge, `fallback_used: false`.

**Confidence.** High.

### #6 Rules classifier 0.54 — NOTE
**What's wrong.** Acc 0.54 on 500 is above chance (~1/6) and above the brief stop (<50%), but weak (KU recall ~0.10, SSA ~0.21). Step 2 correctly not run if no branch win — but see #1.

**Evidence.** `results/lme/_evrec/rules_classifier_s500.json`: `"n": 500, "accuracy": 0.54`.

### #7 Truncation / hollow TR / MS undercount (error analysis) — MAJOR (shared failure mode, not arm-specific inflation)
Open-coding (~24 item-reads across three arms):

| Type | Count (across 3×8) | Note |
|---|---|---|
| TR calendar wrong (~11–12 vs gold 15) or abstain with evidence present | 3/3 arms fail TR | A47 finished wrong; A62 truncated; A72 abstained (`infra_error` via `parse_fallback`) despite `recall_at_k: 1.0` |
| MS clothing undercount (1–2 vs gold 3) | 3/3 | Evidence present, reading fail |
| Preference long-form / parse_fallback | occasional | Still judged correct |
| ABS correct abstain | 3/3 | OK |

Not empty-output scoring, not denominator drops. Metric story matches raw answers.

## What I could not check
- Exact file hashes/mtimes and `git status` cleanliness (Ask mode blocked Shell). Risk: low for content audit; medium for reproducibility stamp.
- Whether A62’s 9th read was a failed HTTP attempt (no server logs). Risk: minor budget miscount.
- Human–judge agreement for Laguna on these answers (no labelled sample). Risk: MAJOR in general (#7 catalogue); here all arms share one judge so cross-arm compare is OK.
- Full METHODS card byte-check of every D4 prompt string vs INSTR_* (spot-checked G-TEMPORAL wiring in `prompts.py` / `route.py`).
- Browser report HTML rendering (not required for number trust).

## Ambiguities and questions
1. **May EXPERIMENTS.md get a phase-2 row?** Yes, as **Screen only / no claim** (like `s04-phase1-evrec-screen-v2`), after executor saves this audit and records CONFIRMED/REFUTED in `fix_plan.md`. Not TRUSTWORTHY absolute — WITH CAVEATS is enough for a non-claim screen row (phase 1 precedent). Do **not** log “A47=A72=A62 winners” or “D4 dead.”
2. **Is D5 step 2 skip final?** Ambiguous. EVREC-only: no. Free real A62: no lift vs A72 under truncated budget. A63/A64: unknown on real. Human/executor should decide whether skip stands or A63/A64 get one free real each.
3. **A47 vs A72 “tied” despite max_tokens gap:** Item outcomes match, so logging equal 0.75 screens is OK if max_tokens is noted.

## Outside the inventory
- Many earlier A47/A72/A62 timestamps (paid, failed, EVREC, fake) — expected; handoff discard list matches.
- Phase-2 EVREC JSON not copied into `results/lme/_evrec/table.md` (table is phase-1 only); scores live only under `results/lme/A*/20261030_21324*/`. Matters for discoverability.
- `phase2_free_ultra.md` executor note — pointer only.
- Current HEAD branch name still `s04-phase1-…` while phase-2 runs already exist.

## What I checked and found clean
1. Free models on every claimable prediction row (reader ultra:free, judge laguna:free). 
2. Denominator: 8 in = 8 out; accuracy recomputes 6/8 from `judge_label`. 
3. Same `sets/debug8.json` ids and `split_sha256` / `data_sha256` across the three. 
4. `proxies: []`, `placeholder: false`, `source_tag: null` on real claimable runs. 
5. Judge prompt pin `lme-official@9e0b455f…` shared. 
6. Dense backend `fastembed` / `BAAI/bge-small-en-v1.5` logged; A72 hybrid RRF as configured. 
7. Paid and validation_failed runs correctly non-claimable. 
8. No systematic empty outputs; n_errors=0 on claimable. 
9. Per-role costs present (read/judge; write 0). 
10. Rules classifier artifact present with n=500 confusion matrix.

---

**EXPERIMENTS.md:** Yes — one append-only **Screen only** phase-2 free-ultra debug8 row (A47/A72/A62 = 0.75, n=8, tag real/free, cite run ids + this audit), with notes: no claim; max_tokens 600 vs 1200; A62 TR truncated; D4 skip not proven by EVREC. No ranking / Winner / Dead for D4.

---

Verdict: **TRUSTWORTHY WITH CAVEATS** 
Blocking: **None** (for screen logging) 
Report path: *(Ask mode — not written; executor should save verbatim to)* `spec/stages/s04-advanced/audits/2026-10-30-audit-experiment-results-phase2.md`

**Next steps for executor:** (1) save report + sha256; (2) CONFIRMED/REFUTED in `fix_plan.md` for #1–#4; (3) optional append EXPERIMENTS screen row; (4) decide A63/A64 free re-run vs accept D5 skip with the wording in #1.
