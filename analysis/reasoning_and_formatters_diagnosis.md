# Reasoning & Formatter Diagnosis

**Date**: 2026-11-29  
**Scope**: 0-call diagnosis of (1) whether “reasoning” arms actually applied model reasoning via API, and (2) which input formatters/pack-format variants were tried and what they showed.  
**Method**: Code inspection + manifest/metrics/prediction artifact inspection. No new LLM calls. No files modified except this report.

---

## 1) Was reasoning actually applied, or only a prompt cue?

### Short answer
**API-level reasoning was requested in the inspected REASON runs, but actual reasoning-token usage is not verifiable from saved artifacts.** The runs are **not proven to be “prompt cue only”**, but they are also **not proven to have produced reasoning tokens**. Treat val40/small deltas as “reasoning requested, effect unverified”.

### Evidence

#### Code: request construction
- `lme/llm.py` `_create` builds OpenRouter chat requests:
  - if `enable_reasoning=True`: `extra_body={"reasoning":{"enabled": True, "max_tokens": int(reasoning_max_tokens)}}`
  - else: `extra_body={"reasoning": {"enabled": False}}`
  - on 400 with `"reasoning"` in error: retries with `omit_reasoning_body=True` (no reasoning body).
- `OpenRouterLLM.complete()` passes `enable_reasoning` / `reasoning_max_tokens` through; cache key includes them (`enable_reasoning`, `reasoning_max_tokens` when enabled). This prevents reasoning-on/off cache collisions.
- `FakeLLM` discards these args (fake path irrelevant for real reasoning check).

#### Code: response/usage logging (instrumentation gap)
- `lme/llm.py` parses usage as:
  - `tokens_in = usage.prompt_tokens`
  - `tokens_out = usage.completion_tokens`
- It **does not** read `usage.completion_tokens_details.reasoning_tokens` (or any reasoning-token field).
- Cache stores `usage.prompt_tokens/completion_tokens` only. `calls.jsonl` records role/qid/model/real/retrieve/ts, not token usage. Predictions store `tokens_in/tokens_out/finish_reason` only.
- Therefore saved artifacts cannot show “zero reasoning tokens”; they show **reasoning tokens unrecorded**.

#### Run manifests (reasoning requested)
| Run | enable_reasoning | reasoning_max_tokens | real_calls | replay_only |
|---|---:|---:|---:|---:|
| `S12-REASON-CUE__mini` | true | 800 | 50 | true |
| `S12-REASON-CUR__mini` | true | 800 | 46 | true |
| `S13-REASON-CUE__debug8` | true | 800 | 15 | true |
| `S13-REASON-CUE__val40` | true | 800 | 72 | true |

Both CUE and CUR manifests inspected have `enable_reasoning=true`. So “CUE” is not evidence of prompt-cue-only at API layer.

#### Predictions (weak indirect signals)
Sampled `S13-REASON-CUE__val40` predictions:
- have `reasoning: True` (internal prediction field/flag, not usage evidence)
- `reader_raw` is short `ANSWER/EVIDENCE` with no visible reasoning trace
- `tokens_out` small (e.g. 153, 210, 178 on sampled rows)

These are weak signals against large visible reasoning output, but they do **not** prove reasoning tokens were zero because OpenRouter reasoning tokens may be accounted separately and are not logged here.

#### Val40 results (small delta, unverified cause)
| Arm | Accuracy | Correct/N |
|---|---:|---:|
| `S13-TEMP__val40` | 0.85 | 34/40 |
| `S13-CON__val40` | 0.80 | 32/40 |
| `S13-REASON-CUE__val40` | 0.775 | 31/40 |
| `S13-SCRATCH-SOFT__val40` | 0.775 | 31/40 |
| `S13-COMB__val40` | 0.75 | 30/40 |
| `S13-CUR-RERUN__val40` | 0.75 | 30/40 |

REASON-CUE is +1 over CUR-RERUN on val40, but val40 was selection-contaminated for TEMP (s13 fix_plan). Regardless, the delta is small and cannot be attributed to actual reasoning without token-usage verification.

### Verdict
- **Prompt-cue-only?** Not supported by code/manifests; API reasoning was requested.
- **Reasoning actually applied?** **Unverified.** No `reasoning_tokens`/`completion_tokens_details` logging.
- **Val40 tie/+1 means nothing definitive about reasoning?** Correct - effect is unverified due to instrumentation gap and small/contaminated context.

### 0-call checks / fixes to do now
1. **Add usage logging** in `lme/llm.py`: capture `usage.completion_tokens_details.reasoning_tokens` (and raw usage dict) when present; persist in cache, call records, predictions/manifests summary.
2. **Audit existing caches/logs** outside repo if any raw OpenRouter responses were cached with full usage (check local cache dirs used by LLMCache). Current repo artifacts are insufficient.
3. **Mark REASON arms as “reasoning requested, usage unverified”** in findings/ledger until backfilled.
4. **Do not rerun just to check**; first instrument, then if needed run a tiny paid/controlled probe with full usage logging.

---

## 2) Better-formatted input: which formatters were tried, and what happened?

### Short answer
We have tried **pack ordering/format controls** (`order=relevance|chrono|chrono_desc/newest`, `position_edges/F-POSITION`, `F-DATES` gate, `dedupe_session`, `user_turns_only`, JSON rendering), and prompt-level “chronological with ISO date headers” instructions. The main explicit formatter experiment was **A73 (chrono order + F-DATES)**, which was **much worse** than A72 on hard30 (10/30 vs 16/30). No S13 “F1/FMT” formatter run was found. The three variants proposed (chronological+dates, +dedupe, +latest-value marking) are mostly 0-call replayable, but “dates” is largely already the default render format.

### What the pack builder actually does (`lme/prompts.py`)

- `render_item` (non-JSON): always emits `[id={item.item_id} | {item.date_label}]` header, plus optional `[superseded on ...]`, then value. **Date headers are default in normal text packs.**
- `order_items`: `relevance` sorts by score desc; `chrono_desc/newest` reverse by (date,item_id); default `chrono` ascending by (date,item_id).
- `assemble_memory`:
  - `dates` accepted: `None/False/""/"F-DATES"/True/"true"`. Unknown values raise. It does **not** remove date headers; it’s a config gate.
  - `dedupe_session=True`: keeps best-scoring item per `session_id` (session-level dedupe, 0 LLM calls). Not near-duplicate passage dedupe.
  - `user_turns_only=True`: strips `Assistant:` lines.
  - `as_json` / `format=F-JSON`: JSON array of records.
  - `position` / `order=F-POSITION`: edge-position ordering by relevance.
- Prompt text: `TEMP_V1` and `INSTR_TEMPORAL_*` say “memory is chronological with ISO date headers...”; this is instruction text, separate from pack layout.

### Formatter/assembly variants found

| Variant | Mechanism | Calls | Status/Evidence |
|---|---|---:|---|
| Relevance order | `order=relevance` (A72 default) | 0 | A72 baseline; hard30 16/30 old judge, 11/30 new abstention rule in s12 rescore. |
| Chronological order + F-DATES | A73: `order=chrono, dates=F-DATES` | 0 | **Bad on hard30**: 10/30 (0.333), real 34 calls, run `A73/20261106_103556`; method card says “−6, 1/7 vs A72”. |
| Chronological desc/newest | `order=chrono_desc/newest` | 0 | Supported in code; no highlighted S13 result found in this pass. |
| Position/edge ordering | `F-POSITION`/`position` | 0 | Supported in code; historical arms exist in repo (not fully audited here). |
| Session-level dedupe | `dedupe_session=True` | 0 | Supported in code; keeps best item per session. Not near-duplicate text dedupe. |
| User-turns-only | `user_turns_only=True` | 0 | Supported in code. |
| JSON pack | `format=F-JSON` / `methods.json` | 0 | Supported in code; A72-json family exists historically; not the same as “better formatted chronological text”. |
| Temporal prompt cue | TEMP prompt says chronological/date-aware | 0 | Prompt-level; S13 TEMP val40 34/40 but selection-contaminated; fresh-v1 NO under frozen rule (fragile). Not a pack formatter. |
| Near-duplicate passage dedupe | not implemented as text-sim dedupe in `assemble_memory` | 0 (if implemented cheaply) | **Not tried/found**. |
| Latest-value marking | needs extraction/state tracking | extraction calls | **Not tried as formatter**; closer to theme 2/write-time or extract-then-compose. Defer. |

### A73 details (main observed formatter result)
- Config: `configs/archs/A73.yaml` - parent A72, `order: chrono`, `dates: F-DATES`, same retrieval stack.
- Results (`results/lme/A73/*/metrics.json`):
  - `20261105_124343`: n=3, acc=1.0, real=0 (smoke/fake-looking)
  - `20261105_152331`: n=3, acc=1.0, real=0 (smoke/fake-looking)
  - `20261106_103556`: n=30, acc=0.3333, real=34 (real hard30 screen) - **10/30**
- Method card: `context/v3/method-cards.md` lists A73 as “chronological order + date headers”, 10/30 (−6, 1/7).

### Interpretation / caveats
- **Chronological+dates already mostly default**: non-JSON packs already include `[id | date]` headers; A73 mainly changes order from relevance to chrono. The bad result is evidence against naive chrono ordering on this retrieved set, not evidence against date headers.
- **Session-level dedupe != near-duplicate passage dedupe**. The proposed “plus dedupe” needs definition; existing `dedupe_session` is coarser.
- **Latest-value marking is not a cheap formatter** if it requires identifying updates; it crosses into extraction/state logic and can introduce (c)/(d) extraction errors.
- **Formatter effects interact with retrieval**. On frozen packs, replay is 0-call and isolates formatting. On live retrieval, order/format can change truncation/attention.

### Recommended 0-call formatter matrix (frozen packs)
1. **Baseline**: current pack as-is.
2. **Chrono+explicit date headers**: ensure stable per-session headers (`[sid | date_start-date_end | session_date]`) and chronological order; 0 calls.
3. **Chrono+headers+session-level dedupe**: existing `dedupe_session` or improved variant; 0 calls.
4. **Chrono+headers+near-duplicate passage dedupe**: cheap text similarity/minhash; 0 calls, but add artifact logging.
5. **Latest-value marking**: defer; only after extraction bucket fixes, and treat as theme 2.

For each: report overall, by question_type, `_abs`, and per-question diffs vs baseline on frozen pack.

---

## Bottom line

1. **Reasoning**: requested by API/config in inspected REASON runs (`extra_body.reasoning.enabled=true`, manifests show enabled). **Not verifiable as actually used** because reasoning-token usage is not logged. Do not interpret small val40 delta as reasoning effect yet.
2. **Formatters**: pack builder supports order/dates gate/dedupe_session/user_turns_only/JSON/position. A73 (chrono+F-DATES) was **10/30 on hard30**, much worse than A72. Date headers are already default in text render; “near-dup passage dedupe” and “latest-value marking” were not found as completed formatter experiments. Latest-value marking should be deferred to extraction/theme 2.