# s11-m-eval wave1-batch03 open-codes (blind)

## 1. m_union61__A72__gpt4_fe651585_abs
qid: gpt4_fe651585_abs · arm: A72 · set: m_union61 · auto: abstention_error
Gold span: Abstain — Alex’s Jan adoption is known, but nothing establishes when (or whether) Tom became a parent. («GOLD» cousin Alex adopted in January; Tom-parent evidence not in context.)
Reader: ANSWER: Alex / EVIDENCE: s087
Failing step: Reader — answered a comparative parent-timing question that requires abstention.
Evidence:
- reader_raw: `ANSWER: Alex`
- context_text (s087): `my cousin Alex just adopted a baby girl from China in January`
- context_text has no Tom-as-parent fact (only unrelated dialog names “Lori and Tom”).
Open-code: ABS item: gold is insufficient-info. Context supports Alex’s adoption date only; no Tom parent event. Reader still commits to “Alex” (first) instead of abstaining → false answer / failed abstention.
Code-hint: FALSE-ANS
Judge: Primary FALSE-ANS (under-abstention on ABS). Not RET-MISS for Alex span (present). Confidence: SURE

## 2. m_union61__A82__06878be2
qid: 06878be2 · arm: A82 · set: m_union61 · auto: abstention_error
Gold span: Prefer Sony-compatible / high-quality photography accessories (session s410; GOLD_ABSENT / in_context false).
Reader: `ANSWER: I don't have enough information in our past conversations to answer this.` / `EVIDENCE: none`
Failing step: Retrieval — Sony A7R IV / Sony-lens preference session never entered context.
Evidence:
- reader_raw abstention as above.
- context_text only generic photography chatter, e.g. `recommendations for photography gear or accessories that I should bring with me on my trip?` and `dedicated shelf in my closet for all my cameras, lenses, and accessories` — no Sony brand preference.
Open-code: Preference gold requires Sony-compatible gear; that session is absent (recall_at_k 0). Abstention is correct given packed context; failure is miss on the preference evidence.
Code-hint: RET-MISS
Judge: RET-MISS (PREF secondary). Confidence: SURE

## 3. m_union61__A82__07741c45
qid: 07741c45 · arm: A82 · set: m_union61 · auto: evidence_present_wrong
Gold span: Current location = shoe rack in closet (later KU update). Prior: under bed.
Reader: `ANSWER: under my bed` / `EVIDENCE: s286#t2`
Failing step: Reader — used superseded location; ignored later update.
Evidence:
- context_text s286#t2: `I've been keeping them under my bed for storage`
- context_text s448#t0: `looking forward to get rid of some of my old sneakers in a shoe rack in it`
- context_text s448#t10: `storing my old sneakers in a shoe rack`
Open-code: Both old and new locations are in context. Reader cites the older under-bed turn and misses the later closet shoe-rack update (knowledge-update / stale read).
Code-hint: STALE
Judge: STALE (KU). Confidence: SURE

## 4. m_union61__A82__0a995998
qid: 0a995998 · arm: A82 · set: m_union61 · auto: assembly_drop
Gold span: 3 clothing pickup/return items; one gold session (return boots) out of context; two pickup mentions in context.
Reader: `ANSWER: 1` / `EVIDENCE: s287#t4`
Failing step: Assembly/aggregation — counted only one of the in-context pickup items (and missing third evidence).
Evidence:
- context_text s287#t4: `I just exchanged a pair of boots I got from Zara on 2/5, and I still need to pick up the new pair`
- context_text s392#t0: `I still need to pick up my dry cleaning for the navy blue blazer`
- reader_raw: `ANSWER: 1`
Open-code: Multi-session count. Context already has ≥2 clothing pickups (boots + dry cleaning); reader returns 1 from a single span. Third gold return-item session absent (RET-PART), but the visible undercount is assembly/aggregation failure.
Code-hint: ASM
Judge: ASM primary; RET-PART secondary. Confidence: SURE

## 5. m_union61__A82__129d1232
qid: 129d1232 · arm: A82 · set: m_union61 · auto: retrieval_partial
Gold span: $5,000 + $600 + $250 = $5,850; $600 yoga session absent from context.
Reader: `ANSWER: $55,750` / `EVIDENCE: s149#t0, s253#t1, s478#t2`
Failing step: Aggregation — treated gala’s $50,000 (attended, not personally raised) as user-raised; also missing $600 evidence.
Evidence:
- context_text s253: `my team managed to raise $5,000`
- context_text s478: `managed to raise $250 through sponsors`
- context_text s149: `charity gala on April 22nd that raised $50,000 for the local children's hospital` (event total, not “I raised”)
- `$600` not in context_text
- reader_raw: `$55,750` ≈ 50000+5000+250
Open-code: Partial gold present ($5k+$250). Reader sums in the $50k gala haul they only attended, producing ~$55.7k, and never sees the missing $600 yoga raise. Dominant error is bad aggregation / event-vs-personal misread; retrieval also incomplete.
Code-hint: AGG
Judge: AGG primary; RET-PART + Q-MISREAD secondary. Confidence: SURE

## 6. m_union61__A82__2788b940
qid: 2788b940 · arm: A82 · set: m_union61 · auto: abstention_error
Gold span: Typical week = 5 classes (yoga Sun, Zumba Tue/Thu, BodyPump Mon, etc.); only BodyPump span in context (1/4; recall 0.25).
Reader: abstention / `EVIDENCE: none`
Failing step: Retrieval — most class-schedule sessions never retrieved into context.
Evidence:
- context_text s067#t0: `BodyPump on Mondays at 6:30 PM`
- no Zumba / Sunday yoga schedule lines in context_text
- reader_raw abstention
Open-code: Cannot reconstruct “5 classes/week” from one BodyPump mention. Abstention matches thin context; root failure is partial/missed retrieval of the schedule bundle.
Code-hint: RET-PART
Judge: RET-PART (toward RET-MISS). Confidence: SURE

## 7. m_union61__A82__32260d93
qid: 32260d93 · arm: A82 · set: m_union61 · auto: abstention_error
Gold span: Prefer Netflix stand-up with strong storytelling (e.g. Mulaney); GOLD_ABSENT.
Reader: abstention / `EVIDENCE: none`
Failing step: Retrieval — comedy-preference session not in context.
Evidence:
- reader_raw abstention
- context_text has generic watch talk (`Parks and Recreation`, `Game of Thrones`, family animated movies) but no stand-up / Netflix storytelling preference.
Open-code: Preference gold absent from packed context (recall 0). Abstention is appropriate locally; failure is RET-MISS on the preference session.
Code-hint: RET-MISS
Judge: RET-MISS (PREF). Confidence: SURE

## 8. m_union61__A82__370a8ff4
qid: 370a8ff4 · arm: A82 · set: m_union61 · auto: evidence_present_wrong
Gold span: Gold label `15` weeks between flu recovery and 10th outdoor jog; both dated turns are in context.
Reader: `ANSWER: 12 weeks` / `EVIDENCE: s150#t0, s375#t0`
Failing step: Gold/label — date math from in-context stamps does not support 15.
Evidence:
- context_text s150#t0 dated `2023-01-19`: `I finally recovered from the flu today`
- context_text s375#t0 dated `2023-04-10`: `I went on my 10th jog outdoors today`
- reader_raw: `12 weeks`
- Elapsed Jan 19 → Apr 10 2023 = 81 days ≈ 11.6 weeks → ~12, not 15.
Open-code: Evidence present and reader’s ~12-week delta matches the session dates. Gold `15` is inconsistent with those dates → gold/label problem rather than reader TEMP slip.
Code-hint: GOLD
Judge: GOLD (TEMP only if gold trusted; dates contradict). Confidence: SURE

## 9. m_union61__A82__3a704032
qid: 3a704032 · arm: A82 · set: m_union61 · auto: abstention_error
Gold span: 3 plants acquired in last month; only snake-plant acquisition clearly in context; nursery peace-lily+succulent span absent.
Reader: abstention / `EVIDENCE: none`
Failing step: Retrieval/assembly — incomplete plant-acquisition evidence in context; reader abstains.
Evidence:
- context_text s221#t4: `my snake plant, which I got from my sister last month`
- `peace lily` / `succulent` / `two weeks ago` not in context_text
- reader_raw abstention
Open-code: One acquisition fact present; other gold plant buys missing. Exact gold count 3 unavailable → RET-PART drives abstention (auto abstention_error / mild OVER-ABS vs partial evidence).
Code-hint: RET-PART
Judge: RET-PART primary; OVER-ABS secondary. Confidence: LIKELY

## 10. m_union61__A82__4c36ccef
qid: 4c36ccef · arm: A82 · set: m_union61 · auto: abstention_error
Gold span: Assistant named `Roscioli` for romantic Rome dinner (metadata in_context/recall 1.0) — but that assistant utterance is not in context_text.
Reader: abstention / `EVIDENCE: none`
Failing step: Context packing — retrieved s093 user asks without the assistant answer turn that contains Roscioli.
Evidence:
- context_text s093#t0: `Can you recommend some authentic Italian restaurants in Rome?`
- context_text s093#t2: `Which one would you say is the best for a romantic dinner?`
- `Roscioli` does not occur anywhere in context_text
- reader_raw abstention
Open-code: Reader never sees the restaurant name; only the user prompts. Effective evidence miss despite session id retrieval → abstention. Failure is missing assistant gold turn in packed context.
Code-hint: RET-MISS
Judge: RET-MISS (context-omit of assistant span; ASM-ish). Confidence: SURE

## 11. m_union61__A82__5d3d2817
qid: 5d3d2817 · arm: A82 · set: m_union61 · auto: abstention_error
Gold span: `Marketing specialist at a small startup` (s054; GOLD_ABSENT).
Reader: abstention / `EVIDENCE: none`
Failing step: Retrieval — occupation session not in context.
Evidence:
- reader_raw abstention
- context_text has no “marketing specialist” / startup prior-role line (only unrelated “previous” mentions: lap time, purchase, name change, trips).
Open-code: Gold occupation fact absent (recall 0). Abstention fits packed context; root cause RET-MISS.
Code-hint: RET-MISS
Judge: RET-MISS. Confidence: SURE

## 12. m_union61__A82__67e0d0f2
qid: 67e0d0f2 · arm: A82 · set: m_union61 · auto: abstention_error
Gold span: 12 Coursera + 8 edX = 20; Coursera “12” in context; explicit “8 edX” count not in packed text.
Reader: abstention / `EVIDENCE: none`
Failing step: Retrieval/packing — edX count span missing; reader abstains instead of summing.
Evidence:
- context_text s182#t8: `Since I've already completed 12 courses on Coursera`
- context_text s095#t0: `solid foundation in data analysis through online courses on edX` (no “8”)
- `8 edX` absent from context_text
- reader_raw abstention
Open-code: Partial course totals only (12 visible, edX uncounted). Cannot reach gold 20 from context_text → RET-PART; abstention follows (OVER-ABS vs gold_status PRESENT).
Code-hint: RET-PART
Judge: RET-PART primary; OVER-ABS secondary. Confidence: SURE
