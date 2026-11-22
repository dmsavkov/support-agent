# s11-m-eval wave1-batch02 open-codes (blind)

## m_union61__A72__a3838d2b
qid: a3838d2b · arm: A72 · set: m_union61 · auto: assembly_drop
Gold span: GOLD_PRESENT (recall 0.5). Gold answer `4` (charity events before Run for the Cure). In-context gold: Dance for a Cause (May 1), Food for Thought (Sep 25); missing Bike-a-Thon / golf / Walk for Wildlife spans.
Reader: `ANSWER: 0 | EVIDENCE: s234`
Failing step: Assembly/aggregation — prior charity events that are in context were not counted; only the reference Run for the Cure session was cited.
Evidence:
- context_text: `I just participated in the "Dance for a Cause" event on May 1st`
- context_text: `I volunteered at the "Food for Thought" charity gala on September 25th`
- context_text: `I just ran 5 kilometers in the "Run for the Cure" event on October 15th`
- reader_raw: `ANSWER: 0` / `EVIDENCE: s234`
Open-code: Question asks how many charity events before Run for the Cure (Oct 15). Context already contains at least Dance (May) and Food for Thought (Sep), both before Oct 15, yet the reader answers 0 and points only at the Run for the Cure turn. Additional gold events are also missing from retrieval (partial), but the decisive fail is failing to count the before-events that did make it into context.
Code-hint: AGG-missed-inctx-priors
Judge: False (correctly). Confidence: SURE

## m_union61__A72__a89d7624
qid: a89d7624 · arm: A72 · set: m_union61 · auto: abstention_error
Gold span: GOLD_ABSENT (recall 0.0). Preference gold about Denver live-music / Brandon Flowers; gold session s344 ranked 8, not in reader context.
Reader: `ANSWER: I don't have enough information in our past conversations to answer this. | EVIDENCE: none`
Failing step: Retrieval miss of the Denver music-preference memory, then abstention on a preference question.
Evidence:
- gold_spans quote (not in context): `During my previous visit to Denver, where I had a great time meeting Brandon Flowers after The Killers' concert`
- reader_raw: `EVIDENCE: none` / abstention answer above
- context_text has 0 hits for Denver / Brandon Flowers / Killers
Open-code: This is a preference-style ask. The only usable prior is the Denver concert / Brandon Flowers session, which never entered context (rank 8). With empty evidence the reader abstains. Primary failure is retrieval; abstention is the downstream symptom.
Code-hint: RET-MISS-pref-denver
Judge: False. Confidence: SURE

## m_union61__A72__c18a7dc8
qid: c18a7dc8 · arm: A72 · set: m_union61 · auto: abstention_error
Gold span: GOLD_ABSENT (recall 0.0). Gold `7` needs age-32 and graduation-at-25 facts; both gold sessions out of context (one unranked / one rank 15).
Reader: abstains with `EVIDENCE: none`
Failing step: Retrieval miss of both age and college-graduation facts needed for the year delta.
Evidence:
- gold_spans (absent): `As a 32-year-old Digital Marketing Specialist`
- gold_spans (absent): `Bachelor's degree ... which I completed at the age of 25`
- reader_raw: `I don't have enough information...` / `EVIDENCE: none`
Open-code: Answering “how many years older than when I graduated” requires current age (32) and graduation age (25). Neither span is in context, so abstention is expected given the retrieved pack. Root cause is RET-MISS, not reader arithmetic.
Code-hint: RET-MISS-age-grad
Judge: False. Confidence: SURE

## m_union61__A72__d6233ab6
qid: d6233ab6 · arm: A72 · set: m_union61 · auto: abstention_error
Gold span: GOLD_ABSENT. Preference gold about positive high-school memories (debate team, AP economics); gold session s062 not in ranked/context.
Reader: abstains, `EVIDENCE: none`
Failing step: Retrieval miss of personal high-school preference evidence, then over-abstention on a preference question.
Evidence:
- gold_spans (absent): `happy high school experiences such as being part of the debate team and taking advanced placement courses in economics`
- reader_raw: abstention + `EVIDENCE: none`
- context hits for “high school” are unrelated fiction/other people (e.g. Seika High School), not the user’s debate/AP memory
Open-code: Preference question needs the user’s own HS nostalgia facts. Those facts never retrieved; reader correctly sees no usable evidence and abstains. Primary = RET-MISS (PREF flavor).
Code-hint: RET-MISS-pref-reunion
Judge: False. Confidence: SURE

## m_union61__A72__e4e14d04
qid: e4e14d04 · arm: A72 · set: m_union61 · auto: evidence_present_wrong
Gold span: GOLD_PRESENT (recall 1.0). Gold `Two weeks`. Both join (“three weeks ago”) and meetup (“last week”) spans in context.
Reader: `ANSWER: Three weeks | EVIDENCE: s033`
Failing step: Temporal/assembly — reported membership age at join-phrasing time instead of duration at meetup (join 3 weeks ago − meetup last week ≈ 2 weeks).
Evidence:
- context_text: `I recently joined a Facebook group called "Book Lovers Unite" three weeks ago`
- context_text: `I attended a meetup organized by Book Lovers Unite last week`
- reader_raw: `ANSWER: Three weeks` / `EVIDENCE: s033`
Open-code: Both facts are present. Gold “Two weeks” is the delta between joining (~3 weeks before qdate) and meetup (~1 week before). Reader copied the “three weeks ago” join phrase and ignored the meetup timing. Not a retrieval miss; classic TEMP/ASM.
Code-hint: TEMP-join-vs-meetup-delta
Judge: False. Confidence: SURE

## m_union61__A72__gpt4_1e4a8aeb
qid: gpt4_1e4a8aeb · arm: A72 · set: m_union61 · auto: assembly_drop
Gold span: GOLD_PRESENT (recall 0.5). Gold ≈6–7 days between Apr 15 gardening workshop (s137, absent) and Apr 21 tomato planting (s358, present).
Reader: `ANSWER: 14 days | EVIDENCE: s011, s358`
Failing step: Used a wrong earlier workshop (s011, Mar 17) because the true Apr 15 workshop span was not retrieved; temporal delta then wrong.
Evidence:
- gold_spans absent: workshop `attended a gardening workshop in my neighborhood today` (2023-04-15, s137)
- context_text present: `I just planted 12 new tomato saplings today` (s358, 2023-04-21)
- context_text distractor used: s011 `I just learned about composting ... at a gardening workshop at a local nursery today` (2023-03-17)
- reader_raw: `ANSWER: 14 days | EVIDENCE: s011, s358`
Open-code: Half the gold pair is missing. Reader latches onto a different gardening-workshop mention a month earlier and computes a bogus interval to the tomato day. Primary is RET-PART (true workshop missing); TEMP error is secondary.
Code-hint: RET-PART-wrong-workshop
Judge: False. Confidence: SURE

## m_union61__A72__gpt4_21adecb5
qid: gpt4_21adecb5 · arm: A72 · set: m_union61 · auto: abstention_error
Gold span: GOLD_ABSENT (recall 0.0). Gold `6 months` between undergrad completion (2022-11-17) and master’s thesis submission (2023-05-15); both spans out of context (ranks 8–9).
Reader: abstains, `EVIDENCE: none`
Failing step: Retrieval miss of both endpoint dates for the month delta.
Evidence:
- gold_spans absent: `I just completed my undergraduate degree in computer science`
- gold_spans absent: `I just submitted my master's thesis on computer science today`
- reader_raw: abstention + `EVIDENCE: none`
Open-code: No usable endpoints in context (only unrelated thesis-writing chatter). Abstention follows empty evidence. Primary RET-MISS.
Code-hint: RET-MISS-degree-thesis
Judge: False. Confidence: SURE

## m_union61__A72__gpt4_468eb063
qid: gpt4_468eb063 · arm: A72 · set: m_union61 · auto: abstention_error
Gold span: GOLD_ABSENT (recall 0.0). Gold ~9–10 days before qdate 2023-04-20; Emma lunch span s424 ranked 25, not in context.
Reader: abstains, `EVIDENCE: none`
Failing step: Retrieval miss / buried gold session about meeting Emma.
Evidence:
- gold_spans absent: `I catch up with Emma, a freelance writer, over lunch today`
- reader_raw: abstention + `EVIDENCE: none`
- context_text: 0 hits for Emma
Open-code: Single gold fact is buried at rank 25 and never surfaces. Without it the day-count is impossible, so abstention is the symptom of RET-MISS/BURIED.
Code-hint: RET-MISS-buried-Emma
Judge: False. Confidence: SURE

## m_union61__A72__gpt4_88806d6e
qid: gpt4_88806d6e · arm: A72 · set: m_union61 · auto: evidence_present_wrong
Gold span: GOLD_PRESENT (recall 1.0). Gold `Tom`. Both Tom (“a few months ago”) and Mark & Sarah (“about a month ago”) are in context.
Reader: `ANSWER: Mark and Sarah | EVIDENCE: s404`
Failing step: Temporal ordering — picked the more recent meeting instead of who was met first.
Evidence:
- context_text: `a few months ago, I volunteered ... including a guy named Tom`
- context_text: `my friends Mark and Sarah, who I met on a beach trip about a month ago`
- reader_raw: `ANSWER: Mark and Sarah | EVIDENCE: s404`
Open-code: Evidence for both parties is present and GOLD-tagged. “First” requires comparing “a few months ago” (Tom) vs “about a month ago” (Mark/Sarah). Reader cites only the Mark/Sarah turn and answers them. Clear TEMP fail (not retrieval).
Code-hint: TEMP-who-first
Judge: False. Confidence: SURE

## m_union61__A72__gpt4_98f46fc6
qid: gpt4_98f46fc6 · arm: A72 · set: m_union61 · auto: abstention_error
Gold span: GOLD_PRESENT (recall 1.0). Gold: bake sale first. Both bake sale (2023-03-15) and charity gala (2023-03-28) spans are in context.
Reader: abstains with `EVIDENCE: none` despite GOLD-tagged evidence.
Failing step: Over-abstention — refused to compare two in-context dated events.
Evidence:
- context_text: `I help organize a charity bake sale at my office today` (s215, 2023-03-15)
- context_text: `mentioning my charity gala attendance tonight` (s366, 2023-03-28)
- reader_raw: `I don't have enough information...` / `EVIDENCE: none`
Open-code: Both events are present with dates that order bake sale before gala. Reader claims no evidence. This is OVER-ABS, not RET-MISS (auto label is misleading relative to gold_status).
Code-hint: OVER-ABS-both-events-present
Judge: False. Confidence: SURE

## m_union61__A72__gpt4_9a159967
qid: gpt4_9a159967 · arm: A72 · set: m_union61 · auto: assembly_drop
Gold span: GOLD_PRESENT (recall ~0.67). Gold `United Airlines`. United March Chicago trip (s341) not in context; Southwest March Vegas flight is; context also name-drops United/American loyalty.
Reader: `ANSWER: American Airlines | EVIDENCE: s094, s102, s479`
Failing step: Partial retrieval of March/April flights plus wrong aggregation toward American Airlines.
Evidence:
- gold_spans absent: `In March, I took a business trip to Chicago with United Airlines`
- context_text present: `flying with Southwest Airlines ... direct flight ... to Las Vegas for a conference in March, from the 15th to the 18th`
- context_text: `my loyalty to United Airlines and American Airlines`
- reader_raw: `ANSWER: American Airlines`
Open-code: The decisive United March flight never enters context (RET-PART). Remaining cues are a Southwest March flight and a loyalty co-mention of United/American; reader invents “American Airlines” as the most-flown carrier. Primary RET-PART; secondary FALSE-ANS/AGG.
Code-hint: RET-PART-missing-United
Judge: False. Confidence: LIKELY

## m_union61__A72__gpt4_a56e767c
qid: gpt4_a56e767c · arm: A72 · set: m_union61 · auto: assembly_drop
Gold span: GOLD_PRESENT (recall ~0.33). Gold: four festivals. Only AFI Fest span in context; Portland / Austin / other festival spans missing.
Reader: `ANSWER: 1 | EVIDENCE: s302`
Failing step: Retrieval partial — counted the single retrieved festival; never saw the other three.
Evidence:
- context_text: `I just got back from AFI Fest in LA`
- gold_spans absent: `volunteered at the Portland Film Festival`
- gold_spans absent: `48-hour film challenge at the Austin Film Festival`
- reader_raw: `ANSWER: 1 | EVIDENCE: s302`
Open-code: With only AFI Fest retrieved, answering 1 matches the visible evidence but misses the true total of four. Root cause is RET-PART (most festival mentions absent), not a counting bug on full evidence.
Code-hint: RET-PART-festivals
Judge: False. Confidence: SURE
