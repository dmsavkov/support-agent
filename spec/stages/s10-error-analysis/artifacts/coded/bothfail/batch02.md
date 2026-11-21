# bothfail batch02 — light open coding (arm failures only)

n=10 · form=light · taxonomy=artifacts/taxonomy/categories.md

```
qid: a3838d2b · arm: A64 · set: hard30 · primary: AGG · conf: SURE
Gold: priors before Run-for-Cure in context: s019 Dance May1, s042 Walk June, s006 Food Sep25 (s033 Golf Jul ABSENT rank10); gold=4.
Failing step: zeroed present priors; answered 0 from anchor s004 only.
ANSWER: 0
EVIDENCE: s004
```

```
qid: ef9cf60a · arm: A73 · set: hard30 · primary: AGG · conf: SURE
Gold: s013 ($200 Tiffany) + s051 ($100 spa card) both in context → $300.
Failing step: took only s013 necklace; never added s051 $100.
ANSWER: $200
EVIDENCE: s013
```

```
qid: d6233ab6 · arm: A74 · set: hard30 · primary: ASM · conf: SURE
Gold: GOLD ABSENT — answer_b0fac439 (HS debate/AP prefs) not in ranked_session_ids / pack.
Failing step: abstained after preference session never retrieved.
ANSWER: I don't have enough information in our past conversations to answer this.
EVIDENCE: none
```

```
qid: ef9cf60a · arm: A75 · set: hard30 · primary: AGG · conf: SURE
Gold: s013 ($200) + s051 ($100) both in context → $300.
Failing step: cited only s013; skipped in-context spa $100.
ANSWER: Around $200
EVIDENCE: s013
```

```
qid: ba61f0b9 · arm: A76 · set: hard30 · primary: STALE · conf: SURE
Gold: s041 Jul "6 women out of 10" (update) + s013 Jan "half…are women" (=5) both in context; gold=6.
Failing step: answered stale half=5 instead of July update 6.
ANSWER: 5 women
EVIDENCE: s041
```

```
qid: gpt4_a56e767c · arm: A77 · set: hard30 · primary: AGG · conf: SURE
Gold: 4 festivals in pack — Austin+Seattle in s006, Portland s029, AFI s032.
Failing step: session-level count 3; missed second festival inside s006.
ANSWER: 3
EVIDENCE: s029, s032, s006
```

```
qid: gpt4_88806d6e · arm: A78 · set: hard30 · primary: TEMP · conf: SURE
Gold: s003 Tom "a few months ago" + s035 Mark/Sarah "about a month ago" both in context; gold=Tom (earlier).
Failing step: picked later beach meet; ignored earlier Tom offset.
ANSWER: Mark and Sarah
EVIDENCE: s035
```

```
qid: ba61f0b9 · arm: A79 · set: hard30 · primary: STALE · conf: SURE
Gold: s041 Jul "6 women out of 10" + s013 Jan half=5 both in context; gold=6.
Failing step: answered stale January half=5 over July update.
ANSWER: 5 women
EVIDENCE: s041
```

```
qid: gpt4_a56e767c · arm: A80 · set: hard30 · primary: ASM · conf: SURE
Gold: s006 (Austin+Seattle) ABSENT rank9; only s029 Portland + s032 AFI in pack.
Failing step: answered 2 from visible pair; multi-festival session never packed.
ANSWER: 2
EVIDENCE: s032, s029
```

```
qid: gpt4_9a159967 · arm: A81 · set: hard30 · primary: OVER-ABS · conf: SURE
Gold: s016 United Mar (2 each way) + s029 Southwest Las Vegas in context (AA Hawaii turn snipped); gold=United.
Failing step: abstained despite United/Southwest spans present for "most."
ANSWER: I don't have enough information in our past conversations to answer this.
EVIDENCE: none
```
