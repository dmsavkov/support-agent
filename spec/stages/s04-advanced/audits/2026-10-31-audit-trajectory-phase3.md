# audit-trajectory audit - s04-advanced - 2026-10-31

Snapshot: branch HEAD `5414d79d03d32e6c645599f247a18a9fedbd1c29` (ref `cursor/s04-phase1-d1-evrec-823a`); Ask mode blocked `git` shell so freeze-commit mtime/log not rechecked beyond `plan.md` text. Key runs: `A61/20261030_231906` (real debug8, 54 calls, acc 0.75), `A59/20261031_005434` (real debug8, 88 calls, acc 0.75), canaries `A59/20261031_000400` / `004032` / `005140`, proxy `A59/20261031_030621` (EVREC-degraded 0.375), baseline `A72/20261030_230800` (0.75, 16 calls). Budget: `results/lme/_budget/budget_day.json` day=`2026-10-31` count=`137`; `approvals.json` has `"2026-10-31": 200`. 
Purpose: Given phase-3 execution so far, continue / adjust / step back? | Decision it feeds: stop further real spend / log phase-3 screen / merge prep? 
Handoff note: executor framed outcomes (A61/A59 0.75, process miss, ~137/200); treated as pointers only; numbers recomputed from raw metrics/manifests/calls.

## Verdict
**ADJUST** — stop further D3 real spend (n=8 screen is flat vs A72; ladder deeper steps are not justified), but do **not** jump straight to EXPERIMENTS or merge: run `audit-experiment-results` first, and treat A59 as a cost/truncation-caveated screen because write calls/Q fail A7 and residual length truncations remain.

Phase 3 answered the brief’s cheap screen question: A59 (b10 extract) and A61 (2-layer tree) both score **0.75** on the same debug8 ids as free-ultra A72, with much higher write cost and no accuracy lift. User +200 is intact (137/200). Remaining spend on b3/b1/raw would not change that screen. What is *not* OK yet is closing the stage as “done”: orchestration requires experiment-results before EXPERIMENTS; A59 fails expected A7 (±30% of ~5 write/Q); post-trunc-fix full run still has 19/`finish_reason=length` writes; FakeLLM EVREC for A59 is still degraded. Confidence high on stop-spend and flat accuracy; medium on exact cause of proxy cache miss after real writes.

Alternatives (tradeoffs):
1. **(a) Stop reals → experiment-results → Screen-only EXPERIMENTS → merge prep with open A7/process caveats.** Cost ~$0. Risk: A7 open item blocks a strict “done test” until human disposition. Tells you whether the screen numbers are trustworthy enough to log. **Recommend.**
2. **(b) Spend remaining ~63 on 0-accuracy write-cache EVREC replay / tooling only (no new accuracy arms).** Cost up to remaining budget. Risk: still EVREC-degraded if cache keys miss (as in `A59/030621`). Tells you proxy fidelity for A59, not frontier movement.
3. **(c) Launch A59 b3/raw or another D3 real.** Cost large vs remaining +200. Risk: plan 3.2 says only after b10 is read and only for winners; b10 tied baseline. Low information. **Do not.**

**Next trigger for audit-trajectory:** after `audit-experiment-results` is disposed in `fix_plan.md` and before any new `mode=real` with `real_calls>0`; also if anyone schedules b3/b1, or if day count approaches the +200 approval without a matching screen close.

## Issues

### #1 A59 b10 write calls/Q fail A7 and sit near the >10 stop — MAJOR (blocks clean “A7 passed” / merge-as-done; not a reason to spend more)
**What's wrong.** Brief expected value: D3-b10 ≈ 5 write calls/Q, stop if >10. A7: within ±30% of 5 → about 3.5–6.5. A59 full real shows `real_calls_by_role.write=72` on n=8 → **9.0 HTTP write/Q**; `writer_calls=79` → **9.875** including cache hits. That fails A7 and is just under the >10 stop.
**Evidence.** `results/lme/A59/20261031_005434/manifest.json` (`write`: 72, `cache_hits.write`: 7); `metrics.json` (`writer_calls`: 79, `n`: 8). Per-qid write counts in `predictions.jsonl` sum to 79 (8+9+11+13+7+9+9+13). Contrast A61 `231906`: write HTTP 38/8 = **4.75**/Q (within a ~5 band). Plan 3.1 assumed ~5 write/Q and ~56 total calls; A59 used 88.
**Why it matters for the goal.** Must-have A7 / expected-values gate whether the D3 ladder is the named method at the intended cost. Merge prep claiming A7 green would mislead.
**How it arises.** Truncation retries after `finish_reason=length` inflate batch call count above ⌈sessions/10⌉ (see #2).
**Confidence.** High on the arithmetic; medium that “write calls” for A7 means HTTP-only vs writer_calls-including-cache (both exceed 6.5).
**How to verify or refute.** `jq '.real_calls_by_role.write / .n_questions' manifest.json` and `jq '.writer_calls / .n' metrics.json`. Refute if A7 was redefined to count only unique successful batches or cold-start only.
**Fix direction.** Do not spend more reals to “fix A7” on this screen. Log Screen-only with A7 fail; human decides SPEC-CHANGE vs open debt. Optional later: smaller batches / higher writer max_tokens / split-before-call — as a code fix, not a budget burn.

### #2 Trunc “fix” still leaves heavy length truncations; that drives #1 — MAJOR (for method fidelity of the A59 screen)
**What's wrong.** Full A59 run reports `writer_truncated: 19`, `writer_parse_fail: 19`, `writer_parse_ok: 60`. `writer.jsonl` has 19 `"finish_reason": "length"` and 60 `"stop"`. Canary after fix (`005140`) still had `writer_truncated: 1`. Truncation was mitigated enough to get `status=success`, not eliminated.
**Evidence.** `metrics.json` and Grep count on `writer.jsonl` for `005434`; canary `005140/metrics.json`. Calls show many `tokens_out: 8000` with `cached: false`.
**Why it matters.** Screen accuracy may understate a clean b10 extract; cost is inflated by retries. EXPERIMENTS must not imply a healthy write path.
**How it arises.** `batch_extract` at `max_tokens: 8000` on dense b10 session packs still hits length; fix splits/retries rather than preventing first-pass overflow.
**Confidence.** High that truncations occurred; medium on accuracy impact (recall_at_k still 1.0 on scored items).
**How to verify or refute.** Count `finish_reason=length` in `writer.jsonl`; if 0, this issue is wrong.
**Fix direction.** Caveat the screen row; defer deeper ladder; any write-path fix is engineering, not more debug8 arms.

### #3 Flat 0.75 vs A72 on identical debug8 — supports stop; do not deepen ladder — NOTE (for spend) / supports ADJUST
**What's wrong.** (Not wrong — decisive for spend.) A59 and A61 match A72 accuracy 0.75 (6/8). Same hard items fail (TR `370a8ff4`, MS `0a995998`). Plan 3.2: b3/b1 only after b10 is read and only for top configs — no accuracy reason to continue.
**Evidence.** Metrics `accuracy: 0.75` on `A59/005434`, `A61/231906`, `A72/230800`; same `question_ids` / `split_sha256`.
**Why it matters.** Further real spend fails cheap-first intent.
**Confidence.** High for n=8 screen stop; high that n=8 cannot separate small gains (phase-2 already noted).
**How to verify or refute.** Diff judge_label vectors across the three prediction files.
**Fix direction.** Stop D3 reals; Screen-only ledger after experiment-results.

### #4 Process: D3 real ahead of phase-2 audit close; A59 full without successful write-cache EVREC — MAJOR (process; already partly logged)
**What's wrong.** Trajectory r1 required phase-2 experiment-results before D3 real; A61 `231906` ran earlier (logged CONFIRMED process miss). Post-phase-2 actions said no new D3 real until trunc fix **and** write-cache EVREC replay; executor then ran A59 full after trunc fix. Proxy `A59/030621` after the real still shows `source_tag: EVREC-degraded`, `evidence_recall: 0.375`, `cache_hits.write: 0` — ranking from FakeLLM EVREC still invalid.
**Evidence.** `fix_plan.md` trajectory #1 / post-audit actions; `A61/231906` created_at ~23:47 UTC 2026-10-30; `A59/030621/manifest.json` + metrics.
**Why it matters.** Gate order exists so EXPERIMENTS don’t outrun audits; EVREC ranking of A59 remains unsafe.
**Confidence.** High on timeline vs audit files; medium why write cache didn’t hit in proxy (arch/key/FakeLLM path).
**How to verify or refute.** Compare audit report mtimes/shas to run `created_at`; for cache, inspect `cache_key_prefix` and whether proxy uses `proxy-writer` without disk replay.
**Fix direction.** Keep A61/A59 as screen-only pending phase-3 experiment-results; do not claim EVREC rank for A59; optional 0-call cache-debug (alternative b), not more accuracy runs.

### #5 Budget / free-only / fallback look held — clean for stop-spend — NOTE
**What's wrong.** Nothing material. Day count 137 ≤ approval 200; soft 750 unused. Scored runs use `:free` models; `fallback_used: false`. No A60 folder (ladder is A59 parameter) — consistent with skipping deeper batches.
**Evidence.** `budget_day.json`, `approvals.json`, manifests for A59/A61.
**Why it matters.** Confirms stopping is not a budget-panic; remaining ~63 is better left unused than burned on dead ladder steps.
**Confidence.** High on file values; could not shell-sum all day’s runs independently (Ask mode).
**Fix direction.** None for spend; keep asserting free-only on any future real.

## What I could not check
- Full `git log` since freeze / whether `plan.md` blob changed (shell blocked); relied on plan text “Frozen at stage start” and open item “Record the start commit…”.
- Exact UTC-day call composition totaling 137 (only key manifests + budget file).
- Live `cache/llm/` key presence explaining `030621` zero write cache hits.
- Full experiment-results correctness (leaks, claim tables) — out of trajectory scope; required next.

## Ambiguities and questions
1. **Does failing A7 on free-ultra b10 block stage done-test, or is Screen-only with A7 open OK?** Reading A: done test needs A7. Reading B: screen logs “A7 miss / trunc-inflated” and human carries debt. Affects merge prep, not stop-spend. **Human/executor via fix_plan.**
2. **Is A61 alone enough as phase-3 “proxy top 2–3” given FakeLLM EVREC couldn’t rank A59?** They ran both reals anyway. For logging, treat as free real screens of planned D3 arms, not EVREC-selected tops.

## Outside the inventory
- `results/lme/_evrec/phase3_a61_free_ultra.md` (executor note; not a substitute for EXPERIMENTS).
- Multiple A59 canary/fail folders (`000400`, `004032`, `234711`, …) — useful failure trail; keep for experiment-results.
- `A59/20261031_030621` post-real proxy still EVREC-degraded — add to orchestration inventory.

## What I checked and found clean
- Same debug8 ids / split hash across A59, A61, A72 compared runs.
- No `fallback_used` on scored free-ultra D3 reals; models are `:free`.
- A61 write/Q ~4.75 not the planted “~50/Q batch ignored” bug (planted checklist #4).
- Plan conformance on skip b3/b1 given flat b10 (3.2).
- User +200 approval mirrored in `approvals.json`; count 137.
- n=8 accuracy 0.75 not implausibly high; matches baseline.
- Process miss for early A61 already recorded in `fix_plan.md`.

---

**Verdict:** ADJUST 
**Blocking for next actions:** (1) no more D3 real spend; (2) do not EXPERIMENTS/merge until `audit-experiment-results` on A59/`005434` + A61/`231906` with A7/trunc/process caveats disposed. 
**Report path:** text only (Ask mode — executor should save verbatim to `spec/stages/s04-advanced/audits/2026-10-31-audit-trajectory-phase3.md` with sha256).

**Next steps for executor:** freeze snapshot → run `audit-experiment-results` (phase 3) → CONFIRMED/REFUTED in `fix_plan.md` → append Screen-only EXPERIMENTS if WITH CAVEATS → merge prep only after that; leave remaining +200 unspent unless human orders alternative (b).
