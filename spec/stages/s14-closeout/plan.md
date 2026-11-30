# plan — s14-closeout

**Status: FROZEN 2026-11-30 (Dmitry confirmed in chat, 15:35 MSK, with the tier re-plan below).** This file is not edited again; changes go to `fix_plan.md`.
**Start commit:** `<set-in-freeze-commit>`. Branch `cursor/s14-closeout-plan-9e75`, master base `c3bbac0`, baseline `pytest`: 207 passed, 1 skipped.
**Reads with:** `brief.md` (wins on conflict), `fix_plan.md` (wins over this file), `methods.md` (per-method detail), `orchestration.md` (agents, audits, day order).
**Owns:** layout, sets, schemas, commands, frozen decision rules, step list, test list. Does not restate goals or method rationale.

## 1. Tiers, phase map, day plan

**Hard cap: 7 quota days (UTC 2026-11-30 … 2026-12-06), about 6,300 requests including judge calls and gates** (900/day, 100 reserve; Dmitry, chat 2026-11-30 15:35 MSK). Day 7 (2026-12-06) is reserved for Phase 6. Tier 1 must finish; Tier 2 fills the remaining budget **in the listed order** and is cut from the bottom if the phase-end re-estimate says Tier 1 + Tier 2 will not fit (Dmitry is told in that day's status note); Tier 3 is recorded as deferred with its reason and does not run unless Dmitry reopens it.

| Tier | Items | Req (central) |
|---|---|---|
| **1 — must finish** | Phase 0 (0 req); R3 probe; R1 (CUR, NEM + ERN, fresh_v2) + **ERN replicate 2**; R2 Ernie cores; S2 oracle-at-same-k and S3 noise curve (+30k, +100k) on **both readers**; Phase 6 headline rerun on fresh_v2 (HL1 ×2, with the arms listed in §7) | ≈ 2,600–3,000 |
| **2 — fill in this order** | (a) X1, (b) X2, (c) X5, (d) X6 (ERN extractor; X8 is therefore built in); (e) Q1–Q8 **retrieval-recall screen** (0-call except Q2/Q6/Q8 planner calls), then only the **top 2–3 query arms** go to the reader; (f) G3 + G0 agent arms; (g) R4 low reasoning level on dev sets, only if R3 shows `reasoning_tokens > 0`; (h) S4 retrieval-recall screen on chunked units only if V6 flags truncation, reader run only if the screen shows a gain | ≈ 3,000–3,300 |
| **3 — deferred, reason recorded** | G1a/G1b, G2 (budget; G3/G0 cover the agent question first); C1 chained reading (budget; whole-history reads cost 10+ calls per row); X3, X4, X7 (budget; after X1/X2/X6 show whether extraction helps at all); W1 A61 Ernie writer (budget); R4 high level (budget; only low is run); S3 1M noise point (budget and latency); S5 many-questions-one-context (budget); L1/L2 low-priority replays (budget); NEM-extractor variants of X methods (budget) | 0 |

Deferred rows appear in `fix_plan.md` §F as `deferred — budget (tier 3)`; they are not "refuted".

| Phase | Steps | Gate before next | Req (central) |
|---|---|---|---|
| P0 (0 req) | S0 plan, S1-0 … S1k below | GATE P0 (`orchestration.md` §2) | 0 |
| P1 Ernie (T1) | R3 → gates → R1 + ERN rep2 → S2-ERN → R2 → S3-ERN | audit-experiment-results P1 | 1,300–1,500 |
| P2 both readers (T1) | S2-NEM → S3-NEM; Day-by-day re-estimate | audit-experiment-results P2 (saturation table) | 500–650 |
| P3 (T2) | X5 → X1 → X2 → X6; Q screen → top 2–3 query arms → reader; R4-low; S4 screen | audit-base per new path | 2,200–2,500 |
| P4 (T2) | G0, G3 | audit-base (controller plants) | 450–600 |
| P6 (T1, day 7) | HL1 ×2, ledger, report | audit-experiment-results + blind-rater; audit-trajectory close | 1,100–1,400 |

(The old P5 chain phase is Tier 3 and is not run.) Day plan (UTC days; every day starts with `s14_preflight`, an `approvals.json` entry and a status note):

| Day | Date | Content |
|---|---|---|
| 1 | 2026-11-30 | Phase 0; R3; ERN/NEM gates; R1 as quota allows |
| 2 | 2026-12-01 | R1 finish + ERN rep2; S2-ERN; R2 |
| 3 | 2026-12-02 | S3-ERN; S2-NEM; S3-NEM; re-estimate → Tier 2 start |
| 4 | 2026-12-03 | Tier 2 (a)–(c) |
| 5 | 2026-12-04 | Tier 2 (d)–(e) |
| 6 | 2026-12-05 | Tier 2 (f)–(h); cut line; final re-estimate; freeze Phase 6 arm list |
| 7 | 2026-12-06 | Phase 6 only; report |

If ERN disappears (orchestration §4) its arms are PAUSED and their slots go to the next Tier-2 item; Tier 1 is then re-derived with NEM-only arms plus the recorded PAUSED list. Per-arm costs are measured on the first completed arm and the phase-end estimate is re-issued from them.

## 2. Sets

All set files are JSON lists of qids (the repo's `--set` shape). All live in `spec/stages/s14-closeout/artifacts/` unless noted.

| Set | Source | Status label | Use |
|---|---|---|---|
| `fresh_v2` | procedure below | clean | headlines (R1, S2, HL1, final R4 config); never for tuning |
| `fresh_v2_s`, `fresh_v2_m` | split of `fresh_v2` | clean | S rows / M rows |
| `fresh_v2_noise40` | seeded stratified 40 of `fresh_v2` (20 S + 20 M, drawn in S1g) | clean | S3 noise points (both readers); S2/R1 use all 70 |
| `m_union61` (`sets/`) | existing | selected (all 61 are in hard30 ∪ val40) | dev / screening, M |
| `pool120_minus_hard30_mini` | `sets/s08_pool120.json` minus hard30, mini | selected (TEMP selected on pool120) | dev / screening, S |
| `deep_gold_a75` (s13 artifacts) | existing | selected | D2/X-screen subset (n=12) |
| `hard30`, `mini`, `overabs23` | existing; `overabs23` = the 23 qids in `spec/stages/s12-reader-abs/artifacts/followup-nemotron-noise23.jsonl` (written to `artifacts/overabs23.json` by `scripts/s14_build_dev_sets.py`, count asserted = 23) | diagnostic (Nemotron-selected) | never a headline |
| `fresh_v1`, `fresh40` | existing | retired / contaminated | dev only; labelled in the ledger |

### fresh_v2 procedure (`scripts/s14_build_fresh_v2.py`, 0 calls, blind to outcomes)
1. Candidates = every qid in `sets/full500.json` that passes `lme.leak_guard.overlaps` (exact and `_abs` twin) against `pool120, hard30, mini, val40, union61, heldout110, fresh_v1`. Measured today: **175 candidates** (temporal 47, multi-session 43, single-session-user 27, knowledge-update 27, single-session-assistant 20, preference 11), **5 of them `_abs`** (all 5 have a clean base partner).
2. Held-out ids are read only inside `leak_guard`; the script prints counts, never ids from that set.
3. Draw **N = 70** (35 S + 35 M, disjoint qids; S and M share the 500 question ids, so a qid is used in one setting only → independent rows). Include **all 5 clean `_abs`** (3 → M, 2 → S, seeded), then fill by proportional allocation per question type (largest remainder, same as `s13_fresh_v1_select.py`), seeded sample inside each type, `SEED = 20261201`. Preference gets ≈ 4 per setting.
4. Output: `fresh_v2_qids.json`, `fresh_v2_s.json`, `fresh_v2_m.json`, `checks/fresh-v2-selection.json` (type mix, `_abs` count, seed, candidate counts, sha256 of each file), `checks/leak-guard-report-fresh-v2.md`.
5. `lme/leak_guard.py`: after the freeze commit add `fresh_v2` to `BAN_NAMES` / `ban_sets()` / `known_sets()`, and add `require_guard(name)` so every `fresh*` set name is guarded inside `lme/` (today that rule lives only in `scripts/s13_replay.py`; `s14_replay.py` must call the shared function). `assert_disjoint(..., exclude={name})` skips the set's own ban entry, so the frozen set is still checked against all *other* ban sets; `test_s14_fresh_v2` uses this form. Within `fresh_v2` an `X` / `X_abs` pair is allowed (documented: they share a haystack, so rows are not independent; pooled tests dedupe by base id).
6. **Gate A9:** `lme.leak_guard.assert_disjoint(fresh_v2, ...)` must pass before any pack build is *scored*; the report is committed first.

**`_abs` consequence (fix_plan SC-1).** The brief's "≥ 12 `_abs`" cannot be met: 30 `_abs` exist in S, 25 are banned, 5 remain. The `_abs` guard on fresh_v2 is therefore descriptive (n = 5). The A6 clause "no `_abs` OVER-ANS regression > 1" is checked on fresh_v2 (5 rows) and on a pooled dev `_abs` board (all 30 minus banned-held-out-free reporting only on dev ids) as a labelled diagnostic.

### Packs (0 calls) — `scripts/s14_pack_builder.py`
- Builds reader packs by calling `lme.pipeline.run_pipeline` with the production methods dict of the named arch and an `NoLLM` object whose `chat` raises. Any LLM call aborts the build and the manifest records `llm_calls = 0`.
- **Verified 2026-11-30:** for 3 qids of `fresh_v1`, `assembled.memory_text` equals the saved A72 `prompts.md` memory byte for byte, 0 calls, 0.1 s/qid. Step S1h repeats this on ≥ 10 qids per arm (A72-S, A72-M, A75-M) as a **reproduction test** and refuses to build if any differ.
- Output is a run-like folder `results/lme/S14-PACK-<arch>__<set>/<ts>/` with `prompts.md`, `predictions.jsonl` (qid, gold ids, `reader_context_ids`, no answers), `manifest.json` (`mode: pack-only`, `real_calls: 0`). The ledger builder never counts a `pack-only` folder as an accuracy run.
- **M history:** `json.load` of `data/longmemeval_m_cleaned.json` (2.7 GB) is killed by the 14.6 GB limit (reproduced 2026-11-30). Build `data/bench/m_fresh_v2.json` by streaming with `ijson`, as `scripts/s11_build_m_sets_benches.py` does (refuses held-out ids; run twice, outputs must be identical).
- **Oracle-at-k packs (S2):** same builder, `mode=oracle_at_k`: all gold sessions (from `answer_session_ids`), then top-ranked non-gold sessions from the same ranking until the method's `k` sessions **and** its token count (± 5 %) are matched; same render order as the method (relevance). `_abs` rows keep the method pack (no gold). Stored with the fields `method_pack_ids`, `oracle_pack_ids`, `n_gold_in_method_pack`.
- **Noise packs (S3):** gold sessions fixed at their oracle-pack rank; add non-gold sessions (seeded, by descending retrieval rank, not random) until +30k and +100k reader tokens; optional ~1M point only if `V12` and ≤ 40 req.
- **Gold-pack status** (ALL / PARTIAL / ABSENT) from `analysis.s10.gold_mark`, retrieval-only, written beside each pack set.

## 3. Layout (new files; existing files change only as listed)

```
lme/llm.py            additive: CallRecord + LLMResult gain reasoning_tokens, raw_usage, provider,
                      attempts, flags; cache blob stores raw usage; real_calls_by_role gains
                      extract/agent/chain/topic; per-call timeout + max_attempts args; refuse
                      LME_ALLOW_PAID truthy when s14 mode is on; no behaviour change for old arms
lme/leak_guard.py     add fresh_v2 (after freeze)
lme/s14_log.py        pydantic models: CallLog, QueryPlanLog, ExtractLog, AgentStepLog (§4)
lme/s14_extract.py    X1-X4, X7 prompts + parsers + row model + deterministic latest-value code
lme/s14_query.py      Q1-Q8 planners (predicted type, templates, HyDE-voice, entity sweep, profile pack, D-TIME real window)
lme/s14_agent.py      controller G0-G3 (tools, step cap, answer gate, failure buckets)
lme/s14_chain.py      C1 chunker + chained reader
lme/s14_stats.py      sign test, noise floor, labels, paired tables, STD-ACC / STD-COST, Pareto data
scripts/s14_build_ledger.py        V1/V2/V3 -> findings-ledger.json/.md, judge-rule ledger
scripts/s14_fallback_count.py      V5
scripts/s14_truncation_audit.py    V6 (embedder tokenizer; per arm and unit)
scripts/s14_d2_rebuild.py          V7/V8
scripts/s14_reports.py             V9, S1 curves (3 measures, per type, S and M)
scripts/s14_build_fresh_v2.py      V10 selection + guard report
scripts/s14_pack_builder.py        packs, oracle-at-k, noise packs (0 calls)
scripts/s14_judge_packet.py        V11 (writes analysis/judge_validity/checks/<id>/ per its README schema)
scripts/s14_context_limits.py      V12 (OpenRouter /models metadata, no completion)
scripts/s14_preflight.py           ledger + approvals + reserve check; ERN metadata check; writes checks/preflight-<ts>.json
scripts/s14_replay.py              reader-only arms on saved packs; ERN + NEM; STD-COST rows; wraps s13_replay logic
scripts/s14_build_dev_sets.py      overabs23.json (23 qids from the s12 noise follow-up)
scripts/s14_method_status.py       checks fix_plan §F lists every methods.md id (A10)
scripts/s14_summarize.py           per-arm STD-ACC + STD-COST tables, Pareto CSV/PNG
configs/archs/S14-*.yaml           one per arm that needs a runner arch (ERN readers have fallbacks: [])
tests/test_s14_*.py                see §8
spec/stages/s14-closeout/
  artifacts/ checks/ audits/ findings-ledger.md findings-ledger.json closeout-report.md
  checks/status-<YYYY-MM-DD>.md   daily status note (orchestration.md §10)
```

Run folders: `results/lme/<arch>/<YYYYMMDD_HHMMSS>/` as in `ARCHITECTURE.md`; every s14 run folder also holds `calls.jsonl` with the §4 schema.

## 4. Logging schema (V4; lands before any scored call; A3)

`calls.jsonl`, one JSON object per **HTTP attempt** that returned a usable body, plus one per failed attempt with `ok=false`:

```json
{"run_id":"", "arm":"", "qid":"", "role":"read|judge|extract|query|topic|agent|chain|write",
 "step":0, "model_requested":"", "model_served":"", "provider":"",
 "ok":true, "http_status":200, "attempt":1, "real_call":true, "cached":false,
 "finish_reason":"stop", "latency_ms":0.0,
 "tokens_in":0, "tokens_out":0, "reasoning_tokens":0, "raw_usage":{},
 "reasoning_requested":"off|on|effort:<x>", "reasoning_body_dropped":false,
 "text_source":"content|reasoning_fallback", "flags":[]}
```

- `reasoning_tokens` = `usage.completion_tokens_details.reasoning_tokens` (or the provider's equivalent) else `null` (never 0 by default; `null` ≠ 0).
- `reasoning_body_dropped=true` when the 400 "reasoning" retry path ran (silent retry today).
- `text_source="reasoning_fallback"` when `_message_text` returned `message.reasoning` because `content` was empty. Such rows are flagged and excluded from accuracy tables unless the arm declares reasoning-as-answer.
- `model_served` must start with `model_requested` stem for ERN arms (`baidu/ernie-5.5-flash-preview`); otherwise the run is marked `INVALID_MODEL` and A7 fires.
- Attempts: `attempt` and the day ledger split **usable** calls (what `budget_day.json` counts today) from **attempts** (`checks/attempts-<date>.jsonl`). The preflight uses `max(usable, attempts − 429-only attempts)` as today's spend.
- Query plan log (`query.jsonl`): `{qid, method, predicted_type, plan, parse_ok, fallback:bool, fallback_reason, queries[], date_range, window_days}`. **Fallback rows are never counted as the method.** `predicted_type` comes only from rules or a model call, never from `question_type` (planted bug 3).
- Extract log (`extract.jsonl`): `{qid, session_id, batch_id, input_chars, prompt_sha, output, rows[], quote_valid[], n_none, finish_reason}`; full input text stored once per prompt sha in `extract_inputs/`.
- Agent log (`agent.jsonl`): per step `{qid, step, tool, args, result_tokens, refused, refusal_reason}`; per question `{bucket, answered, cap_hit, evidence_session_ids}`.
- Reader/judge rows keep today's `predictions.jsonl` fields plus `served_model`, `reasoning_tokens`, `gold_pack_status`, `setting`, `set_status`.

**V4 smoke gate (fake):** a fake-LLM run emits every field; `tests/test_s14_logging.py` fails if any is missing. **Real smoke:** first real smoke3 per new path (audit-base trigger) must show raw usage present and `model_served` populated.

## 5. Budget protocol (every step)

1. `scripts/s14_preflight.py --step <id> --estimate <n>`: reads `budget_day.json`, `approvals.json`, `attempts-<date>.jsonl`; refuses if `spent + estimate > min(approved_cap, 1000) − 100`. Prints remaining and writes a JSON record.
2. Approvals: the code enforces `soft_cap = 750` (`lme/budget_day.py`), stricter than orchestration §3 ("above 900"). So any planned day above 750 needs `{date: cap}` in `results/lme/_budget/approvals.json` plus an approval line in `fix_plan.md` §D. Dmitry's confirmation of this plan (E5) is that authority; the executor writes the entry at the start of each day, with the line in §D, and still plans ≤ 900.
3. Runs: `LME_ALLOW_PAID` must be unset or `0`; `LME_REPLAY=1` only for replay arms; clean git tree before any `real` mode run (existing gate), so commit after every arm.
4. After every arm: commit run folders + ledgers, update `checkpoint.json` in `checks/` (`arm, run_id, completed_qids, next_qid`), then continue.
5. ERN pacing: shared `_FREE_MIN_INTERVAL_S = 3.5`; 429s are logged separately from failures; `reader.fallbacks: []` in every ERN arch; ERN halt rule: `orchestration.md#ernie-halt`.
6. Long calls (X5 batches, G1b, C1 chunks up to ~100k tokens): `timeout_s` and `max_attempts` become per-call arguments (default unchanged: 120 s / 10 attempts for `:free`). Long-context roles use `timeout_s = 600`, `max_attempts = 3` so a stuck call cannot burn ten attempts.

## 6. Frozen decision rules (A6 made operational)

- **Noise floor** `floor(n) = 0.082·n` (n = number of paired rows). This equals the brief's anchors at n = 61 (> 5) and is stricter at n = 40 (≥ 4 instead of ≥ 3). n = 35 → floor 2.87, so net ≥ 3 is above it; n = 70 → net ≥ 6; n = 105 → net ≥ 9. "Above noise floor" always means net **strictly greater** than `0.082·n` (real number); "not above" (net ≤ `floor(n)`) is the falsifier side.
- **Sign test:** exact two-sided binomial on discordant pairs (as in s13: 2W/9L → p = 0.065). Ties dropped.
- **Labels (per arm vs its named baseline, same set, same judge rule):**
  - *confirmed:* net > floor(n); p < 0.10; same sign in both replicates; `_abs` OVER-ANS regression ≤ 1; all auditors' validity checks closed; set status clean.
  - *directional:* net > floor(n) and positive, but fails p, replication, or set is "selected".
  - *refuted:* net ≤ 0, or net ≤ floor(n), or a pre-registered falsifier fired. A selected-set result can never be better than *directional*.
- **Saturation (S2), tightened:** per (set, k, type) cell, *saturated* only if the exact 90 % upper bound of (oracle − method) is ≤ floor(n) **and** the retrieval ceiling (rows whose method pack lacks ALL gold) is reported. If the ceiling itself is ≤ floor(n), the cell is labelled "ceiling-limited: cannot refute saturation". "Not significantly different" alone never confirms F1.
- **R1 → F3 falsifier (pre-registered):** ERN − NEM net ≤ `floor(n)` (n = 35 → net ≤ 2) on the S rows of fresh_v2 → F3 refuted on S; the same rule on the M rows → F3 refuted on M. One rule, no separate numbers.
- **Replicates:** the Phase-1 R1 runs on fresh_v2 (NEM and ERN, CUR) are **replicate 1**; an ERN replicate 2 is run in Phase 1 right after (fix_plan SC-3), the NEM replicate 2 in Phase 6. If ERN disappears before replicate 2, F3 stays *directional* at best.
- **Pooled tests:** dedupe by base id (`X` / `X_abs` share a haystack); S and M rows are disjoint qids on fresh_v2.
- **Per-method rules:** as written in `methods.md`; they are not repeated here. A rule cannot be loosened after the first scored call of that arm (SPEC-CHANGE).

## 7. Steps

### S0 — plan session (0 req)
Read brief/methods/orchestration/spec rule/traps; this file; `fix_plan.md` with the per-phase estimate. **Stop → Dmitry** for confirmation (items in `fix_plan.md` §A). Then freeze.

### S1 — Phase 0 (0 req), in this order
- **S1-0** harness modules that every later step needs (code only, no LLM): `scripts/s14_preflight.py`, `lme/s14_stats.py`, `scripts/s14_replay.py` (+ `scripts/s14_summarize.py`), `scripts/s14_build_dev_sets.py` (`overabs23`), `configs/archs/S14-*.yaml` for the ERN and NEM reader arms, `tests/test_s14_{budget,stats,ernie}.py`. Also the **pure-code halves** of the methods the planted bugs target: rule-based `predicted_type` planner and fallback logging (`lme/s14_query.py`), quote validator, `NONE` re-ask, latest-value code (`lme/s14_extract.py`), answer-gate and step cap (`lme/s14_agent.py`). Q1 templates and the Q2 prompt text are written here too, so Q8 can run on Day 3 as `orchestration.md` §2 schedules it. Prompts for X-methods, G1b and C1 land in their own phase, before that arm's smoke.
- **S1a** logging upgrade (V4): `lme/llm.py`, `lme/s14_log.py`, `tests/test_s14_logging.py`; fake smoke shows all fields.
- **S1b** findings ledger + judge-rule ledger (V1, V2, V3): scan `results/lme/*/*/manifest.json`; rows with `mode ∈ {fake, proxy, replay}` or `real_calls == 0` get `validity=EXCLUDED_NO_REAL_CALLS` (measured 2026-11-30 over 701 manifests: fake 244, proxy 54, replay 1, real-mode with zero calls 16, `mode` missing with zero calls 5); the 81 older manifests with no `mode` field but `real_calls > 0` are kept as `LEGACY_REAL`; rows from A59/A61 (incl. `-pre`) get `INVALID_ACCURACY` (cost kept); set status labels per §2; each number tagged `judge_rule ∈ {old, abs_only}` and `judge_mode ∈ {single, batch8}`. Check that every pin in `results/lme/gate_s02.json` and the s13 replay inputs resolves to a `mode=real` folder.
- **S1c** historical fallback count (V5) from `query.jsonl` and `calls.jsonl` of DECOMP/MULTI/D-TIME/REWRITE/STEPBACK runs; "not recoverable" is a valid answer and is recorded.
- **S1d** truncation audit (V6) with the embedder's own tokenizer: share of index units > 512 tokens for A72/A75 (session units), A74 (400-word pieces), A82 (turn units), per arm; flags written to the ledger. Output decides S4.
- **S1e** D2 offline rebuild + rename (V7, V8): rebuild extract prompts for the 5 qids from saved packs; assert non-empty session text; relabel the run `S13-D2-on-A75-packs` in the ledger (the folder is not renamed; it is committed history).
- **S1f** per-type and `_abs` reports for all valid runs under the `_abs`-only rule (V9) and recall curves (S1: all-evidence recall, gold-in-final-pack, evidence-turn recall; k = 1…50; per type; S and M). Runs on dev sets (pool120, hard30, union61, val40) now; the fresh_v2 curve is added after S1h.
- **S1g** fresh_v2 build + leak-guard report + freeze (V10, A9). Add to ban list after the freeze commit.
- **S1h** pack builds (0 calls): A72-S on `fresh_v2_s`; A72-M and A75-M on `fresh_v2_m`; the R2 inputs (A72-M and A75-M packs for `m_union61`, oracle packs for hard30); oracle-at-k for fresh_v2. Noise packs (S3) and the S5 multi-question packs are built by the same script at the start of their own step. Reproduction test on ≥ 10 saved qids per arch (must be byte-identical) runs first and blocks the rest.
- **S1i** judge packet (V11, 50 items, blinded, stratified by type/arm/judge verdict) → blind-rater subagent rates all 50; Dmitry spot-checks 10; agreement via `analysis/judge_validity` schema. Stop trigger: disagreement > 20 %.
- **S1j** context-limit check (V12): metadata only. Recorded 2026-11-30: ERN 1,024,000 ctx (max completion 921,600; supports `reasoning`, `reasoning_effort`); NEM-VL free 1,000,000 ctx (max completion 131,072; `reasoning` but **no** `reasoning_effort`). The 1M noise point is not context-blocked; it is quota- and latency-bound.
- **S1k** planted-bug tests (§8; they run against the S1-0 pure-code modules) and `audit-base` on Phase 0 → GATE P0.

### P1 and later
Run in the order of `orchestration.md` §2. For every new arm: write the arm card (`checks/arm-<id>.md`: finding link, paper section, set, baseline, rule copied from `methods.md`, estimate, STD-ACC/STD-COST columns) **before** the smoke; smoke3 → debug8 → scored; commit; checkpoint.

**R3 reasoning probe (first scored-quota step, 2–4 req).** 4 calls on 2 debug items: {NEM, ERN} × {`reasoning.enabled=false` (control, today's default), `enabled=true`}. Read `reasoning_tokens` and `text_source`. s12 follow-up recorded "reasoning-only/length" retries for ERN under `enabled=false`, so the control matters: tokens under `false` mean the switch does not turn reasoning off. Results decide R4 per model.

**R1 / R1-rep.** Reader-only replay on `fresh_v2` packs (A72-S, A72-M, A75-M) with CUR; models NEM and ERN; judge Ultra free single mode, `_abs`-only rule. `s14_replay.py` refuses a set that is not on the leak-guard-passing list and refuses to run ERN if `served_model` mismatches.

**R4 on dev, not on fresh_v2 (SC-2); Tier 2, low level only (high is Tier 3).** Levels off / low on `overabs23` + `hard30` (diagnostic). Only the pre-registered final reasoning setting enters fresh_v2, once, in Phase 6. `reasoning_effort` is sent only to models whose metadata lists it (ERN); NEM-VL uses `reasoning.max_tokens` buckets (0 / 800 / 3000) — two different scales, never pooled.

**X-methods:** until X5 reports, every extraction arm uses one session per call (X5 level 1) so the X1/X2/X6 arms are comparable; X5's winner only changes Phase 3 arms (recorded as a batching variable in the arm card). Prompt text lives in `lme/s14_extract.py`; the prompt sha is logged and the file is committed before the arm's smoke. Contract (all X1–X4, X7): each fact is `{item, value, date, session_id, quote}`; `quote` must occur verbatim in that session (checked in code; failing quotes are dropped and counted); `NONE` is allowed only if the model also returns `no_quote_possible: true`, and the code re-asks once with the instruction "copy the lines that mention <entity>" before accepting `NONE` (counted as an extract call). Tier-2 X arms run on `dev_x30` (30 rows of `m_union61`, stratified by type, seed `20261201`, built by `s14_build_dev_sets.py`) with the ERN extractor; Draft X1 prompt skeleton: *"Question: …(date). List every statement in the session below that could help answer it. For each, give the session id, the date, the value, and an exact quote. If nothing relates, return an empty list and say why in one line."*

**Q-methods:** `predicted_type` from rules first (keyword/regex on the question text, ordered), one cheap call only when rules return `unknown`. Q1 templates frozen in `lme/s14_query.py` (update / multi-session / temporal / preference / other). Q7 date window: parse range from question relative to the question date; empty range falls through to unfiltered retrieval and is logged (`empty_range=true`).

**Agents:** tools `open_session(id)`, `later_mentions(entity)`, `neighbors(id)`, `search(keywords, date_range)`, `answer(text, evidence_session_ids)`. Code enforces: step cap 6 (forced answer at cap), and in every arm whose tool list includes `later_mentions` (G3, G1b) `answer` is refused until it was called when `predicted_type ∈ {update, temporal}`. G0, G1a and G2 have the tool lists `methods.md` gives them; they answer without that gate and their update/temporal rows are reported as such. Buckets logged per §4. No model-written code is executed anywhere (counts, dates, latest value are code in `lme/s14_extract.py`).

**Q2, Q3, Q4/Q5, L1, L2, S5:** `methods.md` is the spec for each. Code contracts: Q2 prompts per type, one call, output logged as the query list; Q3 entity sweep is BM25 over extracted capitalised/quoted entities (0 calls); Q4/Q5 standing-query lists are frozen text in `lme/s14_query.py`, appended to the pack with a logged `pack_source` per unit; L1 dedupe and L2 ordering are 0-call transforms of saved packs inside `s14_pack_builder.py` (`mode=dedupe|edge_order`); S5 packs concatenate k questions' histories in one context, built by the same script (`mode=multi_q`).

**C1:** chunker splits the full M history (date order) into chunks of ≤ 100k reader tokens; call i sees chunk i + question + notes so far; the last call sees notes only. Notes must carry dates and quotes (X1 contract).

**P6 (day 7):** `HL1` arms, each ×2 replicates with flips reported: CUR (NEM, ERN), A75 (NEM, ERN; M rows), TEMP (NEM, ERN), plus the Tier-2 winners that reached the reader, at their frozen configs and on the ERN reader (the NEM replicate only if budget remains), plus the R4-low setting if R4 ran and passed. Replicates already run in Phase 1 (R1, ERN rep2) count as replicates and are not re-bought; the cut order inside P6 is: Tier-2 winners on NEM, then TEMP-NEM rep2. `blind-rater` on every claimed gain. Then `findings-ledger.md`, `closeout-report.md` (A13), Pareto figures, README + `ARCHITECTURE.md` updates (`fresh_v2` ban, logging fields, 0-call pack builder, ERN rule, attempts ledger, header "current stage"). Methods not run appear in the report as `deferred — budget (tier 3)`.

## 8. Tests (mapped to acceptance rules and planted bugs)

| Test file | Asserts | Rule / plant |
|---|---|---|
| `tests/test_s14_logging.py` | fake run emits every §4 field; `reasoning_tokens` is `None` not 0 when absent; `reasoning_body_dropped` set on the 400-retry path; `text_source` flags reasoning fallback | A3, A5, plant 5 |
| `tests/test_s14_ledger.py` | `real_calls = 0` / `mode != real` / `pack-only` run is excluded from tables; A59/A61 accuracy marked INVALID; every number has a judge-rule tag | A1, A2, plant 1 |
| `tests/test_s14_fresh_v2.py` | 70 qids; 35 + 35 disjoint; passes guard; `_abs` count = 5; all 5 clean `_abs` included; selection byte-identical on rerun; twin of a banned id refused before any call | A9, plant 6 |
| `tests/test_s14_packs.py` | NoLLM pack equals saved pack (fixture of 3 saved qids); any `chat` call raises; oracle-at-k pack matches method k and token count ± 5 % and contains every gold session | A8 |
| `tests/test_s14_ernie.py` | ERN arch has `fallbacks == []`; `model_served` mismatch marks the run INVALID_MODEL and refuses the table; `LME_ALLOW_PAID=1` refuses the s14 runner | A7, A14, plant 4 |
| `tests/test_s14_query.py` | planner never reads `question_type`; fallback rows carry `fallback=true` and are excluded from method tables; D-TIME window comes from the question, not a forced 28 days | plants 2, 3 |
| `tests/test_s14_extract.py` | quote not in session → dropped and counted; `NONE` without `no_quote_possible` re-asks once; latest-value code picks the newest date | plant 7 |
| `tests/test_s14_agent.py` | `answer` on an update question without `later_mentions` is refused; step cap forces an answer; buckets logged | plant 8, A11 |
| `tests/test_s14_truncation.py` | a unit over 512 tokens is flagged, not silently cut | plant 9 |
| `tests/test_s14_stats.py` | PARTIAL/ABSENT-gold rows are excluded from reader-gain tables; sign test matches the s13 value (2W/9L → 0.065); `floor(n)` anchors | plant 10, A6 |
| `tests/test_s14_chain.py` | chunks ≤ 100k reader tokens; notes carry date + quote; last call sees notes only | A11 |
| `tests/test_s14_report.py` | `closeout-report.md` has the A13 sections; `scripts/s14_method_status.py` fails if a `methods.md` id is missing from the status table; two replicates required for a `confirmed` label | A10, A12, A13 |
| `tests/test_s14_no_model_code.py` | no `exec`, `eval`, `subprocess`, `compile` in `lme/s14_*.py`; counts, dates, latest value computed in code | A14 (model-code clause) |
| `tests/test_s14_budget.py` | preflight refuses when `spent + estimate > cap − 100`; approvals entry required above 750; attempts ledger counted | A14 |

Plants 1–10 are also run as the `orchestration.md` §6 planted-bug test against `audit-base` / `audit-experiment-results`; results in `checks/plants/` and `audits/<date>-planted-bug-test.md`.

## 9. Traceability (brief acceptance rules → where enforced)

| Rule | Enforced by |
|---|---|
| A1 | S1b ledger, `test_s14_ledger` |
| A2 | S1b judge-rule tags, `s14_stats` refuses cross-rule comparisons |
| A3 | S1a, V4 smoke gate, GATE P0 |
| A4 | `s14_summarize.py` columns; audit-experiment-results checks the columns |
| A5 | R3 → R4 gate, `text_source` / `reasoning_tokens` columns |
| A6 | §6 + `s14_stats.py` |
| A7 | `test_s14_ernie`, `model_served` check, ERN halt rule |
| A8 | S2 builder + §6 saturation rule + S1 curves |
| A9 | S1g, guard report, `test_s14_fresh_v2` |
| A10 | method-status table in `fix_plan.md` §F (one row per `methods.md` id) |
| A11 | `lme/s14_agent.py`, `lme/s14_chain.py`, tests |
| A12 | R1-rep (ERN, Phase 1), HL1 (Phase 6) |
| A13 | `closeout-report.md` template in P6 |
| A14 | preflight, ledger, `test_s14_budget`, held-out grep (`scripts/s10_heldout_grep.py`) on every committed set and report |
