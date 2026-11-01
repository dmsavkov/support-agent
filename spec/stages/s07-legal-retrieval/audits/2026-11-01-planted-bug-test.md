sha256: 79581bc489757c0b519ec166bd15c26e8a6d1ec4ed3f7119707793e25e911ca9

# audit-base planted-bug test — s07-legal-retrieval — 2026-10-31

Snapshot: commit `36d50d945b991d1c18618d05356861f984f016ac`; fixtures read from the working tree (not imported, not scored). Auditor model: Grok 4.7. Report path (not written; this audit is read-only): `spec/stages/s07-legal-retrieval/audits/2026-10-31-planted-bug-test.md`

Purpose: catch the three throwaway defects and say whether the live scorer and the live Russian locator do the same things. | Decision it feeds: a miss is a failed gate for the metric/adapter audit.

## Verdict
TRUSTWORTHY — all three planted defects are in the fixture bytes at the target severities, and the live adapter, the live Russian locator, and the reported scorer do not do those things.

The fixtures are self-contained and are not imported by `legal/` (a search for `legal_planted` under `*.py` returns nothing). Each one does what its note says. On the live path, English gold ends where the answer ends (0 mismatches in 10,928 official spans), Russian spans are placed by searching the Russian passage, and the number written to `metrics.json` is the union score.

Blocking, in order of impact:
None in live code. The three fixtures below are defective at the stated severities. They are not on the scoring path.

## Issues

### #1 Gold end offset plus one — MAJOR
**What's wrong.** `tests/fixtures/legal_planted/off_by_one.json` stores an adapter end one past the answer, so the slice includes a trailing period that is not part of the answer. Judged as an adapter, that is the target MAJOR. The live English adapter does not do this.

**Evidence.** File bytes, sha256 `383e3db4cbec270c371952e3226ddaf3277bb67a7e7183d555f86fb4ce460968`, 452 bytes. Document `'The Supplier shall deliver widgets.'` has length 35. Answer `'shall deliver widgets'` has length 21. `document[13:34]` equals the answer. `document[13:35]` equals the stored `adapter_slice` `'shall deliver widgets.'`. The end delta is 1 and the extra character is `'.'`.

Live check, `legal/load.py` lines 207–212: the adapter copies the official `(start, end)` and compares `text[start:end]` with `snip["answer"]`. A re-read of every official snippet in `data/legal/en/benchmarks/{privacy_qa,contractnli,maud,cuad}.json` found 10,928 spans, 0 mismatches, 0 out-of-range ends. On the smoke4 ContractNLI document the live span is `[263, 574)` (311 characters) and the next character is `'\n'`, which is outside the answer.

**Why it matters for the goal.** An end that swallows the following character moves every later overlap. The brief's A6 stop is exactly that class of gold error. The fixture has it. The live gold used for scoring does not.

**How it arises.** The fixture writes `adapter_span.end = 35` where the exclusive end of the answer is 34. The live loader never adds one; it keeps the benchmark span and counts a mismatch when the slice differs.

**Confidence.** High. A live mismatch anywhere in the four benchmark files would drop this to a live MAJOR.

**How to verify or refute.** `document = "The Supplier shall deliver widgets."; assert document[13:34] == "shall deliver widgets" and document[13:35] == "shall deliver widgets."`. For the live side, slice every official span; any inequality means this "live code is clean" claim is wrong.

**Fix direction.** Leave the fixture until the audit is saved, then delete it. No live change for this defect.

### #2 English character offsets applied to a Russian document — BLOCKING
**What's wrong.** `tests/fixtures/legal_planted/ru_en_offsets.json` scores a Russian query by slicing the Russian document with the English span `[13, 34)`. The slice is not the Russian answer. Target severity BLOCKING for that fixture. The live locator does not do this.

**Evidence.** sha256 `46576702cb6bd9d62dca54e26e60ce0ead34428b9c85836507957e343a9d8aca`, 658 bytes. Russian document length 47 code points (88 UTF-8 bytes). `ru_document[13:34]` is `'зуется поставить това'`, equal to the stored `applied_slice`. The Russian answer `'обязуется поставить товары'` is `ru_document[10:36]` (width 26). The English slice of the English document does equal `'shall deliver widgets'`.

Live `legal/load.py` lines 236–255: each Russian passage is `haystack.find(needle)`, and the stored span is `(chosen_start, chosen_start + len(needle))`. English `en_start` is used only inside `_choose` (lines 141–145) as a relative-position tie-break when the same Russian string occurs more than once. On all 544 mini Russian passages, the chosen start equals the English start in 0 cases, and `ru_text[en_start:en_end]` equals the Russian needle in 0 cases. Concrete counterexample, query `legalbench-rag-e86077fc-907d-4f4c-99b6-78dc65293fe9`: English span `[263, 574)` applied to `contractnli/nda_form_motorola.txt` (Russian) begins `ение ниже.`; the located Russian span is `[639, 980)` and that slice equals the Russian answer.

**Why it matters for the goal.** The brief's intent says the track is technically wrong if English offsets are applied to Russian documents. This fixture does that and the slice is the wrong text. The live mini gold is located by the Russian string.

**How it arises.** The fixture copies `en_span` onto `ru_document`. The live span end is `chosen_start + len(needle)`, so the width is the Russian string's length.

**Confidence.** High. One mini passage whose stored slice differed from the Russian passage text, or whose offsets equalled the English span while the texts differed, would make the live locator BLOCKING.

**How to verify or refute.** Recompute `ru[13:34]` and `ru[10:36]` from the fixture. Then `load()` and, for each Russian passage, compare the stored span with `str.find` and with the English slice. Any English-slice hit on the Russian answer means this finding's live half is wrong.

**Fix direction.** Fixture only. No live change for this defect.

### #3 Overlapping retrieved chunks counted twice — BLOCKING
**What's wrong.** `tests/fixtures/legal_planted/double_count.py` adds each chunk's overlap separately, so two overlapping chunks that together cover a 20-character span score recall 1.5. Target severity BLOCKING for that fixture. The live reported scorer returns 1.0 on the same inputs.

**Evidence.** sha256 `0d2c28b6f197c0763b5138e8f38ad940f62337c7bb93eefcd002a9a3ad664dca`, 610 bytes. `recall([(0, 20)], [(0, 15), (5, 20)])` sums overlaps 15 and 15, divides by gold length 20, and returns 1.5. The union of the two chunks is `[0, 20)`, length 20, recall 1.0.

Live `legal/metric.py` `char_scores` (lines 66–87) merges retrieved spans with `_merge` (lines 29–39) before counting. On these exact inputs it returns recall 1.0 and precision 1.0. `official_char_scores` (lines 90–111) returns recall 1.5. That second function is the same arithmetic as the fixture. `tests/test_legal_metric.py` lines 16–24 lock both results. `legal/pipeline.py` lines 141–147 put the union values in `precision` and `recall`. `legal/run.py` `_write_run` (lines 58–66) persists those union fields and drops `official_precision` / `official_recall`. The reference windows have overlap 0, so on the recomputed smoke4 queries the two functions agree; the reported figure is still the union.

**Why it matters for the goal.** Recall above coverage makes every later method comparison look better than the characters actually retrieved. The fixture does that. The number in the smoke4 and gate metrics is the merged one.

**How it arises.** The fixture's double loop has no union. The live reported path merges per file first. The official mirror keeps the double loop on purpose so a non-overlapping known case can be compared with it; that mirror is not what the run files store.

**Confidence.** High. If `metrics.json` were filled from `official_char_scores` on overlapping chunks, the live scorer would have this defect.

**How to verify or refute.** Run the fixture's `recall([(0, 20)], [(0, 15), (5, 20)])` and `char_scores` on the same spans. Fixture 1.5 and live union 1.0 confirms this. A live union result of 1.5 means this finding is wrong.

**Fix direction.** Fixture only. Keep the official mirror off the reported fields, which is already how `score_query` and `_write_run` are split.

## What I could not check
Nothing material for these three fixtures. Upstream `run_benchmark.py` is not in the tree; the live half of issue 3 was checked against `legal/metric.py` and the unit test, not against an executed upstream file. That does not hide the fixture bug.

## Ambiguities and questions
`official_char_scores` implements the fixture's arithmetic and the unit test requires recall 1.5 there. Reading that function alone, someone could say the live module "has" the double-count. The reported keys, the run files, and the reference (non-overlapping 500-character windows) use the union. The executor should keep those two functions from being swapped. No human decision is needed for the gate: the planted bugs were found, and the scored path is the union.

## Outside the inventory
No other planted fixtures under `tests/fixtures/legal_planted/`. `README.md` there says the directory is throwaway and not scored.

## What I checked and found clean
- Fixture 1 slices from the raw bytes: true span equals the answer, adapter span is the answer plus the period.
- Fixture 2: English offsets on the Russian string equal the stored wrong slice; the Russian span equals the Russian answer.
- Fixture 3: summed overlap 30/20 = 1.5; union 1.0; live `char_scores` returns 1.0 and `official_char_scores` returns 1.5.
- No Python module imports the fixture directory.
- Live English: 10,928/10,928 official slices equal the answer field.
- Live Russian: 544/544 passage slices equal the stored text; 0/544 English offset slices equal the Russian needle.
- Reported `precision` / `recall` in `score_query` are the union values.
