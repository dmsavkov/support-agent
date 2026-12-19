# Human judge flip exercise — label 17 pairs blind, then self-score
**Purpose.** A judge model scored these answers yes/no. You are the human check: label them yourself, blind to which prompt style (direct vs listing) produced each response, then compare. Your agreement rate is the human-validation number the project is missing.

## How to label (the exact judge rules — 2 minutes)

For EACH response (A and B separately) write **yes** or **no**:

- **yes** = the response *contains the correct answer* (gold answer shown). Equivalent wording/units are fine ("27 minutes 45 seconds" = "27:45"). Extra correct detail is fine.
- **no** = wrong value, missing part (subset only), vague non-answer, or an answer when the gold says the information is insufficient.
- **Dates:** off-by-one day is tolerated (yes) *only* when the question is about a date/day-count. Wrong month/year = no.
- **Changed facts:** if the response gives the *updated* value when the history contains an old value too, that's yes — but you only see the final gold here, so: matches gold = yes.
- **Counts/lists:** must match exactly. "2 of the 3 items" with wrong total = no.
- **Abstentions:** gold = insufficient-information phrasing → yes iff the response abstains (doesn't invent an answer).

**Worked example (not scored):** Gold = `3`. Response A: "3 pieces of jewelry" → **yes** (contains it). Response B: "2" → **no**.

**Rules:** label from the response text only (ignore style/length/politeness). If torn, use `notes` to write why, then pick the stricter label (no). Do not look at the sealed key at the bottom until all 17 are done. Timebox: ~1 minute/item.

**How to return:** fill the two blanks per item in your copy, or paste your 34 labels to the assistant as `F01: A=yes B=no` etc. — it will score you against the judge and against the hidden arm assignment.

---

## F01
**Question:** What was my previous personal best time for the charity 5K run?
**Gold answer:** 27 minutes and 45 seconds
- **Response A:** 26 minutes and 30 seconds
- **Response B:** Your previous personal best time for the charity 5K run was 27 minutes and 45 seconds.
- Your labels: A = ______  B = ______   Notes: ______________________
## F02
**Question:** How many pieces of jewelry did I acquire in the last two months?
**Gold answer:** 3
- **Response A:** 3 pieces of jewelry
- **Response B:** 2
- Your labels: A = ______  B = ______   Notes: ______________________
## F03
**Question:** How many projects have I led or am currently leading?
**Gold answer:** 2
- **Response A:** 2
- **Response B:** 1
- Your labels: A = ______  B = ______   Notes: ______________________
## F04
**Question:** Which event happened first, the purchase of the coffee maker or the malfunction of the stand mixer?
**Gold answer:** The malfunction of the stand mixer
- **Response A:** The purchase of the coffee maker happened first.
- **Response B:** The malfunction of the stand mixer happened first.
- Your labels: A = ______  B = ______   Notes: ______________________
## F05
**Question:** What is the order of the three events: 'I signed up for the rewards program at ShopRite', 'I used a Buy One Get One Free coupon on Luvs diapers at Walmart', and 'I redeemed $12 cashback for a $10 Amazon gift card from Ibotta'?
**Gold answer:** First, I used a Buy One Get One Free coupon on Luvs diapers at Walmart. Then, I redeemed $12 cashback for a $10 Amazon gift card from Ibotta. Finally, I signed up for the rewards program at ShopRite.
- **Response A:** 1. I used a Buy One Get One Free coupon on Luvs diapers at Walmart (2023-04-01), 2. I redeemed $12 cashback for a $10 Amazon gift card from Ibotta (2023-04-10), 3. I signed up for the rewards program at ShopRite (2023-04-15)
- **Response B:** I used a Buy One Get One Free coupon on Luvs diapers at Walmart, I signed up for the rewards program at ShopRite, I redeemed $12 cashback for a $10 Amazon gift card from Ibotta
- Your labels: A = ______  B = ______   Notes: ______________________
## F06
**Question:** How many pieces of jewelry did I acquire in the last two months?
**Gold answer:** 3
- **Response A:** 2
- **Response B:** 3
- Your labels: A = ______  B = ______   Notes: ______________________
## F07
**Question:** Where does my sister Emily live?
**Gold answer:** Denver
- **Response A:** San Francisco
- **Response B:** Your sister Emily lives in Denver.
- Your labels: A = ______  B = ______   Notes: ______________________
## F08
**Question:** What is the order of the three events: 'I signed up for the rewards program at ShopRite', 'I used a Buy One Get One Free coupon on Luvs diapers at Walmart', and 'I redeemed $12 cashback for a $10 Amazon gift card from Ibotta'?
**Gold answer:** First, I used a Buy One Get One Free coupon on Luvs diapers at Walmart. Then, I redeemed $12 cashback for a $10 Amazon gift card from Ibotta. Finally, I signed up for the rewards program at ShopRite.
- **Response A:** 1) I used a Buy One Get One Free coupon on Luvs diapers at Walmart (2023-04-01), 2) I redeemed $12 cashback for a $10 Amazon gift card from Ibotta (2023-04-10), 3) I signed up for the rewards program at ShopRite (2023-04-15).
- **Response B:** I used a Buy One Get One Free coupon on Luvs diapers at Walmart, I signed up for the rewards program at ShopRite, I redeemed $12 cashback for a $10 Amazon gift card from Ibotta
- Your labels: A = ______  B = ______   Notes: ______________________
## F09
**Question:** Where does my sister Emily live?
**Gold answer:** Denver
- **Response A:** Your sister Emily lives in Denver.
- **Response B:** San Francisco
- Your labels: A = ______  B = ______   Notes: ______________________
## F10
**Question:** How many months have passed since I participated in two charity events in a row, on consecutive days?
**Gold answer:** 2
- **Response A:** I don't have enough information in our past conversations to answer this.
- **Response B:** 2 months
- Your labels: A = ______  B = ______   Notes: ______________________
## F11
**Question:** How many weeks have I been accepted into the exchange program when I started attending the pre-departure orientation sessions?
**Gold answer:** one week
- **Response A:** 3 weeks
- **Response B:** 1 week
- Your labels: A = ______  B = ______   Notes: ______________________
## F12
**Question:** I was going through our previous chat. Can you remind me of the name of the last venue you recommended in the list of popular venues in Portland for indie music shows?
**Gold answer:** Revolution Hall
- **Response A:** Revolution Hall
- **Response B:** The Liquor Store
- Your labels: A = ______  B = ______   Notes: ______________________
## F13
**Question:** Which event happened first, my attendance at a cultural festival or the start of my Spanish classes?
**Gold answer:** Spanish classes
- **Response A:** The start of your Spanish classes happened first.
- **Response B:** Your attendance at a cultural festival happened first.
- Your labels: A = ______  B = ______   Notes: ______________________
## F14
**Question:** I mentioned visiting a museum two months ago. Did I visit with a friend or not?
**Gold answer:** No, you did not visit with a friend.
- **Response A:** No, you did not visit with a friend. You visited the Natural History Museum with your dad.
- **Response B:** Yes, you visited with a friend who is a chemistry professor.
- Your labels: A = ______  B = ______   Notes: ______________________
## F15
**Question:** I'm getting excited about my visit to the music store this weekend. Any tips on what to look for in a new guitar?
**Gold answer:** The user would prefer responses that highlight the differences between Fender Stratocaster and Gibson Les Paul electric guitars, such as the feel of the neck, weight, and sound profile. They might not prefer general tips on buying an electric guitar or suggestions that do not take into account their current guitar and desired upgrade.
- **Response A:** When looking for a new guitar, consider your playing style and musical preferences, body shape and construction, neck and fingerboard, electronics, tone, playability, weight, and price. It's a good idea to try out different guitars before making a purchase to see which one feels and sounds more like "home" to you.
- **Response B:** When visiting the music store, focus on these key areas: (1) Body and construction—decide between a contoured bolt-on neck guitar like a Stratocaster (lighter, brighter tone) or a set-in neck Les Paul (heavier, warmer, more sustain). (2) Electronics—Strat-style guitars typically have three single-coil pickups with a 5-way switch for versatile, crisp tones; Les Paul-style guitars have two humbuckers with a 3-way switch for thicker, fuller sound ideal for rock and blues. (3) Playability—check the neck profile, scale length (25.5" vs 24.75"), string action, and how comfortable the guitar feels sitting and standing. (4) Weight—Strats are usually 7-8 lbs, Les Pauls 9-10 lbs; consider how that feels over a 45-minute practice session. (5) Test the sound—plug it into an amp similar to yours, try clean and overdriven settings, and listen for buzzing, intonation issues, or uneven pickup balance. (6) Inspect condition—check for finish cracks, fret wear, neck straightness, and smooth tuners. Bring a tuner and a cable, and don't hesitate to play several guitars before deciding.
- Your labels: A = ______  B = ______   Notes: ______________________
## F16
**Question:** How many weeks have I been accepted into the exchange program when I started attending the pre-departure orientation sessions?
**Gold answer:** one week
- **Response A:** 4 weeks
- **Response B:** 1 week
- Your labels: A = ______  B = ______   Notes: ______________________
## F17
**Question:** How much cashback did I earn at SaveMart last Thursday?
**Gold answer:** $0.75
- **Response A:** I don't have enough information in our past conversations to answer this.
- **Response B:** You earned $0.75 in cashback at SaveMart last Thursday.
- Your labels: A = ______  B = ______   Notes: ______________________

---

## Sealed key — open only after labeling all 17

<details>
<summary>Judge labels + hidden arm assignment (click to reveal)</summary>

| Item | A arm | Judge: A | Judge: B | Your agreement |
|---|---|---|---|---|
| F01 | direct | false | true | |
| F02 | listing | true | false | |
| F03 | direct | true | false | |
| F04 | direct | false | true | |
| F05 | listing | true | false | |
| F06 | listing | false | true | |
| F07 | direct | false | true | |
| F08 | listing | true | false | |
| F09 | listing | true | false | |
| F10 | direct | false | true | |
| F11 | direct | false | true | |
| F12 | direct | true | false | |
| F13 | listing | true | false | |
| F14 | listing | true | false | |
| F15 | direct | false | true | |
| F16 | direct | false | true | |
| F17 | direct | false | true | |

</details>

**Scoring yourself:**
1. **Agreement** = matching labels / 34. ≥32/34 ≈ judge is reliable on flips; 28–31 = usable with caveats; <28 = judge flips need re-audit.
2. **Bias check:** split your disagreements by arm (listing vs direct). If you systematically agree with "yes" on listing-style answers you may have style bias — note it; that's exactly what this check measures.
3. **Disagreement review:** for every mismatch, re-read the response: is the judge wrong, are you wrong (missed containment / date tolerance), or is the item genuinely ambiguous? Note the pattern — ambiguous items are the finding, not a failure.
4. Record result in `paper/data/judge-flip-sheet.csv` columns `A_correct_yes_no`/`B_correct_yes_no` (your labels) — that closes the human spot-check gap noted in `audit/registry.md` (M5).
