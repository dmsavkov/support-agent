# s11 wave1 batch05 open-codes (blind)

## gpt4_9a159967 · A82 · m_union61 · auto=evidence_present_wrong · recall=1.0 · GOLD_PRESENT

**Gold span:** United wins the March/April flight count. In-context United turn (s341): "In March, I took a business trip to Chicago with United Airlines, flying from my hometown to Chicago on the 10th and returning on the 12th, with two flights each way." Competing Southwest (s102): "I took a direct flight with Southwest Airlines from my hometown to Las Vegas in March" / "direct flight with Southwest Airlines from my hometown to Las Vegas in March, which was very convenient." April American mention exists in gold_spans (s479) but is not needed for the United count win.

**Reader:** `ANSWER: Southwest Airlines` / `EVIDENCE: s102#t0, s102#t2` — cites only the Southwest session, ignores United's multi-leg March trip.

**Failing step:** Aggregation / count across in-context airline trips (not retrieval; recall_at_k=1.0, gold in context).

**Evidence quotes:**
- context: "with two flights each way" + "United Airlines" (s341) → four March legs vs one Southwest March hop
- context: "direct flight with Southwest Airlines from my hometown to Las Vegas in March" (s102)
- reader_raw: "ANSWER: Southwest Airlines"

**Open-code:** Gold present for both airlines; correct answer needs counting flights in March–April. Reader latches onto top Southwest mentions (s102) and skips the United multi-flight evidence → wrong airline.

**Code-hint:** `AGG|count-flights|pref-top-southwest`

**Judge:** false (correctly rejects Southwest vs gold United)

**Confidence:** SURE

---

## gpt4_a56e767c · A82 · m_union61 · auto=assembly_drop · recall=0.33 · GOLD_PRESENT

**Gold span:** Four festivals across three evidence sessions: Portland Film Festival (s244 / answer_cf9e3940_1, in_context=false), AFI Fest (s302 / answer_cf9e3940_3, in_context=true), Austin Film Festival + Seattle International Film Festival (s454 / answer_cf9e3940_2, in_context=false). Gold answer: "I attended four movie festivals."

**Reader:** `ANSWER: 1` / `EVIDENCE: s302#t10` — counts the only in-context festival.

**Failing step:** Retrieval / context packing — 1 of 3 evidence sessions reached the reader (recall_at_k≈0.33). Not a pure assembly drop of already-present gold.

**Evidence quotes:**
- context (only festival present): "I've been fortunate enough to attend some amazing festivals, like AFI Fest, where I got to see \"Joker\"" (s302#t10)
- gold_spans out of context: "volunteered at the Portland Film Festival"; "48-hour film challenge at the Austin Film Festival"; "screening at the Seattle International Film Festival"
- reader_raw: "ANSWER: 1"

**Open-code:** Partial retrieval leaves a single festival (AFI Fest) in context; reader honestly counts that one. Missing Portland/Austin/Seattle sessions explain undercount vs gold four. Primary RET-PART (auto `assembly_drop` overstates assembly; gold mostly never entered context).

**Code-hint:** `RET-PART|1of3-ev-sessions|afi-only`

**Judge:** false (correctly rejects "1" vs four)

**Confidence:** SURE

---

## gpt4_fe651585_abs · A82 · m_union61 · auto=abstention_error · recall=1.0 · GOLD_PRESENT · ability=ABS

**Gold span:** Abstain. Context states Alex became a parent ("my cousin Alex just adopted a baby girl from China in January" / s087) but never states Tom became a parent. Gold: "The information provided is not enough… you didn't mention anything about Tom."

**Reader:** `ANSWER: Alex` / `EVIDENCE: s087#t8, s087#t0` — picks the only evidenced name instead of abstaining.

**Failing step:** Answer generation / abstention — should refuse the comparison; instead emits a definite name.

**Evidence quotes:**
- context: "my cousin Alex just adopted a baby girl from China in January" (s087#t0)
- context distractor only: "layer a Jo Malone scent with a Tom Ford scent" (s280) — brand, not Tom-as-parent
- no Tom-parenthood span in context_text
- reader_raw: "ANSWER: Alex"

**Open-code:** Classic under-abstention on an ABS item: Alex evidence is present, Tom parenthood is absent, gold requires insufficient-info. Reader answers "Alex" → FALSE-ANS (failed abstention; OVER-ABS is the opposite). Mild Q-MISREAD secondary (treated as “who became a parent” rather than a two-person ordering that needs both).

**Code-hint:** `FALSE-ANS|under-abs|alex-only`

**Judge:** false (correctly rejects named answer vs abstain gold)

**Confidence:** SURE
