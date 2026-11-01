sha256: 89b04d621de8dbc77e7776b427a95856de58e5eec328636d33c45e3b0226287e

# audit-base audit — s07-legal-retrieval — 2026-10-31

Snapshot: commit `36d50d945b991d1c18618d05356861f984f016ac` (subject `s07: score the legal retrieval reference and the BM25 wave`, 2026-10-31 23:44:35 +0000). Working tree is dirty only in `spec/stages/s07-legal-retrieval/fix_plan.md`; `cache/` is gitignored and was not read. Auditor model: Grok 4.7. Round r1 of 3.

Runs: `results/legal/reference/en/smoke4/20261031_234116` (metrics sha256 `4da773897df56887c36268e8fdbacbb4d55cedc233cae3ac2017ba88759b6121`), `results/legal/reference/ru/smoke4/20261031_234120` (metrics sha256 `e5458068bc507d32126986d0ad066a606a87ba60a1f057b195785863d4bcc83d`), `results/legal/gate/20261031_232452` (metrics sha256 `5aea1cfea2ae2f2f707c7915ba5113bcb8c2cad7e09d90924f324dd693f29290`). Code hashes: `legal/metric.py` `5962c53d95454578bc95cea3989dd2126e08ee4fc625006f5a52b20fc374f159`, `legal/load.py` `e752ba5173ba7f3b0452891daed7a9ac5da4dbe70b13a48591ef94491749fc4d`.

Purpose: can the span metric and the gold be trusted. | Decision it feeds: can we trust the metric and gold enough to compare methods?

## Verdict
TRUSTWORTHY WITH CAVEATS — yes for method-versus-method comparisons that share this gold and this union scorer; no for treating the reference as the field-guide baseline, and no for averaging `predictions.jsonl` as it is written.

English gold matches the answer field on every official span (10,928/10,928). Russian mini passages match the text they were located by (544/544), and English character offsets do not land on those passages (0/544). An independent character-set intersection, recomputed from the raw documents and a fresh BM25 ranking, matches the stored precision and recall on a partial PrivacyQA query, a 14-span PrivacyQA query, a 3-span ContractNLI query, the smoke4 ContractNLI query, the smoke4 MAUD query, and both smoke4 Russian queries. The same recomputation matches the second, shared-corpus copy of the four English smoke4 rows, including cl100k token count 6154 on the ContractNLI row. The mini reference still misses the field-guide ±1 band on four cells, so those cells are not a measured distance to the published baseline. I moved that from the brief's stop (which would block "this is the field-guide reference") to MAJOR for this decision, because the same scorer hits ContractNLI English at +0.11 and the hand overlap matches the stored scores.

Blocking, in order of impact:
None.

## Issues

### #1 Reference recall@64 is outside ±1 on four cells — MAJOR
**What's wrong.** The mini gate does not reproduce the field-guide recall@64 table. Four cells miss the ±1 point band. The in-file diagnosis only probes ContractNLI English, which is the cell that already hits.

**Evidence.** `results/legal/gate/20261031_232452/metrics.json` (`pass: false`) and the same figures in `summary.md`. Macro-average of the per-query union recalls, recomputed from `predictions.jsonl` zipped with `load()` gold lengths, matches the file to 0.0001:

| Cell | Stored R@64 | Expected | Delta |
|---|---|---|---|
| EN PrivacyQA | 48.2968 | 48.2 | +0.10 |
| EN ContractNLI | 65.1101 | 65.0 | +0.11 |
| EN MAUD | 4.7406 | 5.4 | −0.66 |
| EN CUAD | 45.7927 | 48.1 | −2.31 |
| EN all (shared corpus) | 34.383 | 35.0 | −0.62 |
| RU Snowball ContractNLI | 56.4208 | 54.9 | +1.52 |
| RU Snowball CUAD, short docs dropped (n=186) | 35.2324 | 38.4 | −3.17 |
| RU raw ContractNLI | 46.7723 | 47.2 | −0.43 |
| RU raw CUAD, short docs dropped | 23.1203 | 24.6 | −1.48 |

Unfiltered RU Snowball CUAD is 35.4522, still outside 38.4, so dropping the 8 short-doc queries is not the CUAD miss. Micro-averaging (weighting queries by gold characters) moves EN CUAD to 45.46 and EN PrivacyQA to 42.18. The field-guide PrivacyQA target 48.2 lines up with the macro 48.30, so a micro/macro mix-up does not explain the miss. Gate precision@64 is 0.17–1.58 percent, inside the brief's "about 1–2 percent" band. Zero of 2,328 gate prediction rows have recall or precision above 1. On the reference indexes I rebuilt, fixed 500-character windows do not overlap (`overlapping_windows=0`), and `official_char_scores` equals `char_scores` on every recomputed query.

`legal/run.py` `diagnose_contractnli` (lines 121–181) runs only when there is a miss, and only on ContractNLI. The saved diagnosis is Lucene 65.1101, Robertson 63.1654, bm25s stopword tokenizer 66.56, against expected 65.0. That does not speak to CUAD or Russian.

**Why it matters for the goal.** Brief expected values: outside ±1 means stop, metric or chunker bug. A10 is unmet, so this reference is not yet "how far from the published baseline." It does not, on the evidence above, make arm-versus-arm comparisons on this gold and this union formula incomparable. The decision line is the second question, which is why this is MAJOR rather than BLOCKING.

**How it arises.** Per-source scores index that source's mini documents; `all` indexes every mini document and then takes the mean over 776 queries (`legal/run.py` `score_sources` / `score_all`). Both paths use `char_scores`. ContractNLI English landing on 65.11 with that same function makes a global off-by-one or a global double-count a poor fit for a CUAD-only 2.3 point hole. The hole is still unexplained. I did not re-run the extra chunker probes recorded in the working-tree `fix_plan.md`.

**Confidence.** High that the four deltas are real and that the union formula reproduces the stored per-query scores. Medium on the cause: I cannot see, from these artifacts, which retrieval detail differs from the field guide.

**How to verify or refute.** Recompute `abs(stored - expected) <= 1` from `metrics.json`. CUAD 2.31 and RU Snowball ContractNLI 1.52 stay outside. This issue is wrong if those stored recalls are not the means of `predictions.jsonl` (they matched when I averaged the aligned rows) or if a set-intersection on the raw text disagrees with a stored per-query recall (the queries below agreed).

**Fix direction.** Keep the reference definition fixed until a recorded experiment shows which single change lands the four cells inside the band. Do not read the current CUAD or Russian gaps as the published-baseline gap. Relative comparisons can use this scorer.

### #2 predictions.jsonl repeats every query from two indexes, with no label — MAJOR
**What's wrong.** Each run writes the per-source ranking and the shared-corpus ranking into one jsonl. The two copies of a query can disagree, and neither row says which index it came from. Averaging the file does not recover `metrics.json`.

**Evidence.** `legal/run.py` lines 266–273 call `score_sources` then `score_all`, keep per-source blocks plus `all` from the shared index, and pass `rows + shared_rows` to `_write_run`. The slim row (lines 50–67) has qid, scores, tokens, and failure class, and no corpus flag. Passage text and character offsets are omitted.

English smoke4 `predictions.jsonl` has 8 lines for 4 queries. First copy, per-source index, PrivacyQA `privacy_qa:0167` recall@64 `0.5860864040660737`. Second copy, shared index, the same query `0.4272554002541296`. I rebuilt both indexes and both floats came back. The mean of the 8 lines is about 37.68 recall points. `metrics.json` `all` is 35.6814, which is the mean of the second copy only: `(0.4272554002541296 + 1 + 0 + 0) / 4 = 0.35681385`. Per-source headlines are the first copy. Russian smoke4 precision and recall happen to match across the two copies; token totals do not (ContractNLI 14156 vs 14130). The headline `tokens_mean` 14156 is the first copy; `all` tokens 13766 is the mean of the second copy, `(14130 + 13402) / 2`.

The gate file has 2328 lines = 776 + 776 + 388 + 388. Qids line up with `load()` order. Macro means of the correct slice match `metrics.json`. A naive mean of the 1552 English lines is 37.684, not the stored all-figure 34.383.

**Why it matters for the goal.** A later comparison that reads the raw jsonl will mix two retrieval problems and can double-count queries. The summaries currently in `metrics.json` are the intended split, and those summaries matched the recomputation. This is MAJOR because the only per-query artifact is unsafe, not because the summary table is arithmetically wrong.

**How it arises.** `score_sources` indexes one sub-benchmark; `score_all` indexes the union. Both are written so the summary can show both, and the writer never tags the row.

**Confidence.** High.

**How to verify or refute.** Split `results/legal/reference/en/smoke4/20261031_234116/predictions.jsonl` in half. If the two PrivacyQA recall@64 values are equal, this issue is wrong. They are `0.5860864040660737` and `0.4272554002541296`.

**Fix direction.** One row per query per index, with a field naming the index, or write the shared-corpus rows to a separate file. Until then, read `metrics.json` for headlines and treat the jsonl as two concatenated blocks in source order.

### #3 Headline fc8 count is zero because short documents are removed first — MINOR
**What's wrong.** Russian headline blocks report `flags.fc8_short_doc: 0` even when short-document queries were removed. The removal itself is visible only as `n` versus `unfiltered_n`.

**Evidence.** `legal/report.py` `summarize` drops `short_doc` rows before it counts flags (lines 14–31). Gate RU CUAD: `n` 186, `unfiltered_n` 194, `unfiltered_recall_at_64` 35.4522, `fc8_short_doc` 0. The prediction rows for that source contain 8 `short_doc: true` lines, all CUAD, and the filtered mean matches 35.2324. Prep lists 45 short paths. Recomputed from the paired CUAD and ContractNLI documents: 557 documents, 45 with Russian length strictly below English, 0 equal, 512 longer. The 45 match the prep list. Mini queries touch 8 of them, on two files. Smoke4 Russian queries are not among them.

**Why it matters for the goal.** A8 asks for the 45 short documents to be reported separately and kept out of the headline. The exclusion and the unfiltered recall are present. The flag field in the headline reads as "no short documents," which is the count after the drop.

**How it arises.** Flag counting runs on `chosen`, which already applied `drop_short`.

**Confidence.** High.

**How to verify or refute.** If `summarize(..., drop_short=True)` counted `fc8_short_doc` on the pre-drop rows, this issue is wrong. Lines 15 and 29–31 of `legal/report.py` do the opposite.

**Fix direction.** Count the flag on the unfiltered rows, or print the excluded query count next to `n`.

### #4 NOTE — failure-class coverage can double-count once chunks overlap
**What's wrong.** Nothing in the reference numbers. `legal/failure.py` lines 63–74 add each chunk's overlap into `covered` with no merge, and then decide whether a section id is still uncovered. Reference windows do not overlap, so the smoke4 and gate labels were not shifted by this. An arm with overlapping chunks could mark a partly missed span as covered and skip FC5.

**Evidence.** The loop is the same shape as `double_count.py`. `char_scores`, which supplies the recall used for the primary label, does merge. On the recomputed reference indexes, `overlapping_windows=0`.

**Why it matters for the goal.** Class counts are how later arms will be explained. They are safe on this reference and not yet safe for an overlap arm.

**How it arises.** The class rule was written against non-overlapping windows.

**Confidence.** High for the code path, low for current damage (none observed).

**How to verify or refute.** On overlap-0 chunks the two coverage sums are equal. Build two overlapping chunks that each cover the same half of a span and leave the other half bare; if `covered >= length` while the union does not cover the span, the flag is wrong.

**Fix direction.** Reuse the merged overlap from `char_scores` when deciding "uncovered."

## What I could not check
- A1, main-track pytest. The handoff says 99 passed and 2 skipped. There is no saved pytest log in the tree. I did not re-run the suite. The risk is a main-track failure outside this stage. A log, or a re-run, would close it.
- Upstream LegalBench-RAG `run_benchmark.py` is not in the repo and was not executed. The A4 hand case is the local pair in `tests/test_legal_metric.py`. Arithmetic of that case: gold `(0,10)` and `(20,30)`, retrieved `(0,10)` and `(25,35)`, overlap 10+5=15, gold 20, retrieved 20, precision and recall 0.75. The overlapping unit case is union 1.0 versus official 1.5. I accept that hand case under the brief's open item. I have not shown byte-identity with an upstream checkout.
- Failure-class section-id and definition rules were not re-derived from raw text. Recall thresholds on the recomputed queries line up with the stored labels (`ok` at recall 1, `FC4` at 0.586, zeros on MAUD and Russian CUAD). I did not prove the MAUD `FC5` mention from the chunk text.
- Probes named in the working-tree `fix_plan.md` (Robertson, stopword tokenizer beyond the saved ContractNLI diagnosis, recursive-500, overlap 100, single-document) were not recomputed. I do not use those numbers.
- D3/D4 embedding was left running and was not inspected.

## Ambiguities and questions
The reported metric and `official_char_scores` diverge when retrieved spans overlap. The brief wants both "equals the official implementation on a known case" and "overlapping chunks counted once." The code splits those into two functions and the runs publish the union. On this reference they are the same number, because the windows do not overlap. If a later arm adds overlap, publishing the union is the brief's unit-test rule and will differ from the official loop. That should stay a conscious choice.

The four-cell field-guide gap has at least two live readings: a retrieval/chunker difference that leaves arm-versus-arm comparisons intact, or a subtler corpus mismatch that would also move absolute levels. ContractNLI English at +0.11 point and exact per-query overlap on the queries below support the first reading. They do not identify the CUAD knob. The human decides whether wave-1, which the plan says not to start outside the band, stays valid. This audit's answer is only about the metric and the gold.

## Outside the inventory
`results/legal/*/val80/20261031_233*` and `checks/wave1.md` are a BM25 wave on val80. The plan says not to start that wave when the gate is outside ±1. The working-tree `fix_plan.md` records that as open item D2. I did not score those folders. `checks/dense-prefix.json` and `checks/gate.json` are also on disk; the gate json matches the gate run I used. `cache/` was ignored. D3/D4 were not waited on.

## What I checked and found clean
- A2: AST walk of `lme/`, `analysis/`, and `main.py` finds no import of `legal`, matching `tests/test_legal_boundary.py`.
- A3: `git ls-files data/legal` is empty; `data/` and `cache/` are gitignored. `checks/licences.md` records the Russian card versus upstream licence contradiction. English `SHA256SUMS`: 0 mismatches (`verify_sha256sums`).
- A4 hand case arithmetic holds, and the overlapping unit case is union 1.0 versus official 1.5. Reported fields are the union.
- A5: smoke4 and the gate report precision and recall at k in {1, 4, 16, 64}, fully covered, and tokens, per sub-benchmark and language. `llm_calls` is 0 in all three metrics files. Reference retrieval is BM25.
- A6: 10,928/10,928 official English slices equal `answer`; 0 out of range. Mini subset 1,307/1,307. Grid fit on those mini spans: 491/1307 = 0.3757 at 500 characters, 762/1307 = 0.583 at 1000, 1003/1307 = 0.7674 at 2000, matching `checks/prep.json`.
- A7: 544/544 Russian mini slices equal the passage text; 0 missing. Duplicate rule checked on all 8 passage rows (4 queries share the span at Russian starts 1318 and 2224; chosen start 1318 because relative positions 0.0595 and 0.1004 sit nearer 0.069). Every chosen start matched `_choose`, and the stored span matched that start. URL-decoded `%20` paths: 28 queries, 3 files. The one `%2F` ContractNLI path is outside the mini sample (0 queries) and resolves in the Russian tree to the underscore filename.
- A8: Russian queries are 194 ContractNLI + 194 CUAD, the same ids as the English CUAD and ContractNLI mini, and no MAUD or PrivacyQA. Short-doc rule `ru_len < en_len` yields 45 of 557. Headlines drop the 8 mini queries on those files.
- A9: `derive(mini, seed=42)` matches `smoke4` (4), `debug16` (16), `val80` (80), and `confirm200` (200). One id per source in smoke4, then 4, 20, and 50. The 300 ids are disjoint. Russian filters are 2, 8, 40, and 100, with no MAUD or PrivacyQA ids. Document counts in the loaded mini corpus: PrivacyQA 7, ContractNLI 18, MAUD 18, CUAD 29.
- No overlapping gold spans in the 776 English mini queries, so summing gold lengths does not double-count gold.
- Hand overlap, set intersection versus `char_scores`, and the stored row, for these queries (per-source index unless noted):

ContractNLI English `legalbench-rag-e86077fc-907d-4f4c-99b6-78dc65293fe9`, one span `[263, 574)` = 311 characters on `contractnli/nda_form_motorola.txt` (length 2712). The slice equals the answer and the next character is a newline. At k=16 only window `[500, 1000)` hits, overlap `574-500 = 74`. Retrieved `16*500 = 8000`. Recall `74/311 = 0.2379421221864952`, precision `74/8000 = 0.00925`. At k=64 window `[0, 500)` adds `500-263 = 237`, overlap 311, retrieved 32000, recall 1, precision `311/32000 = 0.00971875`. Smoke4 and gate store those exact floats.

The same id in Russian: span `[639, 980)` = 341 characters; the slice equals the Russian answer. English `[263, 574)` on that Russian file does not. Window `[500, 1000)` is rank 4 and covers all 341. k=4 precision `341/2000 = 0.1705`, recall 1. k=64 precision `341/32000 = 0.01065625`, recall 1. Smoke4 and gate store those floats.

PrivacyQA `privacy_qa:0167`, span `[11655, 14803)` = 3148 on `privacy_qa/Viber Messenger.txt`. k=16 overlap is windows `[12000,12500)`, `[12500,13000)`, `[13000,13500)` = 1500 characters, retrieved 7826 (short tail chunks). Recall `1500/3148 = 0.4764930114358323`, precision `1500/7826 = 0.19166879631995912`. k=64 adds `[11500,12000)` overlap `12000-11655 = 345`, total 1845, retrieved 31826, recall `0.5860864040660737`, precision `0.05797146986740401`. The uncovered tail is `14803-13500 = 1303`, and `3148-1845 = 1303`. Stored smoke4 and gate match. Fully covered stays 0 because 0.586 < 0.95.

PrivacyQA `privacy_qa:0149`, 14 disjoint spans, gold 8473. k=16 per-span overlaps sum `291+500+129+244+1000 = 2164`, retrieved 8000, recall `2164/8473 = 0.25539950430780123`, precision `2164/8000 = 0.2705`. k=64 overlap 5157, retrieved 31922, recall `0.608639206892482`, precision `0.1615500281937222`. Gate stores those floats.

ContractNLI `legalbench-rag-ddaa00c2-f82c-4648-8a3e-5bfea326ca1a`, three spans, widths 594+349+244 = 1187. At k=4 the hit is span `[6994, 7238)`: 6 characters in `[6500,7000)` and 238 in `[7000,7500)`, total 244. Recall `244/1187 = 0.2055602358887953`, precision `244/2000 = 0.122`. Gate stores those floats.

MAUD `maud:1159`, span `[431687, 431838)` = 151 on a document of length 778048. The slice equals the answer; the next character is `(`. Overlap at k=64 is 0, retrieved 32000, precision 0, recall 0. The gold file contributes 18 of the top 64 chunks; the window `[431500, 432000)` that contains the span is not among them. Smoke4 and gate store zeros. Russian CUAD `legalbench-rag-e99c4ee4-4408-4f6e-b69c-bf982071121f`, span `[117067, 117448)` = 381, slice equals the Russian answer, overlap 0 at k=64, gold file present (48 chunks) and the covering window absent. Stored zeros match.

Shared-corpus rebuild (17,403 chunks) reproduced the second English smoke4 copy for all four queries, including ContractNLI precision `0.00971875` and cl100k tokens 6154.

Chunk text equalled `document[start:end]` on every chunk of the five indexes rebuilt here (PrivacyQA, ContractNLI, MAUD, Russian ContractNLI, Russian CUAD), and none of those windows overlapped.
