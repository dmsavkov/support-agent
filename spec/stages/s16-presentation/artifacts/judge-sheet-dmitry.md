# Human judge sample (Dmitry)

Label each item **correct** or **wrong** relative to the gold answer (LongMemEval sense).
Do not look up model/judge labels. Return a list of `qid → your label`.

## Item 1
- qid: `51c32626`
- type: multi-session
- arm (context only): `S14-NEM-CURp6__fresh_v2_m_A75__rep2`
- question: When did I submit my research paper on sentiment analysis?
- gold answer: February 1st
- model answer: You submitted your research paper on sentiment analysis to ACL on May 23, 2023.
- your label: _(correct / wrong)_

## Item 2
- qid: `2ce6a0f2`
- type: multi-session
- arm (context only): `S14-NEM-CUR__fresh_v2_noise40_s_n100k__rep1`
- question: How many different art-related events did I attend in the past month?
- gold answer: 4
- model answer: 3
- your label: _(correct / wrong)_

## Item 3
- qid: `10e09553`
- type: knowledge-update
- arm (context only): `S14-NEM-CURb2__union61_A72_gold_fill__rep1`
- question: How many largemouth bass did I catch with Alex on the earlier fishing trip to Lake Michigan before the 7/22 trip?
- gold answer: 7
- model answer: I don't have enough information in our past conversations to answer this.
- your label: _(correct / wrong)_

## Item 4
- qid: `a89d7624`
- type: single-session-preference
- arm (context only): `S14-NEM-CURb1__union61_noctx__rep1`
- question: I'm planning a trip to Denver soon. Any suggestions on what to do there?
- gold answer: The user would prefer responses that take into account their previous experience in Denver, specifically their interest in live music and memorable encounter with Brandon Flowers. They might appreciate suggestions that revisit or build upon this experience, such as revisiting the same bar or exploring similar music venues in the area. The user may not prefer general tourist recommendations or activities unrelated to their interest in live music.
- model answer: I don't have enough information in our past conversations to answer this.
- your label: _(correct / wrong)_

## Item 5
- qid: `gpt4_98f46fc6`
- type: temporal-reasoning
- arm (context only): `S14-NEM-TEMPb3__union61_A72__rep2`
- question: Which event did I participate in first, the charity gala or the charity bake sale?
- gold answer: I participated in the charity bake sale first.
- model answer: The charity bake sale.
- your label: _(correct / wrong)_

## Item 6
- qid: `58ef2f1c`
- type: single-session-user
- arm (context only): `S13-TEMP__fresh_v1`
- question: When did I volunteer at the local animal shelter's fundraising dinner?
- gold answer: February 14th
- model answer: You volunteered at the "Love is in the Air" fundraising dinner on Valentine's Day, February 14, 2023.
- your label: _(correct / wrong)_

## Item 7
- qid: `e01b8e2f`
- type: single-session-user
- arm (context only): `S14-NEM-TEMPp6hl1__fresh_v2_m_A72_temp__rep2`
- question: Where did I go on a week-long trip with my family?
- gold answer: Hawaii
- model answer: Hawaii
- your label: _(correct / wrong)_

## Item 8
- qid: `720133ac`
- type: multi-session
- arm (context only): `S14-NEM-CURb2__union61_A72_gold_fill__rep2`
- question: What is the total cost of Lola's vet visit and flea medication?
- gold answer: $75
- model answer: $75
- your label: _(correct / wrong)_

## Item 9
- qid: `85fa3a3f`
- type: multi-session
- arm (context only): `S13-TEMP__fresh40`
- question: What is the total cost of the new food bowl, measuring cup, dental chews, and flea and tick collar I got for Max?
- gold answer: $50
- model answer: $50
- your label: _(correct / wrong)_

## Item 10
- qid: `5d3d2817`
- type: single-session-user
- arm (context only): `S14-NEM-CURr4low__union61_A72_r4low__rep1`
- question: What was my previous occupation?
- gold answer: Marketing specialist at a small startup
- model answer: I don't have enough information in our past conversations to answer this.
- your label: _(correct / wrong)_
