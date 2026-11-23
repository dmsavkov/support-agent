# s11 wave1 batch06 open-codes (blind)

## 59524333 · A05 · m_union61 · auto=evidence_present_wrong · KU · GOLD_PRESENT · recall=1.0

**Gold span:** Two gym-time facts: older s078 (2023-02-11) “usually go to at 7:00 pm…”; newer s460 (2023-05-30) “gym, which is usually at 6:00 pm.” Gold answer is **6:00 pm** (knowledge-update).

**Reader:** `ANSWER: 7:00 pm` / `EVIDENCE: s078`

**Failing step:** Reader synthesis / temporal preference — both spans in context; chose the older MWF 7pm over the later usual 6pm.

**Evidence quotes:**
- Q: “What time do I usually go to the gym?”
- «GOLD»…“I usually go to at 7:00 pm on Mondays, Wednesdays, and Fridays”«/GOLD» (s078, Feb)
- «GOLD»…“head to the gym, which is usually at 6:00 pm”«/GOLD» (s460, May)
- reader_raw: “ANSWER: 7:00 pm / EVIDENCE: s078”

**Open-code:** Classic KU conflict. Retriever surfaced both; reader anchored on rank-1 older habit and ignored the later “usually at 6:00 pm” update. Not missing evidence — wrong temporal resolution.

**Code-hint:** TEMP|STALE — prefer later “usually” over earlier schedule detail

**Judge:** FAIL justified (7pm ≠ 6pm). Root = temporal/stale preference, not retrieval.

**Confidence:** SURE

---

## 10e09553 · A30 · m_union61 · auto=abstention_error · KU · GOLD_PRESENT · recall=1.0

**Gold span:** Need the *earlier* Lake Michigan/Alex trip before 7/22 → 7/10 catch count **7**. Both trip facts in context (s022: 7 on 7/10; s468: 9 on 7/22).

**Reader:** abstains — “I don't have enough information…” / `EVIDENCE: none`

**Failing step:** Reader over-abstains despite both dated facts being present in retrieved context (s022 in reader_ctx).

**Evidence quotes:**
- Q: “…earlier fishing trip to Lake Michigan before the 7/22 trip?”
- «GOLD»…“caught 7 largemouth bass on my trip to Lake Michigan with Alex on 7/10”«/GOLD»
- «GOLD»…“with Alex on 7/22 - we caught 9 largemouth bass that day”«/GOLD»
- reader_raw abstention + EVIDENCE: none

**Open-code:** Gold present and separable by date. Reader fails to compare 7/10 vs 7/22 and refuses. Secondary risk of picking 9 if they had answered without the “earlier/before” constraint — but observed failure is refusal.

**Code-hint:** OVER-ABS|TEMP — dated pair present; need “before 7/22” → 7/10 → 7

**Judge:** FAIL justified. Root = over-abstention / failed temporal compare, not RET-MISS.

**Confidence:** SURE

---

## 87f22b4a · A30 · m_union61 · auto=abstention_error · MS · GOLD_PRESENT · recall=1.0

**Gold span:** Revenue = 40 dozen × $3/dozen = **$120**. Both factors in context (s188 quantity; s030 price).

**Reader:** abstains / EVIDENCE: none

**Failing step:** Assembly — refuses to multiply two present facts.

**Evidence quotes:**
- «GOLD»…“sold a total of 40 dozen eggs so far”«/GOLD» (s188)
- «GOLD»…“selling the eggs to my neighbor for $3 a dozen”«/GOLD» (s030)
- Gold: $120; reader abstains

**Open-code:** Multi-session product. Neither span alone states $120; reader must aggregate. Abstention with both operands present → ASM + OVER-ABS.

**Code-hint:** ASM|OVER-ABS — 40 dozen × $3 = $120; both operands in ctx

**Judge:** FAIL justified. Retrieval OK (recall=1); reader didn't assemble.

**Confidence:** SURE

---

## ba61f0b9 · A30 · m_union61 · auto=evidence_present_wrong · KU · GOLD_PRESENT · recall=1.0

**Gold span:** Later update s443 (2023-07-20): “6 women out of 10”. Earlier s282 (2023-01-18): “half of them are women” (=5/10). Gold = **6**.

**Reader:** `ANSWER: 5 women` / `EVIDENCE: s443, s329`

**Failing step:** Temporal/stale resolution — cites s443 (which states 6) but answers 5; likely used older “half” (s282, also in ctx) or misread. s329 is a different Rachel (VC) distractor.

**Evidence quotes:**
- «GOLD»…“Rachel's team … with 6 women out of 10 people”«/GOLD» (s443, Jul)
- «GOLD»…“team of 10 people … half of them are women”«/GOLD» (s282, Jan)
- reader_raw: “ANSWER: 5 women / EVIDENCE: s443, s329”

**Open-code:** Knowledge-update conflict. Correct later count is explicit in cited session s443; answer still mirrors the stale half→5. Distractor Rachel in s329 adds noise.

**Code-hint:** TEMP|STALE|FALSE-ANS — later “6 women” beats earlier “half”; don't answer 5

**Judge:** FAIL justified. Root = stale/wrong number despite gold present.

**Confidence:** SURE

---

## gpt4_65aabe59 · A30 · m_union61 · auto=abstention_error · TR · GOLD_PRESENT · recall=0.5

**Gold span:** Ordering smart thermostat vs mesh network. Thermostat span in ctx (s228): “set up my smart thermostat a month ago”. Mesh spans (s334) **not** in context (rank 11, in_context=false). Gold = Smart thermostat first.

**Reader:** abstains / EVIDENCE: none

**Failing step:** Retrieval partial — missing mesh timing evidence; reader cannot safely order devices, so abstains. Auto marks abstention_error because one gold span is present.

**Evidence quotes:**
- «GOLD»…“since I set up my smart thermostat a month ago”«/GOLD» (s228, in ctx)
- Gold-span quote (absent): “recently upgraded my home Wi-Fi router to a new mesh network system” (s334, not in ctx)
- context search: “mesh” count = 0; “smart thermostat” present
- reader abstains

**Open-code:** RET-PART is primary: only one side of the temporal pair retrieved. Abstention is locally rational; failure vs gold is mostly retrieval incompleteness for the comparison question.

**Code-hint:** RET-PART|TEMP — need mesh+thermostat relative timing; mesh missing from ctx

**Judge:** Card fails; primary blame retrieval partial, not pure OVER-ABS.

**Confidence:** LIKELY

---

## gpt4_7de946e7 · A30 · m_union61 · auto=evidence_present_wrong · TR · GOLD_PRESENT · recall=1.0

**Gold span:** Persistent cough visit Feb 10 (s048) before skin-tag removal Feb 22 (s005). Gold = **Persistent cough** first.

**Reader:** `ANSWER: skin tag removal` / `EVIDENCE: s005`

**Failing step:** Temporal ordering — both dates in context; picked later/rank-1 skin-tag event instead of earlier cough.

**Evidence quotes:**
- «GOLD»…“persistent cough … Dr. Smith, on February 10th”«/GOLD» (s048)
- «GOLD»…“remove a skin tag … on February 22nd”«/GOLD» (s005)
- reader_raw: “ANSWER: skin tag removal / EVIDENCE: s005”

**Open-code:** Both endpoints present with explicit calendar dates. Reader used the top-ranked session and answered the later procedure, inverting order.

**Code-hint:** TEMP|FALSE-ANS — Feb 10 cough precedes Feb 22 skin tag

**Judge:** FAIL justified. Retrieval OK; temporal compare failed.

**Confidence:** SURE

---

## 720133ac · A47 · m_union61 · auto=assembly_drop · MS · GOLD_PRESENT · recall=0.5

**Gold span:** Lola vet consultation **$50** (s453, not in ctx) + flea med **$25** (s205, in ctx) = **$75**. Only flea half present.

**Reader:** `ANSWER: $125` / `EVIDENCE: s205, s058`

**Failing step:** Retrieval drops vet fee; reader then falsely assembles $125 (likely Boris vet **$100** in s382 + Lola flea **$25**), citing irrelevant s058 (Whiskers flea shopping).

**Evidence quotes:**
- «GOLD»…“flea and tick prevention medication, it was $25”«/GOLD» (s205, in ctx)
- Absent gold quote: “took Lola to the vet … consultation fee was $50” (s453 not in ctx; `$50` absent from context_text)
- Present distractor: “I spent $100 on vet care for Boris…” (s382)
- reader_raw: “ANSWER: $125 / EVIDENCE: s205, s058”

**Open-code:** Auto assembly_drop matches missing $50 operand. Wrong $125 is AGG/FALSE-ANS over available pet-cost numbers (100+25), not the gold pair.

**Code-hint:** RET-PART|ASM|FALSE-ANS — need Lola $50+$25; don't sum Boris $100+$25

**Judge:** FAIL justified. Mixed retrieval + false assembly.

**Confidence:** SURE

---

## 87f22b4a · A47 · m_union61 · auto=abstention_error · MS · GOLD_PRESENT · recall=1.0

**Gold span:** Same egg-revenue product as A30 twin: 40 dozen × $3 = **$120**; both spans in context.

**Reader:** abstains / EVIDENCE: none

**Failing step:** Assembly / over-abstention.

**Evidence quotes:**
- «GOLD»…“sold a total of 40 dozen eggs so far”«/GOLD»
- «GOLD»…“selling the eggs … for $3 a dozen”«/GOLD»
- reader abstains

**Open-code:** Identical mechanism to A30__87f22b4a: operands present, product not stated, reader refuses to multiply.

**Code-hint:** ASM|OVER-ABS — 40×$3=$120 from two sessions

**Judge:** FAIL justified; retrieval sufficient.

**Confidence:** SURE

---

## ba61f0b9 · A47 · m_union61 · auto=abstention_error · KU · GOLD_ABSENT · recall=0.0

**Gold span:** Rachel-team “6 women” / “half … women” sessions **not** in context (ranks 6 & 27; in_context=false). Only unrelated Rachel mentions (friends list / girls’ night).

**Reader:** abstains / EVIDENCE: none

**Failing step:** Retrieval miss — gold absent from reader context.

**Evidence quotes:**
- gold_status=GOLD_ABSENT; n_gold_markers=0
- Absent span quotes re “6 women out of 10” / “half of them are women” not found in context_text
- Context Rachel hits are social (“add Rachel to the list… girls' night”), not manager-team counts
- “women” count in context_text = 0
- reader abstains

**Open-code:** Reader abstention is appropriate given empty evidence. Card failure is RET-MISS (system didn't supply gold). Auto abstention_error is misleading relative to gold_status.

**Code-hint:** RET-MISS — manager-Rachel headcount sessions never entered ctx

**Judge:** Answer abstention locally correct; pipeline failure = retrieval. Primary_guess RET-MISS.

**Confidence:** SURE

---

## bb7c3b45 · A47 · m_union61 · auto=abstention_error · MS · GOLD_PRESENT · recall=0.5

**Gold span:** Savings = $500 retail − $200 paid = **$300**. Only paid price in ctx (s017); retail $500 span (s066) missing (rank 11).

**Reader:** abstains / EVIDENCE: none

**Failing step:** Retrieval partial — cannot compute savings from purchase price alone; abstains.

**Evidence quotes:**
- «GOLD»…“Jimmy Choo heels that I got at the outlet mall for $200”«/GOLD» (s017, in ctx)
- Absent: “Jimmy Choo heels … originally retailed for $500” (s066 not in ctx; `$500` absent)
- reader abstains

**Open-code:** RET-PART blocks ASM. Over-abstention only relative to full gold; with half evidence, refusal is reasonable.

**Code-hint:** RET-PART|ASM — need $500 and $200 to get $300 saved

**Judge:** Failure vs gold mainly retrieval incompleteness.

**Confidence:** SURE

---

## 3d86fd0a · A48 · m_union61 · auto=abstention_error · IE · GOLD_ABSENT · recall=0.0

**Gold span:** “For Sophia, it was a coffee shop in the city” (s121) not in context (rank None / in_context=false).

**Reader:** abstains / EVIDENCE: none

**Failing step:** Retrieval miss.

**Evidence quotes:**
- gold_status=GOLD_ABSENT; markers=0
- Absent gold quote not in context_text
- “Sophia” hits are book titles (“The Sophia Code”), not the person; “coffee” count=0
- reader abstains

**Open-code:** Clean RET-MISS. Abstention appropriate; no meet-location evidence in ctx.

**Code-hint:** RET-MISS — Sophia meet-location session absent from ctx

**Judge:** Locally correct abstention; failure = retrieval.

**Confidence:** SURE

---

## 4b24c848 · A48 · m_union61 · auto=abstention_error · KU · GOLD_PRESENT · recall=1.0

**Gold span:** Later count s318 (2023-09-30): “already got five tops from H&M”; earlier s017 (2023-08-11): “bought three tops”. Gold = **five**.

**Reader:** abstains / EVIDENCE: none

**Failing step:** Over-abstention / failed KU resolve despite both counts in context (reader_ctx includes s318 & s017).

**Evidence quotes:**
- «GOLD»…“I've already got five tops from H&M so far”«/GOLD» (s318, Sep)
- «GOLD»…“I've already bought three tops from H&M”«/GOLD» (s017, Aug)
- reader abstains

**Open-code:** Both values present; question “so far” should take latest five. Reader refuses instead of resolving the update.

**Code-hint:** OVER-ABS|TEMP — prefer later “five tops” over earlier “three”

**Judge:** FAIL justified; retrieval OK.

**Confidence:** SURE
