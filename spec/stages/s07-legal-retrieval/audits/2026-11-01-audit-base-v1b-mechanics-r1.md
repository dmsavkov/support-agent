sha256: 31af455ad6770e0cc7c34088518a0a313430f977c7f2e915fcaa9ed2f26d9f73

# audit-base audit - s07-legal-retrieval - 2026-11-01

Snapshot: commit `c51f611303cf829447569520bada6ae41ea866df` (HEAD matches handoff); runs `results/legal/v1b/20261101_210755` (pinned check twin); key artifacts `legal/v1b.py` (sha256 `4fcd5f4d…9221ca5a`), `tests/test_legal_v1b.py` (`b008a3fb…86557529`), `checks/v1b-ladder.json` (`5b28731c…4549c12c`, identical bytes to `results/legal/v1b/20261101_210755/ladder.json`, mtime 2026-11-01 21:07:55Z), `results/legal/_budget/v1b_calls.json` (`662126bd…4353a49f`, `{"calls":5,"cap":300}`), `cache/llm/legal/{query×3,read×1}` (all `setting: legal`, model VL free, mtime 21:07). Auditor model: inherit / Composer (cloud Task; `cursor-cloud/run-info` `originalModelName: null`). Round r1 of 3.

Purpose: independent check of v1b LLM ladder mechanics (FakeLLM → EVREC/proxy → one real canary per method; cache `setting=legal`; stage cap 300; no batched-judge scoring sweeps). Decision it feeds: can we trust those mechanics enough that later debug16/val80 scoring would be valid once s06 batched judging is validated?

Handoff note: executor-stated prerequisites and conclusions were treated as claims, not evidence. Orchestration has no dedicated “v1b mechanics” inventory block; the handoff adapted the metric/adapter inventory and named concrete paths — audit proceeded on that adapted scope.

## Verdict
**TRUSTWORTHY WITH CAVEATS** — FakeLLM/proxy/EVREC, VL canary wiring, role/prompt one-factor method specs, stage counter (5/300), `setting=legal` cache paths, and the batched-sweep block hold for the ladder itself; later debug16/val80 scoring is **not yet safe to treat as budget/cache-valid for C2**, and the shared UTC-day counter is not wired.

The successful pin `20261101_210755` / `checks/v1b-ladder.json` shows five methods, each with fake → proxy (note `EVREC-degraded`) → one real canary on `nvidia/nemotron-3.5-super-vl:free`, zero Gemma in those canary rows, `llm_calls: 5`, `batched_sweeps: blocked_until_s06_validated`. Query and read canaries landed under `cache/llm/legal/`. Two caveats matter for the decision: (1) C2-context uses LME `write` role while emitting freeform prefixes, so `cache_writable` refuses the body and **no `cache/llm/legal/write/` entry exists** — C2 will re-bill on every chunk if scaled; (2) plan.md says v1b shares `results/lme/_budget/budget_day.json`, but the five real canaries only updated `results/legal/_budget/v1b_calls.json` (day file still `2026-10-31` / 259). Neither is enough to call the ladder mechanics untrustworthy for Fake→proxy→canary, but both weaken “later scoring would be valid” under A14.

Blocking, in order of impact:
1. None.

## Issues

### #1 C2-context canaries are uncacheable under role=write - MAJOR
**What's wrong.** Method `C2-context` is registered with `role: "write"` and a freeform “contextual prefix” prompt. The shared client only disk-caches write outputs that parse as JSON (`lme.llm.cache_writable`). The real C2 canary text is prose, so it is not written under `cache/llm/legal/write/`. FakeLLM/EVREC still pass because FakeLLM’s write stub returns LME facts JSON and `_evrec_check` only requires JSON shape — a contract that does not match C2’s intended output.

**Evidence.**
- `METHODS["C2-context"]["role"] == "write"` and prompt asks for situating sentences (`legal/v1b.py` 35–42).
- Canary text: `"In the Merger Agreement between [Company Name] and … ordinary course pending closing."` with `cached: false` (`ladder.json` / `checks/v1b-ladder.json` C2 canary block).
- `cache/llm/legal/` has only `query/` (3) and `read/` (1); `write/` does not exist. The three query + one read cache bodies match E3/E4/F2/H1 canary texts exactly; none match C2.
- `cache_writable` (`lme/llm.py` 101–108): `if role == "write" and _parse_json_loose(text) is None: return False`.
- Proxy/EVREC for C2: `detail: "json_ok"`, `source: "EVREC-degraded"` — FakeLLM facts JSON, not a prefix.

**Why it matters for the goal.** A14 requires cached LLM arms and visible cache rates. LEGAL-METHODS C2 is ~1 call/chunk over debug16/val80 docs. Without write caching, C2 debug16/val80 would burn the 300 stage cap and invalidate “cached, canaried” scoring for that arm. Decision severity stays MAJOR (not BLOCKING): ladder wiring itself worked and other methods cache; C2 must be fixed before C2 scoring is trusted.

**How it arises.** Legal reused LME write-role caching rules built for JSON memory writers, while C2 is freeform prefix generation.

**Confidence.** High (missing write dir + non-JSON canary text + explicit `cache_writable` gate).

**How to verify or refute.** Re-read C2 canary text; `ls cache/llm/legal/write`. If a write cache file appears whose `text` equals the C2 canary and `setting=="legal"`, refute. If C2 is remapped to `query` (or cache rules allow non-JSON legal write) and a second identical canary reports `cached: true`, refute.

**Fix direction.** Use a cacheable role for C2 (e.g. `query`) or a legal-specific cache-writable path for freeform prefixes; align FakeLLM/EVREC checks with prefix shape, not LME facts JSON.

### #2 Shared UTC-day budget not updated by v1b canaries - MAJOR
**What's wrong.** Plan commits v1b to the shared day counter `results/lme/_budget/budget_day.json`. `legal/v1b.py` only maintains `results/legal/_budget/v1b_calls.json`. The five real canaries on 2026-11-01 did not move the day file (still dated 2026-10-31). Brief A14’s day rule (750 soft / 950 hard / free-only 200) is therefore not enforced by the v1b ladder path.

**Evidence.**
- `plan.md` “What is reused”: “v1b, later: `lme.llm` and the shared day counter `results/lme/_budget/budget_day.json`.”
- `legal/v1b.py` `_add_stage_calls` / `stage_calls_used` only touch `RESULTS/_budget/v1b_calls.json` (96–108); no `add_calls` / `budget_day` import under `legal/`.
- `results/lme/_budget/budget_day.json`: `{"day":"2026-10-31","count":259}`, mtime 2026-10-31 18:05Z; `v1b_calls.json` mtime 2026-11-01 21:07:55Z with `calls: 5`.

**Why it matters for the goal.** Later debug16/val80 real calls could stay under the stage 300 while overshooting the shared free-day rule that other tracks and trajectory audits rely on. Severity MAJOR for the decision (stage mechanics OK; cross-track day accounting not).

**How it arises.** Stage-local counter was implemented; day-ledger hook used by `lme.runner` was never called from `legal.v1b`.

**Confidence.** High on “not updated”; medium on whether executor intended stage-only accounting as a temporary deviation (no D-row in `fix_plan.md` records dropping the day counter).

**How to verify or refute.** After any new real v1b canary, diff `budget_day.json`. If `count` rises by the number of new real calls and day is UTC today, refute. If a `fix_plan` deviation explicitly replaces the day rule with stage-only accounting, demote to NOTE.

**Fix direction.** Call `lme.budget_day.add_calls` (and `ensure_room`) from the canary path, or record a dated deviation if stage-only is intentional — do not leave plan and code disagreeing silently.

### #3 Stale Gemma labels in code comment and older ladder runs - MINOR
**What's wrong.** Successful canaries are VL-only (D9), but `ladder()`’s docstring still says “optional one real Gemma canary”, and two earlier run folders still advertise Gemma as `model_canary` (with `canary: null`, so no real Gemma calls).

**Evidence.**
- `legal/v1b.py` 252–253 docstring: “optional one real Gemma canary each.”
- Constants: `EXECUTOR_MODEL` / `CANARY_MODEL` = VL free; `JUDGE_MODEL` = Ultra free; no Gemma ids (`legal/v1b.py` 21–29).
- `results/legal/v1b/20261101_205523/ladder.json`: `model_canary: google/gemma-3-27b-it:free`, all canaries null, `llm_calls: 0`.
- `…/20261101_210030/ladder.json`: `model_canary: google/gemma-4-31b-it:free`, canaries null, `llm_calls: 0`.
- Pin `…/210755` and `checks/v1b-ladder.json`: five VL canaries, no Gemma substring in canary `model` fields.

**Why it matters for the goal.** Risk of an agent pinning the wrong ladder folder or trusting the docstring over D9. Does not invalidate the successful pin.

**How it arises.** Model swap (D9) after earlier fake/proxy-only ladder dumps; docstring not updated.

**Confidence.** High.

**How to verify or refute.** `jq '..|.model?|strings' checks/v1b-ladder.json | grep -i gemma` — empty supports clean pin; if a successful canary row shows Gemma, promote.

**Fix direction.** Update docstring; treat `checks/v1b-ladder.json` / `210755` as the only pin; label older folders superseded.

### #4 Per-canary OpenRouter `Budget(STAGE_CAP)` does not accumulate - MINOR
**What's wrong.** Each `run_method(..., "canary")` builds a new `OpenRouterLLM` with a fresh `Budget(STAGE_CAP)`. Stage enforcement is only via `v1b_calls.json` checked at canary start. The in-client budget cannot stop a multi-call future sweep unless the same client instance is reused.

**Evidence.** `_client` always `Budget(STAGE_CAP)` (`legal/v1b.py` 125–133); `_add_stage_calls` only after each canary returns (`233–235`); cap raise only when `stage_calls_used() >= STAGE_CAP` before starting a canary (`187–188`).

**Why it matters for the goal.** Fine for one-call canaries; easy to under-enforce if debug16 loops call `_client` per item without reading `v1b_calls.json` every time (the current `run_method` does check — keep that invariant).

**Confidence.** High on mechanism; low on near-term exploit (current ladder is one call per method).

**How to verify or refute.** Inspect any future debug16 driver: if it bypasses `run_method` / stage file, promote.

**Fix direction.** Share one Budget or always gate on `stage_calls_used()` before every real chat.

### #5 Ladder report omits aggregate cache hit rate - MINOR
**What's wrong.** A14 asks every report to show cache hit rate and new vs cached calls. The ladder payload has per-row `cached` / `llm_calls` and top-level `llm_calls: 5`, but no hit-rate field. All five canaries are `cached: false` (first fill); four of five left disk entries.

**Evidence.** Payload keys in `checks/v1b-ladder.json` 1–14; no `cache_hit_rate` / similar.

**Why it matters for the goal.** Hygiene for later scoring reports; not a false number today.

**Confidence.** High.

**How to verify or refute.** Grep ladder JSON for hit-rate fields after the next report format change.

**Fix direction.** Add hit/miss totals when emitting ladder/scoring summaries.

### #6 Judge role configured but never canaried - NOTE
**What's wrong.** Judge is Ultra single-mode with empty fallbacks; no METHODS entry uses `role: "judge"`. H1 canary uses executor VL as `read`. This matches “no batched-judge sweeps until s06”, but judge canary wiring is unproven.

**Evidence.** `JUDGE_MODEL` / `_models_for_role("judge")` (`legal/v1b.py` 24–26, 111–114); all five canary `role` values are write/query/read; `judge: "single-mode-nemotron-ultra-canary-only"`.

**Why it matters for the goal.** Decision scopes ladder mechanics now and scoring validity after s06; judge canary is a prerequisite for A16, not for this Fake→proxy→executor-canary gate.

**Confidence.** High.

**How to verify or refute.** After s06, expect a judge canary row with Ultra and `note` containing judge-ultra.

**Fix direction.** Add an explicit judge canary when batched mode is validated.

### #7 EVREC is intentionally degraded and labels say so - NOTE
**What's wrong.** Nothing mechanically wrong: every method’s proxy/evrec path is tagged `EVREC-degraded` with note “no gold expected string for freeform legal canary prompts”. Checks are role-shape only (JSON / non-empty query / ANSWER|NOT_FOUND|EVIDENCE markers). Real H1 canary text (`Yes. "In the event…"`) would fail the read marker check if EVREC were applied to it — EVREC is only run on FakeLLM output.

**Evidence.** `_evrec_check` (`legal/v1b.py` 150–179); all five rows `evrec.source == "EVREC-degraded"`; H1 canary text lacks `ANSWER`/`NOT_FOUND`/`EVIDENCE`.

**Why it matters for the goal.** PROXY/EVREC here proves schema/wiring, not retrieval quality. Do not read “proxy-ok” as evidence that method outputs are task-correct.

**Confidence.** High.

**How to verify or refute.** Apply `_evrec_check` to each canary text; expect H1 fail, C2 fail (non-JSON), queries pass.

**Fix direction.** Keep the degraded label in scoring manifests; add gold-aware checks only when method pipelines exist.

## What I could not check
- **Re-run `tests/test_legal_v1b.py` in this audit VM:** `import lme.llm` fails with `ModuleNotFoundError: No module named 'openai'` (top-level import even for FakeLLM). Risk: low if CI/executor env has openai (handoff claims tests passed); residual risk that fake/proxy import path is env-fragile. Check: install openai or lazy-import OpenRouter symbols, then re-run the test.
- **Live OpenRouter / second canary:** read-only, no API calls. Could not confirm fallback Ultra path or that a repeat query canary returns `cached: true`. Risk: medium for cache-hit claims beyond first fill. Check: dry re-canary E3 with same prompt under `setting=legal`.
- **Full method pipelines (retrieval + chunk loops):** `legal/v1b.py` only runs prompt canaries on fixed `_sample_payload` strings. Risk: ladder trust ≠ end-to-end C2/E3/E4/F2/H1 scoring trust. Check: when debug16 drivers land, audit those separately (results-audit).
- **HTTP call count vs stage counter under VL→Ultra fallback:** all successful canary `model` fields are VL; no fallback evidence in the pin. Risk low for this run.

## Ambiguities and questions
1. **Day budget ownership.** Reading A: plan is binding → #2 stays MAJOR until wired. Reading B: stage-only `v1b_calls.json` is enough for s07 → needs an explicit `fix_plan` deviation; then #2 demotes. Executor/human should decide before debug16 real volume.
2. **C2 role.** Reading A: keep `write` and change cache rules for legal freeform. Reading B: map C2 to `query` so existing cache works. Either fixes #1; mixing FakeLLM JSON EVREC with freeform C2 is the hazard either way.
3. **Inventory.** No orchestration subsection for “v1b mechanics audit”; this r1 used the handoff-adapted list. If r2 is needed, add a real inventory block to avoid CANNOT JUDGE on process grounds.

## Outside the inventory
- `results/legal/v1b/20261101_205523/` and `…/210030/` — earlier fake/proxy ladders with Gemma canary *config* and null canaries; superseded by `210755` / `checks/v1b-ladder.json`. Matter for pin hygiene (#3).
- `results/lme/_budget/budget_day.json` — not listed in handoff scope; material to #2 and plan A14.
- `cache/llm/legal/` **is** present (handoff said “if present”); four files as above. No `cache/llm/legal/write/`.
- No `results/legal/**/debug16` or `val80` trees for C2/E3/E4/F2/H1 — consistent with “no batched scoring sweeps yet.”

## What I checked and found clean
- Snapshot SHA matches handoff; `checks/v1b-ladder.json` byte-identical to `20261101_210755/ladder.json`.
- Five METHODS each change one intended prompt factor; roles are write / query / query / query / read as designed; target_fc declared per arm.
- FakeLLM class has no HTTP client use; `http_calls` stays an unused counter; proxy mode only constructs FakeLLM (`legal/v1b.py` 193–216).
- Proxy and evrec rows all carry `EVREC-degraded`; fake/proxy `llm_calls: 0` on every method in the pin.
- Stage budget file `calls: 5` equals sum of canary `llm_calls` and top-level `llm_calls`; `cap: 300`.
- All five real canaries: `real: true`, `model: nvidia/nemotron-3.5-super-vl:free`, `note: executor-vl`; no Gemma in successful canary rows.
- Payload records `model_executor` VL, fallbacks Ultra, `model_judge` Ultra, `batched_sweeps: blocked_until_s06_validated`.
- Cache entries for E3/E4/F2/H1 all have `"setting": "legal"` and matching canary texts; finish_reason `stop`.
- No v1b debug16/val80 scoring artifacts under `results/legal` for these methods.
- Canary texts are non-empty and not obviously truncated at the 1000-char ladder clip for these short samples.
