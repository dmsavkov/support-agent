# wave1 batch04 — open codes
# coder: bc-7a6b2441-48c8-5edc-b6df-c6fe041478e4
# cards: 12

```
qid: gpt4_1e4a8aeb · arm: A72 · set: hard30 · auto: evidence_present_wrong · A72-stable: yes
Gold span: s005 [2023-04-15] "I attended a gardening workshop in my neighborhood today";
 s039 [2023-04-21] "I just planted 12 new tomato saplings today"
Reader: "ANSWER: 1 day EVIDENCE: s005, s039"
Failing step: cited both correct sessions (Apr 15 → Apr 21 = 6 days) but computed the gap as 1 day.
Evidence: reader ANSWER "1 day"; session dates in context "2023-04-15 (Sat)" and "2023-04-21 (Fri)"; gold accepts "6 days".
Open-code: right evidence, wrong day-count arithmetic
Code-hint: TEMP-bad-arithmetic
Judge: correct (no). Confidence: SURE
```

```
qid: gpt4_1e4a8aeb · arm: A01 · set: hard30 · auto: evidence_present_wrong · A72-stable: yes
Gold span: s005 [2023-04-15] "I attended a gardening workshop in my neighborhood today";
 s039 [2023-04-21] "I just planted 12 new tomato saplings today" (both in full history)
Reader: "ANSWER: 36 days EVIDENCE: s005, s040"
Failing step: kept workshop s005 but paired it with s040 (photography / Red Rock hike) instead of s039 (tomato planting, same date); output 36≠6.
Evidence: s040 User: "editing the photos I took on my solo hike to Red Rock Canyon three weeks ago" (no planting); s039 gold quote above is in context and unused.
Open-code: wrong second endpoint session (adjacent same-day distractor)
Code-hint: TEMP-wrong-event-pair
Judge: correct (no). Confidence: SURE
```

```
qid: gpt4_9a159967 · arm: A72 · set: hard30 · auto: assembly_drop · A72-stable: yes
Gold span: s029 [in ctx] Southwest Mar 15–18 "direct flight"; s003 [in ctx] American to Honolulu+Maui Apr 20–27;
 GOLD ABSENT s016 United Mar 10–12 "two flights each way" — rank 7 in ranked_session_ids
Reader: "ANSWER: American Airlines EVIDENCE: s029, s003"
Failing step: United (4 March segments) never entered the 5-session context; reader mode-picked among remaining airlines → American.
Evidence: absent gold "In March, I took a business trip to Chicago with United Airlines… with two flights each way"; reader cites only s029,s003.
Open-code: top-k assembly dropped the majority airline
Code-hint: ASM-drop-majority-item
Judge: correct (no). Confidence: SURE
```

```
qid: gpt4_9a159967 · arm: A72 · set: val40 · auto: assembly_drop · A72-stable: yes
LINK: identical context_hash + reader_raw_hash to hard30__A72__gpt4_9a159967 (same failure).
Gold: GOLD ABSENT s016 United rank 7; s029 Southwest + s003 American in ctx.
Reader: "ANSWER: American Airlines EVIDENCE: s029, s003"
Failing step: same as hard30 — United session outside k=5; mode over incomplete set.
Evidence: same absent quote "two flights each way" / United; ANSWER American Airlines.
Open-code: ASM-drop-majority-item (duplicate row)
Code-hint: ASM-drop-majority-item
Judge: correct (no). Confidence: SURE
```

```
qid: ef9cf60a · arm: A72 · set: hard30 · auto: evidence_present_wrong · A72-stable: yes
Gold span: s013 [2023-05-22] "gift for my sister recently - a silver necklace… around $200";
 s051 [2023-05-30] "gift card to her favorite spa last time, which was $100" (sum gold $300)
Reader: "ANSWER: $200 EVIDENCE: s013"
Failing step: used only the necklace ($200); never cited s051 spa card ($100) though it is in context (pos 2/5).
Evidence: reader EVIDENCE omits s051; s051 quote above is in assembled context; gold "$300".
Open-code: partial sum — missed one of two gift amounts
Code-hint: AGG-missed-item
Judge: correct (no). Confidence: SURE
```

```
qid: ef9cf60a · arm: A01 · set: hard30 · auto: evidence_present_wrong · A72-stable: yes
Gold span: s013 [2023-05-22] "silver necklace… around $200"; s051 [2023-05-30] "gift card… which was $100" (both in full history; gold $300)
Reader: "ANSWER: $100 EVIDENCE: s052"
Failing step: cited s052 (UK landlord/eviction roleplay — no sister gift); answered only $100 (spa card amount) instead of $200+$100.
Evidence: s052 opens "You are a great professional negotiator… UK house buying"; gold s051 "$100" / s013 "$200" unused in EVIDENCE.
Open-code: wrong cite + took one gift amount, not the total
Code-hint: AGG-partial-plus-bad-cite
Judge: correct (no). Confidence: SURE
```

```
qid: c18a7dc8 · arm: A72 · set: hard30 · auto: assembly_drop · A72-stable: yes
Gold span: s034 [in ctx] "Bachelor's… completed at the age of 25";
 GOLD ABSENT s026 "As a 32-year-old Digital Marketing Specialist" — rank 14 in ranked_session_ids
Reader: "ANSWER: 28 years EVIDENCE: s034"
Failing step: current-age session dropped from k=5; with only age-at-graduation (25) present, invented "28 years" instead of 32−25=7.
Evidence: absent gold "As a 32-year-old…"; reader "ANSWER: 28 years" citing only s034.
Open-code: missing current age → fabricated year gap
Code-hint: ASM-drop-needed-fact + TEMP-invented-gap
Judge: correct (no). Confidence: SURE
```

```
qid: c18a7dc8 · arm: A82 · set: hard30 · auto: abstention_error · A72-stable: yes
Gold: GOLD ABSENT in assembled text — 0 «GOLD» marks; "32-year-old"/"age of 25" not in packed turns.
 s026 present only as #t4 (CDMP earning talk, no age); s034 graduation session rank 11 (outside turn-k=10).
Reader: "ANSWER: I don't have enough information in our past conversations to answer this. EVIDENCE: none"
Failing step: answer-bearing turns never packed (wrong s026 turn + s034 dropped); reader abstained with no ages available.
Evidence: packed s026#t4 "I'm interested in the CDMP certification, but I want to know how it can benefit my career advancement" (no age); no "age of 25" line in context.
Open-code: turn-level assembly miss → forced abstention
Code-hint: ASM-wrong-turn / gold-quote-not-packed
Judge: correct (no) for abstention vs gold 7. Confidence: SURE
Flags: metric gold_status=GOLD_PRESENT (session id hit) but has_answer quotes absent from text
```

```
qid: 67e0d0f2 · arm: A01 · set: hard30 · auto: evidence_present_wrong · A72-stable: yes
Gold span: s006 [2023-05-21] "previous 8 edX courses"; s037 [2023-05-27] "already completed 12 courses on Coursera" (8+12=20; both in history)
Reader: "ANSWER: 12 EVIDENCE: s038"
Failing step: reported only the Coursera 12; missed edX 8; cited s038 (Pinterest privacy) which has no course count.
Evidence: s038 User: "What type of personal information does Pinterest collect…"; gold s037 "12 courses on Coursera" / s006 "8 edX courses" unused in EVIDENCE.
Open-code: took one partial count, wrong cite, no sum
Code-hint: AGG-missed-item
Judge: correct (no). Spotcheck agrees (12≠20). Confidence: SURE
```

```
qid: 67e0d0f2 · arm: A82 · set: hard30 · auto: abstention_error · A72-stable: yes
Gold span: s037#t8 "already completed 12 courses on Coursera"; s006#t4 "previous 8 edX courses" (both «GOLD» in assembled turns)
Reader: "ANSWER: I don't have enough information in our past conversations to answer this. EVIDENCE: none"
Failing step: both addends present in context; refused to answer / gave no EVIDENCE instead of summing 8+12=20.
Evidence: gold quotes above are in context; reader "EVIDENCE: none" + abstention string.
Open-code: over-abstained despite complete countable evidence
Code-hint: OVER-ABS
Judge: correct (no). Spotcheck agrees. Confidence: SURE
```

```
qid: gpt4_21adecb5 · arm: A01 · set: hard30 · auto: evidence_present_wrong · A72-stable: no
Gold span: s024 [2022-11-17] "I just completed my undergraduate degree in computer science";
 s048 [2023-05-15] "I just submitted my master's thesis… today" (≈6 months; both in history)
Reader: "ANSWER: 10 months EVIDENCE: s022, s035"
Failing step: ignored gold sessions; cited s022 (Grammys musicians) and s035 (snowboard wax) — neither has degree/thesis dates; output 10≠6.
Evidence: s022 "Who are some accomplished musicians who are also members of the Grammys Academy?"; s035 "buy snowboard wax and a tuning kit".
Open-code: wrong sessions + wrong month gap
Code-hint: TEMP-wrong-endpoints
Judge: correct (no). Confidence: SURE
Flags: A72-unstable (construction_vs_hard30, pool120_vs_hard30)
```

```
qid: gpt4_21adecb5 · arm: A02 · set: hard30 · auto: evidence_present_wrong · A72-stable: no
Gold span: s000 [2022-11-17] "I just completed my undergraduate degree in computer science";
 s001 [2023-05-15] "I just submitted my master's thesis on computer science today"
Reader: "ANSWER: 18 months EVIDENCE: s000, s001"
Failing step: cited both correct sessions (179 days ≈ 6 months) but computed 18 months.
Evidence: reader ANSWER "18 months"; dates "2022-11-17" and "2023-05-15" in cited sessions; gold "6 months".
Open-code: right evidence, wrong month-count arithmetic
Code-hint: TEMP-bad-arithmetic
Judge: correct (no). Spotcheck agrees (18≠6). Confidence: SURE
Flags: A72-unstable (construction_vs_hard30, pool120_vs_hard30)
```
