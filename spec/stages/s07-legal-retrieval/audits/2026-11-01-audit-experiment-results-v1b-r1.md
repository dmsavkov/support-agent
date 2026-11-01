sha256: 08ac24eaf85a7ccf99000360531c844d1d3f592b8c9079b1fe8c2c079950f919

# audit-experiment-results audit - s07-legal-retrieval - 2026-11-01

Snapshot: commit `1db2d764c90099fee13307be5f666c65df2e2f4f` (HEAD matches handoff); pin twin `spec/stages/s07-legal-retrieval/checks/v1b-ladder.json` ≡ `results/legal/v1b/20261101_212441/ladder.json` (sha256 `7cc526a208cc0387…d42f84`, mtime 2026-11-01 21:24:41Z); supporting runs `20261101_210755` (first 5 VL canaries), `20261101_212411` (C2 re-canary only); stage budget `results/legal/_budget/v1b_calls.json` sha256 `992af4aa…821c15e` `{"calls":6,"cap":300}`; day budget `results/lme/_budget/budget_day.json` sha256 `2cd8aeb1…e5043f08` `{"day":"2026-11-01","count":6}`; code `legal/v1b.py` sha256 `8342699e…9f87b83`; cache `cache/llm/legal/` query×4 + read×1 (all `setting: legal`, model VL free). Auditor model: inherit / Composer (cloud Task; `originalModelName: null`). Round r1 of 3.

Purpose: Can these results be trusted as evidence for the stage's goal? | Decision it feeds: are the v1b FakeLLM→EVREC/proxy→canary ladder results trustworthy enough to stop before debug16/val80 LLM scoring (blocked until s06 batched judging validates), and to treat the 5 methods as canaried under the 300-call cap?

Handoff note: executor-stated prerequisites (“MAJORs fixed”, “mechanics TRUSTWORTHY WITH CAVEATS”) were treated as claims, not evidence. No debug16/val80 LLM scores were demanded (none exist for these methods by design).

## Verdict
**TRUSTWORTHY WITH CAVEATS** — Yes: the five v1b methods (C2-context, E3-decomp, E4-hyde, F2-iter, H1-read) each have FakeLLM → EVREC/proxy (0 real calls) → one real Nemotron-VL canary under stage `6/300` and day count `6`, with `setting=legal` cache entries whose digests match current prompts; Ultra judge is configured and unused; batched sweeps remain blocked. It is appropriate to stop before debug16/val80 LLM scoring and to treat the five methods as canaried under the cap.

n per arm (canary ladder, not retrieval scoring): **5/5 methods in → each emits 1 fake + 1 proxy + 1 canary out → 0 excluded**. Headline delta: **N/A** (this phase is a wiring/canary gate, not a method comparison; no P/R@k or judge scores). PROXY components: FakeLLM and proxy rows are explicitly `real: false` with `EVREC-degraded` labels; canaries are real VL (`real: true`, `note: executor-vl`). Confidence is high on the canary-gate facts; medium on treating `20261101_212441` as a single live ladder invocation (see #1).

Blocking, in order of impact:
1. None.

## Issues

### #1 Pin `20261101_212441` is a merged composite, not one live full `--canary` ladder - MAJOR
**What's wrong.** The pinned ladder folder / `checks/v1b-ladder.json` presents five canary rows all marked `real: true`, `cached: false`, `llm_calls: 1` (row sum = 5) while the top-level / stage counter is `llm_calls: 6`. Byte comparison shows the pin was assembled from two earlier runs: the entire C2 row equals `20261101_212411`, and E3/E4/F2/H1 canary (and fake/proxy/evrec) objects are identical to `20261101_210755`. A live `ladder(..., do_canary=True)` after the C2 query-role cache fill would have marked the four query canaries `cached: true` / `llm_calls: 0` and would likely have billed a new H1 call (read is written to disk but not read unless `LME_REPLAY=1`), pushing the stage counter to 7. Neither happened. So the pin is a truthful *portfolio* of canaries plus the post-D10 C2 fix, but it is not an accurate *single-run* accounting of cache hits vs new calls.

**Evidence.**
- `python` equality: `C2 canary/fake/proxy/evrec` in `212441` == `212411`; `E3/E4/F2/H1` canary (+ fake/proxy/evrec) in `212441` == `210755`.
- Pin: `sum(canary.llm_calls)=5`, `llm_calls=6`; only C2 advanced the counter in commit `1db2d76` (`v1b_calls` 5→6).
- Cache mtimes: E3/E4/F2/H1 at 21:07:42–55Z; C2 query cache `c918eafd…` at 21:24:11Z; pin folder at 21:24:41Z with no new H1 cache write.
- Client policy (`lme/llm.py`): `read_from_cache = role in {"write","query"}` unless replay — H1 would miss.

**Why it matters for the goal.** A14 asks reports to show cache hit rate and new vs cached calls. Reading the pin alone would imply five fresh uncached bills in one run and understate that four methods were already cached from `210755`. For the decision “are the five methods canaried under the 300-cap?”, the underlying canaries and stage total still hold (hence not BLOCKING). Severity stays MAJOR because the pin is the artifact later agents will trust as “the” ladder run.

**How it arises.** After mechanics #1/#2 fixes, executor re-canaried C2 only (`212411`), then wrote a full five-method pin (`212441`) by merging prior VL canaries with the new C2 row and the updated stage counter, without re-executing a full live canary ladder.

**Confidence.** High (byte-identical merges + counter/mtime inconsistency with live `ladder()` behaviour).

**How to verify or refute.** Re-run `python -m legal.v1b --fake-proxy --canary` with the current code and compare the new `ladder.json` to the pin. If every query canary shows `cached: true` and H1 either shows a new real call (count 7) or `cached: true` under replay, this finding stands. If a single live run reproduces the pin’s all-`cached: false` / count-6 shape, refute.

**Fix direction.** Either (a) re-emit the pin from one live ladder and accept cache-hit flags / possible +1 H1 bill, or (b) keep the merge but label the pin `assembled_from: [210755, 212411]` with per-row `canary_source_run` and an explicit `new_calls_this_pin: 1` vs `cumulative_stage_calls: 6`.

### #2 Day ledger for the first five canaries was retroactive - MINOR
**What's wrong.** D10 correctly wires `_add_stage_calls` → `lme.budget_day.add_calls`, and today’s file reads `{"day":"2026-11-01","count":6}`. But commit `c51f611` (first five VL canaries) only created `v1b_calls.json` with `calls: 5` and did **not** change `budget_day.json` (still `2026-10-31` / 259). Commit `1db2d76` then replaced the day file with Nov-1 count 6 in one shot. A single post-fix C2 `add_calls(1)` after a UTC-day rollover would naturally yield `count: 1`, not 6 — so the 6 is a reconciled total (5 prior + 1 re-canary), not a pure live increment sequence.

**Evidence.**
- `git show c51f611 -- results/lme/_budget/budget_day.json` empty; `v1b_calls.json` added at 5.
- `git show 1db2d76 -- results/lme/_budget/budget_day.json`: `2026-10-31/259` → `2026-11-01/6`.
- Current `legal/v1b.py` `_add_stage_calls` does call `add_calls` when `n`.
- Mechanics audit r1 #2 had already observed the unwired day file at snapshot `c51f611`.

**Why it matters for the goal.** A14’s day rule was not enforced during the first five canaries; it is enforced going forward, and 6 ≪ 750/200 so no practical breach. Does not change the canary-gate verdict.

**How it arises.** Stage-local counter shipped first; day hook + backfilled count landed with the C2 re-canary fix.

**Confidence.** High that first five were not live-counted on the day file; medium that the final `6` was hand-reconciled rather than produced by six sequential `add_calls(1)` (no intermediate day-file versions in git).

**How to verify or refute.** Next real miss canary: day `count` must rise by exactly 1. If it jumps or stays flat, promote.

**Fix direction.** Keep the hook; optionally note in the ladder payload `day_calls_at_pin: 6` and that pre-D10 canaries were backfilled.

### #3 Ladder payload still omits aggregate cache hit rate - MINOR
**What's wrong.** A14: “every report shows cache hit rate and new vs cached calls.” The pin has per-row `cached` / `llm_calls` and top-level `llm_calls: 6`, but no hit-rate / new-vs-cached summary. Combined with #1, a reader cannot recover true new-vs-cached for the pin without reconstructing run history.

**Evidence.** Payload keys in `checks/v1b-ladder.json`: `llm_calls`, `cap`, model fields, `judge`, `batched_sweeps`, `rows` — no `cache_hit_rate` / `new_calls` / `cached_calls`. Mechanics r1 #5 already flagged this; still open in `fix_plan.md` audit table as deferred.

**Why it matters for the goal.** Hygiene for later scoring reports; for this canary gate the stage counter and disk cache inventory are enough if read carefully.

**Confidence.** High.

**How to verify or refute.** Grep the next ladder/scoring JSON for hit-rate fields.

**Fix direction.** Emit `new_calls`, `cached_calls`, and `cache_hit_rate` from the canary loop (using client `cached` flags from a live run, not a merge).

### #4 H1-read cache is written but not replayed on the normal path - MINOR
**What's wrong.** H1’s canary body is on disk at `cache/llm/legal/read/4d55ac5d….json` with `setting: legal`, and the digest reconstructs from the current H1 prompt. But `OpenRouterLLM.chat` only reads cache for `write`/`query` unless `LME_REPLAY=1`. A future debug16/val80 H1 driver that calls the same client without replay will re-bill every item even though a file exists.

**Evidence.**
- Cache file exists; digest match confirmed for current `_sample_payload("H1-read")`.
- `lme/llm.py`: `read_from_cache = role in {"write", "query"} or (replay and …)`.
- Architecture text also says reader/judge are not disk-cached for the LME gate path.

**Why it matters for the goal.** Not a problem for “one canary done.” It becomes material when H1 scoring starts under the 300-cap — plan for either replay, a legal exception for `read` cache hits, or a call budget that assumes no H1 hits.

**Confidence.** High on mechanism; N/A until H1 sweeps exist (none found under `results/legal` for H1/C2/E3/E4/F2).

**How to verify or refute.** Second H1 canary without `LME_REPLAY=1`: expect `real: true` and stage +1. With replay: expect `cached: true`.

**Fix direction.** Decide before H1 debug16: enable read replay for `setting=legal`, or document H1 as uncached-on-purpose and size the remaining cap accordingly.

### #5 EVREC remains shape-only (degraded); H1 real canary would fail its own read markers - NOTE
**What's wrong.** Nothing mislabelled: every proxy/evrec row has `source: "EVREC-degraded"` and the note about no gold expected string. Live FakeLLM checks (venv) pass with `query_non_empty` / `read_markers`. Applying `_evrec_check` to the **canary** texts: C2/E3/E4/F2 pass; H1 fails (`Yes. "In the event…"` lacks `ANSWER`/`NOT_FOUND`/`EVIDENCE`). C2’s FakeLLM body is still the generic `fake search query`, not a contextual prefix — acceptable only because the path is explicitly degraded.

**Evidence.** `.venv` run of `run_method` fake/proxy for all five methods; `_evrec_check` on pin canary texts (H1 `read_fail`). Pin proxy notes all `EVREC-degraded`.

**Why it matters for the goal.** Proxy-ok must not be read as task-correct method behaviour. Canary smoke for H1 still looks like a grounded citation of the sample passage, which is enough for A15 wiring.

**Confidence.** High.

**How to verify or refute.** Re-run the EVREC-on-canary snippet above after any H1 prompt/format change.

**Fix direction.** Keep the degraded label into scoring manifests; tighten FakeLLM stubs / canary format only when end-to-end method pipelines exist.

### #6 Judge Ultra configured, never invoked; batched sweeps blocked - NOTE
**What's wrong.** Nothing wrong for this decision. Pin records `model_judge: nvidia/nemotron-3-ultra-550b-a55b:free`, `judge: single-mode-nemotron-ultra-canary-only`, `batched_sweeps: blocked_until_s06_validated`. No METHODS entry uses `role: "judge"`; no `cache/llm/legal/judge/`; canary roles are query×4 + read×1. A16 reading-check judging is correctly out of scope until s06 validates batched mode.

**Evidence.** Pin meta + row roles; `ls cache/llm/legal` has only `query/` and `read/`; `legal/v1b.py` module docstring states no debug16/val80 batched-judge sweeps.

**Why it matters for the goal.** Confirms the handoff instruction not to demand debug16/val80 LLM scores or judge canaries yet.

**Confidence.** High.

**How to verify or refute.** After s06: expect a judge canary row and non-null reading-check verdicts.

**Fix direction.** Add an explicit judge canary when batched mode is validated; then H1 debug16/val80.

## What I could not check
- **Live second canary / OpenRouter:** read-only, no API calls. Could not observe a `cached: true` flag on a live C2/E3 re-canary (disk + digest evidence is strong; flag evidence for a live hit is missing because the pin was merged). Residual risk: low for “cache file exists and keys match,” medium for “client will report cached on hit.”
- **End-to-end method pipelines** (chunk loops, retrieval fusion, multi-call iterative F2): `legal/v1b.py` only exercises fixed `_sample_payload` prompts. Residual risk: high that ladder trust ≠ scoring trust — exactly why stopping before debug16/val80 LLM scoring is right.
- **Whether day `count: 6` was typed by hand vs scripted:** git only shows the final replace. Residual risk: low (total matches 5+1 real VL calls).
- **System python without openai:** `import lme.llm` fails outside `.venv` (top-level `openai` import). Tests pass under `.venv` (`pytest tests/test_legal_v1b.py` → 1 passed). Residual risk: env-fragile imports for FakeLLM-only paths.

## Ambiguities and questions
1. **What is the pin?** Reading A: `212441` is the canonical assembled status of all five canaried methods after D10 — acceptable if labelled as such (#1 fix b). Reading B: every pin folder must be one live `ladder()` output — then #1 requires a live re-emit. Executor/human should pick before any EXPERIMENTS.md line cites `212441` as a single run.
2. **H1 cache policy for legal.** Reading A: follow LME (no read hits) and budget H1 as fully live. Reading B: allow read hits under `setting=legal` for the 300-cap. Decide before H1 debug16 (ties to #4).
3. **Done-test item 7** (“v1b arms with canaries, calls and cache rates; reading check on debug16 and val80”) is only half-met by design until s06. This audit’s decision (“stop before debug16/val80 scoring”) matches D8/D9 and `batched_sweeps: blocked_until_s06_validated`; do not treat missing reading-check scores as a failed done-test yet.

## Outside the inventory
- `results/legal/v1b/20261101_205523/` and `…/210030/` — earlier fake/proxy ladders with Gemma `model_canary` labels and null canaries; superseded (no Gemma in the pin). Pin hygiene only.
- `results/legal/v1b/20261101_210755/` and `…/212411/` — not named as the pin but required to explain #1 and the 6-call total; material.
- `cache/llm/legal/` — five files; digests for all five current method prompts reconstruct and exist (C2 = `c918eafd…`).
- No `results/legal/{C2,E3,E4,F2,H1}*/` debug16 or val80 trees — consistent with blocked scoring.
- `cache/legal/emb` and `cache/legal/rerank` — v1a embedding/rerank caches; unrelated to this LLM ladder.
- Prior mechanics audit `audits/2026-11-01-audit-base-v1b-mechanics-r1.md` (snapshot `c51f611`) — read last; its MAJOR #1 (C2 write) and #2 (day budget) are addressed in code/artifacts at this snapshot, with residual ledger caveats #1–#2 above.

## What I checked and found clean
- Snapshot SHA matches handoff; pin JSON byte-identical to `20261101_212441/ladder.json`.
- Five METHODS, one factor each (distinct prompts / roles); C2 is now `role: "query"` in code and in the pin (mechanics #1 fixed).
- FakeLLM/proxy: `.venv` live run — all five `llm_calls=0`, `real=False`; proxy notes `EVREC-degraded`; `tests/test_legal_v1b.py` passed.
- Stage accounting `6/300` matches 5 first canaries + 1 C2 re-canary; day file `2026-11-01` count 6; both ≪ A14 caps.
- All five pin canaries: `model=nvidia/nemotron-3.5-super-vl:free`, `note=executor-vl`, non-empty, `finish_reason=stop` in matching cache files; no Gemma substring in the pin.
- Cache `setting: legal` on every file; digests for C2/E3/E4/F2/H1 reconstruct from current prompts + sample payloads.
- C2 query-role canary text is cached under `cache/llm/legal/query/c918eafd…` (uncacheable write-role path gone; no `write/` dir).
- Judge Ultra present in pin meta; unused in rows; `batched_sweeps: blocked_until_s06_validated`.
- No v1b method confirm200 / debug16 / val80 LLM scoring artifacts (A17/A16 not claimed here).
- Canary open-coding (all five): C2 situating prefix; E3 three sub-questions; E4 hypothetical Knowledge clause; F2 two follow-up queries; H1 yes + quoted NDA span — all look like real attempts at the prompted task, not empties/errors/truncations.

TRUSTWORTHY WITH CAVEATS — five methods Fake→EVREC/proxy→VL-canaried at 6/300; stop before debug16/val80 LLM scoring is justified; pin is a merged ledger (#1).
Blocking: None.
Report path (executor to save): `spec/stages/s07-legal-retrieval/audits/2026-11-01-audit-experiment-results-v1b-r1.md`
