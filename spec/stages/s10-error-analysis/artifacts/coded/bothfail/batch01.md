# bothfail batch01 — light open codes (ARM failure only)

Coder: open (light). Taxonomy: `artifacts/taxonomy/categories.md`. n=10.

```
qid: d6233ab6 · arm: A03 · set: hard30 · primary: OVER-ABS
Gold: s012 [2023-05-23] in ctx — "happy high school experiences such as being part of the debate team and taking advanced placement courses"
Quote:
ANSWER: I don't have enough information in our past conversations to answer this.
EVIDENCE: none
Failing step: marked gold HS preference session irrelevant and abstained. Confidence: SURE
```

```
qid: ba61f0b9 · arm: A38 · set: hard30 · primary: STALE
Gold: s013 [2023-01-18] "half of them are women"; s041 [2023-07-20] "with 6 women out of 10 people" (both in ctx)
Quote:
ANSWER: 5 women
EVIDENCE: s041
Failing step: answered stale half=5 instead of later update "6 women" in cited s041. Confidence: SURE
```

```
qid: gpt4_9a159967 · arm: A41 · set: hard30 · primary: ASM
Gold: GOLD ABSENT — s016/answer_8a42fedf_1 [2023-04-27] "business trip to Chicago with United Airlines… two flights each way" rank 7/20 (k=5)
Quote:
ANSWER: American Airlines
EVIDENCE: s029, s003
Failing step: United multi-flight session never packed; answered from visible American/Southwest only. Confidence: SURE
```

```
qid: 3a704032 · arm: A47 · set: hard30 · primary: AGG
Gold: s001 [2023-05-20] "bought the peace lily and a succulent"; s016 [2023-05-25] "snake plant, which I got from my sister last month" (all three spans in ctx)
Quote:
ANSWER: 2
EVIDENCE: s013, s001
Failing step: counted nursery pair only; skipped in-context s016 snake plant → undercount vs gold 3. Confidence: SURE
```

```
qid: c18a7dc8 · arm: A48 · set: hard30 · primary: ASM
Gold: GOLD ABSENT — answer_2e2085fa_2/s026 "As a 32-year-old…" never in ranked (k=5); s034 in ctx has "completed at the age of 25"
Quote:
ANSWER: I don't have enough information in our past conversations to answer this.
EVIDENCE: none
Failing step: age-32 session never assembled; abstention forced for 32−25=7. Confidence: SURE
```

```
qid: gpt4_a56e767c · arm: A50 · set: hard30 · primary: ASM
Gold: GOLD ABSENT — Austin/Portland sessions answer_cf9e3940_2 & _1 never ranked; only s032 AFI Fest in pack
Quote:
ANSWER: 1
EVIDENCE: s032
Failing step: multi-festival gold sessions dropped from pack; answer matches sole visible AFI. Confidence: SURE
```

```
qid: gpt4_9a159967 · arm: A59 · set: hard30 · primary: ASM
Gold: GOLD ABSENT — s016/answer_8a42fedf_1 [2023-04-27] United "two flights each way" rank 10/15 (pack 10)
Quote:
ANSWER: Southwest Airlines
EVIDENCE: s029#r0, s029#r1
Failing step: United session cut past pack; picked Southwest from remaining March flight. Confidence: SURE
```

```
qid: gpt4_fe651585_abs · arm: A61 · set: hard30 · primary: OVER-ANS
Gold: abstain — Alex adoption in s006 [2023-03-17] in ctx ("cousin Alex just adopted a baby girl… in January"); Tom parenthood absent
Quote:
ANSWER: Alex
EVIDENCE: s005#sum, s006
Failing step: one-sided Alex evidence only; answered instead of abstaining. Confidence: SURE
```

```
qid: a3838d2b · arm: A62 · set: hard30 · primary: ASM
Gold: GOLD ABSENT — s033/answer_4ffa04a2_4 golf "charity golf tournament on July 17th" rank 10 (k=5); Dance/Walk/Food in ctx
Quote:
ANSWER: 0
EVIDENCE: s004
Failing step: golf prior never packed so gold 4 unreachable; also zeroed three in-pack priors. Confidence: SURE
```

```
qid: 3a704032 · arm: A63 · set: hard30 · primary: AGG
Gold: s001 peace lily+succulent; s016 snake plant "last month" (all in ctx); gold 3
Quote:
ANSWER: 7
EVIDENCE: s001, s016, s013
Failing step: overcounted to 7 by adding basil/fern/violets/spider not acquired in-window. Confidence: SURE
```
