# Paper quality gates — staged review checklist (actively applied)

Provenance: brainstorm by review subagent `ses_d7c6d36b8ffeo36cVc44yra435` (2026-12-17),
persisted here verbatim-in-substance. Sources it inspected: `audit/registry.md`,
`audit/00-summary.md`, `audit/minimal-audit-gates.md`, `audit/s15-s16-review.md`,
`audit/p4-rescore.md`. Registry is source of truth over older stage reports; claim IDs
must state their system (`F*` vs `C*` vs S16 numbering).

How to use — actively, not decoratively: run the stage table in §3 **after each build
stage below**, in build order. Every box ends in PASS (evidence path/command/output
recorded in `paper/docs/draft-v1-audit.md`), FAIL→fix before dependent writing, or an explicit
`[TBD: …]`/caveat in text. “Looks right” is not PASS. **BLOCKING** stops dependent
writing; **MAJOR** may be drafted around only with an explicit caveat/`[TBD]` and must
reach zero at final sign-off.

Build stages these gates guard: (0) `notation-and-names.md` → (1) `claim-evidence-map.md`
→ (2) `assumptions-and-caveats.md` → (3) `visuals-and-cases.md` → (4) `citations-todo.md`
→ (5) Setup draft → (6) Results draft → (7) Error-analysis draft → (8) Discussion draft →
(9) Related Work + Introduction → (10) Abstract (last) → (11) full-draft audit
(`draft-v1-audit.md`, §5 Q1–Q13).

## 1. Review dimensions / checks

### 1.1 Structure & thesis–claim–evidence alignment
- [ ] Diagnostic empirical paper, not SOTA-method paper: no “our method wins” framing;
      contribution = error-budget decomposition (retrieval ceiling → clean-oracle reading
      → distraction/presentation tax → reader-side recovery).
- [ ] Organized by claim, not chronology/lab diary (“then we tried…” = FAIL).
- [ ] One-to-one spine: every Abstract/Intro claim → numbered Result → table/figure →
      row in `paper/docs/claim-evidence-map.md` → Limitations sentence. No chain = cut/demote.
- [ ] Title/abstract/intro/conclusion claim strength identical. If Results say “mixed”,
      Abstract may not say “improves”.
- [ ] Negative/null results presented as findings (chrono-reorder null; read-time
      extraction does-not-pay narrow claim), not buried.
- [ ] Each Results subsection: question + licensing control first; closes with
      “what this does/does not show”. No implicit mechanism claims.
- [ ] Discussion introduces no numbers absent from Results; Related Work introduces no
      claims without `[CITE: …]`.

### 1.2 Controls & negative controls
- [ ] Every ceiling/oracle number: rendered-pack proof (0 empty bodies) **and** reader
      rerun on that exact pack. Pack-build PASS alone never licenses a score.
- [ ] Dose-0 ≈ gold-only within tolerance checked before any dose interpretation (S-1).
- [ ] Token-band check for presentation/distraction arms vs method pack (factorial was
      ~20% short → invalid); chrono-reorder cited only for position.
- [ ] No-context control reported with raw count wherever contamination/judge discussed.
- [ ] Length-matched rival flagged untested wherever listing-vs-CoT discussed
      (brief CoT 45.9 vs structured listing 159.9 tok_out; claim capped at
      “listing > *brief* CoT directionally”).
- [ ] Abstention safety reported wherever a recovery prompt is recommended; raw k/n only.
- [ ] Same-day/same-replicate pairing stated per paired delta; cross-date baselines
      labelled date-drift caveat, never pooled silently.

### 1.3 Statistics
- [ ] Unit = questions (n=35/61/30 as applicable), never replicate-rows (122 ≠ n).
      Every table: n_qid, n_reps, mean-of-reps vs single rep.
- [ ] qid-clustered bootstrap CIs on every headline delta; row-level CIs absent (retired).
- [ ] Paired-flip counts (W/L) beside every delta; mean delta alone insufficient.
- [ ] Noise floor: ≤3/35, ≤5/61, ≤3/30 = noise unless pooled/pre-registered (and pooled
      claims say so). Borderline cells (e.g. structured-listing+reasoning M +3.5
      mean-of-reps) not promoted to “adds”.
- [ ] Delta units unambiguous: correct-count delta on stated n vs percentage points —
      never bare “+23” without scale in caption. Mixed-unit prose = FAIL.
- [ ] Forking acknowledged: 97 dev architectures; exploratory vs confirmed tag per claim.
- [ ] Thin cells (`_abs`, preference, assistant type, per-type slices): raw k/n, no %
      headline, no CI theatre on n<~11.
- [ ] No averaging across S/M without showing both components.

### 1.4 Judge validity
- [ ] Judge defined once precisely (LLM judge; answer-only parsing; judge does **not**
      see scratchpad/listing; abstention-probe rule) and reused verbatim in Setup,
      Limitations, Appendix.
- [ ] V11 blind-agent 48/50 never called human ground truth; human spot-check stated
      incomplete wherever judge-scored numbers are headlined. No “judge-verified”.
- [ ] Differential judge bias open: paired-flip check listed as suggested/not-done, not
      assumed zero; load-bearing flip claims carry this sentence in Limitations.
- [ ] Parse-failure/fallback handling stated; counts if nonzero.

### 1.5 Cost accounting
- [ ] Every cost number: scope (usable vs attempts vs 429 vs cached/discarded),
      denominator (per-run/per-arm/per-question), judge calls counted or excluded.
      One scope per number; scopes never summed (gate G6).
- [ ] “0 tokens” rendered `not found`, never free. Missing historical logs marked not-found.
- [ ] Extraction cost from corrected usable counts (~535–541) / notes rows, not stale
      metrics files.
- [ ] Reasoning claims verified from call logs (requested on/off, nonzero reasoning
      tokens, body not dropped); old unverified reasoning runs never cited.
- [ ] Dirty-attempt arms flagged in cost scope even if accuracy usable.

### 1.6 Qualitative cases
- [ ] 3–4 REAL cases: multi-session counting failure; temporal failure fixed by listing;
      stubborn all-gold-in-pack failure; agent opened-gold-but-wrong.
- [ ] Each: question, gold answer, baseline answer, recovery-arm answer (or persistent
      failure), evidence actually rendered non-empty in the pack (per-case G0 re-check).
- [ ] Selection disclosed as illustrative, not prevalence evidence.
- [ ] No held-out case; no gold-empty-pack case; scratchpad shown only with
      judge-blindness caveat. Counting/temporal cases annotated step-by-step so failure
      is verifiably aggregation/order, not missing evidence.

### 1.7 Related-work positioning
- [ ] Every external claim = `[CITE: topic — claim]` in v1; zero fabricated refs/venues/
      years/numbers. `paper/docs/citations-todo.md` owns resolution.
- [ ] Distinguishes long-context reading vs retrieval/packing vs agent navigation vs
      memory-write extraction; states which budgets this paper does/does not move.
      No “first/no prior work” without resolved citation.

### 1.8 Limitations honesty
- [ ] Explicit sentences (not footnotes): small n; replicates non-independent; LLM judge
      + incomplete human spot-check; synthetic benchmark, session-level gold ≠ usable
      evidence; free-model route drift/quota; secondary-reader route gone (historical
      only); confirmation set multiply reused; pending reruns listed.
- [ ] Each limitation tied to the claim it weakens (claim ID named). Generic filler = FAIL.
- [ ] Irreducible limits separated from fixable pending work (`[TBD]`); neither disguised
      as the other.

### 1.9 Reproducibility
- [ ] Frozen state named: master `c02f9203` only for v1; parallel/other-state runs
      explicitly skipped in one Setup sentence.
- [ ] Every number in claim-evidence-map: run id, pack/prompt/reasoning, judge rule/mode,
      set status, validity class (VALID / LEGACY_REAL / INVALID_ACCURACY / EXCLUDED).
- [ ] Ledger totals (910: VALID 390, LEGACY_REAL 88, INVALID_ACCURACY 49, EXCLUDED 383)
      cited as snapshot; regenerated, never hand-edited.
- [ ] Held-out 110: single “reserved, never opened” statement; no statistics/examples/
      per-type claims anywhere (grep-verified).
- [ ] Tables generated/checked against artifacts (`audit/recompute/check_tables.py`).

### 1.10 Readability / jargon / formatting
- [ ] Main body §§1–7 free of repo jargon: no s14/s15/s16, A72/A75, CUR, TEMP, SCRATCH,
      WORDS, FREE-COT, G0/G3, X1/X2, union61, fresh_v1/fresh_v2. Mapping only in Appendix.
- [ ] Trap words checked individually (“current” as a prompt name, setting letters used
      as names). Paper names from `paper/docs/notation-and-names.md` used consistently;
      acronyms + S/M settings defined operationally at first use.
- [ ] ~12–14pp single-column equivalent; captions carry n/units/CI method.
- [ ] Typesetting deferred; spelling sweep only after validity gates pass.

### 1.11 Claim-specific wording watchlist
- [ ] F1 split by setting everywhere; never unqualified “retrieval is solved”.
- [ ] F2 side-by-side: pilot +1 [−3,+5] (noise, S-only) and confirmation +23 [+13,+33];
      pooled secondary only. Never “untouched” (leak-clean but 66 exposed sessions);
      TVD 0.026 shown against cherry-picking charge.
- [ ] F3/stronger-reader: helps mainly M; historical only; route gone; no substitute.
- [ ] F4 narrow: read-time extraction on the 30-question subset loses to the structured-
      listing baseline at ~535–541 usable extract calls; write-time accuracy
      invalid/unproven. General “write-time extraction doesn’t pay” = FAIL.
- [ ] Reasoning-low: off mean 31.0 vs low 38.0 (paired +5/+9, verified); high = 1 rep
      diagnostic; fresh reasoning-alone confirmation missing; official check file still
      missing; structured-listing+reasoning adds ~nothing on confirmation cells.
- [ ] Agents: as-stated navigation-only claim invalidated; recomputed counts used;
      forced-open untested, typed anatomy not done — marked not-checked.
- [ ] Mechanism: “listing > brief CoT directionally” only; length-matched CoT rival named.
      Generic-scratchpad abstention risk: pooled-11 over-answer 5/11 vs 3/11,
      Δ+2 CI [0.5,4]; full 23-question pool pending → caveat rides every recommendation.
- [ ] Chrono-reorder (real pack, 0 empty): usable null. Gold-fill/dose/factorial
      absolutes: `[TBD: pending fixed rerun]` only.

## 2. Silent killers

| # | Killer | How it slips in | Gate |
|---|---|---|---|
| K1 | Builder-bug scores quoted as ceilings (unpadded `s{i}` vs `s000`; 30–31 empty; 28/61 affected). Fixed `c3f84a05`, rebuilt packs pass G0, reader reruns NOT done | Copying old stage tables | BLOCKING: every such cell `[TBD: pending fixed rerun]`; claim-map validity class |
| K2 | Dose-0 negative control ignored (31.0 vs gold-only 45 → curve uninterpretable) | Dose figure without dose-0 anchor | BLOCKING stop S-1 |
| K3 | Hard-vs-random filler confound (hard packs also missing filler bodies, 33 vs 0) | Citing −1…−3 as “hard distractors don’t matter” | BLOCKING for that claim |
| K4 | Token-band miss (~20% short factorial) as matched test | Table without tokens_in column | MAJOR: token column or chrono-only claim |
| K5 | Confirmation set called pristine/untouched; 66 exposed sessions hidden; pooled headline hides pilot/confirmation disagreement | Abstract “confirmed on held-out fresh set” | BLOCKING wording S-2 |
| K6 | Replicates as samples (n=122), row-level CI, ≤noise deltas headlined | “consistent across 122 runs” | BLOCKING stats S-4 |
| K7 | Stale metrics file (variant B metrics n=8 vs notes n=30; notes are truth) | Cost table from metrics json | MAJOR: G3 n-lint (S-7) |
| K8 | Label/bucket validity (agent bucket mislabel; query-check label drift) | Bucket names as ground truth | MAJOR: recompute from raw events (G4) |
| K9 | Cost-scope summing; 0-token = free; judge calls dropped | Single “total calls” in abstract | MAJOR: G6 scope per number |
| K10 | Judge overclaim (V11 dressed as human accuracy; judge “saw reasoning”) | “human-validated judge” | BLOCKING wording S-5 |
| K11 | Historical stronger reader in present tense; substitute implied | ERN/NEM table without era label | MAJOR: historical tag everywhere |
| K12 | Mechanism overreach from length-mismatched brief CoT; recovery recommended despite abstention signal | “the listing itself is the active ingredient” | MAJOR: rival + abstention k/n same paragraph |
| K13 | Reasoning overreach: high promoted from 1 rep; unverified old runs cited; rescore cited as official check | “reasoning helps (high)” headline | MAJOR (K13) |
| K14 | Write-time claim from read-time data; invalid/proxy scores ranked | “extraction at write time doesn’t pay” | BLOCKING scope S-3 |
| K15 | S/M pooling masking F1 split / F2 composition; post-hoc “explained” arithmetic as causal | Single pooled numbers | MAJOR: side-by-side columns |
| K16 | Jargon leakage incl. trap words | Table headers copied from repo | BLOCKING grep Q10 |
| K17 | Fabricated/thin citations | Fluent Related Work before verification | BLOCKING: `[CITE: …]` only |
| K18 | Held-out leakage by accident (statistics/examples) | Copy from parallel-run notes | BLOCKING: single statement; grep |
| K19 | Parallel-run leakage (non-`c02f9203` numbers imported) | “since we’ll rerun anyway” | MAJOR: frozen-state sentence; claim-map run IDs resolve |
| K20 | Unit/scale drift (counts vs points vs %; mean-of-reps vs single rep mixed) | Delta column without caption | MAJOR: caption audit Q6 |
| K21 | Cherry-picked case (gold not rendered); text/table mismatch; CI in table absent in abstract; figure from superseded run | Hand-typed tables | MAJOR: scripted reconciliation Q1–Q13 |

## 3. Staged audit plan (run in this order; evidence → `paper/docs/draft-v1-audit.md`)

| Stage | After completing | Checks (blocking *) | Evidence of PASS |
|---|---|---|---|
| 0 Freeze & notation | `notation-and-names.md` | Frozen commit `c02f9203` + skip-parallel sentence; plain-language paper names; banned-jargon list incl. trap words; held-out statement drafted. *No paper name collides with a banned ID in §§1–7 sense* | Read notation file; banned-list logged |
| 1 Claim-evidence map | `claim-evidence-map.md` | Per claim: run id, pack/prompt/reasoning, judge rule/mode, set status, validity class, exploratory/confirmed tag. *Claim resting only on INVALID/EXCLUDED, old gold-fill/dose absolutes, write-time accuracy, runnable stronger-reader, or agents-as-stated → FAIL/rewrite*. F2 side-by-side + F1 split locked | Cross-check vs `audit/registry.md` cite/do-not-cite tables |
| 2 Assumptions & caveats | `assumptions-and-caveats.md` | Judge definition, noise floors, replicate non-independence, cost scopes, 66-exposure, route-gone, synthetic construct, route drift — as citable sentences. *Missing judge-blindness or replicate sentence = BLOCKING for all later writing* | Tick per sentence; later paste, don’t paraphrase |
| 3 Visuals & cases | `visuals-and-cases.md` | *Per-case G0 (0 empty, gold rendered)*; token columns; CI method in captions; n_qid stated; cost scope labels; variant costs from notes n=30. *Any figure from invalidated pack = BLOCKING* | `python audit/recompute/minimal_gates.py`; `audit/recompute/check_tables.py`; per-case render proof |
| 4 Citations todo | `citations-todo.md` | Every external claim = `[CITE: topic — claim]`; *zero fabricated refs (BLOCKING)* | Placeholder count = external-claim count |
| 5 Draft Setup | §3 | Definitions match Stage 2 verbatim; held-out single statement; frozen/skip-parallel sentence; *no banned jargon (BLOCKING)* | Grep Q10; cross-read vs claim-map provenance |
| 6 Draft Results | §4 | Per claim: licensing control beside delta (dose-0 anchor or `[TBD]`), paired flips + qid-clustered CI, noise-floor language, S/M split, pilot/confirmation side-by-side, historical tags, narrow extraction scope, rep-labelled reasoning, recomputed agent counts. *Stops S-1…S-6* | Q1–Q9 reconciliation; W−L = delta |
| 7 Draft Error analysis | §5 | Taxonomy = recomputed buckets (never-opened / opened-not-cited / opened-cited-wrong; ALL/PARTIAL/ABSENT × S/M); *no bucket-name-as-truth*; abstention k/n raw; cases tied to taxonomy cells; forced-open/anatomy marked not tested/not done | Counts sum to failure totals |
| 8 Draft Discussion | §6 (+§7) | Every Stage-2 limitation present, tied to its claim; rivals named (length-matched CoT, differential judge bias); recommendations carry abstention caveat; *no new numbers (BLOCKING)* | Discussion numbers ⊆ Results numbers |
| 9 Draft Related Work + Intro | §§2, 1 | Intro strength = Results strength (mixed F2, narrow F4, agents-as-stated withdrawn); *pooled-only F2 anywhere = BLOCKING*; external claims still `[CITE: …]` | Abstract↔Results↔Intro sentence comparison |
| 10 Draft Abstract (last) | Abstract | *Every number traces to a Results cell with CI/n (BLOCKING)*; no ceiling without `[TBD]`; no untouched/human-validated/SOTA words | Q2/Q11 trace per abstract number |
| 11 Full-draft audit | `draft-v1-audit.md` | Hostile + reconciliation pass; jargon/held-out greps; TBD/CITE inventory; ledger snapshot dated; §5 Q1–Q13 | Audit file: check, evidence, verdict; zero open BLOCKING |

### Hard stop conditions (stop, don’t caveat-and-continue)
- **S-1 Dose/gold-fill:** dose-0 control fail or rerun pending → no dose/factorial/gold-fill absolutes, no “gain disappears with fillers” arithmetic. Only `[TBD: pending fixed rerun]` + chrono-reorder null.
- **S-2 Fresh set:** “untouched/pristine/confirmatory held-out” for the confirmation set → stop; rewrite side-by-side with 66-exposure sentence.
- **S-3 Extraction:** any write-time accuracy claim, or invalid/proxy scores ranked → stop; narrow to read-time cost claim.
- **S-4 Statistics:** headline delta without qid-clustered CI + paired flips, or n from replicate rows → stop; recompute first.
- **S-5 Judge:** human-ground-truth/human-validated phrasing → stop; blind-agent + incomplete spot-check.
- **S-6 Provenance:** number lacking run/pack/prompt/reasoning/judge/set/validity in claim-map → stop citing it.
- **S-7 Cost n mismatch:** metrics n ≠ notes n ≠ predictions n → stop; notes/raw predictions win.

## 4. Hostile-reviewer attacks → pre-empting sentence/table

1. “Your perfect-retrieval ceiling is from a buggy pack that dropped gold.” → Setup/Results
   disclosure box (bug, empty-body counts, rebuilt packs pass G0, reader rerun pending);
   ceiling cells `[TBD: pending fixed rerun]`; pack-validity table.
2. “You cherry-picked the fresh set where the listing prompt works.” → Side-by-side table:
   pilot +1 [−3,+5] vs confirmation +23 [+13,+33], pooled secondary, TVD 0.026,
   “leak-clean but 66 sessions exposed, multiply reused — not untouched”.
3. “Gains are output length, not listing.” → 45.9 vs 159.9 tok_out; length-matched CoT
   untested rival; claim capped at “listing > brief CoT directionally”.
4. “The recovery prompt worsens abstention.” → Raw-k/n safety table (generic scratchpad
   5/11 vs direct 3/11, Δ+2 CI [0.5,4]); full 23-question pool pending; caveat in every
   recommendation sentence.
5. “n=35, replicates faked as n=122, deltas are noise.” → n_qid + reps + W/L + clustered
   CI in every table; noise-floor sentence; ≤3/35 labelled noise in text.
6. “LLM judge grading its friends; no human check.” → Answer-only judge never saw the
   scratchpad; abstention rule; V11 blind-agent 48/50 not humans; spot-check incomplete;
   differential-bias check open.
7. “Stronger-reader comparison is vaporware — that route is gone.” → Historical-only tag
   on every such cell + “free route discontinued; no substitute; frozen historical evidence”.
8. “Extraction conclusion is stale-file arithmetic / wrong scope.” → Cost table footnoted
   to notes (n=30; stale metrics n=8 discarded), usable ~535–541, scope labels; narrowed claim.
9. “Your own logs say agents opened gold and still failed.” → Recomputed
   never-opened/opened-not-cited/opened-cited-wrong table; navigation-only claim withdrawn;
   forced-open/anatomy marked not tested/not scored.
10. “97 architectures forked; one lucky pooled CI; S and M differ.” → Exploratory/confirmed
    tags; S/M split columns; pooled never alone; Limitations: synthetic construct, route
    drift, small n.

## 5. Scripted quantitative reconciliation (Stages 3, 6, 10, 11; 0 LLM calls)

Entry points: `python audit/recompute/minimal_gates.py`,
`python audit/recompute/check_s16_packbug.py`, `python audit/recompute/check_tables.py`,
`python paper/scripts/audit_paper.py` (paper-side greps/inventories built with this draft).
Record outputs in `paper/docs/draft-v1-audit.md`.

- **Q1 Number→source:** every numeral in tables/abstract resolves to a claim-map row
  (run id + validity class). Unresolved numeral = FAIL.
- **Q2 Text↔table↔abstract:** every delta/CI/n token in prose matches exactly one table
  cell (value, CI, n, unit). Discussion/Abstract numbers without a Results source = FAIL.
- **Q3 Paired baseline:** paired arms share pack/prompt/reasoning/judge/set/rep pairing;
  tokens in/out (reasoning where relevant) printed side-by-side; cross-date flagged.
- **Q4 CI presence:** headline deltas all carry qid-clustered CI; no delta-without-CI cells.
- **Q5 n correctness:** metrics n = notes rows = predictions rows per cited run (G3);
  table n = qids, reps a separate column; thin cells raw k/n.
- **Q6 Unit audit:** each delta labelled count-on-n or points; % recomputed from counts;
  mixed units in one column = FAIL.
- **Q7 Cost scope labels:** scope + denominator per cost cell; no summed-scope totals;
  bare “0 tokens” must read `not found`; judge calls counted or explicitly excluded.
- **Q8 TBD/CITE inventory:** every `[TBD: …]`/`[CITE: …]` listed; each TBD maps to a
  pending item with owner/next step (fixed-pack reruns, 23-question abstention pool,
  high-rep2 + fresh reasoning confirmation, forced-open, typed anatomy, human spot-check).
- **Q9 Flip arithmetic:** W−L = delta; W+L ≤ n_qid; mean-of-reps reconciles with per-rep
  counts (reasoning off 32/30, low 37/39 → means 31.0 vs 38.0).
- **Q10 Jargon grep §§1–7 only:** banned repo IDs + trap-word review (“current” as a
  name; paper-name vs `notation-and-names.md` mismatches). Appendix exempt.
- **Q11 Forbidden-phrase grep §§1–7:** `untouched|pristine|human-validated|human ground
  truth|state-of-the-art|SOTA` and write-time/held-out-result phrasings — each hit
  cleared or rewritten.
- **Q12 Ledger snapshot:** ledger totals carry regeneration date/commit; counts match file.
- **Q13 Case provenance:** each case qid → pack render proof (gold non-empty), run id,
  verbatim answers; no held-out qids by construction.

## 6. Explicitly NOT in v1 (skip list — parallel work stays parallel)

- No new experiments/reruns/LLM or judge calls: fixed-pack reader reruns, length-matched
  brief CoT, full 23-question abstention pool, high-rep2 + fresh reasoning confirmation,
  forced-open agent test, typed failure anatomy, human judge spot-check all stay `[TBD]`.
- No held-out access/statistics/examples — statement only.
- No parallel-run/other-branch numbers; frozen `c02f9203` only, with skip sentence.
- No paid-model substitution for the discontinued reader route; no present-tense claims.
- No typesetting/LaTeX polish or figure beautification in v1; no resolving `[CITE: …]`
  by memory. No new arms to “fix” weak cells. No editing frozen stage reports/history.
- No SOTA/method-superiority framing; no external leaderboard without resolved citations.

## 7. Severity & sign-off (“v1 done” requires ALL)

Severity: **BLOCKER (P0)** invalidates a cited number/claim or violates a hard constraint
(gold-empty pack cited; pooled-only F2; untouched-confirmation-set wording; human-judge
claim; write-time extraction accuracy; replicate-n; missing provenance; fabricated
citation/number; held-out leakage; banned jargon in §§1–7) → stop, fix, re-run §5.
**MAJOR (P1)** weakens if uncaveated (missing CI on secondary cell; cost-scope ambiguity;
unnamed mechanism rival; missing historical tag; stale-metrics use; bucket-name trust;
thin-cell % headline) → fix or explicit caveat/`[TBD]`; zero unresolved at sign-off.
**MINOR (P2)** readability/consistency; **NIT (P3)** typography — log and accept explicitly.

Sign-off requires: zero BLOCKERs and zero MAJORs open; `paper/docs/draft-v1-audit.md` records
per stage 0–11 the checks, commands, evidence paths, verdicts (no bare assertions);
§5 Q1–Q13 PASS on final text (abstract included, written last); §4 attacks each have their
pre-empting sentence/table present; claim-evidence-map complete with tags and dated ledger
snapshot; grep-verifiable: F1 split, F2 side-by-side, narrow F4, historical stronger-reader,
rep-labelled reasoning, recomputed agent counts, abstention k/n; Limitations complete and
claim-tied; held-out statement single and clean; frozen-state/skip-parallel sentence present;
remaining MINOR/NIT logged with accept decisions; typesetting + citation resolution listed
as post-v1 work, not silent gaps.
