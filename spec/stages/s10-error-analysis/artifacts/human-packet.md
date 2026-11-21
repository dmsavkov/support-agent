# Human review packet (S8)

Mark each row: **agree** / **disagree** / **new label: ___**

n=20; seed=44; stratified (category≥1, A02≥3, judge disputes≥2).

## 1. `pool120__A72__3fdac837` — primary **AGG** (category:AGG)

- Q: What is the total number of days I spent in Japan and Chicago?
- Gold: 11 days (or 12 days, if April 15th to 22nd is considered as 8 days)
- Answer: 4 days

```
qid: 3fdac837 · arm: A72 · set: pool120 · auto: evidence_present_wrong · A72-stable: yes
Gold span: s016 "…last 4-day trip to Chicago"; s038 "I went to Japan before from April 15th to 22nd" (7–8 days) → total 11–12
Reader: ANSWER: "4 days" / EVIDENCE: "s016, s038"
Failing step: cited both sessions but summed only Chicago’s 4 days; dropped Japan Apr 15–22
Evidence: EVIDENCE lists s038; s038 quote above in context; ANSWER "4 days" = Chicago only
Open-code: AGG-missed-item (dropped Japan duration)
Code-hint: cited Japan session but did not add its days
Judge: correct (no). Confidence: SURE
```

Dmitry: agree / disagree / new label: ________

## 2. `hard30__A82__5d3d2817` — primary **ASM** (category:ASM)

- Q: What was my previous occupation?
- Gold: Marketing specialist at a small startup
- Answer: senior marketing analyst

```
qid: 5d3d2817 · arm: A82 · set: hard30 · auto: evidence_present_wrong · A72-stable: no
Gold span: session answer_235eb6fb / s026 in context (rank 1); exact has_answer turn ABSENT from A82 snippets. Present related turn s026#t8 [2023-05-24]: "I'm actually thinking of automating some of the workflows in my new role as a senior marketing analyst. In my previous role at the startup, I was responsible for managing a team of interns..."
Reader: ANSWER: "senior marketing analyst" / EVIDENCE: "s026#t8"
Failing step: answered the new/current role from s026#t8; did not recover prior title "marketing specialist" (that turn not in A82 snippets).
Evidence: reader ANSWER "senior marketing analyst"; context s026#t8 "new role as a senior marketing analyst"; gold title string not in assembled A82 text.
Open-code: wrong-role / snippet-drop (new title for previous occupation)
Code-hint: cited new role; gold previous-title turn missing from A82 context
Judge: batched no (correct); spot-check no — response "senior marketing analyst" ≠ "Marketing specialist at a small startup." Confidence: SURE
Flags: A72-unstable; GOLD-TURN-SNIPPED (session present, has_answer turn absent)
```

Dmitry: agree / disagree / new label: ________

## 3. `val40__A72__370a8ff4` — primary **GOLD** (category:GOLD)

- Q: How many weeks had passed since I recovered from the flu when I went on my 10th jog outdoors?
- Gold: 15
- Answer: 11 weeks

```
qid: 370a8ff4 · arm: A72 · set: val40 · auto: evidence_present_wrong · A72-stable: yes
Gold span: s018 [2023-01-19] «GOLD»"…finally recovered from the flu today…"«/GOLD»; s044 [2023-04-10] «GOLD»"…I went on my 10th jog outdoors today…"«/GOLD»
Reader: ANSWER: "11 weeks" / EVIDENCE: "s018, s044"
Failing step: none on reader — (2023-04-10 − 2023-01-19)=81 days ≈ 11.6 weeks; gold "15" matches ISO week-of-year of jog date (week 15), not elapsed weeks
Evidence: session dates above; reader "11 weeks"; gold "15"; ISO week Apr 10 = 15
Open-code: GOLD-bad-math (week-of-year mistaken for elapsed)
Code-hint: gold/label error, not reader arithmetic
Judge: follows bad gold (no). Flags: GOLD
Confidence: SURE
```

Dmitry: agree / disagree / new label: ________

## 4. `hard30__A01__3a704032` — primary **OVER-ABS** (category:OVER-ABS)

- Q: How many plants did I acquire in the last month?
- Gold: 3
- Answer: I don't have enough information in our past conversations to answer this.

```
qid: 3a704032 · arm: A01 · set: hard30 · auto: abstention_error · A72-stable: yes
Gold span: s001 [2023-05-20] "bought the peace lily and a succulent plant two weeks ago";
 s016 [2023-05-25] "snake plant, which I got from my sister last month"
 (both in full history; ranks 2 and 17)
Reader: "I don't have enough information in our past conversations to answer this."
Failing step: abstained although both acquisition spans are in the assembled history.
Evidence: s001 «bought the peace lily and a succulent plant two weeks ago»; s016 «snake plant, which I got from my sister last month»; reader abstention line above.
Open-code: full-history abstention with multi-session plant buys present — never attempted the count.
Code-hint: ABSTAIN-despite-acquire-spans
Judge: no (correct). Confidence: SURE
```

Dmitry: agree / disagree / new label: ________

## 5. `hard30__A02__gpt4_fe651585_abs` — primary **OVER-ANS** (category:OVER-ANS)

- Q: Who became a parent first, Tom or Alex?
- Gold: The information provided is not enough. You mentioned Alex becoming a parent in January, but you didn't mention anything about Tom.
- Answer: Alex

```
qid: gpt4_fe651585_abs · arm: A02 · set: hard30 · auto: abstention_error · A72-stable: yes
Gold span: ctx s001 «cousin Alex just adopted a baby girl from China in January»
 (Tom never appears; gold = abstain)
Reader: "ANSWER: Alex EVIDENCE: s001"
Failing step: same — picked Alex from the only dated parent fact; skipped required abstention for missing Tom.
Evidence: s001 «cousin Alex just adopted a baby girl from China in January»; no Tom in context_text; reader ANSWER: Alex.
Open-code: oracle two-session context still over-answers ABS when one name is missing.
Code-hint: OVERANSWER-missing-comparand
Judge: no (correct). Confidence: SURE
```

Dmitry: agree / disagree / new label: ________

## 6. `hard30__A01__d6233ab6` — primary **PREF** (category:PREF)

- Q: I've been feeling nostalgic lately. Do you think it would be a good idea to attend my high school reunion?
- Gold: The user would prefer responses that draw upon their personal experiences and memories, specifically their positive high school experiences such as being part of the debate team and taking advanced placement courses. They would prefer suggestions that highlight the potential benefits of attending the reunion, such as reconnecting with old friends and revisiting favorite subjects like history and economics. The user might not prefer generic or vague responses that do not take into account their individual experiences and interests.
- Answer: Attending your high school reunion can be a great way to reconnect with old friends and reminisce about shared memories, but whether it's a good idea depends on your personal feelings and circumstances. If you're feeling nostalgic and curious about how your classmates are doing, it could be a positive experience. However, if you have any reservations or negative associations with high school, it might be better to skip it. Consider your comfort level, the cost, and whether you think you'll enjoy seeing people you haven't seen in years.

```
qid: d6233ab6 · arm: A01 · set: hard30 · auto: evidence_present_wrong · A72-stable: yes
Gold span: s012 [2023-05-23] "debate team and taking advanced placement courses in economics"; "old high school friends" — in context (rank 13)
Reader: generic reunion advice ("reconnect with old friends… depends on your personal feelings…") + "EVIDENCE: none"
Failing step: gold personal facts were in context but unused; produced a generic preference answer with no personalization and no evidence cite.
Evidence: context s012 quote above; reader_raw ends with "EVIDENCE: none" and never mentions debate team / AP economics.
Open-code: IE preference miss — gold wants answers grounded in those HS memories; model gave boilerplate nostalgia advice as if no memory existed.
Code-hint: PREF-ignore-personal-facts
Judge: no (batched). Confidence: SURE
```

Dmitry: agree / disagree / new label: ________

## 7. `hard30__A01__eace081b` — primary **Q-MISREAD** (category:Q-MISREAD)

- Q: Where am I planning to stay for my birthday trip to Hawaii?
- Gold: Oahu
- Answer: You haven't specified where you plan to stay for your birthday trip to Hawaii. You mentioned planning a trip to Oahu and discussed snorkeling spots like Hanauma Bay Nature Preserve and Shark's Cove, as well as hiking trails like Manoa Falls Trail and beaches like Kaimana Beach, Kailua Beach, Lanikai Beach, Shark's Cove, and Waialae Beach, but no specific accommodation was mentioned.

```
qid: eace081b · arm: A01 · set: hard30 · auto: evidence_present_wrong · A72-stable: yes
Gold span: s037 [2023-05-25] "I'm actually planning to stay on Oahu, so the Hanauma Bay Nature Preserve and Shark's Cove sound perfect for me."; earlier s010 [2023-05-22] "recommend some good hiking trails on Kauai?" (superseded).
Reader: ANSWER: "You haven't specified where you plan to stay for your birthday trip to Hawaii. You mentioned planning a trip to Oahu and discussed snorkeling spots like Hanauma Bay... but no specific accommodation was mentioned." / EVIDENCE: "none"
Failing step: read "stay on Oahu" as island itinerary but treated Q "where … stay" as lodging/hotel; refused island answer despite gold wording.
Evidence: s037 quote "planning to stay on Oahu"; reader says "no specific accommodation was mentioned" while admitting "trip to Oahu".
Open-code: question-misparse (stay=hotel vs stay=island)
Code-hint: saw Oahu but answered as missing accommodation
Judge: batched no (correct); spot-check no — "states no specific accommodation… contradicting … stay in Oahu." Confidence: SURE
```

Dmitry: agree / disagree / new label: ________

## 8. `hard30__A72__ba61f0b9` — primary **STALE** (category:STALE)

- Q: How many women are on the team led by my former manager Rachel?
- Gold: 6
- Answer: 5 women

```
qid: ba61f0b9 · arm: A72 · set: hard30 · auto: evidence_present_wrong · A72-stable: no (hard30_twin_answer_diff)
Gold span: s013 [2023-01-18] "team of 10… half of them are women" (=5); s041 [2023-07-20] "6 women out of 10 people" — both in context; gold=6
Reader: "ANSWER: 5 women EVIDENCE: s041"
Failing step: used the stale January count (5) even while citing the July update session that states 6.
Evidence: s041 "with 6 women out of 10 people"; s013 also has follow-up "the 5 women on Rachel's team"; reader ANSWER "5 women" with EVIDENCE s041.
Open-code: KU / temporal miss — update line is in the cited session, yet answer matches the older half=5 / "5 women" framing from s013.
Code-hint: KU-stale-over-update
Judge: no (batched). Confidence: SURE
```

Dmitry: agree / disagree / new label: ________

## 9. `hard30__A82__e4e14d04` — primary **TEMP** (category:TEMP)

- Q: How long had I been a member of 'Book Lovers Unite' when I attended the meetup?
- Gold: Two weeks
- Answer: 3 weeks

```
qid: e4e14d04 · arm: A82 · set: hard30 · auto: evidence_present_wrong · A72-stable: yes
Gold span: s042#t0 [2023-05-28] "…joined … three weeks ago…"; s008#t0 [2023-05-28] "…meetup … last week…"
Reader: ANSWER: 3 weeks / EVIDENCE: s042#t0, s008#t0
Failing step: cited both needed turns but still returned "3 weeks" instead of subtracting one week from join-to-now.
Evidence: reader `EVIDENCE: s042#t0, s008#t0`; s042 "three weeks ago"; s008 "last week"; answer still `3 weeks` vs gold "Two weeks".
Open-code: evidence list shows both facts were seen; arithmetic/composition failed after retrieval.
Code-hint: TEMP-cited-but-no-subtract
Judge: no (correct). Confidence: SURE
Flags: NEW-SUBTYPE (cites both spans yet still skips the subtract)
```

Dmitry: agree / disagree / new label: ________

## 10. `hard30__A02__87f22b4a` — primary **OVER-ABS** (a02_failure)

- Q: How much have I made from selling eggs this month?
- Gold: $120
- Answer: I don't have enough information in our past conversations to answer this.

```
qid: 87f22b4a · arm: A02 · set: hard30 · auto: abstention_error · A72-stable: no
Gold span: s000 [2023-05-24] "I've sold a total of 40 dozen eggs so far."; s001 [2023-05-29] "I've been selling the eggs to my neighbor for $3 a dozen." (40×$3=$120)
Reader: ANSWER: "I don't have enough information in our past conversations to answer this." / EVIDENCE: "none"
Failing step: both factors for $120 are in the 2-session context; abstained instead of multiplying dozen×price.
Evidence: "40 dozen eggs so far"; "$3 a dozen"; reader EVIDENCE "none".
Open-code: abstain-on-compose (failed count×price with both facts present)
Code-hint: refused arithmetic join of volume and price
Judge: batched no (correct); spot-check no — "does not provide the correct answer of $120." Confidence: SURE
Flags: A72-unstable (construction_vs_hard30, pool120_vs_hard30)
```

Dmitry: agree / disagree / new label: ________

## 11. `hard30__A02__32260d93` — primary **OVER-ABS** (a02_failure)

- Q: Can you recommend a show or movie for me to watch tonight?
- Gold: The user would prefer recommendations for stand-up comedy specials on Netflix, especially those that are known for their storytelling. They may not prefer recommendations for other genres or platforms.
- Answer: I don't have enough information in our past conversations to answer this.

```
qid: 32260d93 · arm: A02 · set: hard30 · auto: abstention_error · A72-stable: no (construction_vs_hard30, pool120_vs_hard30)
Gold span: ctx s000 «stand-up comedy specials on Netflix with strong storytelling abilities like John Mulaney's 'Kid Gorgeous'»
Reader: "ANSWER: I don't have enough information… EVIDENCE: none"
Failing step: sole context session states the Netflix stand-up preference; reader still abstains with no evidence cite.
Evidence: s000 «As an aspiring stand-up comedian… stand-up comedy specials on Netflix… 'Kid Gorgeous'»; reader «EVIDENCE: none».
Open-code: even with only the gold session in context, preference not mapped to a recommendation.
Code-hint: ABSTAIN-missed-pref-span
Judge: no (correct). Confidence: SURE
```

Dmitry: agree / disagree / new label: ________

## 12. `pool120__A72__10e09553` — primary **None** (judge_dispute)

- Q: How many largemouth bass did I catch with Alex on the earlier fishing trip to Lake Michigan before the 7/22 trip?
- Gold: 7
- Answer: I don't have enough information in our past conversations to answer this.

- Spot-check dispute: batched=True spot=False — The model response does not contain the correct answer of 7 largemouth bass.

```
(no open code — judge-dispute / listed)
```

Dmitry: agree / disagree / new label: ________

## 13. `pool120__A72__87f22b4a` — primary **None** (judge_dispute)

- Q: How much have I made from selling eggs this month?
- Gold: $120
- Answer: I don't have enough information in our past conversations to answer this.

- Spot-check dispute: batched=True spot=False — The model response states it lacks information, while the correct answer provides a specific dollar amount.

```
(no open code — judge-dispute / listed)
```

Dmitry: agree / disagree / new label: ________

## 14. `hard30__A72__ef9cf60a` — primary **AGG** (fill)

- Q: How much did I spend on gifts for my sister?
- Gold: $300
- Answer: $200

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

Dmitry: agree / disagree / new label: ________

## 15. `hard30__A02__gpt4_2d58bcd6` — primary **TEMP** (fill)

- Q: Which book did I finish reading first, 'The Hate U Give' or 'The Nightingale'?
- Gold: 'The Hate U Give'
- Answer: The Nightingale

```
qid: gpt4_2d58bcd6 · arm: A02 · set: hard30 · auto: evidence_present_wrong · A72-stable: yes
Gold span: s001 [2023-05-22] "I just finished \"The Hate U Give\" … for my book club meeting two weeks ago"; s000 [2023-05-22] "\"The Nightingale\" by Kristin Hannah, which I finished last weekend."
Reader: ANSWER: "The Nightingale" / EVIDENCE: "s000"
Failing step: chose the more recent finish ("last weekend") from s000; ignored Hate U Give finished for a meeting two weeks ago (earlier).
Evidence: reader EVIDENCE "s000"; s001 "book club meeting two weeks ago"; s000 "finished last weekend."
Open-code: temporal order inverted (picked later finish)
Code-hint: cited Nightingale session only; skipped earlier Hate U Give
Judge: batched no (correct); spot-check no — "'The Nightingale' while … 'The Hate U Give'." Confidence: SURE
```

Dmitry: agree / disagree / new label: ________

## 16. `hard30__A81__5d3d2817` — primary **ASM** (fill)

- Q: What was my previous occupation?
- Gold: Marketing specialist at a small startup
- Answer: I don't have enough information in our past conversations to answer this.

```
qid: 5d3d2817 · arm: A81 · set: hard30 · primary: ASM · conf: SURE
GOLD ABSENT: answer_235eb6fb/s026 [2023-05-24] rank 11 (pack 10); hist: "I've used Trello in my previous role as a marketing specialist at a small startup"
Reader: "ANSWER: I don't have enough information in our past conversations to answer this."
"EVIDENCE: none" · Fail: gold occupation session cut past pack; abstained with empty evidence.
```

Dmitry: agree / disagree / new label: ________

## 17. `hard30__A79__gpt4_468eb063` — primary **TEMP** (fill)

- Q: How many days ago did I meet Emma?
- Gold: 9 days ago. 10 days (including the last day) is also acceptable.
- Answer: 6 days ago

```
qid: gpt4_468eb063 · arm: A79 · set: hard30 · primary: TEMP
Gold: s039 [2023-04-11] "I catch up with Emma, a freelance writer, over lunch today"
Quote:
ANSWER: 6 days ago
EVIDENCE: s039
Failing step: cited s039 (2023-04-11) vs question 2023-04-20 but subtracted to 6 days instead of 9. Confidence: SURE
```

Dmitry: agree / disagree / new label: ________

## 18. `hard30__A72__c18a7dc8` — primary **ASM** (fill)

- Q: How many years older am I than when I graduated from college?
- Gold: 7
- Answer: 28 years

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

Dmitry: agree / disagree / new label: ________

## 19. `hard30__A73__5d3d2817` — primary **ASM** (fill)

- Q: What was my previous occupation?
- Gold: Marketing specialist at a small startup
- Answer: I don't have enough information in our past conversations to answer this.

```
qid: 5d3d2817 · arm: A73 · set: hard30 · primary: ASM · conf: SURE
GOLD ABSENT: answer_235eb6fb/s026 [2023-05-24] rank 6 (k=5); hist: "I've used Trello in my previous role as a marketing specialist at a small startup"
Reader: "ANSWER: I don't have enough information in our past conversations to answer this."
"EVIDENCE: none" · Fail: gold occupation session cut past k; abstained with empty evidence.
```

Dmitry: agree / disagree / new label: ________

## 20. `hard30__A81__gpt4_21adecb5` — primary **TEMP** (fill)

- Q: How many months passed between the completion of my undergraduate degree and the submission of my master's thesis?
- Gold: 6 months
- Answer: 14 months

```
qid: gpt4_21adecb5 · arm: A81 · set: hard30 · primary: TEMP
Gold: s024 [2022-11-17] "I just completed my undergraduate degree in computer science"; s048 [2023-05-15] "I just submitted my master's thesis on computer science today"
Quote:
ANSWER: 14 months
EVIDENCE: s024#r0, s048#r0
Failing step: cited both gold turns yet answered 14 months instead of ~6 between those dates. Confidence: SURE
```

Dmitry: agree / disagree / new label: ________
