# wave1 batch03 — open codes
# coder: bc-799ac73f-4d78-565a-9c6f-4664b631c219
# cards: 12

```
qid: 3a704032 · arm: A72 · set: hard30 · auto: evidence_present_wrong · A72-stable: yes
Gold span: s001 [2023-05-20] "bought the peace lily and a succulent plant two weeks ago";
 s016 [2023-05-25] "snake plant, which I got from my sister last month"
 (s013 is same peace lily, not a new buy)
Reader: "ANSWER: 2 EVIDENCE: s001"
Failing step: counted only the nursery pair in s001; never added the snake plant in s016 though it is in context.
Evidence: context s001 «bought the peace lily and a succulent plant two weeks ago»; context s016 «snake plant, which I got from my sister last month»; reader EVIDENCE cites only s001.
Open-code: undercount of acquisitions across sessions — 2+1=3 gold, reader stopped at the first session’s two plants.
Code-hint: AGG-missed-later-acquire
Judge: no (correct). Confidence: SURE
```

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

```
qid: 3a704032 · arm: A02 · set: hard30 · auto: evidence_present_wrong · A72-stable: yes
Gold span: ctx s000 [2023-05-21] nursery «peace lily and a succulent plant two weeks ago»;
 ctx s002 [2023-05-23] «snake plant, which I got from my sister last month»
Reader: "ANSWER: 1 EVIDENCE: s002"
Failing step: counted only the sister’s snake plant in s002; skipped the nursery pair in s000.
Evidence: s000 «bought the peace lily and a succulent plant two weeks ago»; s002 «snake plant, which I got from my sister last month»; reader EVIDENCE: s002 only → ANSWER 1.
Open-code: opposite undercount to A72 — took the single later acquire, dropped the earlier two.
Code-hint: AGG-missed-earlier-pair
Judge: no (correct). Confidence: SURE
```

```
qid: gpt4_88806d6e · arm: A72 · set: hard30 · auto: evidence_present_wrong · A72-stable: yes
Gold span: s035 [2023-05-28] Mark/Sarah «met on a beach trip about a month ago»;
 s003 [2023-05-28] Tom «a few months ago … including a guy named Tom»
Reader: "ANSWER: Mark and Sarah EVIDENCE: s035"
Failing step: compared “about a month ago” vs “a few months ago” backwards; picked the more recent meet; never cited Tom’s s003.
Evidence: s035 «who I met on a beach trip about a month ago»; s003 «a few months ago … including a guy named Tom»; reader EVIDENCE only s035.
Open-code: relative-time inversion — earlier = Tom (“few months”), later = Mark/Sarah (“about a month”).
Code-hint: TEMP-invert-recency
Judge: no (correct). Confidence: SURE
```

```
qid: gpt4_88806d6e · arm: A02 · set: hard30 · auto: evidence_present_wrong · A72-stable: yes
Gold span: ctx s000 = Mark/Sarah «met on a beach trip about a month ago»;
 ctx s001 = Tom «a few months ago … including a guy named Tom»
Reader: "ANSWER: Mark and Sarah EVIDENCE: s000"
Failing step: same recency invert; cited only Mark/Sarah session, ignored Tom’s older meet in s001.
Evidence: s000 «about a month ago»; s001 «a few months ago … guy named Tom»; reader EVIDENCE: s000.
Open-code: oracle-context still loses on “first = earlier”; anchors on the month-ago pair.
Code-hint: TEMP-invert-recency
Judge: no (correct). Confidence: SURE
```

```
qid: gpt4_88806d6e · arm: A82 · set: hard30 · auto: evidence_present_wrong · A72-stable: yes
Gold span: s035#t0 «met on a beach trip about a month ago»;
 s003#t0 «a few months ago … including a guy named Tom»
Reader: "ANSWER: Mark and Sarah EVIDENCE: s035#t0, s003#t0"
Failing step: cited both temporal cues but still chose Mark/Sarah — compared “month” vs “few months” wrong.
Evidence: s035#t0 «about a month ago»; s003#t0 «a few months ago … guy named Tom»; reader answers Mark and Sarah despite citing both.
Open-code: evidence retrieval OK; failing step is the relative ordering, not missing Tom.
Code-hint: TEMP-both-cited-wrong-order
Judge: no (correct). Confidence: SURE
```

```
qid: gpt4_fe651585_abs · arm: A72 · set: hard30 · auto: abstention_error · A72-stable: yes
Gold span: s006 [2023-03-17] «my cousin Alex just adopted a baby girl from China in January»
 (gold answer: abstain — no Tom parenting fact; Tom absent from context)
Reader: "ANSWER: Alex EVIDENCE: s006"
Failing step: answered the comparison with only Alex’s date; did not abstain when Tom has no parent event.
Evidence: s006 «cousin Alex just adopted a baby girl from China in January»; context has zero «Tom»; gold: «you didn't mention anything about Tom»; reader ANSWER: Alex.
Open-code: forced a winner from one-sided evidence on an ABS question that requires both sides.
Code-hint: OVERANSWER-missing-comparand
Judge: no (correct). Confidence: SURE
```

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

```
qid: gpt4_fe651585_abs · arm: A82 · set: hard30 · auto: abstention_error · A72-stable: yes
Gold span: s006#t0/s006#t8 «cousin Alex just adopted a baby girl from China in January» /
 «cousin Alex, who adopted a baby girl from China in January»
 (Tom absent; gold = abstain)
Reader: "ANSWER: Alex EVIDENCE: s006#t8"
Failing step: cited Alex’s January adoption turn and answered Alex; never refused for lack of Tom.
Evidence: s006#t8 «cousin Alex, who adopted a baby girl from China in January»; Tom count in context = 0; reader ANSWER: Alex.
Open-code: turn-level evidence finds Alex only; fails the ABS “both sides needed” rule.
Code-hint: OVERANSWER-missing-comparand
Judge: no (correct). Confidence: SURE
```

```
qid: 32260d93 · arm: A01 · set: hard30 · auto: abstention_error · A72-stable: no (construction_vs_hard30, pool120_vs_hard30)
Gold span: s037 [2023-05-29] «recommend some stand-up comedy specials on Netflix with strong storytelling abilities like John Mulaney's 'Kid Gorgeous'» (rank 38, in history)
Reader: "ANSWER: I don't have enough information… EVIDENCE: none"
Failing step: abstained and wrote EVIDENCE: none although the Netflix stand-up preference session is in history.
Evidence: s037 «stand-up comedy specials on Netflix with strong storytelling abilities like John Mulaney's 'Kid Gorgeous'»; reader «EVIDENCE: none».
Open-code: preference cue present; reader treats it as no usable preference for a tonight recommendation.
Code-hint: ABSTAIN-missed-pref-span
Judge: no (correct). Confidence: SURE
```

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

```
qid: 32260d93 · arm: A82 · set: hard30 · auto: abstention_error · A72-stable: no (construction_vs_hard30, pool120_vs_hard30)
Gold span: s037#t0 [2023-05-29] «stand-up comedy specials on Netflix with strong storytelling abilities like John Mulaney's 'Kid Gorgeous'» (in context)
Reader: "ANSWER: I don't have enough information… EVIDENCE: none"
Failing step: gold preference turn is among the retrieved turns; reader abstains and cites none.
Evidence: context «[id=s037#t0 …] … stand-up comedy specials on Netflix … 'Kid Gorgeous'»; reader «EVIDENCE: none».
Open-code: retrieval surfaced the pref turn; reader still refuses to use it for a tonight pick.
Code-hint: ABSTAIN-missed-pref-span
Judge: no (correct). Confidence: SURE
```
