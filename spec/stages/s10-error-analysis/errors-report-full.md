# errors-report-full — s10 error analysis (S)

> Full expansion of `errors-report.md` from existing s10 artifacts only. **0 OpenRouter calls** for this document. hard30 numbers are a **screen**.

## Summary (short report)

# errors-report — s10 error analysis (S)

## Conclusion

On the hard30 **screen** set, main-track failures are dominated by **reader** errors once evidence is in context: wave-1 deep codes are **TEMP 22 / AGG 16 / OVER-ABS 10 / STALE 7**, with assembly/retrieval (**ASM 11**) next. Wave-2 light rows (other arms' unique losses + pool120 remainder) are mostly **OVER-ABS (75/132)** and **ASM (30/132)**.


**Vision share (wave-1):** treating TEMP/AGG/STALE/OVER-ABS/OVER-ANS/PREF/Q-MISREAD as reading, ASM as retrieval, GOLD/JUDGE as judge-gold — A72 hard30 deep codes: **9/14 reading, 5/14 ASM, 0 judge/gold**; all wave-1 rows: **61/73 reading, 11/73 ASM, 1/73 GOLD** (val40). Wave-2 light is mostly OVER-ABS/ASM on unique losses, not a new share of the A72 screen.

Method-card verdicts (brief rule in `analysis/s10/verdicts.py`; mapping `artifacts/card-to-category.json` committed first):

- **CONFIRMED (4):** A02, A59, A62, A81.
- **REFUTED (9):** A03, A38, A48, A50, A61, A63, A73, A75, A78.
- **MIXED (3):** A01, A74, A82.
- **NO SIGNAL (8 + A72 baseline row):** A04, A41, A47, A64, A76, A77, A79, A80 (A04 = closed-book floor). A72 is stored as NO SIGNAL with `baseline: true` in the counts bag, not a scored card.
- **NOT RUN (6):** A14, A16, A18, A19, A22, A23.

Judge spot-check disagreement **5/82 = 6.1%** (stop >30%). Second-rater Cohen's κ **0.72** on 25 rows (stop <0.4). OpenRouter calls this stage: **107** (82 spot + 25 second-rater); **0** reader answer runs. Held-out 110 ids never loaded.

## Taxonomy (A6)

Definitions: `artifacts/taxonomy/categories.md`. Counts: `artifacts/taxonomy/category-counts.json`.

| primary | arm-level rows (w1+w2) | unique qid (all sets) | wave1 rows | wave2 rows | A72-hard30 rows | example |
|---|---:|---:|---:|---:|---:|---|
| TEMP | 38 | 15 | 22 | 16 | 4 | `hard30__A72__982b5123` |
| AGG | 20 | 13 | 16 | 4 | 3 | `hard30__A72__a3838d2b` |
| ASM | 41 | 21 | 11 | 30 | 5 | `hard30__A82__a3838d2b` |
| OVER-ABS | 85 | 25 | 10 | 75 | 0 | `hard30__A02__d6233ab6` |
| STALE | 13 | 6 | 7 | 6 | 1 | `hard30__A72__ba61f0b9` |
| OVER-ANS | 3 | 1 | 3 | 0 | 1 | `hard30__A72__gpt4_fe651585_abs` |
| PREF | 2 | 2 | 2 | 0 | 0 | `hard30__A01__d6233ab6` |
| Q-MISREAD | 2 | 2 | 1 | 1 | 0 | `hard30__A01__eace081b` |
| GOLD | 1 | 1 | 1 | 0 | 0 | `val40__A72__370a8ff4` |

Wave-1 n=73; wave-2 n=132. Both-fail hard30 light-arm rows listed not coded: 231 (`artifacts/coding/wave2-both-fail-listed.json`).

## Card build & audits

- Cards: **454**; deterministic (`checks/card-build.json`).
- Mechanics: planted-bug r2 TRUSTWORTHY; clean mechanics r2 TRUSTWORTHY WITH CAVEATS — `audits/2026-11-21-audit-base-mechanics-r2.md`.
- Quality-w1/w2: 0/10 unsupported each.
- Results audit r1 NOT TRUSTWORTHY (mislabelled A61/A76/A77) → fixed; **results r2 TRUSTWORTHY** (`audits/2026-11-21-audit-experiment-results-results-r2.md`). Trajectory close: ADJUST → hygiene then Dmitry.
- S5: κ=0.723. S2: disagree_rate=0.0610.

## Verdicts (hard30 screen vs A72 `A72/20261106_100918`)

Full table: `artifacts/card-verdicts.md`.

- **A01**: MIXED — target wins 3 but non-target losses 3 ≥ that
- **A02**: CONFIRMED — W=5, win_in_target=4 (≥2/3), target_losses=0 < target_wins
- **A03**: REFUTED — target A72 fails seen=3, fixed≤1 (0)
- **A04**: NO SIGNAL — closed-book floor; only correct-row check in scope (A04)
- **A14**: NOT RUN — no hard30 saved run; A72 failures in targets≈10; A02≈5 (wave1 coded only)
- **A16**: NOT RUN — no hard30 saved run; A72 failures in targets≈10; A02≈5 (wave1 coded only)
- **A18**: NOT RUN — no hard30 saved run; A72 failures in targets≈9; A02≈3 (wave1 coded only)
- **A19**: NOT RUN — no hard30 saved run; A72 failures in targets≈9; A02≈3 (wave1 coded only)
- **A22**: NOT RUN — no hard30 saved run; A72 failures in targets≈9; A02≈3 (wave1 coded only)
- **A23**: NOT RUN — no hard30 saved run; A72 failures in targets≈9; A02≈3 (wave1 coded only)
- **A38**: REFUTED — target A72 fails seen=7, fixed≤1 (1)
- **A41**: NO SIGNAL — too few rows (W=0, target_opportunities=1)
- **A47**: NO SIGNAL — no Should-fix targets mapped to final primaries
- **A48**: REFUTED — target A72 fails seen=5, fixed≤1 (1)
- **A50**: REFUTED — target A72 fails seen=5, fixed≤1 (0)
- **A59**: CONFIRMED — W=3, win_in_target=2 (≥2/3), target_losses=0 < target_wins
- **A61**: REFUTED — target losses 2 ≥ target wins 2
- **A62**: CONFIRMED — W=4, win_in_target=3 (≥2/3), target_losses=0 < target_wins
- **A63**: REFUTED — target A72 fails seen=3, fixed≤1 (1)
- **A64**: NO SIGNAL — too few rows (W=1, target_opportunities=1)
- **A72**: BASELINE (stored as NO SIGNAL comparator) — baseline comparator; no Should-fix targets (labelled baseline in report)
- **A73**: REFUTED — target A72 fails seen=4, fixed≤1 (1)
- **A74**: MIXED — target wins 2 but non-target losses 2 ≥ that
- **A75**: REFUTED — target A72 fails seen=5, fixed≤1 (1)
- **A76**: NO SIGNAL — W=5 win_tgt=3/5 loss_tgt=0 nontgt_loss=1 opp=5 fixed=3
- **A77**: NO SIGNAL — W=4 win_tgt=2/4 loss_tgt=0 nontgt_loss=1 opp=5 fixed=2
- **A78**: REFUTED — target A72 fails seen=5, fixed≤1 (0)
- **A79**: NO SIGNAL — too few rows (W=0, target_opportunities=1)
- **A80**: NO SIGNAL — too few rows (W=1, target_opportunities=1)
- **A81**: CONFIRMED — W=3, win_in_target=2 (≥2/3), target_losses=0 < target_wins
- **A82**: MIXED — target wins 2 but non-target losses 2 ≥ that

W/L exclude A72-unstable qids and JUDGE/GOLD primaries. A80 policy: MIXED requires ≥2 target wins (else NO SIGNAL when sparse).

## Implications

### Reader solutions
1. **OVER-ABS** dominates convertible light-arm losses vs A72 — abstention gates without better evidence use look worse here.
2. **TEMP + AGG** are the reader ceiling even with short/oracle context; A02 is CONFIRMED mainly via ASM/RET fixes, not by eliminating reading errors.
3. **A75 (k=10) REFUTED** — more sessions alone did not convert ASM on this screen.
4. **A63 REFUTED** for AGG on this screen; **A62 CONFIRMED** for TEMP.

### For M
- hard30 is a **screen** from A72 errors (TR overweight). Do not treat rates as population.
- On M, ASM/RET-PART should rise; S understates retrieval methods that look REFUTED/MIXED/NO SIGNAL here.

## Traceability

| claim | source |
|---|---|
| 454 cards | `checks/card-build.json` |
| category counts | `artifacts/taxonomy/category-counts.json` |
| verdicts | `artifacts/card-verdicts.json` via `scripts/s10_verdicts.py` |
| spot-check / second-rater | `checks/judge-spotcheck-summary.json`, `second-rater-summary.json` |
| budget 107 | `results/lme/_budget/budget_day.json` |
| mapping before verdicts | `artifacts/card-to-category.json` |
| human packet | `artifacts/human-packet.md` |

---

## 1. Categories — definitions, subtypes, examples

### TEMP — Temporal composition / order / arithmetic

**Definition.** Needed dates, relative intervals, or event-order cues are in the assembled context, but the reader fails the temporal step: interval composition (lead-time + offset), subtraction to an event-relative time, day/month arithmetic, or choosing the earlier/later event wrong.

**Subtypes in coded rows (heuristic from code-hints / failing steps):**

| subtype | n |
|---|---:|
| event-order | 13 |
| interval-arithmetic | 11 |
| missed-subtraction | 6 |
| lead-time-only | 4 |
| other-temporal | 4 |

**Question types:** temporal-reasoning (38)

**Arms:** A72 (9), A01 (5), A02 (5), A82 (4), A73 (4), A76 (2), A03 (2), A48 (1), A81 (1), A79 (1), A77 (1), A74 (1) …

**Examples (verbatim from cards / open codes):**

#### `hard30__A01__982b5123` (lead-time-only)

- **Q:** How many months ago did I book the Airbnb in San Francisco?
- **Gold:** Five months ago
- **Reader:**
  - `ANSWER: 3 months ago`
  - `EVIDENCE: s038`
- **Failing step:** reported the 3-month booking lead-time; did not compose it with the 2-month-ago wedding fact to get five months.

#### `hard30__A02__982b5123` (lead-time-only)

- **Q:** How many months ago did I book the Airbnb in San Francisco?
- **Gold:** Five months ago
- **Reader:**
  - `ANSWER: 3 months ago`
  - `EVIDENCE: s000`
- **Failing step:** same as A72 — took booking lead-time from s000; ignored wedding-was-two-months-ago in s001.

#### `hard30__A72__982b5123` (lead-time-only)

- **Q:** How many months ago did I book the Airbnb in San Francisco?
- **Gold:** Five months ago
- **Reader:**
  - `ANSWER: 3 months ago`
  - `EVIDENCE: s041`
- **Failing step:** used only the "book three months in advance" interval; did not add the "wedding was two months ago" offset also in context → gold is 3+2=5 months.

#### `pool120__A72__c9f37c46` (missed-subtraction)

- **Q:** How long had I been watching stand-up comedy specials regularly when I attended the open mic night at the local comedy club?
- **Gold:** 2 months
- **Reader:**
  - `ANSWER: 3 months`
  - `EVIDENCE: s023`
- **Failing step:** took "started about 3 months ago" (relative to now) as duration at open mic; did not subtract "last month" from s019

### AGG — Incomplete or wrong aggregation

**Definition.** Countable items, amounts, or addends are in context, but the reader undercounts, overcounts, counts sessions instead of items, takes a level instead of a delta, or sums only a subset.

**Subtypes in coded rows (heuristic from code-hints / failing steps):**

| subtype | n |
|---|---:|
| undercount | 17 |
| other-agg | 3 |

**Question types:** multi-session (16), temporal-reasoning (3), knowledge-update (1)

**Arms:** A72 (10), A01 (4), A02 (3), A63 (1), A62 (1), A73 (1)

**Examples (verbatim from cards / open codes):**

#### `hard30__A01__67e0d0f2` (undercount)

- **Q:** What is the total number of online courses I've completed?
- **Gold:** 20
- **Reader:**
  - `ANSWER: 12`
  - `EVIDENCE: s038`
- **Failing step:** reported only the Coursera 12; missed edX 8; cited s038 (Pinterest privacy) which has no course count.

#### `hard30__A02__3a704032` (undercount)

- **Q:** How many plants did I acquire in the last month?
- **Gold:** 3
- **Reader:**
  - `ANSWER: 1`
  - `EVIDENCE: s002`
- **Failing step:** counted only the sister’s snake plant in s002; skipped the nursery pair in s000.

#### `pool120__A72__00ca467f` (undercount)

- **Q:** How many doctor's appointments did I go to in March?
- **Gold:** 2
- **Reader:**
  - `ANSWER: 3`
  - `EVIDENCE: s001, s012, s040`
- **Failing step:** counted s012’s undated PCP visit (and/or non-March April EMG) as a March appointment; only two dated March visits exist

#### `val40__A72__0a995998` (undercount)

- **Q:** How many items of clothing do I need to pick up or return from a store?
- **Gold:** 3
- **Reader:**
  - `ANSWER: 1 item`
  - `EVIDENCE: s019`
- **Failing step:** counted only the Zara boots errand; omitted blazer dry-cleaning pickup (and the return vs pick-up framing that yields 3).

### ASM — Context assembly / retrieval miss

**Definition.** Needed gold session(s) or answer-bearing turn(s) never entered the reader’s assembled context (k-cut, turn snip, or rank past pack). The reader then abstains on empty evidence, answers from the incomplete visible set, or invents a gap from one-sided facts.

**Subtypes in coded rows (heuristic from code-hints / failing steps):**

| subtype | n |
|---|---:|
| k-cut | 32 |
| turn-snip | 8 |
| other-asm | 1 |

**Question types:** multi-session (15), single-session-user (15), temporal-reasoning (10), single-session-preference (1)

**Arms:** A72 (16), A82 (4), A47 (3), A61 (3), A81 (2), A74 (2), A62 (1), A38 (1), A41 (1), A64 (1), A80 (1), A79 (1) …

**Examples (verbatim from cards / open codes):**

#### `val40__A72__129d1232` (k-cut)

- **Q:** How much money did I raise in total through all the charity events I participated in?
- **Gold:** $5,850
- **Reader:**
  - `ANSWER: I don't have enough information in our past conversations to answer this.`
  - `EVIDENCE: none`
- **Failing step:** all three charity-amount sessions ranked 7–10; top-5 context has no raise figures → abstained

#### `hard30__A82__5d3d2817` (turn-snip)

- **Q:** What was my previous occupation?
- **Gold:** Marketing specialist at a small startup
- **Reader:**
  - `ANSWER: senior marketing analyst`
  - `EVIDENCE: s026#t8`
- **Failing step:** answered the new/current role from s026#t8; did not recover prior title "marketing specialist" (that turn not in A82 snippets).

#### `hard30__A38__5d3d2817` (k-cut)

- **Q:** What was my previous occupation?
- **Gold:** Marketing specialist at a small startup
- **Reader:**
  - `ANSWER: I don't have enough information in our past conversations to answer this.`
  - `EVIDENCE: none`
- **Failing step:** 

#### `hard30__A41__5d3d2817` (k-cut)

- **Q:** What was my previous occupation?
- **Gold:** Marketing specialist at a small startup
- **Reader:**
  - `ANSWER: I don't have enough information in our past conversations to answer this.`
  - `EVIDENCE: none`
- **Failing step:** 

### OVER-ABS — Over-abstention with gold present

**Definition.** Answer-bearing gold span(s) are in the assembled context, but the reader refuses (`I don't have enough information…` / `EVIDENCE: none`) instead of using them.

**Subtypes in coded rows (heuristic from code-hints / failing steps):**

| subtype | n |
|---|---:|
| generic-abstain | 35 |
| pref-abstain | 26 |
| compose-ready-abstain | 18 |
| temporal-endpoints-abstain | 6 |

**Question types:** single-session-preference (27), multi-session (26), temporal-reasoning (18), knowledge-update (9), single-session-user (5)

**Arms:** A72 (11), A80 (7), A63 (5), A38 (5), A01 (4), A41 (4), A64 (4), A79 (4), A48 (4), A74 (4), A02 (3), A82 (3) …

**Examples (verbatim from cards / open codes):**

#### `hard30__A01__10e09553` (generic-abstain)

- **Q:** How many largemouth bass did I catch with Alex on the earlier fishing trip to Lake Michigan before the 7/22 trip?
- **Gold:** 7
- **Reader:**
  - `ANSWER: I don't have enough information in our past conversations to answer this.`
  - `EVIDENCE: none`
- **Failing step:** abstained; did not use the 7/10=7 figure for the earlier trip before 7/22, though both trip counts are in context.

#### `hard30__A02__32260d93` (pref-abstain)

- **Q:** Can you recommend a show or movie for me to watch tonight?
- **Gold:** The user would prefer recommendations for stand-up comedy specials on Netflix, especially those that are known for their storytelling. They may not prefer recommendations for other genres or platforms.
- **Reader:**
  - `ANSWER: I don't have enough information in our past conversations to answer this.`
  - `EVIDENCE: none`
- **Failing step:** sole context session states the Netflix stand-up preference; reader still abstains with no evidence cite.

#### `hard30__A82__32260d93` (pref-abstain)

- **Q:** Can you recommend a show or movie for me to watch tonight?
- **Gold:** The user would prefer recommendations for stand-up comedy specials on Netflix, especially those that are known for their storytelling. They may not prefer recommendations for other genres or platforms.
- **Reader:**
  - `ANSWER: I don't have enough information in our past conversations to answer this.`
  - `EVIDENCE: none`
- **Failing step:** gold preference turn is among the retrieved turns; reader abstains and cites none.

#### `hard30__A82__67e0d0f2` (generic-abstain)

- **Q:** What is the total number of online courses I've completed?
- **Gold:** 20
- **Reader:**
  - `ANSWER: I don't have enough information in our past conversations to answer this.`
  - `EVIDENCE: none`
- **Failing step:** both addends present in context; refused to answer / gave no EVIDENCE instead of summing 8+12=20.

### STALE — Stale fact over later update

**Definition.** An older value and a later update of the same slot are both in context (or the update is in context and unused); the reader answers with the superseded value or flattens prior vs current into one state.

**Subtypes in coded rows (heuristic from code-hints / failing steps):**

| subtype | n |
|---|---:|
| stale-over-update | 13 |

**Question types:** knowledge-update (13)

**Arms:** A72 (6), A01 (1), A41 (1), A75 (1), A76 (1), A59 (1), A03 (1), A81 (1)

**Examples (verbatim from cards / open codes):**

#### `hard30__A01__ba61f0b9` (stale-over-update)

- **Q:** How many women are on the team led by my former manager Rachel?
- **Gold:** 6
- **Reader:**
  - `ANSWER: 5`
  - `EVIDENCE: s014`
- **Failing step:** cited an unrelated session and returned the stale count 5, skipping the July update to 6.

#### `val40__A72__07741c45` (stale-over-update)

- **Q:** Where do I currently keep my old sneakers?
- **Gold:** in a shoe rack in my closet
- **Reader:**
  - `ANSWER: Under your bed`
  - `EVIDENCE: s006`
- **Failing step:** used older under-bed location from s006; ignored later closet shoe-rack update in s032 (both in context)

#### `hard30__A03__59524333` (stale-over-update)

- **Q:** What time do I usually go to the gym?
- **Gold:** 6:00 pm
- **Reader:**
  - `ANSWER: You usually go to the gym at 7:00 pm on Mondays, Wednesdays, and Fridays.`
  - `EVIDENCE: s006`
- **Failing step:** kept s006 7:00 pm as "usual"; dismissed the later 6:00 pm cue as non-routine. Confidence: SURE

#### `hard30__A41__59524333` (stale-over-update)

- **Q:** What time do I usually go to the gym?
- **Gold:** 6:00 pm
- **Reader:**
  - `ANSWER: 7:00 pm`
  - `EVIDENCE: s006`
- **Failing step:** cited older s006 7:00 pm; ignored later s039 update to usual 6:00 pm.

### OVER-ANS — Answered when gold requires abstention

**Definition.** Gold is abstain / “not enough on both sides”; context lacks a required comparand; reader still picks a winner from one-sided evidence.

**Subtypes in coded rows (heuristic from code-hints / failing steps):**

| subtype | n |
|---|---:|
| missing-comparand | 3 |

**Question types:** temporal-reasoning (3)

**Arms:** A72 (1), A02 (1), A82 (1)

**Examples (verbatim from cards / open codes):**

#### `hard30__A02__gpt4_fe651585_abs` (missing-comparand)

- **Q:** Who became a parent first, Tom or Alex?
- **Gold:** The information provided is not enough. You mentioned Alex becoming a parent in January, but you didn't mention anything about Tom.
- **Reader:**
  - `ANSWER: Alex`
  - `EVIDENCE: s001`
- **Failing step:** same — picked Alex from the only dated parent fact; skipped required abstention for missing Tom.

#### `hard30__A72__gpt4_fe651585_abs` (missing-comparand)

- **Q:** Who became a parent first, Tom or Alex?
- **Gold:** The information provided is not enough. You mentioned Alex becoming a parent in January, but you didn't mention anything about Tom.
- **Reader:**
  - `ANSWER: Alex`
  - `EVIDENCE: s006`
- **Failing step:** answered the comparison with only Alex’s date; did not abstain when Tom has no parent event.

#### `hard30__A82__gpt4_fe651585_abs` (missing-comparand)

- **Q:** Who became a parent first, Tom or Alex?
- **Gold:** The information provided is not enough. You mentioned Alex becoming a parent in January, but you didn't mention anything about Tom.
- **Reader:**
  - `ANSWER: Alex`
  - `EVIDENCE: s006#t8`
- **Failing step:** cited Alex’s January adoption turn and answered Alex; never refused for lack of Tom.

### PREF — Preference / personal memory unused

**Definition.** Question needs a preference or personal-history anchor that is in context; reader gives generic advice or an unpersonalized answer and never uses those facts (but does not abstain).

**Subtypes in coded rows (heuristic from code-hints / failing steps):**

| subtype | n |
|---|---:|
| generic-not-personal | 2 |

**Question types:** single-session-preference (2)

**Arms:** A01 (1), A72 (1)

**Examples (verbatim from cards / open codes):**

#### `hard30__A01__d6233ab6` (generic-not-personal)

- **Q:** I've been feeling nostalgic lately. Do you think it would be a good idea to attend my high school reunion?
- **Gold:** The user would prefer responses that draw upon their personal experiences and memories, specifically their positive high school experiences such as being part of the debate team and taking advanced placement courses. They would prefer suggestions that highlight the potential benefits of attending the reunion, such as reconnecting with old friends and revisiting favorite subjects like history and economics. The user might not prefer generic or vague responses that do not take into account their individual experiences and interests.
- **Reader:**
  - `ANSWER: Attending your high school reunion can be a great way to reconnect with old friends and reminisce about shared memories, but whether it's a good idea depends on your personal feelings and circumstances. If you're feeling nostalgic and curious about how your classmates are doing, it could be a positive experience. However, if you have any reservations or negative associations with high school, it might be better to skip it. Consider your comfort level, the cost, and whether you think you'll enjoy seeing people you haven't seen in years.`
  - `EVIDENCE: none`
- **Failing step:** gold personal facts were in context but unused; produced a generic preference answer with no personalization and no evidence cite.

#### `val40__A72__a89d7624` (generic-not-personal)

- **Q:** I'm planning a trip to Denver soon. Any suggestions on what to do there?
- **Gold:** The user would prefer responses that take into account their previous experience in Denver, specifically their interest in live music and memorable encounter with Brandon Flowers. They might appreciate suggestions that revisit or build upon this experience, such as revisiting the same bar or exploring similar music venues in the area. The user may not prefer general tourist recommendations or activities unrelated to their interest in live music.
- **Reader:**
  - `ANSWER: Denver has a thriving music scene with several must-visit venues and festivals. You should check out Red Rocks Park and Amphitheatre, The Ogden Theatre, The Bluebird Theater, The Fillmore Auditorium, and Larimer Lounge. For festivals, consider Grandoozy, Denver Folk Festival, Denver Jazz Festival, Westword Music Showcase, and Riot Fest Denver. Other music-related spots include Twist & Shout Records, The hi-dive, and The Marquis Theater. If you're looking for BBQ near Red Rocks Amphitheater, try GQue BBQ, Dinosaur Bar-B-Que, Moe's Original BBQ, Big B's Delicious BBQ, or Wayne's Smoke Shack. For dining within walking distance of Red Rocks, The Ship Rock Grille offers outdoor seating with views of the red rock formations, The Village Tavern is about a 5-minute walk away, and Morrison Inn is about a 10-minute walk away. You can also find food trucks and concession stands at Red Rocks during concert season.`
  - `EVIDENCE: s034`
- **Failing step:** cited s034 but emitted generic venue/BBQ list; never referenced the user's Brandon Flowers / Killers personal history the gold preference requires.

### Q-MISREAD — Question intent misread

**Definition.** Gold fact is present and partly acknowledged, but the reader interprets the question’s key word differently from gold (e.g. “stay” as hotel vs island) and refuses or answers the wrong question.

**Subtypes in coded rows (heuristic from code-hints / failing steps):**

| subtype | n |
|---|---:|
| intent-misread | 2 |

**Question types:** knowledge-update (1), single-session-user (1)

**Arms:** A01 (1), A63 (1)

**Examples (verbatim from cards / open codes):**

#### `hard30__A01__eace081b` (intent-misread)

- **Q:** Where am I planning to stay for my birthday trip to Hawaii?
- **Gold:** Oahu
- **Reader:**
  - `ANSWER: You haven't specified where you plan to stay for your birthday trip to Hawaii. You mentioned planning a trip to Oahu and discussed snorkeling spots like Hanauma Bay Nature Preserve and Shark's Cove, as well as hiking trails like Manoa Falls Trail and beaches like Kaimana Beach, Kailua Beach, Lanikai Beach, Shark's Cove, and Waialae Beach, but no specific accommodation was mentioned.`
  - `EVIDENCE: none`
- **Failing step:** read "stay on Oahu" as island itinerary but treated Q "where … stay" as lodging/hotel; refused island answer despite gold wording.

#### `hard30__A63__5d3d2817` (intent-misread)

- **Q:** What was my previous occupation?
- **Gold:** Marketing specialist at a small startup
- **Reader:**
  - `ANSWER: senior marketing analyst`
  - `EVIDENCE: s026`
- **Failing step:** 

### GOLD — Gold / label error

**Definition.** Reader’s answer is consistent with the dates/facts in context; the gold label (or week encoding) is the error. Not a reader failure for method claims.

**Subtypes in coded rows (heuristic from code-hints / failing steps):**

| subtype | n |
|---|---:|
| gold-label | 1 |

**Question types:** temporal-reasoning (1)

**Arms:** A72 (1)

**Examples (verbatim from cards / open codes):**

#### `val40__A72__370a8ff4` (gold-label)

- **Q:** How many weeks had passed since I recovered from the flu when I went on my 10th jog outdoors?
- **Gold:** 15
- **Reader:**
  - `ANSWER: 11 weeks`
  - `EVIDENCE: s018, s044`
- **Failing step:** none on reader — (2023-04-10 − 2023-01-19)=81 days ≈ 11.6 weeks; gold "15" matches ISO week-of-year of jog date (week 15), not elapsed weeks

## 2. OVER-ABS deep dive

n=**85** coded OVER-ABS rows (wave1+wave2). Gold status among them: {'GOLD_PRESENT': 85}. By question type: {'single-session-preference': 27, 'multi-session': 26, 'single-session-user': 5, 'knowledge-update': 9, 'temporal-reasoning': 18}.

These are mostly **wave-2 light-arm unique losses** (A72 correct, arm abstains) plus some deep oracle/turn abstentions. Mechanism: evidence is in the pack (`GOLD_PRESENT` common) but the reader emits abstention / `EVIDENCE: none`.

| arm | n | example | gold_status | in-ctx gold spans | failing step |
|---|---:|---|---|---:|---|
| A72 | 11 | `pool120__A72__09d032c9` | GOLD_PRESENT | 1 | abstained despite power-bank preference span in s028. Confidence: SURE |
| A80 | 7 | `hard30__A80__32260d93` | GOLD_PRESENT | 1 | abstained despite s037 Netflix stand-up storytelling preference in context. Conf |
| A63 | 5 | `hard30__A63__32260d93` | GOLD_PRESENT | 1 | abstained despite s037 Netflix stand-up storytelling preference in context. Conf |
| A38 | 5 | `hard30__A38__32260d93` | GOLD_PRESENT | 1 | abstained despite s037 Netflix stand-up storytelling preference in context. Conf |
| A01 | 4 | `hard30__A01__3a704032` | GOLD_PRESENT | 3 | abstained although both acquisition spans are in the assembled history. |
| A41 | 4 | `hard30__A41__32260d93` | GOLD_PRESENT | 1 | abstained despite s037 Netflix stand-up storytelling preference in context. Conf |
| A64 | 4 | `hard30__A64__32260d93` | GOLD_PRESENT | 1 | abstained despite s037 Netflix stand-up storytelling preference in context. Conf |
| A79 | 4 | `hard30__A79__32260d93` | GOLD_PRESENT | 1 | abstained despite s037 Netflix stand-up storytelling preference in context. Conf |
| A48 | 4 | `hard30__A48__32260d93` | GOLD_PRESENT | 1 |  |
| A74 | 4 | `hard30__A74__32260d93` | GOLD_PRESENT | 1 |  |
| A02 | 3 | `hard30__A02__d6233ab6` | GOLD_PRESENT | 2 | abstained despite the only context session containing the preference-bearing HS  |
| A82 | 3 | `hard30__A82__d6233ab6` | GOLD_PRESENT | 2 | gold turns were in the turn pack; reader still abstained and cited nothing. |
| A75 | 3 | `hard30__A75__32260d93` | GOLD_PRESENT | 1 | abstained despite s037 Netflix stand-up storytelling preference in context. Conf |
| A76 | 3 | `hard30__A76__32260d93` | GOLD_PRESENT | 1 | abstained despite s037 Netflix stand-up storytelling preference in context. Conf |
| A77 | 3 | `hard30__A77__32260d93` | GOLD_PRESENT | 1 | abstained despite s037 Netflix stand-up storytelling preference in context. Conf |
| A78 | 3 | `hard30__A78__32260d93` | GOLD_PRESENT | 1 | abstained despite s037 Netflix stand-up storytelling preference in context. Conf |
| A03 | 3 | `hard30__A03__32260d93` | GOLD_PRESENT | 1 |  |
| A61 | 3 | `hard30__A61__32260d93` | GOLD_PRESENT | 1 |  |
| A47 | 2 | `hard30__A47__32260d93` | GOLD_PRESENT | 1 | abstained despite s037 Netflix stand-up storytelling preference in context. Conf |
| A50 | 2 | `hard30__A50__32260d93` | GOLD_PRESENT | 1 |  |
| A81 | 2 | `hard30__A81__32260d93` | GOLD_PRESENT | 1 |  |
| A62 | 1 | `hard30__A62__32260d93` | GOLD_PRESENT | 1 | abstained despite s037 Netflix stand-up storytelling preference in context. Conf |
| A73 | 1 | `hard30__A73__32260d93` | GOLD_PRESENT | 1 |  |
| A59 | 1 | `hard30__A59__32260d93` | GOLD_PRESENT | 1 |  |

**Quoted examples:**

##### `pool120__A72__09d032c9` (A72)

- Q: I've been having trouble with the battery life on my phone lately. Any tips?
- Gold: The user would prefer responses that build upon their previous mention of purchasing a portable power bank, such as suggestions on how to optimize its use, like ensuring it's fully charged before use. They might also appreciate tips on utilizing battery-saving features on their phone. The user may not prefer responses that suggest alternative solutions or unrelated advice.
- Reader raw:
```
ANSWER: I don't have enough information in our past conversations to answer this.
EVIDENCE: none
```
- Why refused: abstained despite power-bank preference span in s028. Confidence: SURE

##### `hard30__A80__32260d93` (A80)

- Q: Can you recommend a show or movie for me to watch tonight?
- Gold: The user would prefer recommendations for stand-up comedy specials on Netflix, especially those that are known for their storytelling. They may not prefer recommendations for other genres or platforms.
- Reader raw:
```
ANSWER: I don't have enough information in our past conversations to answer this.
EVIDENCE: none
---VERIFY---
ANSWER: I don't have enough information in our past conversations to answer this.
EVIDENCE: none
```
- Why refused: abstained despite s037 Netflix stand-up storytelling preference in context. Confidence: SURE

##### `hard30__A63__32260d93` (A63)

- Q: Can you recommend a show or movie for me to watch tonight?
- Gold: The user would prefer recommendations for stand-up comedy specials on Netflix, especially those that are known for their storytelling. They may not prefer recommendations for other genres or platforms.
- Reader raw:
```
REASONING: - None
ANSWER: I don't have enough information in our past conversations to answer this.
EVIDENCE: none
```
- Why refused: abstained despite s037 Netflix stand-up storytelling preference in context. Confidence: SURE

##### `hard30__A38__32260d93` (A38)

- Q: Can you recommend a show or movie for me to watch tonight?
- Gold: The user would prefer recommendations for stand-up comedy specials on Netflix, especially those that are known for their storytelling. They may not prefer recommendations for other genres or platforms.
- Reader raw:
```
ANSWER: I don't have enough information in our past conversations to answer this.
EVIDENCE: none
```
- Why refused: abstained despite s037 Netflix stand-up storytelling preference in context. Confidence: SURE

##### `hard30__A01__3a704032` (A01)

- Q: How many plants did I acquire in the last month?
- Gold: 3
- Reader raw:
```
I don't have enough information in our past conversations to answer this.
```
- Why refused: abstained although both acquisition spans are in the assembled history.

##### `hard30__A41__32260d93` (A41)

- Q: Can you recommend a show or movie for me to watch tonight?
- Gold: The user would prefer recommendations for stand-up comedy specials on Netflix, especially those that are known for their storytelling. They may not prefer recommendations for other genres or platforms.
- Reader raw:
```
ANSWER: I don't have enough information in our past conversations to answer this.
EVIDENCE: none
```
- Why refused: abstained despite s037 Netflix stand-up storytelling preference in context. Confidence: SURE

## 3. Method cards — CONFIRMED / MIXED / REFUTED

Per arm vs A72 on hard30 **screen**. Wins = A72 wrong, arm right (category = A72's failure). Losses = A72 right, arm wrong (category = arm's coded failure). “Mechanism fired?” = share of wins whose A72 failure ∈ card target primaries (from `card-to-category.json`).

### A01 — **MIXED** (mechanism fired: **partial**)

Targets: ['ASM']; seeds: ['RET-MISS', 'RET-PART', 'ASM']. hard30 correct=14/30 (screen). W=5 L=3; win∈tgt=3; loss∈tgt=0; nontgt L=3; tgt opp=5; fixed=3. Reason: target wins 3 but non-target losses 3 ≥ that.

**Wins (A72 failed, arm correct):**

- qid `5025383b` A72 primary **ASM**: A72 answered `Cooking and food-related discussions` vs gold `photography and cooking`; arm answered `Cooking and photography`. A72 failing step: only cooking half available in k=5 context; photography session ranked 8 so never seen → one-hobby answer.
- qid `c18a7dc8` A72 primary **ASM**: A72 answered `28 years` vs gold `7`; arm answered `7 years`. A72 failing step: current-age session dropped from k=5; with only age-at-graduation (25) present, invented "28 years" instead of 32−25=7.
- qid `gpt4_88806d6e` A72 primary **TEMP**: A72 answered `Mark and Sarah` vs gold `Tom`; arm answered `Tom`. A72 failing step: compared “about a month ago” vs “a few months ago” backwards; picked the more recent meet; never cited Tom’s s003.

**Losses (arm failed, A72 correct):**

- qid `67e0d0f2` arm primary **AGG**: arm `12` vs gold `20`; A72 had `20`. Failing step: reported only the Coursera 12; missed edX 8; cited s038 (Pinterest privacy) which has no course count.
- qid `eace081b` arm primary **Q-MISREAD**: arm `You haven't specified where you plan to stay for your birthday trip to Hawaii. You mentioned planning a trip to Oahu and discussed snorkeling spots like Hanauma Bay Nature Preserve and Shark's Cove, as well as hiking trails like Manoa Falls Trail and beaches like Kaimana Beach, Kailua Beach, Lanikai Beach, Shark's Cove, and Waialae Beach, but no specific accommodation was mentioned.` vs gold `Oahu`; A72 had `Oahu`. Failing step: read "stay on Oahu" as island itinerary but treated Q "where … stay" as lodging/hotel; refused island answer despite gold wording.
- qid `gpt4_7de946e7` arm primary **TEMP**: arm `skin tag removal` vs gold `Persistent cough`; A72 had `The persistent cough`. Failing step: ordered by citing only skin-tag date (Feb 22); ignored cough visit Feb 10 in s018 which is earlier.

### A02 — **CONFIRMED** (mechanism fired: **yes**)

Targets: ['AGG', 'ASM']; seeds: ['RET-MISS', 'RET-PART', 'ASM', 'BURIED']. hard30 correct=18/30 (screen). W=5 L=1; win∈tgt=4; loss∈tgt=0; nontgt L=1; tgt opp=8; fixed=4. Reason: W=5, win_in_target=4 (≥2/3), target_losses=0 < target_wins.

**Wins (A72 failed, arm correct):**

- qid `5025383b` A72 primary **ASM**: A72 answered `Cooking and food-related discussions` vs gold `photography and cooking`; arm answered `Cooking and photography`. A72 failing step: only cooking half available in k=5 context; photography session ranked 8 so never seen → one-hobby answer.
- qid `c18a7dc8` A72 primary **ASM**: A72 answered `28 years` vs gold `7`; arm answered `7 years`. A72 failing step: current-age session dropped from k=5; with only age-at-graduation (25) present, invented "28 years" instead of 32−25=7.
- qid `ef9cf60a` A72 primary **AGG**: A72 answered `$200` vs gold `$300`; arm answered `$300`. A72 failing step: used only the necklace ($200); never cited s051 spa card ($100) though it is in context (pos 2/5).

**Losses (arm failed, A72 correct):**

- qid `gpt4_2d58bcd6` arm primary **TEMP**: arm `The Nightingale` vs gold `'The Hate U Give'`; A72 had `The Hate U Give`. Failing step: chose the more recent finish ("last weekend") from s000; ignored Hate U Give finished for a meeting two weeks ago (earlier).

### A03 — **REFUTED** (mechanism fired: **no**)

Targets: ['AGG']; seeds: ['BURIED', 'AGG']. hard30 correct=16/30 (screen). W=6 L=2; win∈tgt=0; loss∈tgt=0; nontgt L=2; tgt opp=3; fixed=0. Reason: target A72 fails seen=3, fixed≤1 (0).

**Wins (A72 failed, arm correct):**

- qid `c18a7dc8` A72 primary **ASM**: A72 answered `28 years` vs gold `7`; arm answered `7 years`. A72 failing step: current-age session dropped from k=5; with only age-at-graduation (25) present, invented "28 years" instead of 32−25=7.
- qid `gpt4_1e4a8aeb` A72 primary **TEMP**: A72 answered `1 day` vs gold `6 days. 7 days (including the last day) is also acceptable.`; arm answered `6 days`. A72 failing step: cited both correct sessions (Apr 15 → Apr 21 = 6 days) but computed the gap as 1 day.
- qid `gpt4_88806d6e` A72 primary **TEMP**: A72 answered `Mark and Sarah` vs gold `Tom`; arm answered `Tom`. A72 failing step: compared “about a month ago” vs “a few months ago” backwards; picked the more recent meet; never cited Tom’s s003.

**Losses (arm failed, A72 correct):**

- qid `gpt4_65aabe59` arm primary **TEMP**: arm `The mesh network system was set up first.` vs gold `Smart thermostat`; A72 had `smart thermostat`. Failing step: noted month-ago thermostat and 3-weeks-ago mesh, then ordered mesh first. Confidence: SURE
- qid `gpt4_7de946e7` arm primary **TEMP**: arm `The skin tag removal` vs gold `Persistent cough`; A72 had `The persistent cough`. Failing step: NOTES already record cough on Feb 10 and skin tag on Feb 22, yet answer still names the later event as first. Confidence: SURE

### A38 — **REFUTED** (mechanism fired: **partial**)

Targets: ['AGG', 'TEMP']; seeds: ['TEMP', 'AGG']. hard30 correct=11/30 (screen). W=1 L=1; win∈tgt=1; loss∈tgt=0; nontgt L=1; tgt opp=7; fixed=1. Reason: target A72 fails seen=7, fixed≤1 (1).

**Wins (A72 failed, arm correct):**

- qid `gpt4_1e4a8aeb` A72 primary **TEMP**: A72 answered `1 day` vs gold `6 days. 7 days (including the last day) is also acceptable.`; arm answered `6 days`. A72 failing step: cited both correct sessions (Apr 15 → Apr 21 = 6 days) but computed the gap as 1 day.

**Losses (arm failed, A72 correct):**

- qid `gpt4_65aabe59` arm primary **OVER-ABS**: arm `I don't have enough information in our past conversations to answer this.` vs gold `Smart thermostat`; A72 had `smart thermostat`. Failing step: abstained despite both relative-time device cues present for ordering. Confidence: SURE

### A48 — **REFUTED** (mechanism fired: **partial**)

Targets: ['ASM']; seeds: ['RET-PART']. hard30 correct=12/30 (screen). W=2 L=1; win∈tgt=1; loss∈tgt=0; nontgt L=1; tgt opp=5; fixed=1. Reason: target A72 fails seen=5, fixed≤1 (1).

**Wins (A72 failed, arm correct):**

- qid `gpt4_1e4a8aeb` A72 primary **TEMP**: A72 answered `1 day` vs gold `6 days. 7 days (including the last day) is also acceptable.`; arm answered `6 days`. A72 failing step: cited both correct sessions (Apr 15 → Apr 21 = 6 days) but computed the gap as 1 day.
- qid `gpt4_9a159967` A72 primary **ASM**: A72 answered `American Airlines` vs gold `United Airlines`; arm answered `United Airlines`. A72 failing step: United (4 March segments) never entered the 5-session context; reader mode-picked among remaining airlines → American.

**Losses (arm failed, A72 correct):**

- qid `gpt4_65aabe59` arm primary **OVER-ABS**: arm `I don't have enough information in our past conversations to answer this.` vs gold `Smart thermostat`; A72 had `smart thermostat`. Failing step: abstained despite both relative-time device cues present for ordering. Confidence: SURE

### A50 — **REFUTED** (mechanism fired: **no**)

Targets: ['ASM']; seeds: ['RET-PART', 'ASM']. hard30 correct=13/30 (screen). W=1 L=2; win∈tgt=0; loss∈tgt=1; nontgt L=1; tgt opp=5; fixed=0. Reason: target A72 fails seen=5, fixed≤1 (0).

**Wins (A72 failed, arm correct):**

- qid `gpt4_1e4a8aeb` A72 primary **TEMP**: A72 answered `1 day` vs gold `6 days. 7 days (including the last day) is also acceptable.`; arm answered `6 days`. A72 failing step: cited both correct sessions (Apr 15 → Apr 21 = 6 days) but computed the gap as 1 day.

**Losses (arm failed, A72 correct):**

- qid `67e0d0f2` arm primary **ASM**: arm `12` vs gold `20`; A72 had `20`. Failing step: answered from the only visible addend; the 8-course edX session never entered the pack so 20 is unreachable. Confidence: SURE
- qid `71017276` arm primary **TEMP**: arm `5 weeks ago` vs gold `4`; A72 had `4 weeks ago`. Failing step: cited the right session/date but off-by-one week arithmetic (5 vs gold 4). Confidence: SURE

### A59 — **CONFIRMED** (mechanism fired: **yes**)

Targets: ['AGG', 'STALE', 'TEMP']; seeds: ['AGG', 'TEMP', 'STALE']. hard30 correct=17/30 (screen). W=3 L=0; win∈tgt=2; loss∈tgt=0; nontgt L=0; tgt opp=7; fixed=2. Reason: W=3, win_in_target=2 (≥2/3), target_losses=0 < target_wins.

**Wins (A72 failed, arm correct):**

- qid `5025383b` A72 primary **ASM**: A72 answered `Cooking and food-related discussions` vs gold `photography and cooking`; arm answered `Cooking and photography`. A72 failing step: only cooking half available in k=5 context; photography session ranked 8 so never seen → one-hobby answer.
- qid `ef9cf60a` A72 primary **AGG**: A72 answered `$200` vs gold `$300`; arm answered `$300`. A72 failing step: used only the necklace ($200); never cited s051 spa card ($100) though it is in context (pos 2/5).
- qid `gpt4_1e4a8aeb` A72 primary **TEMP**: A72 answered `1 day` vs gold `6 days. 7 days (including the last day) is also acceptable.`; arm answered `6 days`. A72 failing step: cited both correct sessions (Apr 15 → Apr 21 = 6 days) but computed the gap as 1 day.

### A61 — **REFUTED** (mechanism fired: **partial**)

Targets: ['ASM']; seeds: ['RET-PART']. hard30 correct=13/30 (screen). W=2 L=2; win∈tgt=2; loss∈tgt=2; nontgt L=0; tgt opp=5; fixed=2. Reason: target losses 2 ≥ target wins 2.

**Wins (A72 failed, arm correct):**

- qid `5025383b` A72 primary **ASM**: A72 answered `Cooking and food-related discussions` vs gold `photography and cooking`; arm answered `Cooking and photography`. A72 failing step: only cooking half available in k=5 context; photography session ranked 8 so never seen → one-hobby answer.
- qid `gpt4_9a159967` A72 primary **ASM**: A72 answered `American Airlines` vs gold `United Airlines`; arm answered `United Airlines`. A72 failing step: United (4 March segments) never entered the 5-session context; reader mode-picked among remaining airlines → American.

**Losses (arm failed, A72 correct):**

- qid `71017276` arm primary **ASM**: arm `I don't have enough information in our past conversations to answer this.` vs gold `4`; A72 had `4 weeks ago`. Failing step: chandelier/aunt turn never packed (empty summary), so abstention is forced by assembly. Confidence: SURE
- qid `gpt4_468eb063` arm primary **ASM**: arm `I don't have enough information in our past conversations to answer this.` vs gold `9 days ago. 10 days (including the last day) is also acceptable.`; A72 had `9 days ago`. Failing step: gold session remapped in but turn-snip left only empty #sum; abstained with Emma meet line unreachable.

### A62 — **CONFIRMED** (mechanism fired: **yes**)

Targets: ['TEMP']; seeds: ['TEMP']. hard30 correct=17/30 (screen). W=4 L=1; win∈tgt=3; loss∈tgt=0; nontgt L=1; tgt opp=4; fixed=3. Reason: W=4, win_in_target=3 (≥2/3), target_losses=0 < target_wins.

**Wins (A72 failed, arm correct):**

- qid `982b5123` A72 primary **TEMP**: A72 answered `3 months ago` vs gold `Five months ago`; arm answered `5 months ago`. A72 failing step: used only the "book three months in advance" interval; did not add the "wedding was two months ago" offset also in context → gold is 3+2=5 months.
- qid `gpt4_1e4a8aeb` A72 primary **TEMP**: A72 answered `1 day` vs gold `6 days. 7 days (including the last day) is also acceptable.`; arm answered `6 days`. A72 failing step: cited both correct sessions (Apr 15 → Apr 21 = 6 days) but computed the gap as 1 day.
- qid `gpt4_88806d6e` A72 primary **TEMP**: A72 answered `Mark and Sarah` vs gold `Tom`; arm answered `Tom`. A72 failing step: compared “about a month ago” vs “a few months ago” backwards; picked the more recent meet; never cited Tom’s s003.

**Losses (arm failed, A72 correct):**

- qid `67e0d0f2` arm primary **AGG**: arm `12` vs gold `20`; A72 had `20`. Failing step: counted Coursera 12 only; skipped in-context edX 8 addend. Confidence: SURE

### A63 — **REFUTED** (mechanism fired: **partial**)

Targets: ['AGG']; seeds: ['AGG']. hard30 correct=11/30 (screen). W=3 L=3; win∈tgt=1; loss∈tgt=0; nontgt L=3; tgt opp=3; fixed=1. Reason: target A72 fails seen=3, fixed≤1 (1).

**Wins (A72 failed, arm correct):**

- qid `a3838d2b` A72 primary **AGG**: A72 answered `0` vs gold `4`; arm answered `4`. A72 failing step: treated only the Run session as relevant and answered zero priors; ignored three earlier charity events already in the 5-session context (Dance, Food, Walk). Golf (needed for gold 4) is outside top-5.
- qid `gpt4_1e4a8aeb` A72 primary **TEMP**: A72 answered `1 day` vs gold `6 days. 7 days (including the last day) is also acceptable.`; arm answered `6`. A72 failing step: cited both correct sessions (Apr 15 → Apr 21 = 6 days) but computed the gap as 1 day.
- qid `gpt4_a56e767c` A72 primary **ASM**: A72 answered `2` vs gold `I attended four movie festivals.`; arm answered `4`. A72 failing step: k=5 assembly never included answer_cf9e3940_2 (rank 9); only 2 of 4 festivals remained, and reader counted those two.

**Losses (arm failed, A72 correct):**

- qid `0100672e` arm primary **OVER-ABS**: arm `I don't have enough information in our past conversations to answer this.` vs gold `$12`; A72 had `$12`. Failing step: saw the $60 total but abstained instead of dividing by the in-context count of 5. Confidence: SURE
- qid `67e0d0f2` arm primary **OVER-ABS**: arm `I don't have enough information in our past conversations to answer this.` vs gold `20`; A72 had `20`. Failing step: named both addend sessions in REASONING/EVIDENCE yet abstained instead of summing 12+8=20. Confidence: SURE
- qid `gpt4_7de946e7` arm primary **TEMP**: arm `skin tag removal` vs gold `Persistent cough`; A72 had `The persistent cough`. Failing step: listed both dated events yet picked the later skin-tag (Feb 22) over the earlier cough visit (Feb 10). Confidence: SURE

### A73 — **REFUTED** (mechanism fired: **partial**)

Targets: ['STALE', 'TEMP']; seeds: ['TEMP', 'STALE']. hard30 correct=10/30 (screen). W=1 L=5; win∈tgt=1; loss∈tgt=4; nontgt L=1; tgt opp=4; fixed=1. Reason: target A72 fails seen=4, fixed≤1 (1).

**Wins (A72 failed, arm correct):**

- qid `gpt4_88806d6e` A72 primary **TEMP**: A72 answered `Mark and Sarah` vs gold `Tom`; arm answered `Tom`. A72 failing step: compared “about a month ago” vs “a few months ago” backwards; picked the more recent meet; never cited Tom’s s003.

**Losses (arm failed, A72 correct):**

- qid `67e0d0f2` arm primary **AGG**: arm `12` vs gold `20`; A72 had `20`. Failing step: counted only the Coursera 12; never added the in-context edX 8 from s006. Confidence: SURE
- qid `gpt4_2d58bcd6` arm primary **TEMP**: arm `The Nightingale` vs gold `'The Hate U Give'`; A72 had `The Hate U Give`. Failing step: picked later finish (last weekend) over earlier (two weeks ago). Confidence: SURE
- qid `gpt4_468eb063` arm primary **TEMP**: arm `13 days ago` vs gold `9 days ago. 10 days (including the last day) is also acceptable.`; A72 had `9 days ago`. Failing step: cited s039 but answered 13 days ago instead of 9 (2023-04-11→2023-04-20). Confidence: SURE

### A74 — **MIXED** (mechanism fired: **partial**)

Targets: ['ASM']; seeds: ['ASM']. hard30 correct=14/30 (screen). W=4 L=3; win∈tgt=2; loss∈tgt=1; nontgt L=2; tgt opp=5; fixed=2. Reason: target wins 2 but non-target losses 2 ≥ that.

**Wins (A72 failed, arm correct):**

- qid `5025383b` A72 primary **ASM**: A72 answered `Cooking and food-related discussions` vs gold `photography and cooking`; arm answered `Cooking and photography`. A72 failing step: only cooking half available in k=5 context; photography session ranked 8 so never seen → one-hobby answer.
- qid `gpt4_1e4a8aeb` A72 primary **TEMP**: A72 answered `1 day` vs gold `6 days. 7 days (including the last day) is also acceptable.`; arm answered `6 days`. A72 failing step: cited both correct sessions (Apr 15 → Apr 21 = 6 days) but computed the gap as 1 day.
- qid `gpt4_88806d6e` A72 primary **TEMP**: A72 answered `Mark and Sarah` vs gold `Tom`; arm answered `Tom`. A72 failing step: compared “about a month ago” vs “a few months ago” backwards; picked the more recent meet; never cited Tom’s s003.

**Losses (arm failed, A72 correct):**

- qid `eace081b` arm primary **OVER-ABS**: arm `I don't have enough information in our past conversations to answer this.` vs gold `Oahu`; A72 had `Oahu`. Failing step: abstained despite gold stay-on-Oahu update packed in s037. Confidence: SURE
- qid `gpt4_468eb063` arm primary **ASM**: arm `I don't have enough information in our past conversations to answer this.` vs gold `9 days ago. 10 days (including the last day) is also acceptable.`; A72 had `9 days ago`. Failing step: meet-Emma gold session never entered pack (rank 10 past k); abstained on empty evidence.
- qid `gpt4_65aabe59` arm primary **TEMP**: arm `mesh network system` vs gold `Smart thermostat`; A72 had `smart thermostat`. Failing step: cited both offsets yet chose the later mesh as first. Confidence: SURE

### A75 — **REFUTED** (mechanism fired: **partial**)

Targets: ['ASM']; seeds: ['ASM', 'RET-PART']. hard30 correct=14/30 (screen). W=2 L=0; win∈tgt=1; loss∈tgt=0; nontgt L=0; tgt opp=5; fixed=1. Reason: target A72 fails seen=5, fixed≤1 (1).

**Wins (A72 failed, arm correct):**

- qid `gpt4_1e4a8aeb` A72 primary **TEMP**: A72 answered `1 day` vs gold `6 days. 7 days (including the last day) is also acceptable.`; arm answered `6 days`. A72 failing step: cited both correct sessions (Apr 15 → Apr 21 = 6 days) but computed the gap as 1 day.
- qid `gpt4_9a159967` A72 primary **ASM**: A72 answered `American Airlines` vs gold `United Airlines`; arm answered `United Airlines`. A72 failing step: United (4 March segments) never entered the 5-session context; reader mode-picked among remaining airlines → American.

### A78 — **REFUTED** (mechanism fired: **no**)

Targets: ['ASM']; seeds: ['RET-MISS', 'RET-PART']. hard30 correct=14/30 (screen). W=1 L=1; win∈tgt=0; loss∈tgt=0; nontgt L=1; tgt opp=5; fixed=0. Reason: target A72 fails seen=5, fixed≤1 (0).

**Wins (A72 failed, arm correct):**

- qid `gpt4_1e4a8aeb` A72 primary **TEMP**: A72 answered `1 day` vs gold `6 days. 7 days (including the last day) is also acceptable.`; arm answered `6 days`. A72 failing step: cited both correct sessions (Apr 15 → Apr 21 = 6 days) but computed the gap as 1 day.

**Losses (arm failed, A72 correct):**

- qid `0100672e` arm primary **OVER-ABS**: arm `I don't have enough information in our past conversations to answer this.` vs gold `$12`; A72 had `$12`. Failing step: both $60 and count-of-5 spans packed; abstained with empty evidence instead of $60/5. Confidence: SURE

### A81 — **CONFIRMED** (mechanism fired: **yes**)

Targets: ['AGG']; seeds: ['BURIED', 'AGG']. hard30 correct=14/30 (screen). W=3 L=1; win∈tgt=2; loss∈tgt=0; nontgt L=1; tgt opp=3; fixed=2. Reason: W=3, win_in_target=2 (≥2/3), target_losses=0 < target_wins.

**Wins (A72 failed, arm correct):**

- qid `3a704032` A72 primary **AGG**: A72 answered `2` vs gold `3`; arm answered `3`. A72 failing step: counted only the nursery pair in s001; never added the snake plant in s016 though it is in context.
- qid `5025383b` A72 primary **ASM**: A72 answered `Cooking and food-related discussions` vs gold `photography and cooking`; arm answered `Cooking and photography`. A72 failing step: only cooking half available in k=5 context; photography session ranked 8 so never seen → one-hobby answer.
- qid `ef9cf60a` A72 primary **AGG**: A72 answered `$200` vs gold `$300`; arm answered `$300`. A72 failing step: used only the necklace ($200); never cited s051 spa card ($100) though it is in context (pos 2/5).

**Losses (arm failed, A72 correct):**

- qid `gpt4_468eb063` arm primary **ASM**: arm `I don't have enough information in our past conversations to answer this.` vs gold `9 days ago. 10 days (including the last day) is also acceptable.`; A72 had `9 days ago`. Failing step: meet-Emma gold session never entered pack (rank 7 past k); abstained on empty evidence.

### A82 — **MIXED** (mechanism fired: **partial**)

Targets: ['AGG']; seeds: ['BURIED', 'AGG']. hard30 correct=18/30 (screen). W=5 L=2; win∈tgt=2; loss∈tgt=0; nontgt L=2; tgt opp=3; fixed=2. Reason: target wins 2 but non-target losses 2 ≥ that.

**Wins (A72 failed, arm correct):**

- qid `3a704032` A72 primary **AGG**: A72 answered `2` vs gold `3`; arm answered `3`. A72 failing step: counted only the nursery pair in s001; never added the snake plant in s016 though it is in context.
- qid `5025383b` A72 primary **ASM**: A72 answered `Cooking and food-related discussions` vs gold `photography and cooking`; arm answered `cooking and photography`. A72 failing step: only cooking half available in k=5 context; photography session ranked 8 so never seen → one-hobby answer.
- qid `ef9cf60a` A72 primary **AGG**: A72 answered `$200` vs gold `$300`; arm answered `$300`. A72 failing step: used only the necklace ($200); never cited s051 spa card ($100) though it is in context (pos 2/5).

**Losses (arm failed, A72 correct):**

- qid `67e0d0f2` arm primary **OVER-ABS**: arm `I don't have enough information in our past conversations to answer this.` vs gold `20`; A72 had `20`. Failing step: both addends present in context; refused to answer / gave no EVIDENCE instead of summing 8+12=20.
- qid `gpt4_65aabe59` arm primary **TEMP**: arm `mesh network system` vs gold `Smart thermostat`; A72 had `smart thermostat`. Failing step: treated mesh as first; used s002#t4 ISP router "since mid-January" as mesh timing, and cited s033#t4 which actually dates the thermostat a month ago (earlier than "recently" mesh).

## 4. Matrices

### Category × question type

| category | knowledge-update | multi-session | single-session-preference | single-session-user | temporal-reasoning | total |
|---|---:|---:|---:|---:|---:|---:|
| TEMP | 0 | 0 | 0 | 0 | 38 | 38 |
| AGG | 1 | 16 | 0 | 0 | 3 | 20 |
| ASM | 0 | 15 | 1 | 15 | 10 | 41 |
| OVER-ABS | 9 | 26 | 27 | 5 | 18 | 85 |
| STALE | 13 | 0 | 0 | 0 | 0 | 13 |
| OVER-ANS | 0 | 0 | 0 | 0 | 3 | 3 |
| PREF | 0 | 0 | 2 | 0 | 0 | 2 |
| Q-MISREAD | 1 | 0 | 0 | 1 | 0 | 2 |
| GOLD | 0 | 0 | 0 | 0 | 1 | 1 |

### Category × arm (top counts; full JSON in `report-full-matrices.json`)

| category | arm breakdown |
|---|---|
| TEMP | A72:9, A01:5, A02:5, A82:4, A73:4, A76:2, A03:2, A48:1, A81:1, A79:1, A77:1, A74:1, A50:1, A63:1 |
| AGG | A72:10, A01:4, A02:3, A63:1, A62:1, A73:1 |
| ASM | A72:16, A82:4, A47:3, A61:3, A81:2, A74:2, A62:1, A38:1, A41:1, A64:1, A80:1, A79:1, A77:1, A73:1, A59:1, A48:1, A50:1 |
| OVER-ABS | A72:11, A80:7, A63:5, A38:5, A01:4, A41:4, A64:4, A79:4, A48:4, A74:4, A02:3, A82:3, A75:3, A76:3, A77:3, A78:3, A03:3, A61:3, A47:2, A50:2, A81:2, A62:1, A73:1, A59:1 |
| STALE | A72:6, A01:1, A41:1, A75:1, A76:1, A59:1, A03:1, A81:1 |
| OVER-ANS | A72:1, A02:1, A82:1 |
| PREF | A01:1, A72:1 |
| Q-MISREAD | A01:1, A63:1 |
| GOLD | A72:1 |

### Win/loss per arm per category (hard30 screen vs A72)

Wins tabulated by **A72 failure category**; losses by **arm failure category**.

- **A01** (MIXED): wins_by_a72_cat={'ASM': 3, 'TEMP': 1, 'OVER-ANS': 1}; losses_by_x_cat={'AGG': 1, 'Q-MISREAD': 1, 'TEMP': 1}
- **A02** (CONFIRMED): wins_by_a72_cat={'ASM': 3, 'AGG': 1, 'TEMP': 1}; losses_by_x_cat={'TEMP': 1}
- **A03** (REFUTED): wins_by_a72_cat={'ASM': 3, 'TEMP': 2, 'OVER-ANS': 1}; losses_by_x_cat={'TEMP': 2}
- **A04** (NO SIGNAL): wins_by_a72_cat={'OVER-ANS': 1}; losses_by_x_cat={'UNK': 10}
- **A38** (REFUTED): wins_by_a72_cat={'TEMP': 1}; losses_by_x_cat={'OVER-ABS': 1}
- **A41** (NO SIGNAL): wins_by_a72_cat={}; losses_by_x_cat={}
- **A47** (NO SIGNAL): wins_by_a72_cat={'ASM': 1}; losses_by_x_cat={'ASM': 1}
- **A48** (REFUTED): wins_by_a72_cat={'TEMP': 1, 'ASM': 1}; losses_by_x_cat={'OVER-ABS': 1}
- **A50** (REFUTED): wins_by_a72_cat={'TEMP': 1}; losses_by_x_cat={'ASM': 1, 'TEMP': 1}
- **A59** (CONFIRMED): wins_by_a72_cat={'ASM': 1, 'AGG': 1, 'TEMP': 1}; losses_by_x_cat={}
- **A61** (REFUTED): wins_by_a72_cat={'ASM': 2}; losses_by_x_cat={'ASM': 2}
- **A62** (CONFIRMED): wins_by_a72_cat={'TEMP': 3, 'OVER-ANS': 1}; losses_by_x_cat={'AGG': 1}
- **A63** (REFUTED): wins_by_a72_cat={'AGG': 1, 'TEMP': 1, 'ASM': 1}; losses_by_x_cat={'OVER-ABS': 2, 'TEMP': 1}
- **A64** (NO SIGNAL): wins_by_a72_cat={'AGG': 1}; losses_by_x_cat={}
- **A73** (REFUTED): wins_by_a72_cat={'TEMP': 1}; losses_by_x_cat={'AGG': 1, 'TEMP': 4}
- **A74** (MIXED): wins_by_a72_cat={'ASM': 2, 'TEMP': 2}; losses_by_x_cat={'OVER-ABS': 1, 'ASM': 1, 'TEMP': 1}
- **A75** (REFUTED): wins_by_a72_cat={'TEMP': 1, 'ASM': 1}; losses_by_x_cat={}
- **A76** (NO SIGNAL): wins_by_a72_cat={'ASM': 3, 'TEMP': 2}; losses_by_x_cat={'TEMP': 1}
- **A77** (NO SIGNAL): wins_by_a72_cat={'ASM': 2, 'TEMP': 2}; losses_by_x_cat={'TEMP': 1}
- **A78** (REFUTED): wins_by_a72_cat={'TEMP': 1}; losses_by_x_cat={'OVER-ABS': 1}
- **A79** (NO SIGNAL): wins_by_a72_cat={}; losses_by_x_cat={'TEMP': 1}
- **A80** (NO SIGNAL): wins_by_a72_cat={'OVER-ANS': 1}; losses_by_x_cat={'OVER-ABS': 3}
- **A81** (CONFIRMED): wins_by_a72_cat={'AGG': 2, 'ASM': 1}; losses_by_x_cat={'ASM': 1}
- **A82** (MIXED): wins_by_a72_cat={'AGG': 2, 'ASM': 2, 'TEMP': 1}; losses_by_x_cat={'OVER-ABS': 1, 'TEMP': 1}

## 5. Both-fail sample (30 of 231)
Universe: 231 hard30 light-arm both-fail rows (arm wrong ∧ A72 wrong), listed not coded in wave 2 (`artifacts/coding/wave2-both-fail-listed.json`). Sample: **30** rows, seed **47**, stratified across arms (`artifacts/coding/bothfail-sample.json`). Coded light-form, blind, final taxonomy. **hard30 is a screen.**
Primary counts in sample: **ASM** 10, **AGG** 10, **OVER-ABS** 3, **STALE** 3, **TEMP** 2, **OVER-ANS** 1, **Q-MISREAD** 1.
All sample primaries are in the existing 9-category taxonomy. Share OVER-ABS=10%, ASM=33% (wave-2 light was 75/132≈57% OVER-ABS, 30/132≈23% ASM). Both-fail rows still land in the same buckets; they are not a new failure species.

| card_id | primary | subtype/failing step (short) |
|---|---|---|
| `hard30__A03__d6233ab6` | OVER-ABS | marked gold HS preference session irrelevant and abstained. Confidence: SURE |
| `hard30__A38__ba61f0b9` | STALE | answered stale half=5 instead of later update "6 women" in cited s041. Confidence: SURE |
| `hard30__A41__gpt4_9a159967` | ASM | United multi-flight session never packed; answered from visible American/Southwest only. Confidence: |
| `hard30__A47__3a704032` | AGG | counted nursery pair only; skipped in-context s016 snake plant → undercount vs gold 3. Confidence: S |
| `hard30__A48__c18a7dc8` | ASM | age-32 session never assembled; abstention forced for 32−25=7. Confidence: SURE |
| `hard30__A50__gpt4_a56e767c` | ASM | multi-festival gold sessions dropped from pack; answer matches sole visible AFI. Confidence: SURE |
| `hard30__A59__gpt4_9a159967` | ASM | United session cut past pack; picked Southwest from remaining March flight. Confidence: SURE |
| `hard30__A61__gpt4_fe651585_abs` | OVER-ANS | one-sided Alex evidence only; answered instead of abstaining. Confidence: SURE |
| `hard30__A62__a3838d2b` | ASM | golf prior never packed so gold 4 unreachable; also zeroed three in-pack priors. Confidence: SURE |
| `hard30__A63__3a704032` | AGG | overcounted to 7 by adding basil/fern/violets/spider not acquired in-window. Confidence: SURE |
| `hard30__A64__a3838d2b` | AGG | zeroed present priors; answered 0 from anchor s004 only. |
| `hard30__A73__ef9cf60a` | AGG | took only s013 necklace; never added s051 $100. |
| `hard30__A74__d6233ab6` | ASM | abstained after preference session never retrieved. |
| `hard30__A75__ef9cf60a` | AGG | cited only s013; skipped in-context spa $100. |
| `hard30__A76__ba61f0b9` | STALE | answered stale half=5 instead of July update 6. |
| `hard30__A77__gpt4_a56e767c` | AGG | session-level count 3; missed second festival inside s006. |
| `hard30__A78__gpt4_88806d6e` | TEMP | picked later beach meet; ignored earlier Tom offset. |
| `hard30__A79__ba61f0b9` | STALE | answered stale January half=5 over July update. |
| `hard30__A80__gpt4_a56e767c` | ASM | answered 2 from visible pair; multi-festival session never packed. |
| `hard30__A81__gpt4_9a159967` | OVER-ABS | abstained despite United/Southwest spans present for "most." |
| `hard30__A03__3a704032` | AGG | counted only nursery pair in s001 (2); dismissed s016 acquisition → ANSWER 2 not 3. |
| `hard30__A38__ef9cf60a` | AGG | summed only s013 necklace; never added s051 $100. |
| `hard30__A41__ef9cf60a` | AGG | cited only s013; skipped in-context spa addend. |
| `hard30__A47__ef9cf60a` | AGG | answered necklace alone; missed s051 $100 gift card. |
| `hard30__A48__gpt4_88806d6e` | TEMP | chose later Mark/Sarah meeting; ignored earlier Tom offset. |
| `hard30__A50__5025383b` | ASM | only cooking visible → answered one hobby; photography never packed. |
| `hard30__A59__d6233ab6` | OVER-ABS | abstained despite quotable personal HS memory in pack. |
| `hard30__A61__c18a7dc8` | ASM | both age/grad sessions outside pack → forced abstain. |
| `hard30__A62__gpt4_9a159967` | ASM | gold United never packed; abstained after seeing one-each SW/AA. |
| `hard30__A63__gpt4_9a159967` | Q-MISREAD | listed United/AA then answered numeric "2" instead of naming United as most-flown. |

## 6. Ranked fix hypotheses per category

### TEMP

1. **Force interval composition checklist**
   - Evidence: Wave-1 TEMP subtypes lead-time-only / missed-subtraction (e.g. `982b5123`, `e4e14d04`) cite one relative interval and skip the offset.
   - Cheapest test: Prompt-only: require listing each dated cue then arithmetic; cheapest test = re-judge saved A72 TEMP failures with that prompt (no retrieval change).
2. **Event-order explicit compare**
   - Evidence: Event-order subtype is the largest TEMP cluster (13); skin-tag vs cough (`gpt4_7de946e7`) picks the later event.
   - Cheapest test: Add “earlier/later?” line before ANSWER; test on the 13 event-order coded rows' saved contexts.

### AGG

1. **Enumerate items then count with item quotes**
   - Evidence: AGG undercount rows leave Walk/Golf / festivals unused while gold items are in context (`a3838d2b`).
   - Cheapest test: Require a bulleted item list with session ids before the number; test on A02 AGG losses (oracle already has items).
2. **Avoid session-level counting**
   - Evidence: Subtype session-vs-item appears when festivals share a session.
   - Cheapest test: Instruction: count user claims not sessions; test on `gpt4_a56e767c` family.

### ASM

1. **Raise k or pack gold turns**
   - Evidence: ASM k-cut / turn-snip dominate wave-2 (30 ASM); A75 k=10 is REFUTED on hard30 screen — depth alone did not convert.
   - Cheapest test: Cheapest negative test already done (A75). Positive: turn-unit packing (A82 MIXED) on ASM-labelled A72 fails only.
2. **Detect empty `#sum` stubs**
   - Evidence: A61 empty summary marked GOLD_PRESENT in metadata but answer turn absent — quality-w2 note.
   - Cheapest test: Refuse empty stubs in assembler; unit test on `hard30__A61__gpt4_468eb063`.

### OVER-ABS

1. **Answer when non-empty evidence spans exist**
   - Evidence: 85 OVER-ABS rows; gold often GOLD_PRESENT; reader still `EVIDENCE: none` (e.g. `32260d93`, `87f22b4a`).
   - Cheapest test: Soft gate: if ≥1 gold-like keyword/session in context, forbid abstention; replay on 20 OVER-ABS cards' saved contexts.
2. **Separate preference questions**
   - Evidence: pref-abstain subtype on Netflix/stand-up preference.
   - Cheapest test: Preference-specific prompt; test on `32260d93` across arms that abstained.

### STALE

1. **Prefer latest update for same slot**
   - Evidence: STALE rows keep January half=5 over July update (`ba61f0b9`).
   - Cheapest test: KU tag / last-write-wins instruction; test on STALE-coded cards (n=13 arm-rows).

### OVER-ANS

1. **Abstain when comparand missing**
   - Evidence: OVER-ANS on `_abs` when only one side present (`gpt4_fe651585_abs`).
   - Cheapest test: ABS detector already in data; reinforce abstain if opposite entity absent — test on 3 OVER-ANS rows.

### PREF

1. **Require personal fact citation**
   - Evidence: PREF answers generic advice with preference in context (`d6233ab6` A01).
   - Cheapest test: Must cite preference span; test on 2 PREF rows.

### Q-MISREAD

1. **Restate question intent**
   - Evidence: Q-MISREAD rare (2); stay=hotel vs other intent.
   - Cheapest test: One-line intent paraphrase before answer; test on those 2 rows.

### GOLD

1. **Exclude from W/L (already)**
   - Evidence: GOLD is label/encoding error (`370a8ff4` ISO week).
   - Cheapest test: No reader fix; keep exclusion rule. Audit gold week encoding offline.

## 7. Uncertainty per verdict (hard30 **screen**)
All W/L are vs A72 on hard30 (screen set). Unstable A72 qids and JUDGE/GOLD excluded from W/L. What would flip the label uses the brief rule in `analysis/s10/verdicts.py`.

| arm | verdict | W | L | win∈tgt | loss∈tgt | nontgt L | tgt opp | fixed | what would flip |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| A01 | MIXED | 5 | 3 | 3 | 0 | 3 | 5 | 3 | cut nontarget losses below target wins, or raise target-win share to ≥2/3 with W≥3 for CONFIRMED |
| A02 | CONFIRMED | 5 | 1 | 4 | 0 | 1 | 8 | 4 | drop to <2/3 target wins (need ≤2 target wins) or target losses ≥ target wins |
| A03 | REFUTED | 6 | 2 | 0 | 0 | 2 | 3 | 0 | fix ≥2 of 3 target A72 fails (now fixed=0) |
| A04 | NO SIGNAL | 1 | 10 | 0 | 0 | 10 | 0 | 0 | need W≥3 with ≥2/3 target wins and target losses < target wins (CONFIRMED), or clear REFUTED/MIXED pattern |
| A38 | REFUTED | 1 | 1 | 1 | 0 | 1 | 7 | 1 | fix ≥2 of 7 target A72 fails (now fixed=1) |
| A41 | NO SIGNAL | 0 | 0 | 0 | 0 | 0 | 1 | 0 | need W≥3 with ≥2/3 target wins and target losses < target wins (CONFIRMED), or clear REFUTED/MIXED pattern |
| A47 | NO SIGNAL | 1 | 1 | 0 | 0 | 1 | 0 | 0 | need W≥3 with ≥2/3 target wins and target losses < target wins (CONFIRMED), or clear REFUTED/MIXED pattern |
| A48 | REFUTED | 2 | 1 | 1 | 0 | 1 | 5 | 1 | fix ≥2 of 5 target A72 fails (now fixed=1) |
| A50 | REFUTED | 1 | 2 | 0 | 1 | 1 | 5 | 0 | fix ≥2 of 5 target A72 fails (now fixed=0) |
| A59 | CONFIRMED | 3 | 0 | 2 | 0 | 0 | 7 | 2 | drop to <2/3 target wins (need ≤1 target wins) or target losses ≥ target wins |
| A61 | REFUTED | 2 | 2 | 2 | 2 | 0 | 5 | 2 | raise target wins above target losses |
| A62 | CONFIRMED | 4 | 1 | 3 | 0 | 1 | 4 | 3 | drop to <2/3 target wins (need ≤1 target wins) or target losses ≥ target wins |
| A63 | REFUTED | 3 | 3 | 1 | 0 | 3 | 3 | 1 | fix ≥2 of 3 target A72 fails (now fixed=1) |
| A64 | NO SIGNAL | 1 | 0 | 0 | 0 | 0 | 1 | 0 | need W≥3 with ≥2/3 target wins and target losses < target wins (CONFIRMED), or clear REFUTED/MIXED pattern |
| A73 | REFUTED | 1 | 5 | 1 | 4 | 1 | 4 | 1 | fix ≥2 of 4 target A72 fails (now fixed=1) |
| A74 | MIXED | 4 | 3 | 2 | 1 | 2 | 5 | 2 | cut nontarget losses below target wins, or raise target-win share to ≥2/3 with W≥3 for CONFIRMED |
| A75 | REFUTED | 2 | 0 | 1 | 0 | 0 | 5 | 1 | fix ≥2 of 5 target A72 fails (now fixed=1) |
| A76 | NO SIGNAL | 5 | 1 | 3 | 0 | 1 | 5 | 3 | need W≥3 with ≥2/3 target wins and target losses < target wins (CONFIRMED), or clear REFUTED/MIXED pattern |
| A77 | NO SIGNAL | 4 | 1 | 2 | 0 | 1 | 5 | 2 | need W≥3 with ≥2/3 target wins and target losses < target wins (CONFIRMED), or clear REFUTED/MIXED pattern |
| A78 | REFUTED | 1 | 1 | 0 | 0 | 1 | 5 | 0 | fix ≥2 of 5 target A72 fails (now fixed=0) |
| A79 | NO SIGNAL | 0 | 1 | 0 | 0 | 1 | 1 | 0 | need W≥3 with ≥2/3 target wins and target losses < target wins (CONFIRMED), or clear REFUTED/MIXED pattern |
| A80 | NO SIGNAL | 1 | 3 | 1 | 0 | 3 | 1 | 1 | need W≥3 with ≥2/3 target wins and target losses < target wins (CONFIRMED), or clear REFUTED/MIXED pattern |
| A81 | CONFIRMED | 3 | 1 | 2 | 0 | 1 | 3 | 2 | drop to <2/3 target wins (need ≤1 target wins) or target losses ≥ target wins |
| A82 | MIXED | 5 | 2 | 2 | 0 | 2 | 3 | 2 | cut nontarget losses below target wins, or raise target-win share to ≥2/3 with W≥3 for CONFIRMED |

NOT RUN arms: upper bounds only in `card-verdicts.json` (A72/A02 wave-1 failures in targets). NO SIGNAL arms with W&lt;3 are under-powered on this screen — do not over-read.

## Traceability

| piece | source |
|---|---|
| short summary | `errors-report.md` |
| definitions | `artifacts/taxonomy/categories.md` |
| coded rows | `artifacts/taxonomy/wave1-primary.json`, `wave2-primary.json`, coded batches |
| matrices | `artifacts/report-full-matrices.json` |
| examples/method digests | `artifacts/report-full-bundle.json` |
| verdicts | `artifacts/card-verdicts.json` |
| both-fail sample | `artifacts/coding/bothfail-sample.json` + `artifacts/coded/bothfail/` |
| spot-check | `checks/judge-spotcheck-summary.json` |
