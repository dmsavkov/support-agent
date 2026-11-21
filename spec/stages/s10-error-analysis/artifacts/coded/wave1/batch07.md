# wave1 batch07 — open codes
# coder: bc-ef71fd54-8bbb-5588-9294-9f959ebbf916
# cards: 2 (pool120 EPW)

```
qid: gpt4_fa19884c · arm: A72 · set: pool120 · auto: evidence_present_wrong · A72-stable: yes
Gold span: s017 [2023-03-25 (Sat)] "By the way, I started playing along to my favorite songs on my old keyboard today, and it was a lot of fun!";
 s040 [2023-03-31 (Fri)] "I recently discovered a bluegrass band that features a banjo player and started enjoying their music today."
Reader: "ANSWER: 10 days
EVIDENCE: s040, s040"
Failing step: both event dates are in context (keyboard start Mar 25; bluegrass discovery Mar 31 → 6 days, 7 inclusive OK); reader answered 10 and cited only s040 twice, never s017.
Evidence: gold asks 6/7; reader ANSWER/EVIDENCE as above; s017 quote present in assembled context.
Open-code: wrong day-count between two dated events; end session cited twice, start session unused
Code-hint: TEMP-bad-day-count
Judge: correct (no). Confidence: SURE
```

```
qid: gpt4_fa19884d · arm: A72 · set: pool120 · auto: evidence_present_wrong · A72-stable: yes
Gold span: s044 [2023-03-31 (Fri)] "I recently discovered a bluegrass band that features a banjo player and started enjoying their music today."
 (Q-date 2023-04-05 Wed → last Friday = 2023-03-31; s027 is fallback only, has_answer false)
Reader: "ANSWER: Jinsang
EVIDENCE: s020"
Failing step: anchored on s020 [2023-03-19 (Sun)] Jinsang (already a favorite on Tidal), not the Mar-31 discovery of the bluegrass/banjo band in s044.
Evidence: s020 User: "especially Jinsang's album \"Life\""; s044 gold quote above; reader EVIDENCE cites s020 only.
Open-code: temporal mis-anchor — wrong session/date for "last Friday," picked prior artist mention
Code-hint: TEMP-wrong-event-anchor
Judge: correct (no). Confidence: SURE
```
