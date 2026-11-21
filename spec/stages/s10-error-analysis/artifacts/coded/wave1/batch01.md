# wave1 batch01 — open codes
# coder: bc-e4505292-90f6-5bf0-9d73-eb4ee8f047bb
# cards: 12

```
qid: 982b5123 · arm: A72 · set: hard30 · auto: evidence_present_wrong · A72-stable: yes
Gold span: s041 [2023-05-21] "…stayed in Haight-Ashbury for my best friend's wedding and had to book three months in advance."; s038 [2023-05-21] "…I've been to SF before, exactly two months ago, for my best friend's wedding…"
Reader: ANSWER: 3 months ago / EVIDENCE: s041
Failing step: used only the "book three months in advance" interval; did not add the "wedding was two months ago" offset also in context → gold is 3+2=5 months.
Evidence: reader `EVIDENCE: s041`; context s038 "exactly two months ago, for my best friend's wedding"; gold "Five months ago".
Open-code: both gold turns are present (recall 1.0); reader treated lead-time as the answer instead of composing the two relative dates.
Code-hint: TEMP-lead-time-only
Judge: no (correct rejection). Confidence: SURE
```

```
qid: 982b5123 · arm: A01 · set: hard30 · auto: evidence_present_wrong · A72-stable: yes
Gold span: s041 [2023-05-21] "…had to book three months in advance."; s038 [2023-05-21] "…exactly two months ago, for my best friend's wedding…" (both in full history)
Reader: ANSWER: 3 months ago / EVIDENCE: s038
Failing step: reported the 3-month booking lead-time; did not compose it with the 2-month-ago wedding fact to get five months.
Evidence: s041 "book three months in advance"; s038 "exactly two months ago, for my best friend's wedding"; reader `ANSWER: 3 months ago`.
Open-code: full history contains both facts; answer matches lead-time alone (oddly cites s038, which only has the 2-month offset).
Code-hint: TEMP-lead-time-only
Judge: no (correct). Confidence: SURE
```

```
qid: 982b5123 · arm: A02 · set: hard30 · auto: evidence_present_wrong · A72-stable: yes
Gold span: s000 [2023-05-27] "…had to book three months in advance."; s001 [2023-05-27] "…exactly two months ago, for my best friend's wedding…"
Reader: ANSWER: 3 months ago / EVIDENCE: s000
Failing step: same as A72 — took booking lead-time from s000; ignored wedding-was-two-months-ago in s001.
Evidence: reader `EVIDENCE: s000`; s001 "exactly two months ago, for my best friend's wedding"; gold "Five months ago".
Open-code: oracle-style 2-session context still has both pieces; failure is temporal composition, not retrieval.
Code-hint: TEMP-lead-time-only
Judge: no (correct). Confidence: SURE
```

```
qid: 982b5123 · arm: A82 · set: hard30 · auto: evidence_present_wrong · A72-stable: yes
Gold span: s041#t0 [2023-05-21] "…book three months in advance."; s038#t0 [2023-05-21] "…exactly two months ago, for my best friend's wedding…"
Reader: ANSWER: 3 months ago / EVIDENCE: s041#t0
Failing step: cited only the advance-booking turn; did not add the two-month-ago wedding turn also assembled.
Evidence: reader `EVIDENCE: s041#t0`; context s038#t0 "exactly two months ago, for my best friend's wedding".
Open-code: turn-level assembly still surfaces both gold turns; same lead-time-only arithmetic error.
Code-hint: TEMP-lead-time-only
Judge: no (correct). Confidence: SURE
```

```
qid: e4e14d04 · arm: A72 · set: hard30 · auto: evidence_present_wrong · A72-stable: yes
Gold span: s042 [2023-05-28] "…joined a Facebook group called \"Book Lovers Unite\" three weeks ago…"; s008 [2023-05-28] "…attended a meetup organized by Book Lovers Unite last week…"
Reader: ANSWER: 3 weeks / EVIDENCE: s042
Failing step: reported membership duration as of now (3 weeks); did not subtract the week before the meetup ("last week") → should be 2 weeks at meetup time.
Evidence: reader `EVIDENCE: s042`; s008 "attended a meetup organized by Book Lovers Unite last week"; gold "Two weeks".
Open-code: both spans in top-5 context; reader never used the meetup-relative date.
Code-hint: TEMP-no-subtract
Judge: no (correct). Confidence: SURE
```

```
qid: e4e14d04 · arm: A01 · set: hard30 · auto: evidence_present_wrong · A72-stable: yes
Gold span: s042 [2023-05-28] "…joined … \"Book Lovers Unite\" three weeks ago…"; s008 [2023-05-28] "…meetup organized by Book Lovers Unite last week…" (both in history)
Reader: ANSWER: three weeks / EVIDENCE: s043
Failing step: answered with join-to-now ("three weeks"); failed to subtract meetup "last week"; EVIDENCE points at unrelated s043 (marathon / running routes), not the book-club turns.
Evidence: s042 "joined … three weeks ago"; s008 "meetup … last week"; reader `EVIDENCE: s043` while s043 is "I just completed my first full marathon…".
Open-code: gold facts present in full history; answer matches unadjusted join duration; evidence id is wrong.
Code-hint: TEMP-no-subtract
Judge: no (correct). Confidence: SURE
```

```
qid: e4e14d04 · arm: A02 · set: hard30 · auto: evidence_present_wrong · A72-stable: yes
Gold span: s000 [2023-05-24] "…joined … \"Book Lovers Unite\" three weeks ago…"; s001 [2023-05-24] "…meetup organized by Book Lovers Unite last week…"
Reader: ANSWER: Three weeks / EVIDENCE: s000
Failing step: used join duration only; ignored meetup-last-week in s001 needed to get two weeks at meetup.
Evidence: reader `EVIDENCE: s000`; s001 "attended a meetup organized by Book Lovers Unite last week"; gold "Two weeks".
Open-code: both oracle sessions present; pure interval-subtraction miss.
Code-hint: TEMP-no-subtract
Judge: no (correct). Confidence: SURE
```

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

```
qid: a3838d2b · arm: A72 · set: hard30 · auto: assembly_drop · A72-stable: yes
Gold span: s004 Run for the Cure Oct 15; priors in context — s019 Dance May 1, s006 Food Sept 25, s042 Walk June; Bike Nov in context (after); golf answer_4ffa04a2_4 GOLD ABSENT at ranked rank 10
Reader: ANSWER: 0 / EVIDENCE: s004
Failing step: treated only the Run session as relevant and answered zero priors; ignored three earlier charity events already in the 5-session context (Dance, Food, Walk). Golf (needed for gold 4) is outside top-5.
Evidence: reader `ANSWER: 0` `EVIDENCE: s004`; context s019 "Dance for a Cause\" event on May 1st"; s006 "Food for Thought\" charity gala on September 25th"; s042 "Walk for Wildlife event in June".
Open-code: assembly misses golf (rank 10) so gold 4 is unreachable from context (max 3); answer 0 is still wrong given three priors present.
Code-hint: AGG-zeroed-priors
Judge: no (correct). Confidence: SURE
```

```
qid: a3838d2b · arm: A01 · set: hard30 · auto: evidence_present_wrong · A72-stable: yes
Gold span: all six answer_4ffa04a2_* sessions in full history — Run Oct 15; before it: Dance May 1, Walk June, Golf July 17, Food Sept 25; Bike Nov after
Reader: ANSWER: 1 / EVIDENCE: s004
Failing step: only cited the Run session; did not enumerate the four earlier charity events present elsewhere in history (answered 1 instead of 4).
Evidence: reader `ANSWER: 1` `EVIDENCE: s004` (Run Oct 15); gold priors e.g. s019 "Dance for a Cause\" event on May 1st"; s006 "Food for Thought\" … September 25th"; s033 "charity golf tournament on July 17th"; s042 "Walk for Wildlife event in June".
Open-code: full-history arm has every gold session; failure is incomplete enumeration under a before-date filter.
Code-hint: AGG-undercount-priors
Judge: no (correct). Confidence: LIKELY — why "1" (vs 0) is underspecified from the short raw; evidence only names the Run turn.
```

```
qid: a3838d2b · arm: A02 · set: hard30 · auto: evidence_present_wrong · A72-stable: yes
Gold span: all six sessions in context — s001 Run Oct 15; before: s005 Dance May 1, s002 Walk June, s003 Golf July 17, s000 Food Sept 25; s004 Bike Nov after
Reader: ANSWER: 2 / EVIDENCE: s000, s001, s005
Failing step: counted only Food + Dance as before-Run; skipped Walk (s002) and Golf (s003) though both are in the oracle context (correctly left Bike out of the count).
Evidence: reader `ANSWER: 2` `EVIDENCE: s000, s001, s005`; uncited s002 "Walk for Wildlife event in June"; s003 "charity golf tournament on July 17th"; gold "4".
Open-code: retrieval complete; undercount of prior events (2/4).
Code-hint: AGG-missed-two-priors
Judge: no (correct). Confidence: SURE
```

```
qid: a3838d2b · arm: A82 · set: hard30 · auto: assembly_drop · A72-stable: yes
Gold span: in context — s004 Run, s019 Dance May 1, s006 Food Sept 25, s033 Golf July 17; GOLD ABSENT — s042 Walk June (rank 5), s012 Bike Nov (rank 6)
Reader: ANSWER: 2 / EVIDENCE: s019#t0, s006#t0
Failing step: assembly dropped Walk (needed prior); of the three before-Run events still in context (Dance, Food, Golf), reader counted only Dance+Food and skipped Golf in s033.
Evidence: reader `ANSWER: 2` `EVIDENCE: s019#t0, s006#t0`; context has s033 "charity golf tournament on July 17th"; Walk s042 `in_context: false` rank 5; gold "4".
Open-code: dual fault — missing Walk caps reachable count at 3; reader still undercounts to 2 by omitting Golf.
Code-hint: ASM-drop-plus-undercount
Judge: no (correct). Confidence: SURE
```
