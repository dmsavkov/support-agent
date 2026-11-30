# Query & Extraction Failure Diagnosis

**Date**: 2026-11-29  
**Scope**: 0-call diagnosis of why queries and extraction do not produce good results. Focused on the quoted D2/E2 close-out point, with related query/write-path evidence.  
**Method**: Repo code inspection + saved artifact analysis. No new LLM calls. No files modified except this report.

## Executive answer

Queries and extraction fail for **different reasons at different layers**. The saved D2/E2 evidence shows the dominant extraction failure is **not** JSON formatting (D2/E2 extract prompts ask for plain-text notes, not JSON), and not mainly output-cap truncation. The main observed failures are:

1. **(c) Empty-by-choice / under-recall extraction** - extractor returns `NONE`/no relevant notes even when relevant evidence exists in the packed context. This is the D2 killer.
2. **(d) Lossy notes** - notes are present but drop key entities, quantities, dates, order, or one side of an update/comparison; compose then cannot answer correctly.
3. **(e) Notes sufficient, reader/compose failed** - evidence is in notes but final answer is wrong/abstains or mis-aggregates. This must be separated from extraction failure.
4. **(a) Output-cap truncation** - real but rare in observed E2 (2/60 rows); one correct despite truncation, one wrong with noisy/capped notes.
5. **(b) Format/parse failure** - rare in D2/E2 note extraction as currently instrumented (`parse_fail=0` in D2 metrics), but a major issue in older write-time extraction paths (A59-pre: 26 parse fails, 17 truncations on 8 qids in real debug8).

Query-side methods (D-REWRITE/TIME/HYDE/DECOMP/MULTI/STEPBACK) have a different problem: they often change retrieval but not end accuracy on S; some have parsing/fallback behavior that makes them no-ops or noisy (D-TIME clamp history, JSON parse fallback to original question).

---

## Evidence sources

- Code: `lme/s13_methods.py`, `lme/write.py`, `lme/query.py`, `lme/retrieve.py`, `lme/pipeline.py`, `lme/prompts.py`, `lme/emb.py`.
- D2 run: `results/lme/S13-D2__deep_gold_a75/20261127_020146/` (`metrics.json`, `predictions.jsonl`, 12 qids).
- E2 run: `results/lme/S13-E2__m_union61_a75/20261127_014051/predictions.jsonl` (60 qids).
- TEMP comparison: `results/lme/S13-TEMP__m_union61_a75/20261127_001710/predictions.jsonl`.
- Stage docs: `spec/stages/s13-reader-robustness/fix_plan.md`, `checks/s5-b4-summary.md`, `checks/s5-b3-summary.md`, `checks/s5-b-extras.json`.
- Prior diagnosis: `analysis/s13_closeout_diagnosis.md`.

## 0-call bucketing artifacts (generated now)

- `analysis/query_extraction_buckets/d2_deep_gold_a75_buckets.csv` - D2 question-level buckets.
- `analysis/query_extraction_buckets/e2_m_union61_a75_buckets.csv` - E2 question-level buckets with E2-vs-TEMP outcome.
- `analysis/query_extraction_buckets/summary.json` - bucket counts.

Summary (refined after manual spot-check):
- **D2 (n=12)**: `c_empty_by_choice=5, d_lossy_notes=5, e_reader_or_compose_failed=1, ok=1`.
- **E2 (n=60)**: `ok_noncap_nonempty=29, noncap_nonempty_incorrect_tie=18, ok=3, d_lossy_notes=3, d_lossy_plus_e=3, e_reader_or_compose_failed=2, a_cap_plus_d_lossy=1, a_cap_nonfatal=1`.
- **E2 vs TEMP losses (n=9)**: `d_lossy_notes=3, d_lossy_plus_e=3, e_reader_or_compose_failed=2, a_cap_plus_d_lossy=1`.
- **E2 noncap/nonempty incorrect total**: 26/60 (9 losses vs TEMP + 18 ties where both wrong) - confirms extraction/compose quality issues beyond cap/empty.

*Caveat*: heuristic from saved prediction fields (notes, finish, tokens, abstention, answer, gold). D2 lacks per-session raw extract text in `calls.jsonl`; the 2 formerly ambiguous D2 rows were reclassified as `d_lossy_notes` after inspecting notes/gold/answer but still need pack-level confirmation. E2 `noncap_nonempty_incorrect_tie` rows need manual cause audit.

---

## 1) D2/E2: what the saved outputs show

### D2 (deep_gold_a75, n=12)
From `metrics.json`: `n_correct=1, n_abstained=5, accuracy=0.0833, real_calls=139, parse_fail=0, truncated_length=0`.

Per prediction fields available: `notes`, `extract_truncated`, `n_extract_calls`, `extract_finish` (list per session extract), `extract_tokens_out` (list), `answer`, `reader_raw`, `judge_label`.

#### Row-level bucketing

| qid | type | correct | abst | extract_trunc | finishes | tokens_out (per session) | notes | Bucket | Notes |
|---|---|---:|---:|---:|---|---|---|---|---|
| 720133ac | multi-session | no | yes | 0 | all stop | [3,3,3,3,3,3,3,3,3,3] | `(no relevant notes were extracted)` | **c** | All 10 session extracts returned tiny stop responses; compose abstained. |
| 07741c45 | knowledge-update | no | no | 0 | all stop | [3,3,3,3,3,3,3,13,3,3] | kept old sneakers under bed | **d** | Lossy/stale: captured old location, missed update; gold “in a shoe rack in my closet”. |
| 06878be2 | single-session-preference | no | no | 0 | all stop | [3,3,3,3,3,3,60,3,3,3] | gear/storage setup | **d** | Notes capture gear/storage but miss Sony-compatible/preference personalization cues. |
| a89d7624 | single-session-preference | no | no | 0 | all stop | [3,3,3,3,3,3,3,162,3,3] | Denver venues/festivals | **d** | Notes capture generic venues but miss prior Brandon Flowers/personalization cue. |
| gpt4_98f46fc6 | temporal-reasoning | no | yes | 0 | all stop | all 3 | NONE | **c** | Empty extraction. |
| 67e0d0f2 | multi-session | yes | no | 0 | all stop | [3,8,3,5,3,3,3,3,3,3] | Coursera 12, edX 8 | **ok** | Correct. |
| 32260d93 | single-session-preference | no | yes | 0 | all stop | all 3 | NONE | **c** | Empty extraction. |
| e4e14d04 | temporal-reasoning | no | yes | 0 | all stop | all 3 | NONE | **c** | Empty extraction. |
| ba61f0b9 | knowledge-update | no | no | 0 | all stop | [9,3,3,3,3,3,14,3,3,3] | 6 women (s443) and 5 women (s282) | **e** | Notes contain both updates with dates; reader picked old value (5) over latest (6). |
| 2788b940 | multi-session | no | no | 0 | all stop | [3,3,3,3,40,3,3,3,3,3] | 4 classes listed | **d** | Lossy: missing 5th class; gold 5. |
| 3a704032 | multi-session | no | no | 0 | all stop | [3,3,3,3,3,3,3,24,3,3] | peace lily and succulent (2) | **d** | Lossy: missing 3rd plant; gold 3. |
| gpt4_21adecb5 | temporal-reasoning | no | yes | 0 | all stop | all 3 | NONE | **c** | Empty extraction. |

#### D2 bucket counts (question-level, refined)
- **(a) Output cap**: 0/12 observed.
- **(b) Format failure**: 0/12 observed as parse failure; extraction format is plain text notes, not JSON.
- **(c) Empty by choice / NONE**: 5/12. All 5 became abstentions.
- **(d) Lossy notes**: 5/12 (07741c45 stale update; 2788b940 missing addend; 3a704032 missing addend; 06878be2 missing personalization cue; a89d7624 missing personalization cue).
- **(e) Notes sufficient, reader/compose failed**: 1/12 clear (ba61f0b9 had both dated updates but reader picked old value).
- **Correct**: 1/12.

**Key D2 fact**: The 5 NONE cases are not truncation or parse errors. Each has 10 extract calls, all `finish=stop`, most `tokens_out=3` - the model actively returned “nothing relevant”/NONE-like minimal output. This points to prompt conservatism, bad per-session relevance judgment, or pack/session alignment/context issues.

### E2 (m_union61_a75, n=60)
E2 summary from saved predictions: 2 cap-flagged rows, 0 empty-NONE rows, 58 ok-no-cap-nonempty.

#### E2 cap/empty flags
| qid | correct | abst | extract_truncated | extract_finish | extract_tokens_out | Bucket | Notes |
|---|---:|---:|---:|---|---:|---|---|
| 06878be2 | no | no | 1 | ['length'] | [1200] | **a+d** | Notes 4000 chars, capped at 1200 tokens, content noisy/irrelevant decoration dump; wrong answer. |
| ce6d2d27 | yes | no | 1 | ['length'] | [1200] | **a (non-fatal)** | Repeated-line loop, but answer correct (`Friday`). Cap happened, outcome survived. |

#### E2 vs TEMP (all common qids, n=60)
Wins 3, losses 9, ties 48. (s5-b-extras reports ALL-gold 2/9, net -7, p=0.065; close.)

| kind | qid | type | et | ef | notes_len | abst_e | abst_t | Bucket | Why |
|---|---|---|---:|---|---:|---:|---:|---|---|
| LOSS | 06878be2 | single-session-preference | 1 | length | 4000 | F | F | **a+d** | Capped/noisy extraction, missed relevant preference/setup. |
| LOSS | 6456829e | multi-session | 0 | stop | 146 | F | F | **d** | Notes kept “5 tomato plants” and “3 plants producing...” but lost cucumber label -> answered 5+0. |
| LOSS | 71315a70 | knowledge-update | 0 | stop | 79 | F | F | **e** | Notes contain 10-12h and 5-6h, but compose summed them to 15-18h; gold latest 10-12h. |
| LOSS | 3a704032 | multi-session | 0 | stop | 53 | F | F | **d** | Only 2 plants in notes, gold 3. |
| LOSS | gpt4_88806d6e | temporal-reasoning | 0 | stop | 70 | F | F | **d** | Both names present but same-date order/first-event cue lost. |
| LOSS | e4e14d04 | temporal-reasoning | 0 | stop | 96 | T | F | **d+e** | Note has “joined... three weeks ago” but missing meetup date; model abstained. |
| LOSS | 10e09553 | knowledge-update | 0 | stop | 54 | T | F | **e** | Note has “7 largemouth bass on 7/10”; E2 abstained despite relevant note. |
| LOSS | 87f22b4a | multi-session | 0 | stop | 71 | T | F | **d+e** | Note has “40 dozen eggs so far” but missing price; E2 abstained, TEMP answered $120. |
| LOSS | 0100672e | multi-session | 0 | stop | 64 | T | F | **d+e** | Note has $60 total but missing quantity; E2 abstained. |
| WIN | ba61f0b9 | knowledge-update | 0 | stop | 145 | F | F | **ok** | Notes kept both dated updates; E2 picked latest correctly. |
| WIN | eace081b | knowledge-update | 0 | stop | 33 | F | T | **ok** | Simple correct extraction. |
| WIN | gpt4_fe651585_abs | temporal-reasoning | 0 | stop | 4 | T | F | **ok/guard** | Correct abstention; TEMP over-answered. |

**E2 takeaways**: main losses are **lossy notes (d)** and **reader/compose failures on imperfect notes (e)**. Cap is rare. No empty-NONE extraction. This is different from D2's main failure mode.

---

## 2) Diagnosis by the 4 candidate causes (plus e)

### (a) Output cap / truncation
**Observed**: Rare in D2/E2 extraction. D2: 0/12 cap. E2: 2/60 cap (`06878be2`, `ce6d2d27`).

**Mechanics**:
- `lme/s13_methods.py` extraction calls used `role="extract"` (fix plan AB3-2) and `extract_truncated`/finish/tokens are recorded. Truncated extraction is kept, not retried as length-without-ANSWER.
- `lme/write.py` batch extract splits on `finish_reason==length` and retries halves (`_batch_extract_once`, `batch_extract_facts`); single extract records truncation in WriteStats but does not auto-split.
- `lme/llm.py` has retry/fallback behavior for read/length-without-ANSWER in some paths; extraction role avoids that loop (per AB3-2).

**Conclusion**: Cap is real but not the main cause of D2/E2 failure. Fix still worthwhile: detect cap, retry with smaller chunk/higher cap/continuation; never silently treat capped notes as complete.

### (b) Format failure / parse too strict
**Observed in D2/E2**: 0 parse failures in D2 metrics; E2 extraction is plain text notes, not JSON.

**Important nuance**: The user’s hypothesis says “JSON invalid/parser too strict”. That applies to **write-time extraction** (`EXTRACT_V1`, `BATCH_EXTRACT_V1`, `CRUD_V1` in `lme/prompts.py`/`write.py`) and **query planning** (`query.py` parses JSON for D-TIME/DECOMP/MULTI). It does **not** directly describe D2/E2 note extraction, which asks for plain-text note lines.

**Write-path evidence**: A59-pre real debug8 (`results/lme/A59-pre__m_debug8/20261123_013357/metrics.json`) had `writer_parse_fail=26`, `writer_truncated=17`, 74 writer calls, 5065 items - severe write-path fragility. A61-pre had `writer_parse_fail=5`.

**Query-path evidence**: `lme/query.py:_parse` accepts raw JSON or first `{...}`/`[...]`; on failure returns `None` and code falls back (D-TIME fallback clamps window; DECOMP/MULTI fall back to original query; REWRITE/STEPBACK take first line). This is robust against crashes but can silently degrade to near-raw behavior.

**Conclusion**: (b) is a major historical/write-path problem and a silent-degradation risk in query planning; not the main D2/E2 note-extraction problem.

### (c) Empty by choice / extractor returns NONE
**Observed**: D2 5/12 all-NONE note sets. All 10 per-session extracts were `finish=stop`, tiny `tokens_out` mostly 3. Compose abstained.

**Why plausible**:
- Per-session extraction asks “If the session contains information relevant... Otherwise write `NONE`.” Even with recall-biased SC5 rule, small model can miss relevance, especially under long/complex sessions or when relevance is indirect (temporal comparison, preference, multi-session aggregation).
- D2 gives model only one session at a time - no global clue that other sessions contain counterpart evidence; but each session should still be judged on its own. Still, relevance judgment is harder.
- `notes_block` drops NONE/empty lines; if all dropped, compose gets `(no relevant notes were extracted)`.

**Conclusion**: This is D2’s primary observed failure mode. It is “empty by choice”, but the choice is often wrong for the task. Fix direction: force evidence scan output (e.g., require short “relevant: yes/no + evidence quote/id/date” schema), return candidate facts with confidence, or do two-pass recall (cheap heuristic prefilter + LLM extraction).

### (d) Lossy notes
**Observed**: Clear in D2 (07741c45 old value only; 2788b940 missing class; 3a704032 missing plant) and E2 (6456829e lost cucumber label; 3a704032 missing plant; gpt4_88806d6e lost order cue; 06878be2 noisy/capped dump).

**Typical loss patterns**:
- **Dropped update counterpart**: kept old or new but not both (D2 07741c45).
- **Dropped list member**: count/list questions lose one addend (D2 2788b940, D2/E2 3a704032).
- **Dropped attribute/entity**: kept count but lost label/type (E2 6456829e).
- **Dropped temporal/order cue**: same-day events lose “first/later” relation (E2 gpt4_88806d6e).
- **Dropped second operand**: has total but not quantity/price or has join date but not meetup date (E2 87f22b4a, 0100672e, e4e14d04).

**Conclusion**: Real scientific failure mode. Notes can look plausible and compact while omitting the exact fact needed for composition. This is the main E2 risk.

### (e) Notes sufficient-ish, reader/compose failed (extra bucket)
**Observed**: D2 ba61f0b9 had both dated updates; compose picked old 5 instead of latest 6. E2 71315a70 had 10-12h and 5-6h in notes but composed 15-18h instead of latest 10-12h. E2 10e09553 had relevant note but abstained.

**Conclusion**: Extraction quality and reader/compose quality must be separated. A bad final answer after good notes is not an extraction failure.

---

## 3) Query-side diagnosis (related)

### What query methods do
`lme/query.py` builds `QueryPlan`:
- `D-REWRITE`: LLM returns one query line; uses `[rewritten, question]`.
- `D-TIME`: LLM returns JSON date range; `_clamp_dtime_window` forces <=28-day window ending at question date; null/invalid becomes recent 28-day window.
- `D-HYDE`: LLM writes 2-3 hypothetical sentences; added as query text for dense/hybrid retrieval.
- `D-DECOMP`: JSON list of 1-4 subqueries + original question.
- `D-MULTI`: JSON list of 3 paraphrases + original question.
- `D-STEPBACK`: first line abstract query + original question.

`lme/retrieve.py` fuses multiple query rankings by RRF. HyDE texts are appended as query strings when store is dense/hybrid.

### Why query methods often underperform

1. **Parse-fallback degradation (silent)**. If DECOMP/MULTI JSON parse fails, code falls back to original question only. REWRITE/STEPBACK fallback to question. Result can look “ran query method” but behave like raw.
2. **D-TIME historically no-op / over-constrained**. Fix plan/old notes and code show D-TIME clamp was introduced because null/wide windows made A28≈A07 on debug8. A forced 28-day recent window can miss older relevant evidence; also D-TIME is a filter, so wrong window can harm recall.
3. **Retrieval gain != answer gain**. Method cards/experiments repeatedly show retrieval movement without reader improvement on S (HyDE, decomp, multi-query often neutral/negative on small sets). Reader and evidence packing become bottleneck.
4. **Query generation by small/free model**. Same Nemotron-class weakness: paraphrases may be generic, decompositions miss key entity/date, HyDE invents plausible but off-target details.
5. **RRF fusion can dilute signal**. Bad paraphrase/subquery adds noisy ranking; RRF gives it influence unless carefully capped/weighted.
6. **HyDE is query-text, not oracle doc**. It’s searched through normal index; invented details can pull wrong sessions.

### Query-side 0-call checks to run
- Bucket query outputs by: parse_ok, fallback_used, empty, duplicate-of-original, date_range_null_clamped, hyde_empty.
- Compare retrieved top-k/session ids vs raw query on saved runs; label “retrieval changed but answer unchanged/worse/better”.
- For D-TIME, measure gold-session date distance vs forced 28-day window.

---

## 4) Write-time extraction diagnosis (related, higher severity)

D2/E2 are reader-side extract-then-compose. The older write-time memory builders (`lme/write.py`) have harsher failure modes:

- **A59-pre real debug8**: `writer_parse_fail=26`, `writer_truncated=17`, `writer_calls=74`, `acc=0.625` - accuracy invalid.
- **A61-pre real debug8**: `writer_parse_fail=5`, `writer_truncated=0`.
- Write path relies on JSON schemas (`EXTRACT_V1`, `BATCH_EXTRACT_V1`, `CRUD_V1`) with regex JSON extraction fallback; batch extract splits on length truncation but parse-failed JSON can drop facts.
- CRUD prompts include existing/new facts; large prompts can cause truncation/format drift. Consolidation is 0-call heuristic; reflection is another LLM call.

**Implication**: for write-time extraction, (a) and (b) are first-class. For D2/E2 note extraction, (c)/(d)/(e) dominate.

---

## 5) What should be bucketed (0-call) before reruns

The user’s requested bucketing is right. Implement it as a script over saved predictions/calls/artifacts.

### Buckets
- **a_cap**: extraction output truncated (`finish_reason==length` or `extract_truncated`/token cap hit).
- **b_format**: output complete but unusable format/parse failure (JSON invalid for JSON-mode extractors; empty/malformed note structure for note extractors; parser-too-strict cases).
- **c_empty**: parsed/complete but NONE / “no relevant notes” / empty fact set where gold evidence is present in source pack.
- **d_lossy**: notes/facts present but missing required date/entity/quantity/update/order/comparison operand.
- **e_reader_failed**: extraction contains sufficient evidence; final answer wrong/abstained due to compose/reader/judge.
- **ok**: extraction sufficient and final answer correct.

### Required fields per extraction response
`run_dir, arm, qid, question_type, gold, answer, judge, abstained, extract_call_idx, extract_role, extract_finish, extract_tokens_out, extract_truncated, raw_extract_text (if available), parsed_notes/facts, note_count, contains_none, has_date, has_number, overlaps_gold_entities, bucket, bucket_reason`.

### Immediate 0-call pass on existing artifacts
- D2: can bucket from predictions now (has per-session finish/tokens/notes). Raw per-session text not in calls.jsonl - instrument in next run.
- E2: can bucket from predictions/notes; compare against TEMP disagreements.
- A59/A61 write: bucket writer parse/trunc records from WriteStats/call records if persisted.

---

## 6) Fix priority before rerunning D2/E2

1. **Instrument extraction raw outputs**. Save every extractor prompt/response/finish/tokens/parse status. Without this, bucketing is partial.
2. **Fix (a) cap**. On length, split/chunk/continue; mark incomplete; never treat capped extraction as complete.
3. **Fix (b) format where applicable**. For JSON extractors: lenient parse, repair pass, schema retry. For note extractors: enforce minimal line schema `[id | date] ...` or structured JSON notes.
4. **Address (c) empty-by-choice**. Add recall-oriented two-stage extraction: candidate evidence quoting first, then normalize. Or require “evidence quotes + NONE only if no quote possible”. Evaluate on deep-gold subset.
5. **Address (d) lossy notes**. Require fields for dates, amounts, entities, update status; for multi-session/count questions ask for per-item rows before composition.
6. **Separate (e)**. If notes contain evidence but compose fails, change compose prompt/reader, not extractor.

Only after (a)-(c) instrumentation/fixes should D2/E2 be rerun on 12-20 questions.

---

## 7) Bottom line

- **D2**: broken as method-quality result. Primary observed mode is **(c) empty-by-choice/NONE extraction** (5/12), with secondary **(d) lossy notes** (5/12) and 1 clear **(e) reader/compose failure**. Not a cap/JSON-parse problem.
- **E2**: no empty-NONE rows; cap rare (2/60). Main risks are **(d) lossy notes** and **(e) compose/reader failures**. 26/60 are incorrect with noncap/nonempty notes (9 E2-vs-TEMP losses + 18 ties) - extraction/compose quality, not truncation/empty.
- **Queries**: often parse-fallback/silent-degradation or retrieval-only gains; query_plan is not logged in sampled S13 predictions (instrumentation gap). Need query-output bucketing and retrieval-vs-answer attribution.
- **Write-time extraction**: severe (a)/(b) fragility in A59-pre; accuracy invalid where parse/trunc high.

The next useful artifact is a 0-call **extraction/query failure bucket report** over saved outputs, with raw response instrumentation added for future runs.