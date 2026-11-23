# s11-m-eval wave1-batch01 open-codes (blind)

## m_union61__A72__06878be2
qid: 06878be2 · arm: A72 · set: m_union61 · auto: assembly_drop
Gold span: Prefer Sony-compatible / high-quality photography accessories (not other brands). Gold session s410 quotes Sony A7R IV / Sony lens / Sony camera bag — `in_context=False`, `gold_status=GOLD_ABSENT`.
Reader: Long Nikon-centric accessory list (EN-EL15a for Nikon D850, Nikon i-TTL flash, etc.), evidence s372/s313/s164/s294/s302.
Failing step: retrieval — Sony preference session never enters reader context; reader assembles accessories for a Nikon kit instead.
Evidence:
- reader_raw: `ANSWER: Based on your photography setup, which includes a Nikon D850... EN-EL15a batteries for your Nikon D850... Speedlight/Flash: Compatible with Nikon's i-TTL system.`
- context_text (distractor kit, not gold): `torn between the Canon EOS 5D Mark IV and the Nikon D850`; `invested in a Sigma 14-24mm f/2.8 DG HSM Art lens`; `drone, like my DJI Mavic Air 2`
Open-code: Gold requires Sony-compatible suggestions, but that Sony session is absent from context (`GOLD_ABSENT`, recall 0). Reader answers from Nikon/drone photography sessions and invents a full Nikon accessory list. Root failure is missing the preference evidence, not a late format issue.
Code-hint: RET-MISS
Judge: Primary RET-MISS (PREF secondary: preference gold). Confidence: SURE

## m_union61__A72__0a995998
qid: 0a995998 · arm: A72 · set: m_union61 · auto: evidence_present_wrong
Gold span: `3` — three clothing errands across sessions (Zara boots pickup/exchange + dry-cleaning blazer).
Reader: `ANSWER: 1 item` / `EVIDENCE: s294, s392`
Failing step: aggregation — under-counts distinct pick-up/return items present in context.
Evidence:
- context_text: `I just exchanged a pair of boots I got from Zara on 2/5, and I still need to pick up the new pair.`
- context_text: `I need to return some boots to Zara, actually... I just haven't had a chance to pick them up yet.`
- context_text: `I still need to pick up my dry cleaning for the navy blue blazer...`
- reader_raw: `ANSWER: 1 item`
Open-code: All gold errand spans are in context (recall 1.0). Reader cites two sessions but reports a single item instead of combining boots pickup/return with dry cleaning into 3.
Code-hint: AGG
Judge: Primary AGG. Confidence: SURE

## m_union61__A72__129d1232
qid: 129d1232 · arm: A72 · set: m_union61 · auto: assembly_drop
Gold span: `$5,850` from personal raises ($5,000 + $600 + $250) in sessions that are `in_context=False` / `GOLD_ABSENT`.
Reader: `ANSWER: $50,100` / `EVIDENCE: s149, s437`
Failing step: retrieval — true raise sessions missing; reader sums/uses attended-gala total instead of user’s own raises.
Evidence:
- reader_raw: `ANSWER: $50,100`
- context_text (s149 distractor): `I just got back from a charity gala on April 22nd that raised $50,000 for the local children's hospital`
Open-code: Gold personal totals never appear in retrieved context. Reader latches onto a $50,000 gala figure (event total, not user-raised) and answers $50,100. Classic miss-then-wrong-assembly from distractors.
Code-hint: RET-MISS
Judge: Primary RET-MISS (ASM secondary on distractors). Confidence: SURE

## m_union61__A72__22d2cb42
qid: 22d2cb42 · arm: A72 · set: m_union61 · auto: evidence_present_wrong
Gold span: `The music shop on Main St.` (past servicing).
Reader: `ANSWER: Rhythm Central on Main St` / `EVIDENCE: s061`
Failing step: answer composition — upgrades an unnamed past shop into a friend’s suggested shop name.
Evidence:
- context_text (s403): `having got my guitar services from that music shop on Main St`; `I remember the music shop on Main St where I got my guitar serviced, they're really good with guitar maintenance.`
- context_text (s061): `I actually remember my friend mentioning a music shop on Main St called "Rhythm Central" that has a good reputation for guitar servicing. I think I'll give them a call`
- reader_raw: `ANSWER: Rhythm Central on Main St`
Open-code: Gold past-service fact is present and unnamed. Reader merges it with a later friend tip about “Rhythm Central” (planned call, not confirmed past service) and states that proper name as fact.
Code-hint: FALSE-ANS
Judge: Primary FALSE-ANS (ASM secondary: session merge). Confidence: LIKELY

## m_union61__A72__2788b940
qid: 2788b940 · arm: A72 · set: m_union61 · auto: assembly_drop
Gold span: `5` weekly fitness-class attendances.
Reader: `ANSWER: 4` / `EVIDENCE: s028, s028`
Failing step: aggregation / partial schedule use — counts four class *names* rather than five weekly slots (Zumba twice).
Evidence:
- context_text (s028): `I usually take Zumba classes on Tuesdays and Thursdays at 7:00 PM`
- context_text (s028): `I've recently started taking a BodyPump class on Mondays`
- context_text (s028): `attending different classes like Zumba, Hip Hop Abs, yoga, and BodyPump`
- context_text (s067): `BodyPump on Mondays at 6:30 PM`
- reader_raw: `ANSWER: 4`
Open-code: Partial gold is present (recall 0.5); yoga/Hip-Hop schedule sessions ranked out. Even inside s028, Zumba is twice weekly plus BodyPump/Hip Hop/yoga. Reader’s 4 matches the type-list length, not the 5-attendance gold.
Code-hint: AGG
Judge: Primary AGG (RET-PART secondary for missing schedule turns). Confidence: LIKELY

## m_union61__A72__32260d93
qid: 32260d93 · arm: A72 · set: m_union61 · auto: assembly_drop
Gold span: Prefer Netflix stand-up specials with strong storytelling (e.g. Mulaney) — gold session `in_context=False`, `GOLD_ABSENT`.
Reader: Recommends Parks and Recreation / The X-Files / Back to the Future from Office/Stranger Things viewing history.
Failing step: retrieval of preference session.
Evidence:
- reader_raw: `I'd recommend starting with "Parks and Recreation"... or "The X-Files"... "Back to the Future"`
- context_text: `I just finished the new season of "Stranger Things"... I had been watching "The Office" on and off`
- context_text: `I've been thinking of re-watching Back to the Future (1985)`
Open-code: Stand-up/Netflix storytelling preference never retrieved. Reader answers a generic “similar to what you watched” recs from comedy/sci-fi history sessions.
Code-hint: RET-MISS
Judge: Primary RET-MISS (PREF secondary). Confidence: SURE

## m_union61__A72__370a8ff4
qid: 370a8ff4 · arm: A72 · set: m_union61 · auto: evidence_present_wrong
Gold span: `15` weeks between flu recovery and 10th outdoor jog.
Reader: `ANSWER: 11 weeks` / `EVIDENCE: s150, s375`
Failing step: gold vs dated evidence — both endpoints are in context; calendar gap is ~11–12 weeks, not 15.
Evidence:
- context_text header: `[id=s150 | 2023-01-19 (Thu)]` with `I finally recovered from the flu today`
- context_text header: `[id=s375 | 2023-04-10 (Mon)]` with `I went on my 10th jog outdoors today`
- reader_raw: `ANSWER: 11 weeks`
Open-code: Retrieval succeeded (recall 1.0). Reader’s ~11 weeks matches Jan 19→Apr 10 (~81 days). Gold label 15 does not match those session dates, so the scored miss looks like a gold/temporal-label problem more than a model arithmetic miss.
Code-hint: GOLD
Judge: Primary GOLD (TEMP only if gold 15 is trusted despite dates). Confidence: LIKELY

## m_union61__A72__5025383b
qid: 5025383b · arm: A72 · set: m_union61 · auto: retrieval_partial
Gold span: `photography and cooking`
Reader: `ANSWER: Cooking and collecting action figures` / `EVIDENCE: s298, s203`
Failing step: partial retrieval — cooking community present; photography community session missing; distractor hobby filled in.
Evidence:
- context_text (s298): `I've already joined a few online communities related to cooking, which led me to engage in discussions about recipe techniques`
- context_text (s203): `I've got a lot of comic books and action figures` / `selling some of my duplicate action figures`
- reader_raw: `ANSWER: Cooking and collecting action figures`
Open-code: One of two gold hobbies is in context; photography join-community span is absent (`in_context=False`). Reader keeps cooking and substitutes action-figure collecting from s203.
Code-hint: RET-PART
Judge: Primary RET-PART. Confidence: SURE

## m_union61__A72__5d3d2817
qid: 5d3d2817 · arm: A72 · set: m_union61 · auto: abstention_error
Gold span: `Marketing specialist at a small startup` (s054) — `in_context=False`, rank 39, `GOLD_ABSENT`.
Reader: `ANSWER: I don't have enough information in our past conversations to answer this.` / `EVIDENCE: none`
Failing step: retrieval — occupation evidence never shown; abstention is the consequent behavior on empty evidence.
Evidence:
- reader_raw: `ANSWER: I don't have enough information in our past conversations to answer this.` / `EVIDENCE: none`
- gold_spans quote (not in context_text): `previous role as a marketing specialist at a small startup` — card marks `in_context=False`; no matching occupation line in retrieved context_text.
Open-code: Auto labels abstention_error, but context truly lacks the occupation span. Blind read: first failure is RET-MISS; OVER-ABS would only apply if the span were visible.
Code-hint: RET-MISS
Judge: Primary RET-MISS. Confidence: SURE

## m_union61__A72__6456829e_abs
qid: 6456829e_abs · arm: A72 · set: m_union61 · auto: abstention_error
Gold span: Abstain — tomatoes=5 known, chili peppers never stated.
Reader: `ANSWER: 5 tomato plants` / `EVIDENCE: s291`
Failing step: should abstain on the joint tomato+chili question; instead answers the tomato half.
Evidence:
- context_text (s291): `I planted 5 tomato plants initially, and they've been producing like crazy.`
- reader_raw: `ANSWER: 5 tomato plants`
- context_text has no chili-pepper planting count (only unrelated `chili powder` ingredient gloss).
Open-code: Partial tomato evidence is present; chili side is missing. Gold wants insufficiency. Reader over-answers with the tomato count instead of abstaining.
Code-hint: FALSE-ANS
Judge: Primary FALSE-ANS (under-abstention on an abs gold). Confidence: SURE

## m_union61__A72__71017276
qid: 71017276 · arm: A72 · set: m_union61 · auto: abstention_error
Gold span: `4` weeks (chandelier from aunt on session date → question date).
Reader: abstains with no evidence.
Failing step: over-abstention / missed temporal compute despite gold present (recall 1.0).
Evidence:
- context_text: `[id=s441 | 2023-03-04 (Sat)]` … `I also got a stunning crystal chandelier from my aunt today`
- question_date on card: `2023-04-01 (Sat)` (four weeks later)
- reader_raw: `ANSWER: I don't have enough information in our past conversations to answer this.` / `EVIDENCE: none`
Open-code: Date-stamped receipt of the chandelier is in the top retrieved session. Reader refuses instead of computing Mar 4→Apr 1 = 4 weeks.
Code-hint: OVER-ABS
Judge: Primary OVER-ABS (TEMP secondary). Confidence: SURE

## m_union61__A72__982b5123
qid: 982b5123 · arm: A72 · set: m_union61 · auto: evidence_present_wrong
Gold span: `Five months ago` (booked 3 months ahead for a trip that was 2 months before question).
Reader: `ANSWER: 3 months ago` / `EVIDENCE: s025`
Failing step: assembly of two temporal facts into booking lag.
Evidence:
- context_text (s025): `I stayed in Haight-Ashbury for my best friend's wedding and had to book three months in advance.`
- context_text (s129): `I've been to SF before, exactly two months ago, for my best friend's wedding`
- reader_raw: `ANSWER: 3 months ago`
Open-code: Both facts are retrieved. Reader echoes the “three months in advance” phrase and skips adding the two-months-ago trip offset (2+3=5).
Code-hint: ASM
Judge: Primary ASM (TEMP secondary). Confidence: SURE
