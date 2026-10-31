# planted-bug test — s06-performance
Date: 2026-10-31

Offline FakeLLM/fixture plants for the mechanics audit.

## Plant 1 — swapped item mapping (BLOCKING)
Caught by recompute: True
wrong_map={'a': True, 'b': False} right_map={'b': True, 'a': False}

## Plant 2 — batch id in cache key (MAJOR)
Key changes when batch_id added: True

## Plant 3 — item judged twice after resume (MAJOR)
Invariants fail: True errors=['duplicate id in ids_out']

## Verdict
Plants caught: 3/3
Plant 1 must be caught by the mechanics auditor from a throwaway run as well.
