# wave1 batch02 — open codes
# coder: bc-6c669e0c-25cc-5db9-8050-f03e7eba583b
# cards: 11

```
qid: gpt4_a56e767c · arm: A72 · set: hard30 · auto: assembly_drop · A72-stable: yes
Gold span: PARTIAL — in context: s032 [2023-05-26] "I just got back from AFI Fest in LA…"; s029 [2023-05-25] "volunteered at the Portland Film Festival…"; ABSENT: answer_cf9e3940_2 (Austin + Seattle) rank 9
Reader: "ANSWER: 2 EVIDENCE: s032, s029"
Failing step: k=5 assembly never included answer_cf9e3940_2 (rank 9); only 2 of 4 festivals remained, and reader counted those two.
Evidence: context has no "Austin"/"Seattle"; ranked_session_ids place answer_cf9e3940_2 at index 9; reader EVIDENCE cites only s032, s029.
Open-code: Dropped gold session held both remaining festivals ("48-hour film challenge at the Austin Film Festival"; "Seattle International Film Festival"); with it out, ANSWER 2 matches visible evidence, so the miss is assembly not counting.
Code-hint: ASM-drop-multi-item-session
Judge: no (batched). Confidence: SURE
```

```
qid: gpt4_a56e767c · arm: A01 · set: hard30 · auto: evidence_present_wrong · A72-stable: yes
Gold span: s006 [2023-05-21] Austin + Seattle; s029 [2023-05-25] Portland; s032 [2023-05-26] AFI Fest — all in full-history context (gold=4)
Reader: "ANSWER: 2 EVIDENCE: s033, s039"
Failing step: ignored the three festival gold sessions and cited two unrelated sessions; undercounted 4→2.
Evidence: s006 has "Austin Film Festival" / "Seattle International Film Festival"; cited s033 is "virtual reality in patient therapy"; s039 is "interdisciplinary collaborations in computer science".
Open-code: Full history contains all four festivals, but EVIDENCE points at non-film sessions with zero festival mentions — retrieval-inside-context failed, not missing gold.
Code-hint: WRONG-EVIDENCE-IDS
Judge: no (batched). Confidence: SURE
```

```
qid: gpt4_a56e767c · arm: A02 · set: hard30 · auto: evidence_present_wrong · A72-stable: yes
Gold span: s000 Portland; s001 Austin + Seattle; s002 AFI Fest (oracle sessions answer_cf9e3940_1/2/3; gold=4)
Reader: "ANSWER: 3 EVIDENCE: s000, s001, s002"
Failing step: cited all three gold sessions but counted 3 (one per session) instead of 4 festivals; missed the second festival inside s001.
Evidence: s001 contains both "Austin Film Festival" and "Seattle International Film Festival"; reader ANSWER is 3 while EVIDENCE lists s000, s001, s002.
Open-code: Session-level counting: Portland + (Austin|Seattle conflated) + AFI → 3; Seattle is a distinct attend in the same session as Austin.
Code-hint: AGG-session-not-item
Judge: no (batched). Confidence: SURE
```

```
qid: gpt4_a56e767c · arm: A82 · set: hard30 · auto: assembly_drop · A72-stable: yes
Gold span: PARTIAL — in turns: s032#t0 AFI; s006#t2 Austin; ABSENT: Portland session answer_cf9e3940_1 rank 7; Seattle turn never assembled (no "Seattle" in context_text)
Reader: "ANSWER: 2 EVIDENCE: s032#t0, s006#t2"
Failing step: turn/session assembly left only Austin + AFI visible; Portland session and Seattle turn dropped, so max recoverable count is 2.
Evidence: context quotes "AFI Fest in LA" and "Austin Film Festival"; context_text has no "Portland"/"Seattle"; answer_cf9e3940_1 rank 7.
Open-code: Reader’s 2 matches the two festivals actually present in the turn pack; loss is upstream assembly, not miscount of visible text.
Code-hint: ASM-turn-drop-siblings
Judge: no (batched). Confidence: SURE
```

```
qid: d6233ab6 · arm: A72 · set: hard30 · auto: abstention_error · A72-stable: yes
Gold span: GOLD ABSENT — answer_b0fac439 / s012 [2023-05-23] "happy high school experiences such as being part of the debate team and taking advanced placement courses in economics" — rank 29 (not in top-20 ranked_session_ids; not in k=5 context)
Reader: "ANSWER: I don't have enough information in our past conversations to answer this. / EVIDENCE: none"
Failing step: preference gold session never retrieved into the 5-session context; reader abstained on empty evidence.
Evidence: gold_spans in_context=False rank_in_ranked=29; context has no "debate"/"advanced placement"/"high school" about the user.
Open-code: Abstention is locally rational given assembled context; the arm fails because ranking/assembly never surfaced the only preference-bearing session.
Code-hint: RET-miss-then-abstain
Judge: no (batched). Confidence: SURE
```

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

```
qid: d6233ab6 · arm: A02 · set: hard30 · auto: abstention_error · A72-stable: yes
Gold span: s000 (=answer_b0fac439) [2023-05-23] "debate team and taking advanced placement courses in economics" — sole session in context
Reader: "ANSWER: I don't have enough information in our past conversations to answer this. / EVIDENCE: none"
Failing step: abstained despite the only context session containing the preference-bearing HS memories.
Evidence: context User line "I still remember the happy high school experiences such as being part of the debate team…"; reader_raw "EVIDENCE: none".
Open-code: Same abstention string as A72/A82 (raw hash c449370d) but here gold is present — clear over-abstention on preference evidence.
Code-hint: ABSTAIN-despite-gold
Judge: no (batched). Confidence: SURE
```

```
qid: d6233ab6 · arm: A82 · set: hard30 · auto: abstention_error · A72-stable: yes
Gold span: s012#t2 [2023-05-23] "debate team and taking advanced placement courses in economics"; s012#t6 "old high school friends" — both assembled
Reader: "ANSWER: I don't have enough information in our past conversations to answer this. / EVIDENCE: none"
Failing step: gold turns were in the turn pack; reader still abstained and cited nothing.
Evidence: context turns s012#t2 / s012#t6 as above; reader_raw identical abstention + "EVIDENCE: none".
Open-code: Over-abstention with preference evidence explicitly present at turn level (same output text as A02/A72, different context).
Code-hint: ABSTAIN-despite-gold
Judge: no (batched). Confidence: SURE
```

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

```
qid: ba61f0b9 · arm: A01 · set: hard30 · auto: evidence_present_wrong · A72-stable: no (hard30_twin_answer_diff)
Gold span: s013 [2023-01-18] half=5; s041 [2023-07-20] "6 women out of 10 people" — both in full history; gold=6
Reader: "ANSWER: 5 EVIDENCE: s014"
Failing step: cited an unrelated session and returned the stale count 5, skipping the July update to 6.
Evidence: s041 has "6 women out of 10 people"; cited s014 is West Elm / "high-waisted Levi's jeans" with no Rachel/team content.
Open-code: Wrong evidence id plus stale KU value — update was available in-history at s041 but never used.
Code-hint: KU-stale-wrong-cite
Judge: no (batched). Confidence: SURE
```

```
qid: ba61f0b9 · arm: A72 · set: val40 · auto: evidence_present_wrong · A72-stable: yes
Gold span: s013 [2023-01-18] "half of them are women"; s041 [2023-07-20] "6 women out of 10 people" — same context_hash as hard30 A72; gold=6
Reader: "ANSWER: 5 women EVIDENCE: s013"
Failing step: anchored on the January session (half of 10 → 5) and ignored the later update in s041.
Evidence: reader EVIDENCE "s013"; s013 "half of them are women"; s041 "with 6 women out of 10 people" also in assembled context.
Open-code: Clean KU-stale pattern (same context as hard30 A72 twin, different EVIDENCE line: s013 here vs s041 there; answer still 5).
Code-hint: KU-stale-over-update
Judge: no (batched). Confidence: SURE
```
