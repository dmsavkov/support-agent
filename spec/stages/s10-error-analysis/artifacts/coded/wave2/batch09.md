# wave2 batch09 — light codes
# form: light · n: 12
# taxonomy: artifacts/taxonomy/categories.md (final primaries)

```
qid: 67e0d0f2 · arm: A63 · set: hard30 · primary: OVER-ABS
Gold: s037 [2023-05-27] "…completed 12 courses on Coursera…"; s006 [2023-05-21] "…previous 8 edX courses…" (both in context; gold 20)
Quote:
ANSWER: I don't have enough information in our past conversations to answer this.
EVIDENCE: s037, s006
Failing step: named both addend sessions in REASONING/EVIDENCE yet abstained instead of summing 12+8=20. Confidence: SURE
```

```
qid: 67e0d0f2 · arm: A80 · set: hard30 · primary: OVER-ABS
Gold: s037 [2023-05-27] "…12 courses on Coursera…"; s006 [2023-05-21] "…8 edX courses…" (both in context; gold 20)
Quote:
ANSWER: I don't have enough information in our past conversations to answer this.
EVIDENCE: none
Failing step: after a correct pre-VERIFY `ANSWER: 20` / `EVIDENCE: s037, s006`, VERIFY overwrote to abstain with empty evidence. Confidence: SURE
```

```
qid: 67e0d0f2 · arm: A73 · set: hard30 · primary: AGG
Gold: s037 [2023-05-27] "…12 courses on Coursera…"; s006 [2023-05-21] "…8 edX courses…" (both in context; gold 20)
Quote:
ANSWER: 12
EVIDENCE: s037
Failing step: counted only the Coursera 12; never added the in-context edX 8 from s006. Confidence: SURE
```

```
qid: 67e0d0f2 · arm: A50 · set: hard30 · primary: ASM
Gold: s037 in pack "…12 courses on Coursera…"; s006 edX "…8 edX courses…" GOLD ABSENT (not in ranked/context; recall 0.5)
Quote:
ANSWER: 12
EVIDENCE: s037
Failing step: answered from the only visible addend; the 8-course edX session never entered the pack so 20 is unreachable. Confidence: SURE
```

```
qid: 71017276 · arm: A80 · set: hard30 · primary: OVER-ABS
Gold: s048 [2023-03-04] "…got a stunning crystal chandelier from my aunt today…" (in context; Q date 2023-04-01 → gold 4 weeks)
Quote:
ANSWER: I don't have enough information in our past conversations to answer this.
EVIDENCE: none
Failing step: pre-VERIFY had correct `ANSWER: 4 weeks ago` / `EVIDENCE: s048`; VERIFY abstained despite the dated gold span. Confidence: SURE
```

```
qid: 71017276 · arm: A50 · set: hard30 · primary: TEMP
Gold: s048 [2023-03-04] "…got a stunning crystal chandelier from my aunt today…" (in context; Q 2023-04-01 → 4 weeks)
Quote:
ANSWER: 5 weeks ago
EVIDENCE: s048
Failing step: cited the right session/date but off-by-one week arithmetic (5 vs gold 4). Confidence: SURE
```

```
qid: 71017276 · arm: A61 · set: hard30 · primary: ASM
Gold: answer-bearing s048 text GOLD ABSENT from assembled pack — only `s048#sum` / period#p6 with "(empty summary)" (session id ranked 3)
Quote:
ANSWER: I don't have enough information in our past conversations to answer this.
EVIDENCE: none
Failing step: chandelier/aunt turn never packed (empty summary), so abstention is forced by assembly. Confidence: SURE
```

```
qid: gpt4_7de946e7 · arm: A63 · set: hard30 · primary: TEMP
Gold: s018 [2023-02-28] "…persistent cough… Dr. Smith, on February 10th"; s007 "…remove a skin tag… on February 22nd" (both in context; gold: Persistent cough)
Quote:
ANSWER: skin tag removal
EVIDENCE: s007, s018
Failing step: listed both dated events yet picked the later skin-tag (Feb 22) over the earlier cough visit (Feb 10). Confidence: SURE
```

```
qid: gpt4_7de946e7 · arm: A73 · set: hard30 · primary: TEMP
Gold: s018 "…persistent cough… February 10th"; s007 "…skin tag… February 22nd" (both in context; gold: Persistent cough)
Quote:
ANSWER: skin tag removal
EVIDENCE: s007
Failing step: used only the later skin-tag session; ignored in-context Feb 10 cough date that makes cough first. Confidence: SURE
```

```
qid: gpt4_7de946e7 · arm: A03 · set: hard30 · primary: TEMP
Gold: cough "February 10th" and skin tag "February 22nd" both present in history notes/context (gold: Persistent cough)
Quote:
ANSWER: The skin tag removal
EVIDENCE: s007
Failing step: NOTES already record cough on Feb 10 and skin tag on Feb 22, yet answer still names the later event as first. Confidence: SURE
```

```
qid: 0100672e · arm: A63 · set: hard30 · primary: OVER-ABS
Gold: s036 [2023-05-27] "…spent $60 on some coffee mugs…"; s045 [2023-05-28] "…purchased 5 coffee mugs… one for each…" (both in context; gold $12)
Quote:
ANSWER: I don't have enough information in our past conversations to answer this.
EVIDENCE: s036
Failing step: saw the $60 total but abstained instead of dividing by the in-context count of 5. Confidence: SURE
```

```
qid: 0100672e · arm: A78 · set: hard30 · primary: OVER-ABS
Gold: s036 "…spent $60 on some coffee mugs…"; s045 "…purchased 5 coffee mugs… one for each…" (both in context; gold $12)
Quote:
ANSWER: I don't have enough information in our past conversations to answer this.
EVIDENCE: none
Failing step: both $60 and count-of-5 spans packed; abstained with empty evidence instead of $60/5. Confidence: SURE
```
