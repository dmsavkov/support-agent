# Wave-1 primary taxonomy (s10-error-analysis)

**Source:** 73 wave-1 open-code texts in `artifacts/coded/wave1/open-codes-for-taxonomy.md`.  
**Rule:** A6 — 5–10 categories; every coded row has exactly one primary.  
**Seeds used as optional name candidates only:** RET-MISS, RET-PART, AGG, TEMP, STALE, BURIED, OVER-ABS, FALSE-ANS, FORMAT, JUDGE, GOLD.  
**Renames/merges from seeds:** RET-MISS + RET-PART → **ASM** (evidence codes say assembly/turn-pack drop); FALSE-ANS split into **PREF**, **OVER-ANS**, **Q-MISREAD**; BURIED/FORMAT/JUDGE not used as primary (no clean cluster; JUDGE-borderline stays under STALE where flagged).

Counts below are **wave-1 row counts** (arm-level coded failures). Question-level / full-corpus counts come later.

| primary | n | plain name |
|---|---:|---|
| TEMP | 22 | Temporal composition / order / arithmetic |
| AGG | 16 | Incomplete or wrong aggregation |
| ASM | 11 | Context assembly / retrieval miss |
| OVER-ABS | 10 | Over-abstention with gold present |
| STALE | 7 | Stale fact over later update |
| OVER-ANS | 3 | Answered when gold requires abstention |
| PREF | 2 | Preference / personal memory unused |
| Q-MISREAD | 1 | Question intent misread |
| GOLD | 1 | Gold / label error (not reader) |
| **total** | **73** | |

---

## TEMP — Temporal composition / order / arithmetic

**Definition.** Needed dates, relative intervals, or event-order cues are in the assembled context, but the reader fails the temporal step: interval composition (lead-time + offset), subtraction to an event-relative time, day/month arithmetic, or choosing the earlier/later event wrong.

**Inclusion.** Gold temporal spans present (or both endpoints present); failing step is time math or ordering. Includes cases that cite both spans yet still get the interval/order wrong.

**Exclusion.** Not when the needed dated session/turn was never packed (→ ASM). Not when the wrong value is an older *state* superseded by a later update of the same fact (→ STALE). Not when the gold week number itself is wrong (→ GOLD).

**Examples:** `hard30__A72__982b5123` (lead-time only; skipped “two months ago” offset); `hard30__A82__e4e14d04` (cited both join and meetup turns; still no subtract).

---

## AGG — Incomplete or wrong aggregation

**Definition.** Countable items, amounts, or addends are in context, but the reader undercounts, overcounts, counts sessions instead of items, takes a level instead of a delta, or sums only a subset.

**Inclusion.** At least one needed item present; answer is a wrong count/sum/total attributable to incomplete enumeration or wrong combine op. Wrong EVIDENCE ids that skip in-context addends still land here when the failure is “missed items,” not temporal order.

**Exclusion.** Not when the missing items were outside the pack so the reachable set cannot support gold (→ ASM), unless the open code’s primary failing step is undercount of items that *were* present (e.g. zeroed priors). Not pure abstention with items present (→ OVER-ABS).

**Examples:** `hard30__A02__a3838d2b` (2 of 4 priors; Walk and Golf in oracle context unused); `hard30__A02__gpt4_a56e767c` (session-level count 3 vs 4 festivals in one session).

---

## ASM — Context assembly / retrieval miss

**Definition.** Needed gold session(s) or answer-bearing turn(s) never entered the reader’s assembled context (k-cut, turn snip, or rank past pack). The reader then abstains on empty evidence, answers from the incomplete visible set, or invents a gap from one-sided facts.

**Inclusion.** Open code marks GOLD ABSENT / partial pack / turn not packed as the reason the gold answer is unreachable or the abstention is locally forced. Merges seed RET-MISS and RET-PART.

**Exclusion.** Not when all needed gold text is in context and the reader still undercounts (→ AGG), abstains (→ OVER-ABS), or botches time (→ TEMP). Secondary undercount on a truncated pack may co-occur; primary stays ASM when assembly made gold unreachable.

**Examples:** `hard30__A72__gpt4_a56e767c` (multi-festival session rank 9 dropped; answer 2 matches visible pair); `val40__A72__129d1232` (all three charity amounts ranks 7–10; abstain).

---

## OVER-ABS — Over-abstention with gold present

**Definition.** Answer-bearing gold span(s) are in the assembled context, but the reader refuses (`I don't have enough information…` / `EVIDENCE: none`) instead of using them.

**Inclusion.** Explicit abstention (or empty evidence) despite quotable gold in context — including preference cues, counts, occupation lines, or compose-ready factors.

**Exclusion.** Abstention after gold was never packed (→ ASM). Generic non-abstaining preference answer (→ PREF). Forced answer on an ABS item that should abstain (→ OVER-ANS).

**Examples:** `hard30__A02__d6233ab6` (sole oracle session has HS preference facts; still abstains); `hard30__A82__67e0d0f2` (both 8+12 course addends packed; OVER-ABS).

---

## STALE — Stale fact over later update

**Definition.** An older value and a later update of the same slot are both in context (or the update is in context and unused); the reader answers with the superseded value or flattens prior vs current into one state.

**Inclusion.** Knowledge-update / KU patterns: stale count, location, finish status, schedule, or pre-event plan cited instead of the later confirm/update.

**Exclusion.** Relative-time composition between two different events (→ TEMP). Missing update session from pack (→ ASM).

**Examples:** `val40__A72__ba61f0b9` (January half=5 over July “6 women”); `val40__A72__07741c45` (under-bed over later closet shoe-rack).

---

## OVER-ANS — Answered when gold requires abstention

**Definition.** Gold is abstain / “not enough on both sides”; context lacks a required comparand; reader still picks a winner from one-sided evidence.

**Inclusion.** ABS / missing-comparand open codes (`OVERANSWER-missing-comparand`).

**Exclusion.** Abstaining when evidence *is* present (→ OVER-ABS). Ordinary wrong factual answers with full evidence (→ TEMP/AGG/STALE/PREF).

**Examples:** `hard30__A72__gpt4_fe651585_abs` (Alex adoption only; Tom absent; answered Alex); `hard30__A02__gpt4_fe651585_abs` (same on oracle pack).

---

## PREF — Preference / personal memory unused

**Definition.** Question needs a preference or personal-history anchor that is in context; reader gives generic advice or an unpersonalized answer and never uses those facts (but does not abstain).

**Inclusion.** Open codes that name preference miss / ignored personal facts while producing a substantive answer.

**Exclusion.** Abstention despite pref span (→ OVER-ABS). Pref gold never retrieved (→ ASM).

**Examples:** `hard30__A01__d6233ab6` (HS debate/AP facts in history; boilerplate reunion advice, EVIDENCE none); `val40__A72__a89d7624` (cites s034 but drops Brandon Flowers / Killers anchor).

---

## Q-MISREAD — Question intent misread

**Definition.** Gold fact is present and partly acknowledged, but the reader interprets the question’s key word differently from gold (e.g. “stay” as hotel vs island) and refuses or answers the wrong question.

**Inclusion.** Explicit question-misparse open codes where evidence is seen but intent is wrong.

**Exclusion.** Wrong temporal order or wrong count with the question understood (→ TEMP/AGG).

**Examples:** `hard30__A01__eace081b` (“stay on Oahu” present; answered as missing accommodation).

---

## GOLD — Gold / label error

**Definition.** Reader’s answer is consistent with the dates/facts in context; the gold label (or week encoding) is the error. Not a reader failure for method claims.

**Inclusion.** Open codes flagged GOLD / gold-bad-math.

**Exclusion.** Judge-borderline factual ties where the reader still cited the wrong session for a completed-event question (primary STALE unless coder marks GOLD).

**Examples:** `val40__A72__370a8ff4` (reader ~11 elapsed weeks; gold “15” = ISO week-of-year).

---

## Seed → final map (names only)

| seed | fate |
|---|---|
| TEMP | kept as TEMP |
| AGG | kept as AGG |
| STALE | kept as STALE |
| OVER-ABS | kept as OVER-ABS |
| GOLD | kept as GOLD |
| RET-MISS, RET-PART | merged → ASM |
| FALSE-ANS | split → PREF, OVER-ANS, Q-MISREAD |
| BURIED | not a primary; buried-in-history abstains → OVER-ABS |
| FORMAT | unused (no wave-1 cluster) |
| JUDGE | unused as primary (one JUDGE-borderline row kept under STALE) |
