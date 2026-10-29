# brief — s02-debug-gate-s

Status: Gate 1 complete on debug8/S; human should revise this draft if intent is misaligned.
Decision: `context/v1/DECISION-001-dataset-settings.md`.

## Goal
Run **all 46 architectures** through Gate 0 (fake) and Gate 1 (real) on the frozen `debug8` ids with history setting **S** (A02 remains the oracle reading ceiling, re-judged free), produce a committed offline story page that explains scores and patterns, and leave process artifacts under this stage folder.

## Intent
- A low score on 8 questions is a **result**, not a reason to skip an architecture or jump to `val40`.
- S means: can the method **find** evidence among filler and then **read** it. Oracle A02 answers a different question and must not mix into the S average.
- Prefer like-for-like free reader + free judge, partitioned caches by setting, and inspectable run folders over chasing leaderboard rank on n=8.
- Unlabelled FakeLLM / stub paths in a “real” claim, or averaging A02 into S, is unacceptable even if the HTML looks polished.
- Old short `analyst.md` / planner STATUS notes were discarded as unreliable; trustworthy claims need `audit-*` reports under `audits/` (or explicit orchestration saying a batch skips audit).

## Must-haves
1. Gate 0: A01–A46 fake on `sets/debug8.json`, 0 real calls — check: each latest fake `manifest` success, `real_calls=0`.
2. Gate 1: real runs; setting `s` for A01 and A03–A46; A02 oracle kept + free rejudge of stored answers — check: manifests + `rejudge_free.json`.
3. Reader `nvidia/nemotron-3.5-super-vl:free`; judge `poolside/laguna-s-2.1:free`; daily cap 950 UTC-day real calls.
4. Cache key includes setting so oracle write/query cache cannot serve S.
5. `analysis/leaderboard.csv` rows include arch, set, setting, judge id.
6. `analysis/story/index.html` opens from disk with embedded data (no fetch).
7. Stage process files: brief, frozen plan, fix_plan, orchestration, audits/.

## Expected values
- Closed book (A04) near floor; strong retrieval / full-history near or below oracle ceiling (~0.75 on these 8).
- Uniform ~0 or ~1 across all 46, or A02 mixed into S average → stop and investigate.
- Expensive writers exploding past declared call class without a batched variant → stop / queue, do not silent-replace.

## Done test
Every architecture has a successful real Gate 1 folder on debug8 (A02 oracle + free rejudge); story page regenerates from committed JSON; `fix_plan.md` has no open checklist items; SPEC-CHANGE lines for A03/A45 settings are recorded; `val40` not started.

## Non-goals
- `val40` / `confirm150` / `full500`; M history; second reader model; editing `context/v1/spec.html` or `METHODS.md`; new items in `s01-debug-gate-oracle/`.
