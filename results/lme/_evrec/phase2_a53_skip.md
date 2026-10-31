# Phase 2 · A53 / H-CLS-LLM skip (A6)

Oracle routing A71 EVREC = 0.875, tied with A72 parent on debug8 (same by-type pattern).
Standalone D4 EVREC A62–A64 also 0.875 (EVREC is retrieval-blind to answer prompts).

Free real (ultra:free): A62 = A72 = 0.75 (same two misses). Post-reset free real at max_tokens=1200:
A63/`20261031_001524` and A64/`20261031_002550` also 0.75 — still no lift vs A72.

**Decision:** skip A53 / H-CLS-LLM (step 2). Do not claim “D4 dead”; claim “no branch beat A72 on free ultra debug8 screen.”
