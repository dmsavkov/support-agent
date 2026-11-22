# s11-m-eval wave1-batch04 open-codes (blind)

## m_union61__A82__70b3e69b
qid: 70b3e69b · arm: A82 · set: m_union61 · auto: abstention_error
Gold span: Manolo García (assistant reply in s077; gold_status GOLD_PRESENT, recall@k=1.0)
Reader: ANSWER: I don't have enough information in our past conversations to answer this. / EVIDENCE: none
Failing step: assembly → reader (gold session retrieved, answer turn not in context_text)
Evidence:
- context_text has Catalonia user turns only, e.g. `[id=s077#t4 | 2023-05-21 (Sun)] Do you think there are any Catalan writers or musicians who take a different stance...`
- context_text has no "Manolo" / "García" / "Garcia"
- reader_raw: `ANSWER: I don't have enough information in our past conversations to answer this.`
Open-code: Ranked gold session s077 is present as user questions about Catalan politics/art, but the assistant utterance that names Spanish-Catalan singer-songwriter Manolo García is absent from assembled context. Reader abstains with EVIDENCE none. Surface is over-abstention; root is assembly dropping the answer turn while keeping same-session probes.
Code-hint: ASM→OVER-ABS
Judge: abstention looks locally rational for the assembled turns, but fails because the gold name-turn was not packed. Confidence: SURE

## m_union61__A82__8aef76bc
qid: 8aef76bc · arm: A82 · set: m_union61 · auto: abstention_error
Gold span: Mod Podge or another sealant (assistant DIY list in s399; GOLD_PRESENT, recall@k=1.0)
Reader: abstain / EVIDENCE: none
Failing step: assembly → reader
Evidence:
- context_text: `[id=s399#t0 | 2023-05-29 (Mon)] Can you suggest some DIY home decor projects using recycled materials?`
- context_text: `[id=s399#t4 | 2023-05-29 (Mon)] I love the idea of incorporating sustainable and eco-friendly elements into my home decor...`
- no "Mod Podge" / "sealant" / "Newspaper Flower" in context_text
- reader_raw abstains with `EVIDENCE: none`
Open-code: Gold session s399 is retrieved, but only follow-up user turns appear; the assistant recommendation that seals the newspaper flower vase with Mod Podge is missing. Reader abstains despite gold_status GOLD_PRESENT. Classic answer-turn assembly drop → over-abstention.
Code-hint: ASM→OVER-ABS
Judge: same mechanism as 70b3e69b; high confidence. Confidence: SURE

## m_union61__A82__982b5123
qid: 982b5123 · arm: A82 · set: m_union61 · auto: evidence_present_wrong
Gold span: Five months ago (combine advance booking + visit lag)
Reader: ANSWER: 3 months ago / EVIDENCE: s025#t0
Failing step: temporal reasoning / reading
Evidence:
- context_text s025#t0: `...had to book three months in advance.`
- context_text s129#t0: `I've been to SF before, exactly two months ago, for my best friend's wedding`
- reader_raw: `ANSWER: 3 months ago` citing only s025#t0
Open-code: Both gold pieces are in context. "Book three months in advance" is lead time before the wedding stay, not "booked three months ago." With the wedding/visit "exactly two months ago," booking time is ~5 months before the question. Reader literalizes the "three months" phrase and ignores the second temporal anchor → wrong TEMP answer.
Code-hint: TEMP (lead-time misread)
Judge: clear arithmetic/temporal misparse with both spans present. Confidence: SURE

## m_union61__A82__a3838d2b
qid: a3838d2b · arm: A82 · set: m_union61 · auto: assembly_drop
Gold span: 4 charity events before Run for the Cure (Dance May 1, Walk for Wildlife June, charity golf July 17, Food for Thought Sep 25; Run Oct 15)
Reader: ANSWER: 2 / EVIDENCE: s246#t0, s453#t0
Failing step: assembly (recall@k=0.5) → incomplete count
Evidence:
- in context: `"Dance for a Cause" event on May 1st` (s453#t0); `"Food for Thought" charity gala on September 25th` (s095#t0); `"Run for the Cure" event on October 15th` (s234#t0)
- missing from context_text: Bike-a-Thon (after), and the pre-Run gold sessions for golf (s188) and Walk for Wildlife (s346)
- reader_raw counts `2` and cites s246#t0 (`"Run for a Cause" marathon`) plus s453
Open-code: Only half of the pre-Run gold event sessions are assembled. With Dance + Food for Thought visible, the readable in-context count is 2, matching the reader answer; the missing July golf and June Walk sessions are why gold is 4. Auto assembly_drop is the root; the cited s246 "Run for a Cause" is a distractor, not one of the four priors.
Code-hint: ASM (partial gold sessions)→undercount
Judge: primary is assembly; secondary AGG only if one assumes missing sessions should have been inferred. Confidence: SURE

## m_union61__A82__c18a7dc8
qid: c18a7dc8 · arm: A82 · set: m_union61 · auto: abstention_error
Gold span: 7 (needs age-at-now vs college graduation evidence; GOLD_ABSENT, recall@k=0.0)
Reader: abstain / EVIDENCE: none
Failing step: retrieval
Evidence:
- gold_spans s059 / s429 both `in_context: false` (ranks 30 / 21)
- context_text distractors only: `graduated from high school`; `cousin Alex, who graduated ... from college`
- no 32-year-old / college-graduation-year anchors for the user in context_text
- reader_raw abstains
Open-code: Neither gold session enters the reader context. Assembled text has unrelated graduation mentions (high school; cousin). Abstention is correct for the packed context; the failure is retrieval miss of the age/graduation evidence needed for "years older than when I graduated."
Code-hint: RET-MISS
Judge: GOLD_ABSENT + recall 0.0 makes RET-MISS primary over OVER-ABS. Confidence: SURE

## m_union61__A82__d6233ab6
qid: d6233ab6 · arm: A82 · set: m_union61 · auto: abstention_error
Gold span: preference gold (draw on debate team / AP economics high-school memories; GOLD_ABSENT, recall@k=0.0)
Reader: abstain / EVIDENCE: none
Failing step: retrieval (preference memory session missing)
Evidence:
- gold_spans on s062 both `in_context: false`; quote includes `happy high school experiences such as being part of the debate team and taking advanced placement courses in economics`
- context_text has no "high school" / debate / AP memory; only unrelated `reunion tour` (Fleetwood Mac) in s084#t4
- reader_raw abstains
Open-code: Preference-style question needs personal high-school memory session; that session never makes context. Reader abstains. Root is RET-MISS of preference evidence (PREF-flavored), not a judge/format issue.
Code-hint: RET-MISS (PREF memory absent)
Judge: GOLD_ABSENT confirms retrieval primary. Confidence: SURE

## m_union61__A82__e4e14d04
qid: e4e14d04 · arm: A82 · set: m_union61 · auto: evidence_present_wrong
Gold span: Two weeks (joined 3 weeks ago; meetup last week)
Reader: ANSWER: 3 weeks / EVIDENCE: s033#t0, s305#t0
Failing step: temporal subtraction
Evidence:
- context_text s033#t0: `I recently joined a Facebook group called "Book Lovers Unite" three weeks ago`
- context_text s305#t0: `I attended a meetup organized by Book Lovers Unite last week`
- reader_raw: `ANSWER: 3 weeks` with both evidence ids
Open-code: Both anchors are present and cited, but the reader reports tenure-as-of-now ("three weeks ago") instead of tenure-at-meetup (3 weeks − 1 week = 2 weeks). Temporal arithmetic failure with complete evidence.
Code-hint: TEMP
Judge: textbook TEMP; gold and wrong answer both directly supported by mis-applied spans. Confidence: SURE

## m_union61__A82__ef9cf60a
qid: ef9cf60a · arm: A82 · set: m_union61 · auto: evidence_present_wrong
Gold span: $300 (= ~$200 necklace + ~$100 prior spa gift card)
Reader: ANSWER: $200 / EVIDENCE: s442#t0
Failing step: partial gold packing → incomplete aggregation
Evidence:
- context_text s442#t0: `...gift for my sister recently - a silver necklace ... that cost around $200`
- gold_spans also require s401 `$100` spa gift card turn; that quote text is not in context_text (only s401#t2/t6 about future spa-day oils / $20–$50 companion gift)
- reader_raw answers `$200` from the necklace alone
Open-code: One sister-gift dollar amount is present ($200 necklace); the second gold component (~$100 spa gift card) was not assembled, so the reader cannot reach $300. Wrong numeric answer reflects RET-PART/ASM of the multi-hop spend, not a pure hallucinated figure.
Code-hint: RET-PART→under-AGG ($200 of $300)
Judge: $300 never appears; partial evidence strongly supports RET-PART over plain FALSE-ANS. Confidence: LIKELY

## m_union61__A82__gpt4_21adecb5
qid: gpt4_21adecb5 · arm: A82 · set: m_union61 · auto: abstention_error
Gold span: 6 months (undergrad completion → master's thesis submission)
Reader: abstain / EVIDENCE: none
Failing step: retrieval/assembly of first temporal endpoint (recall@k=0.5)
Evidence:
- in context: s430#t0 `I just submitted my master's thesis on computer science today` (2023-05-15)
- gold undergrad completion span s233 `in_context: false`; context_text has no "undergraduate" / "completed my undergraduate"
- reader_raw abstains
Open-code: Only the thesis-submission endpoint is packed. Without the undergraduate-completion date session, the six-month gap cannot be computed, so the reader abstains. Partial gold retrieval → over-abstention relative to full gold, but locally forced by missing endpoint.
Code-hint: RET-PART→OVER-ABS
Judge: clear half-gold pattern. Confidence: SURE

## m_union61__A82__gpt4_468eb063
qid: gpt4_468eb063 · arm: A82 · set: m_union61 · auto: abstention_error
Gold span: 9 days ago (meet Emma over lunch on 2023-04-11; question 2023-04-20)
Reader: abstain / EVIDENCE: none
Failing step: assembly (session retrieved, meet-date turn dropped)
Evidence:
- gold quote (not in context_text): `I catch up with Emma, a freelance writer, over lunch today...` on 2023-04-11
- context_text only later Emma mentions: `since Emma mentioned she's seen some great results...` (s424#t6/t8) — no meet date
- reader_raw abstains with EVIDENCE none
Open-code: Gold session s424 is ranked in, but the turn that dates meeting Emma is omitted; remaining Emma chatter lacks a timestamp for "how many days ago." Abstention follows from ASM of the dating turn.
Code-hint: ASM→OVER-ABS
Judge: same answer-turn/date-turn drop pattern as other A82 absences. Confidence: SURE

## m_union61__A82__gpt4_88806d6e
qid: gpt4_88806d6e · arm: A82 · set: m_union61 · auto: evidence_present_wrong
Gold span: Tom (met "a few months ago" vs Mark/Sarah "about a month ago")
Reader: ANSWER: Mark and Sarah / EVIDENCE: s404#t0, s445#t0
Failing step: temporal comparison
Evidence:
- context_text s404#t0: `friends Mark and Sarah, who I met on a beach trip about a month ago`
- context_text s445#t0: `a few months ago, I volunteered ... including a guy named Tom`
- reader_raw picks Mark and Sarah while citing both evidence ids
Open-code: Both meeting mentions are present and cited. "A few months ago" is earlier than "about a month ago," so Tom was met first. Reader inverts the relative offsets (or prefers the more salient Mark/Sarah beach story).
Code-hint: TEMP (order inversion)
Judge: both spans present; failure is ordering. Confidence: SURE

## m_union61__A82__gpt4_98f46fc6
qid: gpt4_98f46fc6 · arm: A82 · set: m_union61 · auto: abstention_error
Gold span: charity bake sale first (bake sale session 2023-03-15 vs gala "tonight" 2023-03-28)
Reader: abstain / EVIDENCE: none
Failing step: reader temporal compare / over-abstention (gold sessions present; key "today" bake-sale turn thin)
Evidence:
- context_text s215#t4 (2023-03-15): `...promote our bake sale...`
- context_text s366#t6 (2023-03-28): `mentioning my charity gala attendance tonight`
- also distractor s401#t6: `charity gala dinner I attended on May 8th`
- reader_raw abstains
Open-code: Bake-sale and gala evidence both appear with dated sessions that already order bake sale (Mar 15) before gala (Mar 28 "tonight"). The explicit gold "bake sale ... today" user turn is not packed, and a May 8 gala mention adds noise, but enough dated bake-sale/gala signal remains to answer. Reader over-abstains instead of comparing dates.
Code-hint: OVER-ABS (TEMP-compare available)
Judge: could argue ASM of the exact bake-sale "today" turn as a contributor; still primarily over-abstention on usable dated mentions. Confidence: LIKELY
