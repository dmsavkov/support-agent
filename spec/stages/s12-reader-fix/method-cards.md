# Method theory — s12-reader-fix

Reference file for stage `spec/stages/s12-reader-fix/`. Owner: Dmitry. Written 2026-11-22 against master `e19a163`.
This file does two things: (1) points at existing method definitions and at `brainstorm.md` in this folder, so s12 does not rewrite them; (2) defines only the variants this stage will actually run.

Links like `brainstorm.md#21-prompt-rules` assume `brainstorm.md` sits next to this file. Idea ids (R1, S1, P1, …) are those in the brainstorm. Cost is reader-side requests per question, judge excluded (judge is `ceil(n / 8)` extra).

Text marked **EXPECTATION** is a guess before the s12 runs. It is not a measured fact. S numbers cited as **Observed (S)** are from s09 / s10 / `spec/EXPERIMENTS.md` and the s10 validation, not from this stage.

## 1. Where existing methods are already defined

Cite these paths. Do not paste the method text into the brief, the plan, or the report.

Primary sources, in this order when they disagree on *intent*: `context/v3/method-cards.md`, then `context/v2/METHODS-v0.2.md`, then `configs/archs/<id>.yaml`. `context/v1/METHODS.md` remains valid for early ids. Prompts: `lme/prompts.py`. Router: `lme/route.py`. Run history: `spec/EXPERIMENTS.md`.

| Arm / family | In scope here | Defined in | Gap this stage must not repeat |
|---|---|---|---|
| A72 baseline packed memory | Default context for almost every replay | `context/v3/method-cards.md` §1; `configs/archs/A72.yaml` | Re-score under the `_abs`-only rule before comparing. Do not retrieve again. |
| A02 oracle contexts | Optional CoN-on-A02 leftover; date-fix is in scope | method-cards §2; `configs/archs/A02.yaml` | Packing dates must match official `haystack_dates` / `question_date` before A02 is used as a TEMP probe. |
| A03 CoN+JSON on *full* history | Cite only, do not rerun | method-cards §4; METHODS-v0.2 F-CON / F-JSON, catalogue A03; `configs/archs/A03.yaml` | REFUTED on full S. That does **not** refute CoN+JSON on short / oracle context (brainstorm §4, E1). |
| A34 CoN on retrieved sessions | Parent of short-context CoN | METHODS-v0.2 F-CON, catalogue A34; `configs/archs/A34.yaml` (`con: true`, no JSON) | Not on the s10 hard30 board. S12-CON adds JSON and the no-illegal-abs rule, on *saved* A72 memory. |
| A35 JSON memory only | Cite | METHODS-v0.2 F-JSON; `configs/archs/A35.yaml` | JSON alone is weak; use it as a block inside S12-CON or S12-JSON, not as its own wave 1 arm. |
| A62 temporal prompt | Prompt reused as S12-TEMP; 0-call timeline parse | method-cards §15; METHODS-v0.2 G-TEMPORAL, A62; `configs/archs/A62.yaml`; `INSTR_TEMPORAL_V1` | Observed (S): 17/30, +1, CONFIRMED, stable. That run also used chrono + date headers on *all* questions. S12-TEMP is the A62 *instruction* on default A72 memory, not a new retrieval, and not a silent re-pack unless labelled. |
| A63 list-then-count | Prompt idea reused as S12-ENUM; 0-call list parse; synthetic routing | method-cards §16; METHODS-v0.2 G-AGG, A63; `configs/archs/A63.yaml`; `INSTR_AGG_V1` | Observed (S): 11/30, −5, REFUTED *as a global k=20 package*. Do not replay at k=20. Do not throw the list-then-reduce idea away (brainstorm S1). |
| A71 oracle routing | S12-A71, required bound | METHODS-v0.2 H-ROUTE, catalogue A71, R1 exception X1; `configs/archs/A71.yaml` (`routing.oracle: true`) | debug8 only (5/8). Tag `ORACLE`. Never a deployable claim. |
| A53 rule routing | S12-A53, conditional | METHODS-v0.2 H-CLS-RULES + H-ROUTE, catalogue A53; `configs/archs/A53.yaml`; `lme/route.py` | debug8 only (5/8). Step 2 after A71, per METHODS. |
| A54 LLM classifier | Out of wave 1 | METHODS-v0.2 H-CLS-LLM; `configs/archs/A54.yaml` | Not in this stage unless a SPEC-CHANGE (would add 1 call/q). |
| Type prompts G-TEMPORAL / G-AGG / G-KU / G-PREF | Used by routing and by S12-TEMP / S12-ENUM / leftover latest-wins | `lme/prompts.py` (`INSTR_TEMPORAL_V1`, `INSTR_AGG_V1`, `INSTR_KU_V1`, `INSTR_PREF_V1`) | Default `INSTR_DIRECT_V1` still contains the abstention sentence. Routing must apply the *revised* type rules, not the old ones that still invite abstention. |
| A38, A64, A41, A79, A80, A75, A73 | Out | method-cards §§6, 17–20, 10 | Already tested or harmful here (brainstorm §5). Do not revive in s12. |

## 2. New s12 variants

All of these, unless a card says otherwise, replay on **saved A72 packed contexts**. Same reader: `nvidia/nemotron-3.5-super-vl:free`.

### S12-ABS-CUR — current prompt, new judge (baseline)

- **Mechanism:** The default `INSTR_DIRECT_V1` abstention sentence, unchanged. Only the *score* changes.
- **Targets:** none as a fix; this is the honest baseline.
- **Brainstorm:** `brainstorm.md#21-prompt-rules` (R1, as the control).
- **Variant:** Reuse saved A72 (and other-arm) outputs when the prompt is identical. Do not spend a reader call. Re-score with brief A1.
- **Cost/q:** 0 reader if reused; 1 if the replay wrapper cannot be shown identical on smoke3.
- **Falsifier:** identity check on smoke3 fails (wrapper changed the memory or the instruction).
- **Stop:** if identity fails, fix the harness before any scored replay.

### S12-ABS-CUE — abstain only if nothing relevant is in memory

- **Mechanism:** Narrow the abstention sentence. If memory contains anything relevant to the question (a number, date, name, or like/dislike cue), the reader must answer. Preference questions must not be treated as unanswerable (official LME has 0 preference `_abs`).
- **Targets:** OVER-ABS (preference, multi-session, temporal).
- **Brainstorm:** `brainstorm.md#21-prompt-rules` (R1, R2, R6).
- **Variant:** Mid strictness in the mini test. Prompt intent only (exact wording is plan.md): drop or replace the default “if the records do not contain the answer, say I don't have enough information…” rule with “abstain only if memory contains nothing relevant; if you found any relevant fact or addend, answer with it; never abstain on preference.”
- **Cost/q:** 1.
- **Falsifier:** on the ALL-gold OVER-ABS slice, most former abstentions become *wrong answers*, not correct ones; or OVER-ANS rises by ≥ 3 of 6 on the `_abs` guard.
- **Stop:** if the falsifier fires *and* the hard strictness is no better, do not promote this wording. Still run the other wave 1 families. If OVER-ANS ≥ 3 of 6, do not promote this strictness.

### S12-ABS-HARD — never abstain unless the question explicitly has no answer

- **Mechanism:** The strongest prompt rule: answer unless the question itself says the information is missing / unanswerable. Still never abstain on preference.
- **Targets:** OVER-ABS, at higher OVER-ANS risk.
- **Brainstorm:** `brainstorm.md#21-prompt-rules` (R1 hardest reading); `brainstorm.md#22-answerability--abstention-gating` (A1, cue-biased, not a second “can I answer?” call).
- **Variant:** Hard strictness in the mini test. One reader call, no separate answerability call.
- **Cost/q:** 1.
- **Falsifier / stop:** same as S12-ABS-CUE. Wave 1 uses the better of CUE vs HARD (brief OPEN 5).

### S12-REASON — same prompt, `reasoning` on

- **Mechanism:** OpenRouter `reasoning` enabled on the same Nemotron VL reader. Tests whether “thinking” on this model cuts TEMP / AGG / OVER-ABS without a new prompt family.
- **Targets:** TEMP, AGG, OVER-ABS (weak to strong, unknown).
- **Brainstorm:** `brainstorm.md#210-model-choice-and-reasoning-effort` (M1, this model only).
- **Variant:** `reasoning` on, token cap in `plan.md` and the manifest. No `reasoning_effort` (this model does not support it). Mini test: on the current prompt and on S12-ABS-CUE. Not a model swap.
- **Cost/q:** 1 (longer outputs possible).
- **Falsifier:** accuracy ≤ the same prompt with reasoning off on the mini set; or smoke3 errors / hangs / blows the token budget.
- **Stop:** drop the arm on infra failure; do not spend the day retrying. Not promoted only for being “on” if the net is ≤ 0.

### S12-ENUM — enumerate all, then compose

- **Mechanism:** Before the final answer, list every matching item with a session id (and amount / date if present), then count, sum, or compose from that list. An explicit “do not stop after the first item” rule.
- **Targets:** AGG (stop-after-first-addend); some OVER-ABS where the model listed items and then refused.
- **Brainstorm:** `brainstorm.md#21-prompt-rules` (R3); `brainstorm.md#24-structuring-context-into-tables-timelines-item-lists` (S1).
- **Variant:** A63's *instruction idea* on **saved A72 k=5 (or whatever was packed) memory**. Not `configs/archs/A63.yaml` as-is (that arm used k=20).
- **Cost/q:** 1.
- **Falsifier:** lists still miss later addends that are in `<memory>` on the known AGG qids (`ef9cf60a`, `3a704032`, `67e0d0f2`, …); or hard30 strict-board net ≤ 0 vs re-scored A72.
- **Stop:** do not scale a global enum prompt that hurts non-count types if routing or JSON-CALC already does the job better on those types.

### S12-TEMP — A62-style temporal tail on default A72 memory

- **Mechanism:** List each dated event (header ISO date and in-text relative phrase), compute against `Current date`, then answer.
- **Targets:** TEMP (event order, interval arithmetic, missed subtraction).
- **Brainstorm:** `brainstorm.md#21-prompt-rules` (R4); `brainstorm.md#24-structuring-context-into-tables-timelines-item-lists` (S2).
- **Variant:** `INSTR_TEMPORAL_V1` (or a tightened copy) on saved A72 memory, which is relevance-ordered by default. A 0-call chrono re-order of those *same* sessions is allowed only if labelled as a packing variant, not mixed into this arm.
- **Cost/q:** 1.
- **Falsifier:** no gain vs re-scored A72 on temporal-reasoning questions; or the tail helps TR but the all-question hard30 net is ≤ 0 *and* routing is not being run to keep the gain.
- **Stop:** keep it as a *routed* branch even if the global net is flat, if the TR slice is clearly up. Do not drop the mechanism because a global apply looks quiet.

### S12-COMB — no-illegal-abstention + enumerate + temporal tail

- **Mechanism:** One prompt that stacks the S4-winning abstention rule, the list-then-compose rule, and the A62 tail.
- **Targets:** OVER-ABS, AGG, TEMP together.
- **Brainstorm:** `brainstorm.md#1-top-line-the-most-promising-idea-families` (families 1–2).
- **Variant:** Single call. Uses the winning mid/hard wording, not both.
- **Cost/q:** 1.
- **Falsifier:** no better than the best single-rule arm on the hard30 strict board (the combination added only length).
- **Stop:** if it is worse than the best singleton by ≥ 2 on the strict board, do not promote COMB; promote the singleton instead.

### S12-A71 — oracle type routing (upper bound)

- **Mechanism:** The harness passes the official `question_type` to H-ROUTE. Each type gets the revised type prompt (temporal / list-and-count / latest-wins / preference / default), on saved A72 memory.
- **Targets:** TEMP, AGG, STALE, OVER-ABS, PREF — each on its own slice.
- **Brainstorm:** `brainstorm.md#28-routing-by-question-type` (T2); METHODS-v0.2 H-ROUTE / A71.
- **Variant:** Replay-only A71. Tag every row and table line `ORACLE`. Use the revised abstention rules, not the old type prompts that still force the default abstain sentence.
- **Cost/q:** 1 (0 extra for the label).
- **Falsifier:** strict-board net vs re-scored A72 ≤ 0; or the bound is entirely on unstable / noise qids.
- **Stop:** if net ≤ 0 on the strict board, skip S12-A53 and do not call routing confirmed. If net ≥ +1, run A53.

### S12-A53 — rule-classifier type routing

- **Mechanism:** Same branches as S12-A71, but the type comes from H-CLS-RULES (`lme/route.py`), not from gold labels.
- **Targets:** same as S12-A71, minus the oracle leak.
- **Brainstorm:** `brainstorm.md#28-routing-by-question-type` (T1); METHODS-v0.2 H-CLS-RULES + H-ROUTE / A53.
- **Variant:** Replay-only. No H-CLS-LLM (A54) in this stage. Report misroute cost = acc(A53) − acc(A71) on the same questions.
- **Cost/q:** 1 (0 extra for the rules).
- **Falsifier:** A53 ≤ re-scored A72 on the strict board; or misroute cost erases the A71 gain.
- **Stop:** do not promote A53 if A71 was not better, or if A53 is ≤ A72. A54 is out unless a SPEC-CHANGE.

### S12-JSON — extract JSON items, our code computes

- **Mechanism:** The reader emits a small JSON list of items (amount, date, session as required). Deterministic project Python sums amounts or subtracts dates. The model does not do the arithmetic in prose, and its text is never executed.
- **Targets:** AGG undercounts; TEMP interval-arithmetic and missed-subtraction.
- **Brainstorm:** `brainstorm.md#26-program--tool-use-for-arithmetic-and-dates` (P1, safe half); `brainstorm.md#23-extract--notes-first` (E3 as the format).
- **Variant:** One reader call. Schema and the compute functions are plan.md. Allowed operations: sum, difference, day/month interval from parsed dates. **Forbidden:** `eval`, `exec`, `compile`, a shell, or any tool that runs model-written Python.
- **Cost/q:** 1 reader + 0 interpreter requests.
- **Falsifier:** debug8 parse failures > 20%; or parsed lists are complete but the computed answer is still wrong no more often than a prose baseline (code not the bottleneck); or hard30 strict net ≤ 0.
- **Stop:** parse failures > 20% on debug8 → do not scale. A parse failure on a scored row is wrong, not a silent fall-back to prose labelled as JSON-CALC.

### S12-CON — Chain-of-Note + JSON on saved short context

- **Mechanism:** For each packed session, write a short note, then reason over the notes, then answer. JSON memory block on. Abstention follows the winning no-illegal-abs rule, so CoN's usual “unknown” reflex is not invited.
- **Targets:** mixed reading errors on short context (the LongMemEval oracle-CoN setup we never ran).
- **Brainstorm:** `brainstorm.md#23-extract--notes-first` (E1, E3); `brainstorm.md#4-what-existing-arms-already-tested-and-what-that-actually-tells-us` (A03 vs the paper).
- **Variant:** `INSTR_CON_V1` + JSON, on **saved A72** contexts (required). Not A03 (`F-FULL`). Optional leftover: the same prompt on date-fixed **A02** contexts, labelled `S12-CON-A02`, still not full-history.
- **Cost/q:** 1.
- **Falsifier:** hard30 strict net ≤ 0 vs re-scored A72; or notes skip later addends that are in `<memory>`; or the arm mostly abstains.
- **Stop:** do not scale full-history CoN. Do not treat a S12-CON failure as a second refutation of the paper if the notes were poor or the abstention sentence was left intact.

### S12-LW — latest-wins / update table (leftover only)

- **Mechanism:** At read time, build a small table (fact, old value, new value, dates) from the already packed sessions, then answer with the latest dated real update.
- **Targets:** STALE; some TEMP / AGG.
- **Brainstorm:** `brainstorm.md#21-prompt-rules` (R5); `brainstorm.md#24-structuring-context-into-tables-timelines-item-lists` (S3); `brainstorm.md#212-hybrid-with-memory-construction-facts-first-and-friends` (H1, cheap A59).
- **Variant:** Prompt-only table, one call, on saved A72 memory. Not a write-time A59 rerun. Leftover only (brief OPEN 8).
- **Cost/q:** 1.
- **Falsifier:** no change on the STALE qids; or a plan / hypothetical is treated as the latest fact and accuracy falls.
- **Stop:** do not take it to pool120 unless leftover remains and the STALE slice actually moves.

## 3. Explicitly deferred (not cards, not plan items)

| Idea | Brainstorm | Why it is out of s12 |
|---|---|---|
| ERNIE 5.5 Flash, Grok 4.7, any other reader | M1 | Confounds the prompt result. Later val40 ceiling. |
| R-Tuning and other training-time refusal | A5 | Wrong direction for OVER-ABS; Dmitry deferred it explicitly. |
| Verbal confidence, retrieval-score gates, self-consistency-with-abstain, A80 as built | A2–A4, V1-as-built | They add abstention. A redesigned “correct, don't illegally abstain” checker is not in this stage either. |
| Conformal / semantic-entropy sets | A6 | Costly, same bias toward abstention. |
| New retrievers, k=10, lost-in-the-middle reorder, HyDE / decomp | C2, C5, D1, H2 | Not reader-fix on S. |
| Global CoT (A38), full-history CoN (A03 again) | R7, E1-on-full | Already refuted as packaged. |
| Free-form model Python in a sandbox | P1 unsafe half | Revisit only as a SPEC-CHANGE. |
| Winner on val40 | — | Next stage, after this report. |

## 4. How s12 uses these cards
1. The 0-call analysis (A62 timelines, A63 lists, synthetic routing) is measured by script, not by rewriting these cards.
2. Verdicts use the falsification lines above, both hard30 boards (brief A8), and ALL-gold reader-only n (brief A2).
3. A71 never appears in a “methods that work” list without the ORACLE tag.
4. Existing family cards in `context/v3/method-cards.md` stay as they are. This file does not replace them.
