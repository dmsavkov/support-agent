# START HERE — the whole project in plain English

*Written for a smart 18-year-old who has never seen this repo. Read top to bottom, ~15 minutes. Technical words are defined at first use or in the legend box in §1 — if a word is new to you, check there first. Numbers come from `audit/master-stress-table.md` and `paper/data/numbers.json` (recomputed from raw run files, 0 new model calls).*

---

## 0. The one-sentence story

**We took a cheap AI model, gave it a human's entire chat history with an AI assistant, asked questions whose answers hide somewhere in that history, and measured — stage by stage — exactly where it fails: finding the right pages, or reading them once found.**

That distinction ("finding vs reading") turned out to be the whole discovery: **on short histories the model usually *has* the right pages and still answers wrong. On long histories it's about half-and-half. And the cheapest fix that measurably helps is not finding more pages — it's making the model list-dates-and-events before answering.**

---

## 1. The setup, with an analogy

Imagine a person who has chatted with an AI assistant for **years**: hundreds of separate conversations (we call each conversation a **session**). Now someone asks: *"When did we move the meeting about the visa application, and what did we decide?"*

The answer exists somewhere in those hundreds of sessions. Nobody can paste all of them into the model — too long. So the system works in 5 steps:

```
Step 1  RETRIEVE   A search picks the 5 (or 10) most likely relevant sessions.
                   This bundle of picked sessions is called a PACK.
Step 2  PROMPT     The pack + the question are handed to a reader model
                   (in our runs: a free budget model, "Nemotron"). The prompt
                   tells it HOW to answer (see §4).
Step 3  ANSWER     The model replies "ANSWER: ... / EVIDENCE: <session ids>".
Step 4  JUDGE      A second model checks: does the ANSWER part match the
                   benchmark's correct answer? Yes/no. (It never sees the
                   model's reasoning — only the final answer.)
Step 5  SCORE      1 point if the judge says yes, 0 if no. We count points.
```

Two more words you'll need:

- **Gold sessions** = the sessions the benchmark creators marked as *truly containing the answer*. If the pack happens to include all gold sessions, we say the question's evidence status is **ALL**; some gold missing = **PARTIAL**; none = **ABSENT**. This grading is done afterwards, by us, purely to diagnose: *was the failure because the right pages weren't shown (finding problem), or because they were shown and still misread (reading problem)?*
- **Legend (codes used throughout this pack):** *token* = one unit of model text (output tokens ≈ words generated); *LLM* = large language model (the reader/judge AI); *pooled* = all cells' wins/losses added into one total (pre-declared for the confirmation contrast — always read the per-cell numbers too); *oracle pack* = show only gold sessions; *dose/gold_fill* = controls adding random filler sessions to gold (dose0 = gold, zero fillers); *top-5/top-10 pack* = repo codes A72/A75; *union61* = the 61-question development set, *fresh_v1/fresh_v2* = pilot/final-exam sets; prompt codes CUR=direct, TEMP=structured listing, SCRATCH=generic scratchpad, FREE-COT=brief step-by-step; readers NEM=`nvidia/nemotron-3.5-super-vl:free`, ERN=`baidu/ernie-5.5-flash-preview:free` (historical); *harness* = our plumbing code (retrieval/prompt/scoring); *compose* = writing the final answer from extracted notes; *cell* = one (set × pack × reader) slice of results.
- **Abstention questions (`_abs`)** = trap questions whose correct answer is "I don't have enough information." A good model should refuse to guess. If it invents an answer, that's an **over-answer**.

The benchmark is **LongMemEval**: 500 questions built from synthetic (made-up but realistic) long chat histories, with gold sessions annotated. Short histories have ~45 sessions each (**S**); long histories have ~500 (**M**).

## 2. The four exam papers (question sets)

You cannot judge methods on questions people have already tuned on, so the 500 questions were split — like a teacher keeping a test sealed:

| Set | Size | Role in this project | Honest label |
|---|---|---|---|
| Development set | 61 | The **playground**: most experiments ran here. Heavily reused, so results here are *exploratory* (clues, not proof). | "training questions" |
| Pilot set | 40 | An early *test*: first confirmation attempt. Later found to be **contaminated** (its questions/sessions had leaked into earlier tuning), so it was retired. | "retired mock exam" |
| Confirmation set | 70 (35 short + 35 long) | The **real final exam**, drawn after methods were frozen. Leak-checks show no gold leaked into prompts, but it has been *reused* in later studies, so it's "clean but exposed" — not pristine. | "the final exam" |
| Held-out set | 110 | **Sealed. Never opened, never read by anyone on the project.** Exists only so a future honest test is possible. | "sealed vault" |

Rule we followed throughout: **a claim is only as strong as the set it was tested on.** Playground results = hints. Final-exam results = evidence.


### Landscape & scope matrix — what was tested, blocked, or deferred

Benchmarks actually scored: **LongMemEval only** (short + long histories, §2). LoCoMo, LegalBench-RAG, and robustness slices (`d12`/`date_shift`) were used only as proxy/screening material in early stages and are **excluded** from all conclusions; newer benchmarks (BRIGHT/MemTrace/AMA-Bench) were never run.

| Method family (7-part taxonomy) | Tested in S11–S16 (scored) | Blocked / diagnosed in S01–S10 | Deferred / future work |
|---|---|---|---|
| 1. Retrieval & pack size | Hybrid top-5/top-10 packs; 2×/4× expansion (R2) | Dense encoders truncate at 512 tokens — 93.7% of units exceed the window (see diagnostic below) | Chunked dense retrieval (S4 screen) |
| 2. Presentation & order | Chronological reorder (null, R4); slim fixed dose/filler controls (R3) | Pre-fix factorial packs dropped gold bodies (invalid) | Full dose curve + position factorial on fixed packs |
| 3. Reader prompting | Direct vs listing/scratchpad/wording/brief & length-matched CoT (R5–R6) | — | Length-matched arm on final exam |
| 4. Native reasoning | Off/low/high on dev set (R7) | Older reasoning logs unverifiable (no token fields) | Final-exam confirmation |
| 5. Read-time extraction | X1/X2 per-session extraction (R8: rejected on cost) | — | Compose-stage fixes (X3+) |
| 6. Write-time memory | **Not scored** (invalid generation) | Structured-output parse/truncation collapse on the free reader (see below) | W1 with a structured-output-capable writer |
| 7. Agents & query rewriting | Tool agents G0/G3 (R9); query variants Q1/Q3/Q4/Q5/Q7 (R10) | — | Forced-open-gold test; Q2/Q6/Q8 |

## 3. How every experiment works (the one rule that matters)

Every experiment is a **paired comparison**: two runs on *exactly the same questions with the same pack*, differing in exactly one thing (the prompt, the pack order, the reasoning setting...). Then we count flips:

- **Win** = treatment got it right, baseline got it wrong.
- **Loss** = treatment got it wrong, baseline got it right.
- **Net** = wins − losses = the score difference, nothing more mysterious.

**Noise rule.** With only 35–61 questions, a net difference of 2–3 can happen by luck alone (rerunning the *identical* setup flips a few questions, because the free models are not perfectly deterministic). So we pre-committed: **net ≤3 (of 35), ≤5 (of 61), ≤3 (of 30) = noise, no matter what.** Replicates (same run repeated) measure that luck; they do *not* create new questions.

**Paired baseline** simply means "the control run described above." **CI** (confidence interval) is the range the true difference plausibly lies in; if it includes 0, "no effect" is still possible.

## 4. The prompts (the "how to answer" instructions tested)

All prompts show the same pack and ask for `ANSWER:` + `EVIDENCE:`. They differ only in step 2's instructions:

| Name | Plain-English instruction | Why test it |
|---|---|---|
| **Direct** | "Answer from the records. If missing, say you don't know." | The plain baseline. |
| **Structured listing** | "First, *list* the relevant dated events in a REASONING section, compute time differences, then answer." | Forces the model to write evidence down before answering — like making a student show working. |
| **Generic scratchpad** | Same listing idea, without the temporal/dated framing. | Is it the *listing* or the *date wording* that helps? |
| **Wording only** | Temporal phrasing, but no listing step. | The control for the row above. |
| **Brief step-by-step** | "Think step by step" (short). | Is any deliberation enough? |
| **Length-matched step-by-step** | Step-by-step, but pushed to write *as much* as listing does (~160 tokens). | The strong control: if mere verbosity explained listing's gain, this should match it. |

Separate lever: **native reasoning** — a model setting (`low`/`high` effort) that lets the reader "think harder" internally before answering, tokens counted separately.

## 5. Execution timeline — what actually happened, stage by stage

Stage numbers are internal batch labels. **Before S11 (S01–S10):** exploratory screening (~97 configurations, proxy/small slices) that locked the clean protocol above — its accuracy numbers are *not* revived here (the S12 abstention-rule change alone moved hard30 from 16/30 to 11/30, so eras are incomparable). Screening surfaced two concrete failure modes worth keeping: **(i) Silent 512-token truncation** — the dense encoders used early (`bge-small`, `ms-marco-MiniLM`) have a 512-token window, but 93.7% of session units exceed it, so most sessions were seen only through their first 512 tokens. That is a plausible contributor to dense retrieval trailing BM25/hybrid on long histories and to missing-gold failures there (gold-offset — where in the session the evidence sat — was never measured, so this stays a diagnostic, not a scored claim). **(ii) Write-time parse collapse** — write-time variants (A59/A61) failed on structured-output generation with the free reader (A59-pre: 26 parse failures, 17 truncations on debug8), so their accuracy is invalid/unproven — a *generation-format* failure, not a conceptual refutation of write-time memory.

In human terms for S11–S16:

1. **S11 — First honest baseline, after a wide search.** ~97 retrieval architectures were screened; the winners carried forward were hybrid top-5 (A72) and top-10 (A75) packs. Built the pipeline (retrieve → prompt → judge), ran the plain direct prompt on short and long histories. Established: scores are low (~40–60%), and failures are everywhere. *Lesson: we needed diagnosis, not vibes.*
2. **S12 — Reader and abstention fixes.** Bug-fixes to prompting and to scoring: abstention credit was restricted to `_abs` trap questions only — this single rule change moved the hard-30 baseline from 16/30 (old rule) to 11/30 (new rule), so old-rule and new-rule scores are **not comparable** (about half the ledger's numbered rows predate the rule). *Lesson: a chunk of early "model failures" were actually harness (our plumbing) failures.*
3. **S13 — Robustness diagnosis.** Systematically bucketed failures: empty-by-choice answers, lossy notes, composition mistakes. A consequential decision also happened here: making structured listing (TEMP) the default was tested and judged **fragile — 'NO'**, hinging partly on one contested trap item. *Lesson: most one-off failures were models producing thin/lossy evidence notes — a reading problem, not a search problem.*
4. **S14 — Closeout: the error budget.** The decomposition (§1): split every failure by ALL/PARTIAL/ABSENT gold. On the final exam, short-history failures were mostly ALL-gold (10 of 14) — the pages *were* there. On the pilot set, listing showed no gain (+1, noise); on the confirmation set it showed +23 pooled. Official verdict became **mixed, reported side-by-side** (the earlier 'refuted' label was itself revised; the pooled +23 is secondary, not the headline — see R5 for its reader split). A second, once-free reader model (ERN) was noted as helping mainly on long histories — but its free route was **discontinued**, so all ERN results are historical only.
5. **S15 — Confirmation attempts.** Tried to measure ceilings with "oracle" packs (§6). Afterwards, during the audit, a builder bug was found (see §8) that invalidated those absolute scores — the claims were retracted in the registry, not quietly edited.
6. **S16 — Presentation study + repair.** Re-ran controls on **rebuilt, fixed packs** (#41: dose/gold-fill cells), tested listing vs length-matched deliberation (#43), replication of reasoning high (#43), partial abstention pool (#43), agents and extraction audits. This is the state summarized in §6–§9.

Total evidence base: **910 recorded runs**, of which only **390 VALID** (+88 legacy-real) count for accuracy; 49 are invalid-accuracy (real calls, unusable scoring — cost kept, accuracy discarded) and 383 had no real model calls at all (dry runs/tests). That filtering is itself one of the findings: *most runs in a messy project should not be quoted.*

## 6. Results — family by family (supports / rejects / limits)

| # | What was tested | Verdict | The numbers (paired, same questions) |
|---|---|---|---|
| R1 | **Is finding the bottleneck?** (short histories) | **REJECTED** for short histories | On the final exam (short, direct): of 14 failures, **10 had ALL gold sessions in the pack** (one of the 14 is an `_abs` trap; excluding traps: 9 of 13 — direction unchanged). The pages were shown; the model still missed. |
| R1b | Same question, long histories | **MIXED** — finding still matters | Of 20 long-history failures, only ~10 had ALL gold; ~half lacked some/all gold. Reading *and* finding both fail here. |
| R2 | **Show more pages** (double/quadruple the pack) | **REJECTS "more is better"** | Coverage of all-gold questions rose 47→52→58 of 61, accuracy stayed 37→38→37 (noise; historical ERN reader, 10-session base pack). More pages ≠ more correct. |
| R3 | **Oracle ceiling**: show *only* gold sessions | Diagnostic only, inflated | +13 vs the 10-page pack (primary reader). Looks huge, but the pack is tiny and 100% relevant — a structural giveaway. With random filler pages added back on rebuilt packs (5-session pack baseline = A72, a *different* baseline than the 10-page oracle comparison — do not mix): gold-only 45 → gold+fillers **41.0** → gold-first+10 random **40.5** → zero-filler control reproduces gold-only (**44.0**, gate PASS). Directionally most of the oracle gain does not survive fillers; the drops vs gold-only are within the ≤5 noise floor (dose10−dose0 −3.5, CI includes 0). |
| R4 | **Pack order** (chronological vs retrieved order) | **NULL** | Same sessions, same tokens, reordered: direct −3.0, listing +1.0 (both inside the ≤5 noise floor). Don't spend on reordering. |
| R5 | **Structured listing prompt** (final exam) | **SUPPORTS, pooled only** | Confirmation set, 6 cells pooled: **+23 net, interval [+13,+33] excludes 0** — split by reader: current reader (NEM) +11 over its 3 cells, historical ERN +12 over its 3 (ERN cannot be re-run; half the pooled evidence is historical). Long-history questions count more than once across pack variants (M-weighted pooling, disclosed in the paper). But every single cell is small (+2…+6 of 35, individually noise), the pilot set showed +1 (noise), and listing costs **~5× the output tokens** (~160 vs ~30/question). One honest sentence: "a real but small pooled gain, not yet a per-setting guarantee." |
| R6 | **Is it just verbosity / generic thinking?** (development set only) | **Verbosity rival: not supported on dev** | Brief step-by-step: 32.5. Length-matched step-by-step (same ~160 tokens as listing): **34.0** vs direct 35.0 — no recovery of listing's small dev mean (36.5, itself within noise). Generic listing without date framing: 37.0 (noise vs listing 36.5). Scope note: no length-matched arm was run on the final exam, so this controls the *dev* mechanism question, not the fresh pooled claim directly. |
| R7 | **Native reasoning effort** (playground, 10-page pack) | **SUPPORTS low; high adds little** | Reasoning off: 31.0 → low: **38.0** (+7 mean; replicates +5, +9) → high: **39.5** (replicates 40, 39). Mean-based intervals exclude 0 for low/high vs off (rep1 low is exactly at the ≤5 floor, its paired interval touches 0); high-vs-low is noise. Final-exam confirmation now exists for low on one cell (#54): fresh_v2 medium/long 5-session pack, low 21.5 vs off 14.5 (**Δ+7.0, CI [+3.5,+11.0]**, same +7 as dev) — scored with a VL judge fallback during an Ultra outage, with Ultra re-judging of the baseline answers agreeing 49/49, so the delta is not a judge-swap artifact (disclose the fallback wherever cited). Reasoning tokens verified in logs (dev low ≈557/q; fresh low ≈429/q). |
| R8 | **Per-session extraction first** (split history into ~18 mini-extractions, then compose) | **REJECTS on cost-benefit** (variant X1 supported; X2 at noise floor) | Two variants scored 19/30 (Δ−4 vs listing 23/30, beyond the ≤3/30 floor) and 20/30 (Δ−3, exactly at floor = noise by our rule) at **~540 usable extraction calls per 30-question run** (~18/question; raw attempt logs count 533–541 depending on role filter). High recall (39–40 of 43 packed gold sessions covered) still did not win — finding the facts wasn't the problem; composing them was. (Write-time extraction is a different family: invalid, see §5 diagnostic ii.) |
| R9 | **Tool-using agents** (model opens sessions itself, no GUI) | **MIXED failure, far worse overall** | Basic agent 7/30, extended-tools agent 9/30 vs plain pack-reading ~18–20/30 on the same questions. Of 44 failures, 26 *had opened the gold session and still failed* — so "agents fail at navigation" is **withdrawn**; they fail before *and* after opening. |
| R10 | **Query rewriting** (rephrase the question before searching x5 variants) | **NO reader-verified gain** | Screen metrics moved slightly; end-to-end reader accuracy did not (net 0 / +2, noise). |
| R11 | **Does listing make it hallucinate more?** (abstention traps) | **NOT CLEARED — unresolved/unsafe for listing family** | Reconciled 26-trap pool (2026-12-20 single-definition recompute from predictions, supersedes the mixed #54 wrapup deltas): **TEMP Δ+4.5 CI[1.5,7.5] unsafe, SCRATCH Δ+3.0 CI[1.0,5.5] unsafe** vs CUR (prior-14: CUR 4.0, TEMP/SCRATCH 6.0, FREECOT 4.0; remain-12: CUR 0.0, TEMP 2.5, SCRATCH 1.0; `audit/recompute/abstention_reconcile.py` + pooled recompute). Brief-CoT remain12 not run (prior pool ok). **Listing trades recall gains for systematic over-answering — do not deploy without an abstention guard.** |
| R12 | **Is the benchmark leaking answers?** (no-context control) | **CLEAN (scoped)** | Given *no* history at all, the reader scored **0/52** answerable questions (and correctly abstained 9/9 traps). The benchmark isn't answerable from memory/questions alone — for this reader. |
| R13 | **Stronger second reader** (ERN vs Nemotron) | Historical only | ERN better mainly on long histories (+5/+6 of 35); gold-only difference +3 = noise. Free route discontinued 2026-12-10; cannot be re-run. |

## 7. The conclusions we are willing to defend (and their strength)

1. **[Confirmed, final-exam] Short-history failures are mostly reading failures** (10/14 with all gold shown). Retrieval is not the main lever there.
2. **[Confirmed with caveat] Long-history failures are mixed** — about half still lack full gold. One-size "reading vs finding" claims fail.
3. **[Confirmed pooled / exploratory per-cell] Structured listing helps**: +23 pooled on the final exam (reader split NEM +11 / historical ERN +12; pilot +1 noise reported side-by-side), ~5× output tokens, abstention cost now settled: both listing variants unsafe on the reconciled 26-trap pool (R11). The length-matched control (R6, dev set) supports — but does not by itself prove for the final exam — that the gain is not mere verbosity.
4. **[Confirmed on one fresh cell + replicated on playground] Low reasoning effort helps this reader class**: dev +7.0 mean (#43) and fresh_v2 M A72 +7.0 CI[+3.5,+11.0] (#54, VL-fallback judge with Ultra-agreement check disclosed); high adds ~nothing over low and remains dev-exploratory.
5. **[Nulls, scoped to where tested] Reordering identical evidence (dev, current reader), bigger packs (dev, historical reader), tested query rewrites (dev, tested variants only): no gain beyond noise.** Extraction-by-540-calls (X1 supported-negative; X2 at floor) and tool-using agents score below plain reading at a fraction of the cost.
6. **[Methodological – the finding about findings] Only 390 of 910 recorded runs are VALID; 432 are unusable for accuracy** (49 invalid generation, 383 dry/no-real-call runs), plus 88 legacy-real kept with caveats. Any number quoted without its run's validity class, pack, prompt, and judge rule is not a result.

## 8. The bug that invalidated early ceilings (why some old numbers died)

The pack-builder mapped the *i*-th history session to ID `s{i}` (e.g. `s5`), but the data store keys are zero-padded (`s005`). For gold sessions with index <100, lookup missed and the pack rendered **empty bodies** — 28 of 61 playground questions were silently affected. Any "oracle + fillers" or "dose" score from pre-fix packs is **invalid and must not be cited**. The builder was fixed (render asserts added), packs rebuilt, and only the slim fixed controls (R3) are citable. The full dose curve (0/2/5/10/20 fillers) and position factorial were **not** re-run — they remain `[TBD]`, not conclusions.

## 9. What this project does *not* establish (limits, plainly)

- **Small samples everywhere.** 35-question cells cannot support per-cell claims; pooled claims need the pooling caveat attached, always.
- **The judge is an LLM, not a human.** Blind-check agreement was 48/50 against a human rater, but no completed human spot-check exists. A judge biased toward listing-style answers would inflate R5.
- **Synthetic benchmark.** "Sessions containing the answer" is an annotation, not a guarantee the text is usable (see R8: covered ≠ understood). Real-user deployment needs separate privacy/harm evaluation — explicitly out of scope.
- **One primary reader, dead second reader.** All confirmed claims are about this free budget model class around Dec 2026; model-route drift is a real confound.
- **Open experiments** (mechanical, not rhetorical): full fixed dose/factorial curves, reconciled abstention pool (done), reasoning confirmation on the final exam, forced-open-gold agent test, human judge spot-check.

## 10. Hostile Q&A — the 5 questions you will get, answered

1. **"Your listing gain is just longer outputs, right?"** — That's exactly why we ran the length-matched control: same ~160 tokens, no listing → 34.0 vs listing 36.5 and direct 35.0 (R6). Length alone doesn't explain it. (Caveat kept: all within playground noise; the *confirmation* of listing is the pooled final-exam +23, R5.)
2. **"Each cell is noise — isn't +23 just pooling tricks?"** — Pooling was pre-declared for the confirmation contrast, intervals are question-clustered, and we publish the pilot's +1 side-by-side instead of hiding it. Per-cell claims are explicitly not made.
3. **"Did you tune on the test set?"** — The confirmation set was drawn after freezing; leak audit found 0 gold overlaps, and the no-context control scored 0/52 (R12). Honest caveat: the set has since been *reused* across studies (66 touching sessions), so we call it clean-but-exposed, never pristine.
4. **"Your judge is a model scoring a model — circular?"** — Judge sees only the final answer vs the gold answer; blind-rater agreement 48/50. The unfinished human spot-check is listed as a limit (§9), not glossed.
5. **"Half your runs were invalid — why trust any of this?"** — Because the invalid ones are *labelled* invalid (ledger: 390 VALID / 88 legacy / 49 invalid-accuracy / 383 no-real-calls) and every number in §6 names its paired baseline. The bug in §8 is precisely how the invalid class was found and quarantined.

## 11. Where to look — reading paths

**Reading order only** (post-cleanup canonical paths; full inventory = `git ls-files`):

**10 minutes (the story):**
1. This file, §6–§7.
2. `audit/master-stress-table.md` — one row per family with baselines/CIs/costs (the auditable version of §6).
3. `audit/registry.md` — what is citable now, what is do-not-cite, what is pending.

**1 hour (the evidence):**
4. `paper/draft-v1.md` — the actual paper draft (abstract = the compressed story; §3 = results; §6 = limitations worded as carefully as §7).
5. `paper/data/numbers.json` — every number, machine-readable, generated — never hand-edit.
6. `audit/s15-s16-review.md` — verdicts and the prioritized bug/retraction list.

**Expert / reproduce:**
7. `audit/recompute/sync_master_bundle.py` (regenerates numbers + flips/CIs from raw `results/lme/**/predictions.jsonl`), `audit/recompute/minimal_gates.py` (rendered-pack gate), `audit/recompute/build_registry.py` (registry generator).
8. Run ledger: `spec/stages/s14-closeout/findings-ledger.json` (910 runs classified). Stage evidence: `spec/stages/s16-presentation/checks/` (p2 fixed controls, p3 length/abstention, p4 reasoning, p5 agents, p6 anatomy).
9. Reproduce the checks: `python audit/recompute/minimal_gates.py`, `python audit/recompute/sync_master_bundle.py`, `python paper/scripts/audit_paper.py` — all zero model calls.

**Never cite:** pre-fix oracle/dose/factorial absolute scores (§8), fake/proxy-mode scores, write-time accuracy (invalid), ERN numbers as current (route gone), or the held-out 110 for anything (it is sealed).

## 12. Glossary (one line each)

**Pack** = retrieved sessions shown to the reader. **Gold** = benchmark-marked answer-bearing sessions. **ALL/PARTIAL/ABSENT** = how much gold the pack contained. **Prompt** = answer instructions (direct/listing/...). **Judge** = model scoring the final answer yes/no. **Paired baseline** = identical rerun with one thing changed. **Win/loss/net** = flipped questions either way. **Noise floor** = ≤3/35 etc. pre-set "could be luck" band. **Replicate** = rerun measuring luck (not new questions). **Dose0/gold_fill/dose10** = fixed-pack controls: gold-only, gold+random-fillers-to-5, gold-first+10-random. **Validity class** = ledger grade of a run (VALID/LEGACY/INVALID/EXCLUDED). **SSOT** = single source of truth (`numbers.json` + registry).
