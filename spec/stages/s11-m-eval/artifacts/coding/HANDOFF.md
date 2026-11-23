# s11 wave1 coder handoff (blind)

**Blind:** do NOT read `method-cards.md`, other batches, other coders' output, or `fix_plan.md`.

**Inventory allowed:**
1. This batch JSON (`wave1-batchNN.json`)
2. The listed card JSON files under `spec/stages/s11-m-eval/artifacts/cards/`
3. s10-style inspection fields already on each card (question, gold, answer, reader_raw, context_text / context_text_marked, auto_failure_class, gold_status)

**Output (final message only):** one markdown code block per card, same shape as s10 open-codes:
- Header line: `qid · arm · set · auto · …`
- Gold span / Reader / Failing step / Evidence / Open-code / Code-hint / Judge / Confidence (SURE|LIKELY|UNSURE)
- Every counted claim needs a quote from context_text or reader_raw
- Prefer s10 seed names when they fit: RET-MISS, RET-PART, ASM, AGG, TEMP, STALE, BURIED, OVER-ABS, FALSE-ANS, FORMAT, JUDGE, GOLD, PREF, Q-MISREAD
- New primary only if those cannot cover the row (name it clearly)

Also return a JSON array: `[{card_id, code_hint, primary_guess, confidence, quotes: [...]}]` after the markdown.
