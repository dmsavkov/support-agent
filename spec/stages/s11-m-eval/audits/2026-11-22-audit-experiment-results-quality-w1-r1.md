sha256: dea1f67c8aa9cc45b790ead34713e73070889b4294de6a594292bcfc4f81d31f

# audit-experiment-results quality — s11-m-eval — 2026-11-22

Snapshot: commit `7eea941781e9dee14435450b6232d60ce376c918`; wave1 `spec/stages/s11-m-eval/artifacts/coded/wave1/` (85 cards, 8 batches); `status.json` sha256 prefix `af072cd2e5756dcd`.
Purpose: A9 quality — are wave1 open-codes trustworthy enough to map to categories / continue?
Decision it feeds: may we keep these codes or must we re-code?
Pass rule (brief Expected values / orchestration quality lens): ≤ 2 unsupported of 10; every counted label needs a quote from real `context_text` or `reader_raw`.

## Verdict

**TRUSTWORTHY WITH CAVEATS** — wave1 open-codes may be kept and mapped; **0/10 unsupported** (pass ≤2). No invented sessions or fabricated quotes in the sample. Blocking: none.

n_sampled: **10**. n_unsupported: **0**. n_cards_coded: 85 (sum of `primary_counts` = 85). Coders flagged `quote_ok: true` on all 85 JSON rows; this audit independently verified the 10-row sample against card bytes.

## Sample

Rule: first 2 cards from batches 01, 03, 05, 06, 08 (batch05 has only 3; both first two used).

| # | Batch | card_id | primary_guess | Result |
|---|---|---|---|---|
| 1 | 01 | `m_union61__A72__06878be2` | RET-MISS | SUPPORTED |
| 2 | 01 | `m_union61__A72__0a995998` | AGG | SUPPORTED |
| 3 | 03 | `m_union61__A72__gpt4_fe651585_abs` | FALSE-ANS | SUPPORTED |
| 4 | 03 | `m_union61__A82__06878be2` | RET-MISS | SUPPORTED |
| 5 | 05 | `m_union61__A82__gpt4_9a159967` | AGG | SUPPORTED |
| 6 | 05 | `m_union61__A82__gpt4_a56e767c` | RET-PART | SUPPORTED |
| 7 | 06 | `m_union61__A05__59524333` | TEMP | SUPPORTED (NOTE: STALE boundary) |
| 8 | 06 | `m_union61__A30__10e09553` | OVER-ABS | SUPPORTED |
| 9 | 08 | `m_union61__A63__c8090214_abs` | FALSE-ANS | SUPPORTED |
| 10 | 08 | `m_union61__A63__edced276_abs` | FALSE-ANS | SUPPORTED |

### Per-row checks

1. **`A72__06878be2` — RET-MISS.** Gold Sony A7R IV / Sony-lens preference session `s410` is `in_context=false`, `gold_status=GOLD_ABSENT`, `recall_at_k=0.0`. Reader answers a Nikon accessory list; quoted Nikon/Sigma/DJI distractors appear in `context_text`. Auto class was `assembly_drop`; coder correctly primary’d retrieval miss. Failing step matches.

2. **`A72__0a995998` — AGG.** Gold `3`, all three gold spans in context (`recall_at_k=1.0`). Reader `ANSWER: 1 item` with cited Zara/dry-cleaning quotes present. Undercount of present items → AGG. Supported.

3. **`A72__gpt4_fe651585_abs` — FALSE-ANS.** ABS gold: insufficient info (Alex adoption present; Tom parenthood absent). Reader `ANSWER: Alex`; Alex quote in context. Under-abstention → FALSE-ANS. Supported.

4. **`A82__06878be2` — RET-MISS.** Same PREF gold as (1); A82 pack also misses Sony session (`GOLD_ABSENT`). Reader abstains — correct given packed context; root is retrieval. Supported. (Auto `abstention_error` rightly overridden.)

5. **`A82__gpt4_9a159967` — AGG.** Gold `United Airlines`; reader `Southwest Airlines`; recall 1.0. United “two flights each way” and Southwest March hop both in context. Count/compare failure, not retrieval. One Southwest quote in the prose used “a” vs context “that” — sibling substring still matches verbatim. Supported.

6. **`A82__gpt4_a56e767c` — RET-PART.** Gold four festivals; recall ≈0.33; only AFI Fest in context; Portland/Austin/Seattle phrases absent from `context_text`; reader `ANSWER: 1`. Auto `assembly_drop` overridden to RET-PART. Supported — good discrimination vs AGG/ASM.

7. **`A05__59524333` — TEMP.** Both 7:00 pm (s078, Feb) and 6:00 pm (s460, May) in context; reader answers 7:00 pm vs gold 6:00 pm. Failure is quote-backed. s10 STALE definition (same fact, later update) fits better than TEMP; code_hint already says `TEMP|STALE`. Count as supported with a taxonomy NOTE, not unsupported.

8. **`A30__10e09553` — OVER-ABS.** Gold `7`; both 7/10 (7 bass) and 7/22 (9 bass) quotes in context; reader abstains. Over-abstention with evidence present. Supported.

9. **`A63__c8090214_abs` — FALSE-ANS.** ABS gold (no iPad purchase); Holiday Market + iPhone 13 Pro quotes in context; reader `ANSWER: 0`. False concrete answer under required abstention. Supported.

10. **`A63__edced276_abs` — FALSE-ANS.** ABS gold (no Seattle trip days); Hawaii island-hopping in context; reader invents “Seattle trip (session s445)” and `ANSWER: 2`. s445 is destination brainstorming, not a completed Seattle trip. Supported. Coder’s soft GOLD note on Hawaii “10 days” wording is appropriately flagged, not counted as primary.

## primary_counts skim

```
RET-MISS 17, RET-PART 13, TEMP 11, OVER-ABS 10, FALSE-ANS 9, ASM 9,
AGG 6, STALE 6, GOLD 2, FORMAT 2  (sum 85 = n_cards_coded)
```

**What we know:** counts reconcile; 0 `quote_ok: false`; confidence 75 SURE / 10 LIKELY; 0 UNRESOLVED (under the ≤10% expected-value stop). Seed-style primaries (`RET-MISS`/`RET-PART`/`FALSE-ANS`) are used rather than the frozen s10 merges (`ASM` / `OVER-ANS`/`PREF`/`Q-MISREAD`) — expected for an open-coding wave before taxonomy mapping.

**Oddities (not blocking):**
- Batch 07 concentrates OVER-ABS (4/12); batch 08 concentrates FALSE-ANS (4) + STALE (3) — consistent with light ABS/`_abs` and KU cards, not empty coding.
- TEMP (11) > STALE (6): sample row 7 shows at least one KU that may flip to STALE at taxonomy time.
- Coders often correctly override misleading `auto_failure_class` (assembly_drop → RET-MISS/RET-PART; abstention_error → RET-MISS when gold absent). That is a positive quality signal for mapping.

## Issues

### BLOCKING
None.

### MAJOR
None.

### NOTE

#### #1 Form drift across batches — NOTE
**What's wrong.** Batch markdown schemas differ: batch01/03 use backtick evidence bullets; batch05/06/08 use bold headers, curly quotes, and `«GOLD»` excerpts. One Southwest quote paraphrased “a” vs “that”.
**Evidence.** Compare `batch01.md` vs `batch05.md` headers; substring check on `m_union61__A82__gpt4_9a159967` context.
**Why it matters.** Slows audit automation; does not invent evidence in this sample.
**Fix direction.** Optional wave2 style note: quote ANSWER/EVIDENCE and context spans byte-verbatim.

#### #2 TEMP vs STALE on same-fact KU — NOTE
**What's wrong.** `m_union61__A05__59524333` primary TEMP while both spans are successive “usually go to the gym” updates → s10 STALE inclusion.
**Evidence.** Card gold `6:00 pm`; reader `7:00 pm`; gold_spans dates 2023-02-11 vs 2023-05-30; s10 `categories.md` STALE vs TEMP exclusion.
**Why it matters.** Taxonomy mapping must re-bin some TEMP→STALE; does not make the open-code unsupported.
**Fix direction.** At taxonomy: apply STALE when same fact + later update; keep TEMP for cross-event order/arithmetic.

#### #3 Seed primaries vs s10 frozen merges — NOTE
**What's wrong.** Wave1 `primary_guess` still uses RET-MISS / RET-PART / FALSE-ANS seeds; s10 frozen taxonomy merged RET-* → ASM and split FALSE-ANS.
**Evidence.** `status.json` primary_counts; `spec/stages/s10-error-analysis/artifacts/taxonomy/categories.md` rename table.
**Why it matters.** Mapping step must translate seeds → frozen labels; do not treat wave1 JSON as final category tallies for A10.
**Fix direction.** Taxonomy pass owns the merge/split; keep wave1 codes as quote-backed open codes.

## What I could not check
- Inter-coder agreement on overlapping qids across arms (same qid, different packs) beyond noticing A72 vs A82 `06878be2` / `0a995998` differ for good pack reasons.
- Full 85-row quote verification (sample only, per quality lens).
- Blindness to `method-cards.md` beyond `status.json` claim (handoff text not re-audited here).

## Ambiguities
- Whether TEMP/STALE rebinning happens in taxonomy or requires any recode: **taxonomy only** under this verdict (labels remain quote-supported).

## Outside the inventory
None material. All 10 card JSON paths under `artifacts/cards/` exist; matching batch md/json present.

## Decision
**Keep wave1 codes.** Proceed to category/taxonomy mapping. Do **not** re-code. Caveats #1–#3 travel with the mapping step; they do not reopen coding.

---
n_sampled: 10  
n_unsupported: 0  
verdict: TRUSTWORTHY WITH CAVEATS
