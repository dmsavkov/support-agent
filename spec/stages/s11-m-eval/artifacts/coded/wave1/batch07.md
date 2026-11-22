# s11 wave1 batch07 open-codes (blind)

## 87f22b4a · A48 · m_union61 · auto=abstention_error · gold_status=GOLD_PRESENT · judge=False

**Gold span:** s188: "I've sold a total of 40 dozen eggs so far." + s030: "selling the eggs to my neighbor for $3 a dozen." → 40×$3=$120.

**Reader:** `ANSWER: I don't have enough information in our past conversations to answer this.` / `EVIDENCE: none`

**Failing step:** READ/ASM (not RET — `recall_at_k=1.0`, both gold spans `in_context=True`)

**Evidence quotes:**
- context: "I've sold a total of 40 dozen eggs so far."
- context: "selling the eggs to my neighbor for $3 a dozen."
- reader_raw: "I don't have enough information… EVIDENCE: none"

**Open-code:** Both multiplicative facts are in the reader context (s188 + s030 remapped). Model abstains with no evidence instead of aggregating. Classic over-abstention on an answerable MS aggregate.

**Code-hint:** `OVER-ABS` (+`AGG`)

**Judge:** False is correct (abstention ≠ $120).

**Confidence:** SURE

---

## gpt4_65aabe59 · A48 · m_union61 · auto=evidence_present_wrong · gold_status=GOLD_PRESENT · judge=False

**Gold span:** s228: "since I set up my smart thermostat a month ago…" vs s334: mesh upgraded "3 weeks ago" / "new mesh network system" → thermostat earlier → Smart thermostat.

**Reader:** `ANSWER: mesh network system` / `EVIDENCE: s334`

**Failing step:** TEMP (cited mesh session; ignored older "month ago" thermostat)

**Evidence quotes:**
- context: "since I set up my smart thermostat a month ago"
- context: "upgraded my home Wi-Fi router 3 weeks ago"
- context: "upgraded my home Wi-Fi router to a new mesh network system"
- reader_raw: "ANSWER: mesh network system"

**Open-code:** Temporal comparison fails: mesh is more recent (3 weeks) so thermostat (month ago) was first. Model answers the more salient recent device instead of ordering by time.

**Code-hint:** `TEMP`

**Judge:** False correct.

**Confidence:** SURE

---

## 87f22b4a · A62 · m_union61 · auto=evidence_present_wrong · gold_status=GOLD_PRESENT · judge=False

**Gold span:** same as A48 — 40 dozen (s188) + $3/dozen (s030) → $120.

**Reader:** `ANSWER: You have sold 40 dozen eggs this month, but I don't have enough information to determine the total amount made.` / `EVIDENCE: s188`

**Failing step:** ASM/AGG (retrieved quantity; missed price fact also in context)

**Evidence quotes:**
- context: "I've sold a total of 40 dozen eggs so far."
- context: "selling the eggs to my neighbor for $3 a dozen."
- reader_raw: "sold 40 dozen eggs… don't have enough information to determine the total"

**Open-code:** Partial assembly: uses s188 count but not s030 unit price though both gold spans are present (`recall_at_k=1.0`). Fails the multiply step / claims insufficiency.

**Code-hint:** `AGG` (+`RET-PART` of price)

**Judge:** False correct.

**Confidence:** SURE

---

## eace081b · A62 · m_union61 · auto=abstention_error · gold_status=GOLD_PRESENT · judge=False

**Gold span:** s343: "I'm actually planning to stay on Oahu, so the Hanauma Bay Nature Preserve and Shark's Cove sound perfect for me." (Kauai hiking in s017 is distractor, `has_answer=False`)

**Reader:** abstains / `EVIDENCE: none`

**Failing step:** READ (OVER-ABS; KU answer present at remapped s343 in reader_context_ids)

**Evidence quotes:**
- context: "I'm actually planning to stay on Oahu, so the Hanauma Bay Nature Preserve and Shark's Cove sound perfect for me."
- context: "planning a birthday trip to Hawaii… hiking trails on Kauai?"
- reader_raw: "I don't have enough information… EVIDENCE: none"

**Open-code:** Stay location is explicit (Oahu). Model abstains despite gold in context; may have been distracted by Kauai hiking talk but did not even answer Kauai.

**Code-hint:** `OVER-ABS`

**Judge:** False correct.

**Confidence:** SURE

---

## 0100672e · A63 · m_union61 · auto=abstention_error · gold_status=GOLD_PRESENT · judge=False

**Gold span:** s158: "I once spent $60 on some coffee mugs for my coworkers" + s000: "purchased 5 coffee mugs… one for each of them" → $60/5=$12.

**Reader:** reasoning notes `$60 on coffee mugs… (s158)` then abstains; evidence s158 only.

**Failing step:** ASM/AGG → OVER-ABS (has total; needs count from second span)

**Evidence quotes:**
- context: "I once spent $60 on some coffee mugs for my coworkers"
- context: "I purchased 5 coffee mugs with funny quotes… one for each of them"
- reader_raw: "REASONING: - $60 on coffee mugs… ANSWER: I don't have enough information…"

**Open-code:** Sees $60 but abstains instead of dividing by 5 mugs also in context. Over-abstention on a two-hop aggregate.

**Code-hint:** `OVER-ABS` (+`AGG`)

**Judge:** False correct.

**Confidence:** SURE

---

## 10e09553 · A63 · m_union61 · auto=evidence_present_wrong · gold_status=GOLD_PRESENT · judge=False

**Gold span:** s022: "I caught 7 largemouth bass on my trip to Lake Michigan with Alex on 7/10" (earlier than 7/22 trip which caught 9).

**Reader:** `REASONING: - 7 largemouth bass (session s022…)` then `ANSWER: 1` / `EVIDENCE: s022`

**Failing step:** FORMAT/emit (reasoning has gold; final answer channel wrong)

**Evidence quotes:**
- context: "I caught 7 largemouth bass on my trip to Lake Michigan with Alex on 7/10"
- context: "with Alex on 7/22 - we caught 9 largemouth bass that day"
- reader_raw: "REASONING: - 7 largemouth bass… ANSWER: 1"

**Open-code:** Correct fact extracted in reasoning for the earlier (7/10) trip, but final answer is `1` — emit/format failure, not missing retrieval. Not the 9 from 7/22 either.

**Code-hint:** `FORMAT` (+`FALSE-ANS`)

**Judge:** False correct.

**Confidence:** LIKELY

---

## 2311e44b_abs · A63 · m_union61 · auto=abstention_error · gold_status=GOLD_PRESENT · judge=False

**Gold span:** Gold is abstain: pages-left for Sapiens never stated. Context only has pace "reading \"Sapiens\" at a pace of 10-20 pages a week" and Nightingale page count — not pages remaining.

**Reader:** `ANSWER: 1` / `EVIDENCE: s426`

**Failing step:** ABSTAIN gate (should refuse; invents number)

**Evidence quotes:**
- context: "I've been reading \"Sapiens\" at a pace of 10-20 pages a week."
- context: "finish it - it's a long one with 440 pages!" (Nightingale, not pages-left for Sapiens)
- gold: "The information provided is not enough…"
- reader_raw: "ANSWER: 1"

**Open-code:** Abstention-gold item; model fabricates `1` from reading-goal clutter. False answer where correct behavior is insufficient-info.

**Code-hint:** `FALSE-ANS` (failed abstention)

**Judge:** False correct.

**Confidence:** SURE

---

## 26bdc477 · A63 · m_union61 · auto=evidence_present_wrong · gold_status=GOLD_PRESENT · judge=False

**Gold span:** s478: "I've had my Canon EOS 80D with me on five trips now"

**Reader:** lists Zion + NYC + California + Japan → `ANSWER: 4` (misses explicit five; mixes other trip mentions / planned Zion)

**Failing step:** ASM (ignored explicit count; rebuilt wrong inventory)

**Evidence quotes:**
- context: "I've had my Canon EOS 80D with me on five trips now, and it's been a beast!"
- context: "taken my camera on quite a few adventures, including three trips to Yellowstone, Yosemite, and the Grand Canyon"
- reader_raw: "trip to Zion… New York City… California… Japan… ANSWER: 4"

**Open-code:** Explicit gold count "five trips" present; model reassembles a 4-trip list from other travel mentions (including a planned Zion trip), yielding 4.

**Code-hint:** `ASM` (+`FALSE-ANS`)

**Judge:** False correct.

**Confidence:** SURE

---

## 3d86fd0a · A63 · m_union61 · auto=evidence_present_wrong · gold_status=GOLD_PRESENT · judge=False

**Gold span:** s121: "For Sophia, it was a coffee shop in the city."

**Reader:** `REASONING: - Sophia (session s121…)` / `ANSWER: 1`

**Failing step:** FORMAT/emit (right session; wrong answer type)

**Evidence quotes:**
- context: "For Sophia, it was a coffee shop in the city."
- reader_raw: "REASONING: - Sophia (session s121…)\nANSWER: 1"

**Open-code:** Location answer is verbatim in cited session; model emits numeric `1` instead of the place string — format/emit failure.

**Code-hint:** `FORMAT` (+`FALSE-ANS`)

**Judge:** False correct.

**Confidence:** SURE

---

## 59524333 · A63 · m_union61 · auto=evidence_present_wrong · gold_status=GOLD_PRESENT · judge=False

**Gold span:** s460 (newer): "gym, which is usually at 6:00 pm." vs s078 (older): "gym sessions… at 7:00 pm on Mondays, Wednesdays, and Fridays"

**Reader:** answers the stale 7:00 pm schedule (cites both s460 and s078)

**Failing step:** KU/STALE (saw update; preferred old habit time)

**Evidence quotes:**
- context: "head to the gym, which is usually at 6:00 pm."
- context: "gym sessions, which I usually go to at 7:00 pm on Mondays, Wednesdays, and Fridays"
- reader_raw: "ANSWER: 7:00 pm on Mondays, Wednesdays, and Fridays"

**Open-code:** Knowledge-update item; later 6:00 pm supersedes earlier 7:00 pm. Model returns the outdated schedule.

**Code-hint:** `STALE`

**Judge:** False correct.

**Confidence:** SURE

---

## 71315a70 · A63 · m_union61 · auto=abstention_error · gold_status=GOLD_PRESENT · judge=False

**Gold span:** s384: "I've already put in 10-12 hours" on abstract ocean sculpture (updates earlier 5-6 hours).

**Reader:** reasoning lists `10-12 hours (s384)` and `5-6 hours (s012)` then abstains.

**Failing step:** READ/OVER-ABS (KU answer already in reasoning)

**Evidence quotes:**
- context: "abstract ocean sculpture lately - I've already put in 10-12 hours"
- context: "spent around 5-6 hours on it so far"
- reader_raw: "REASONING: - 10-12 hours (session s384)… ANSWER: I don't have enough information…"

**Open-code:** Latest total is explicit and even appears in reasoning; model still abstains. Over-abstention / failed KU resolve (should take 10-12 over 5-6).

**Code-hint:** `OVER-ABS` (+`STALE` unresolved)

**Judge:** False correct.

**Confidence:** SURE

---

## ba61f0b9 · A63 · m_union61 · auto=evidence_present_wrong · gold_status=GOLD_PRESENT · judge=False

**Gold span:** s443 (new): "Rachel's team… with 6 women out of 10 people." vs older s282: "team of 10… half of them are women" / later "5 women on Rachel's team".

**Reader:** cites s443 but `ANSWER: 5`

**Failing step:** STALE/ASM (cited updated session; emitted outdated half=5)

**Evidence quotes:**
- context: "my former manager Rachel's team… with 6 women out of 10 people."
- context: "leading a team of 10 people… half of them are women"
- context: "the 5 women on Rachel's team of 10 people"
- reader_raw: "EVIDENCE: s443" + "ANSWER: 5"

**Open-code:** Updated count is 6 in the cited session; answer 5 matches the older half-of-10 thread. Stale value wins despite citing the refresh.

**Code-hint:** `STALE` (+`FALSE-ANS`)

**Judge:** False correct.

**Confidence:** LIKELY
